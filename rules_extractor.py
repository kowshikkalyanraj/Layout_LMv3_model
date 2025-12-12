import re

class RuleBasedExtractor:
    def __init__(self):
        self.zip_pattern = r'\b\d{5}(?:-\d{4})?\b'
        
        # Blacklist for Sender/Return Addresses (Strong penalties)
        # Only 95661 (Roseville, CA) is the confirmed sender ZIP for Notifii LLC
        self.sender_zips = ["95661"] 
        self.sender_streets = [
            "8150 srra", "8150 sierra", "8150 s8rr", "8150 s",
            "sierra college blvd", "srra college", "notifii", "return to"
        ]
        self.sender_cities = ["roseville"]
        
        # Noise words to ignore when looking for names
        self.noise_words = [
            "usps", "tracking", "signature", "priority", "mail", "postage", "paid", "fees",
            "notifii", "llc", "inc", "ltd", "group", "apt", "suite", "ste", "blvd", "rd", "st", "ave",
            "ship", "to", "recipient", "address", "label", "fedex", "ground", "express",
            "p", "co", "c0", "station", "box", "regional", "rate", "id", "date", "weight",
            "zone", "commercial", "parcels", "return", "service", "department", "dept"
        ]

    def extract(self, text):
        print(f"DEBUG: Extracting from: {text[:50]}...")
        # Normalize
        text_clean = text.replace('\n', ', ').replace('[', '').replace(']', '')
        
        # 1. Find all potential addresses
        candidates = self._find_address_candidates(text_clean)
        print(f"DEBUG: Found {len(candidates)} candidates.")
        
        # 2. Pick the best address (Recipient)
        best_addr = self._pick_best_address(candidates)
        
        recipient_name = None
        address_str = None
        
        if best_addr:
            print(f"DEBUG: Best Address Selected: {best_addr['full_text']} (Score: {best_addr['score']})")
            address_str = best_addr['full_text']
            
            # 3. Find Name
            recipient_name = self._find_name(text_clean, best_addr)
            print(f"DEBUG: Found Name: {recipient_name}")
        else:
            print("DEBUG: No valid address found.")
            
        return {
            "recipient_name": recipient_name,
            "address": address_str
        }

    def _find_address_candidates(self, text):
        candidates = []
        
        # Invalid street patterns (service-related text that shouldn't be treated as streets)
        invalid_street_patterns = [
            r'priority\s+mail',
            r'usps\s+(tracking|signature)',
            r'postage\s+fees',
            r'regional\s+rate',
            r'fedex',
            r'^\s*p\s*$',  # Just "P" alone
            r'^\s*to\s*$',  # Just "TO" alone
            r'^\s*ship\s*$',  # Just "SHIP" alone
        ]
        
        # Find all ZIPs
        for match in re.finditer(self.zip_pattern, text):
            zip_code = match.group()
            start, end = match.span()
            
            # Expand backwards to find State and City
            pre_zip = text[:start].strip()
            
            # Regex for State (2 letters)
            state_match = re.search(r'\b([a-zA-Z]{2})\b[\s,]*$', pre_zip)
            
            if state_match:
                state = state_match.group(1)
                state_start = state_match.start()
                
                # Expand backwards for City/Street
                pre_state = pre_zip[:state_start].strip()
                if pre_state.endswith(','): pre_state = pre_state[:-1].strip()
                
                parts = [p.strip() for p in pre_state.split(',')]
                
                if not parts: 
                    parts = [pre_state.split()[-1]] if pre_state else []
                
                if not parts: continue
                
                # Last part is city
                city = parts[-1]
                
                # NEW APPROACH: Search ALL parts before city for valid street addresses
                # Score each potential street and pick the best one
                street_candidates = []
                
                for i in range(len(parts) - 2, -1, -1):  # All parts before city
                    part = parts[i]
                    part_lower = part.lower()
                    
                    # Skip if contains another ZIP
                    if re.search(self.zip_pattern, part):
                        continue
                    
                    # Skip tracking numbers
                    if re.match(r'^\d{4}\s+\d{4}\s+\d{4}', part):
                        continue
                    
                    # Skip sender patterns
                    if any(sender_st in part_lower for sender_st in self.sender_streets):
                        continue
                    
                    # Skip invalid patterns
                    is_invalid = False
                    for pattern in invalid_street_patterns:
                        if re.search(pattern, part_lower):
                            is_invalid = True
                            break
                    if is_invalid:
                        continue
                    
                    # Skip person names (unless they have numbers/street indicators)
                    words = part.split()
                    if len(words) >= 2 and not re.search(r'\d', part):
                        if all(w[0].isupper() for w in words if w):
                            continue
                    
                    # Check if it's a valid street
                    has_number = re.search(r'\d', part)
                    has_street_indicator = re.search(r'\b(st|street|ave|avenue|blvd|boulevard|rd|road|dr|drive|ln|lane|way|ct|court|pl|place|pkwy|parkway|hwy|highway|cir|circle|suite|ste|apt|unit|box|hwy)\b', part_lower)
                    
                    if has_number or has_street_indicator:
                        # This is a potential street address
                        street_score = 0
                        
                        # Prefer streets with numbers
                        if has_number:
                            street_score += 10
                        
                        # Prefer streets with indicators
                        if has_street_indicator:
                            street_score += 5
                        
                        # Prefer streets closer to city (higher index)
                        proximity_score = i / max(len(parts), 1) * 5
                        street_score += proximity_score
                        
                        # Penalize if it's just a number (like "379624")
                        if part.replace(' ', '').isdigit():
                            street_score -= 20
                        
                        # Penalize short codes (like "co02", "c100")
                        if len(part) < 6 and re.match(r'^[a-z]*\d+$', part_lower):
                            street_score -= 15
                        
                        street_candidates.append({
                            'text': part,
                            'score': street_score,
                            'index': i
                        })
                
                # Pick best street candidate
                street = ""
                if street_candidates:
                    street_candidates.sort(key=lambda x: x['score'], reverse=True)
                    best_street = street_candidates[0]
                    if best_street['score'] > 0:  # Only use if score is positive
                        street = best_street['text']
                        
                        # Check if there's a consecutive part that should be included
                        # (e.g., "2700 whitney" and "ave" might be split)
                        next_idx = best_street['index'] + 1
                        if next_idx < len(parts) - 1:  # Not the city
                            next_part = parts[next_idx]
                            next_lower = next_part.lower()
                            # If next part is a street indicator, include it
                            if re.search(r'\b(ave|avenue|blvd|boulevard|rd|road|dr|drive|ln|lane|way|ct|court|pl|place|suite|ste|apt|unit)\b', next_lower):
                                street = f"{street}, {next_part}"
                
                # Construct Address
                if street:
                    full_addr_text = f"{street}, {city}, {state} {zip_code}"
                else:
                    full_addr_text = f"{city}, {state} {zip_code}"

                # Score this candidate
                score = 10
                
                # Boost if address has a street (more complete)
                if street:
                    score += 30
                    # Extra boost if street has a number
                    if re.search(r'\d', street):
                        score += 20
                
                # STRONG penalties for Sender Addresses
                lower_addr = full_addr_text.lower()
                lower_street = street.lower() if street else ""
                
                has_sender_zip = any(bad_zip in zip_code for bad_zip in self.sender_zips)
                has_sender_street = any(bad_st in lower_addr for bad_st in self.sender_streets)
                has_sender_city = any(city in lower_addr for city in self.sender_cities)
                
                # Only apply STRONG penalty if it's clearly a sender address
                # (has sender street pattern AND sender ZIP/city)
                if has_sender_street and (has_sender_zip or has_sender_city):
                    score -= 200  # Very strong penalty - definitely sender
                elif has_sender_street:
                    score -= 100  # Moderate penalty - might be sender
                elif has_sender_zip and has_sender_city:
                    score -= 150  # Strong penalty - likely sender
                elif has_sender_zip or has_sender_city:
                    score -= 50   # Light penalty - could be sender
                
                # Boost if address appears early in text (likely recipient)
                position_ratio = start / max(len(text), 1)
                if position_ratio < 0.5:  # First half of text
                    score += 40
                
                # Boost if "Ship To" is nearby
                pre_addr_chunk = text[:max(0, start - 100)].lower()
                if "ship" in pre_addr_chunk or "to" in pre_addr_chunk:
                    score += 20
                    
                candidates.append({
                    "full_text": self._clean_case(full_addr_text),
                    "zip": zip_code,
                    "start": start - len(full_addr_text), 
                    "end": end,
                    "score": score
                })
            else:
                pass
                
        return candidates

    def _pick_best_address(self, candidates):
        if not candidates: return None
        # Sort by score descending
        candidates.sort(key=lambda x: x['score'], reverse=True)
        
        # Return best if score is reasonable
        if candidates[0]['score'] > -100:
            return candidates[0]
        return None

    def _find_name(self, text, address_entry):
        tokens = [t.strip() for t in text.split(',') if t.strip()]
        
        # Known sender companies to exclude
        sender_companies = ['notifii llc', 'notifii l', 'notifi llc', 'notifw l', 'notif llc']
        
        # OCR noise patterns to exclude
        ocr_noise_patterns = [
            r'^[a-z]{1,2}\s*$',  # Single/double letters like "p", "to", "co"
            r'^c0?\d+$',  # Codes like "co02", "c100"
            r'^\d+$',  # Pure numbers
            r'hold\s+at\s+following',  # Service instructions
            r'al\s+raie\s+paooed',  # OCR garbage
            r'suall\s+fatate',  # OCR garbage
            r'anery\s+pamgano',  # OCR error for "Pompano"
            r'com\s+pispice',  # OCR garbage
            r'pramier\s+property',  # OCR error for "Premier Property"
            r'ramier\s+property',  # OCR error for "Premier Property"
            r'nier\s+amor',  # OCR garbage
            r'ssy\s+ee',  # OCR garbage
            r'notifl\s+llc',  # Sender company variant
        ]
        
        # Location/business indicators (not personal names)
        location_indicators = [
            'apartments', 'apartment', 'homes', 'village', 'pointe', 'crossing',
            'parkway', 'station', 'office', 'location', 'beach', 'design group',
            'property management', 'management', 'corporation', 'church', 'condo',
            'llc', 'inc', 'ltd', 'corp', 'company', 'properties', 'design', 'echo',
            'group'
        ]
        
        clean_tokens = []
        for t in tokens:
            # Check if token is part of the chosen address
            if t.lower() in address_entry['full_text'].lower():
                continue
            if t.lower() in address_entry['full_text'].lower().replace(',', ''):
                continue
                
            if self._is_noise(t):
                continue
            
            # Skip known sender companies
            if any(sender in t.lower() for sender in sender_companies):
                continue
            
            # Skip OCR noise patterns
            is_noise = False
            for pattern in ocr_noise_patterns:
                if re.search(pattern, t.lower()):
                    is_noise = True
                    break
            if is_noise:
                continue
                
            clean_tokens.append(t)
            
        # Try to find names near the address in the original text
        # Look for tokens that appear before or after the address
        potential_names = []
        
        # Find position of address components in text
        addr_zip = address_entry['zip']
        zip_pos = text.lower().find(addr_zip.lower())
        
        if zip_pos > 0:
            # Look in a window around the address (before and after)
            window_start = max(0, zip_pos - 300)
            window_end = min(len(text), zip_pos + 150)
            window_text = text[window_start:window_end]
            
            # Extract potential names from the window
            window_tokens = [t.strip() for t in window_text.split(',') if t.strip()]
            
            # Pre-process tokens to split concatenated names (e.g., "bryancurley" -> "bryan curley")
            expanded_tokens = []
            for t in window_tokens:
                expanded_tokens.append(t)
                # Check if it's a concatenated name (lowercase followed by uppercase, no spaces)
                if ' ' not in t and len(t) > 5:
                    # Look for camelCase pattern (lowercase letters followed by uppercase letter)
                    if re.search(r'[a-z][A-Z]', t):
                        # Try to split on uppercase letters
                        split_name = re.sub(r'([a-z])([A-Z])', r'\1 \2', t)
                        if split_name != t and split_name.lower() != t.lower():
                            expanded_tokens.append(split_name)
            
            for t in expanded_tokens:
                if self._is_noise(t):
                    continue
                if any(sender in t.lower() for sender in sender_companies):
                    continue
                if t.lower() in address_entry['full_text'].lower():
                    continue
                
                # Skip OCR noise
                is_noise = False
                for pattern in ocr_noise_patterns:
                    if re.search(pattern, t.lower()):
                        is_noise = True
                        break
                if is_noise:
                    continue
                
                # Title-case single-word lowercase tokens (like "anissa")
                # before validation to allow them to pass
                t_check = t
                words = t.split()
                if len(words) == 1 and t.islower() and len(t) >= 4 and len(t) <= 10:
                    t_check = t.title()
                
                if self._is_valid_name(t_check):
                    # Calculate proximity to address (closer is better)
                    token_pos = window_text.lower().find(t.lower())
                    distance = abs(token_pos - (zip_pos - window_start))
                    potential_names.append({
                        'name': t_check,  # Use the title-cased version
                        'distance': distance
                    })
                
                # Also check for single-word names that might be part of a split name
                # (e.g., "colquitt" and "patricia" as separate tokens)
                words = t.split()
                if len(words) == 1 and len(t) > 3 and not re.search(r'\d', t):
                    # Check if it's capitalized OR all lowercase (OCR might lose capitalization)
                    if t[0].isupper() or t.islower():
                        # This could be a surname or first name
                        # Look for adjacent tokens in the window that might complete the name
                        t_idx = expanded_tokens.index(t) if t in expanded_tokens else -1
                        if t_idx >= 0:
                            # Check next token
                            if t_idx + 1 < len(expanded_tokens):
                                next_t = expanded_tokens[t_idx + 1]
                                next_words = next_t.split()
                                if len(next_words) == 1 and len(next_t) > 2 and not re.search(r'\d', next_t):
                                    if next_t[0].isupper() or next_t.islower():
                                        # Skip if either word looks like a location
                                        skip_words = ['olympus', 'station', 'village', 'tower', 'plaza', 'center']
                                        if t.lower() not in skip_words and next_t.lower() not in skip_words:
                                            # Try combining them (next_t is likely first name, t is likely last name)
                                            combined = f"{next_t.title()} {t.title()}"
                                            if self._is_valid_name(combined):
                                                token_pos = window_text.lower().find(t.lower())
                                                distance = abs(token_pos - (zip_pos - window_start))
                                                potential_names.append({
                                                    'name': combined,
                                                    'distance': distance
                                                })
                        
                        # Also check if this single word could be a name on its own
                        # (for lowercase concatenated names like "bryancurley")
                        if t.islower() and len(t) > 8:
                            # Might be a concatenated name - try to split it intelligently
                            # Look for common name patterns (e.g., "bryancurley" -> "Bryan Curley")
                            # Try splitting at common breakpoints
                            titlecased = t.title()
                            
                            # Try to find a split point (common first name lengths: 4-6 chars)
                            best_split = None
                            for split_pos in range(5, min(8, len(t) - 3)):
                                first_part = t[:split_pos].title()
                                second_part = t[split_pos:].title()
                                # Both parts should be reasonable name lengths
                                if len(first_part) >= 3 and len(second_part) >= 3:
                                    best_split = f"{first_part} {second_part}"
                                    break
                            
                            if best_split:
                                token_pos = window_text.lower().find(t.lower())
                                distance = abs(token_pos - (zip_pos - window_start))
                                potential_names.append({
                                    'name': best_split,
                                    'distance': distance
                                })
                            else:
                                # Fallback to just title-casing
                                token_pos = window_text.lower().find(t.lower())
                                distance = abs(token_pos - (zip_pos - window_start))
                                potential_names.append({
                                    'name': titlecased,
                                    'distance': distance
                                })
        
        # If no names found in window, fall back to all clean tokens
        if not potential_names:
            for t in clean_tokens:
                if self._is_valid_name(t):
                    potential_names.append({
                        'name': t,
                        'distance': 1000  # High distance for non-window names
                    })
        
        # Categorize and score names
        scored_names = []
        
        for item in potential_names:
            name = item['name']
            name_lower = name.lower()
            score = 100 - (item['distance'] / 10)  # Proximity bonus
            
            # Check if it's a location/business
            is_location = any(indicator in name_lower for indicator in location_indicators)
            
            # Check if it looks like a personal name (2-3 capitalized words, no business indicators)
            words = name.split()
            is_personal = (
                len(words) >= 2 and 
                len(words) <= 4 and
                not is_location and
                not re.search(r'\d', name)
            )
            
            # Scoring
            if is_personal:
                score += 50  # Strong boost for personal names
                # Extra boost for single-word names that look like first names (short, simple)
                if len(words) == 1 and len(name) >= 4 and len(name) <= 10:
                    score += 60  # Likely a first name - strong preference
                    # Extra boost if it's a common name pattern (starts with capital, all lowercase after)
                    if name[0].isupper() and name[1:].islower():
                        score += 20
            elif is_location:
                score -= 50  # Strong penalty for locations/businesses
            
            # Boost for common name patterns
            if len(words) == 2 and all(len(w) > 2 for w in words):
                score += 20  # "First Last" pattern
            elif len(words) == 3 and len(words[1]) == 2 and '.' in words[1]:
                score += 15  # "First M. Last" pattern
            
            # Penalize city/state names appearing as names
            us_states = ['new york', 'california', 'texas', 'florida', 'ohio', 'georgia']
            if any(state in name_lower for state in us_states):
                score -= 100
            
            scored_names.append({
                'name': name,
                'score': score,
                'is_personal': is_personal
            })
        
        # Sort by score
        scored_names.sort(key=lambda x: x['score'], reverse=True)
        
        # Return best name if score is reasonable
        if scored_names and scored_names[0]['score'] > 0:
            return self._clean_case(scored_names[0]['name'])
            
        return None

    def _is_noise(self, token):
        t = token.lower()
        if len(t) < 2: return True 
        if any(w == t for w in self.noise_words): return True # Exact match for short words
        if any(w in t for w in ["usps", "tracking", "postage", "paid", "priority mail"]): return True # Substring for phrases
        if re.search(r'\d', t): return True 
        return False

    def _is_valid_name(self, token):
        words = token.split()
        # Accept names with 1-4 words (relaxed from 2+ to handle split names)
        if len(words) < 1 or len(words) > 4: 
            return False
        if re.search(r'\d', token): 
            return False
        if re.search(r'[<>[\]{}]', token): 
            return False
        # For single-word tokens, ensure they're at least 3 characters and capitalized
        if len(words) == 1:
            if len(token) < 3:
                return False
            if not token[0].isupper():
                return False
        return True

    def _clean_case(self, text):
        return text.title()
