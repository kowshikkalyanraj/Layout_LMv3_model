# Problem Entries Analysis

## ✅ CORRECT Entries (Good Results)
- Entry #1: Tashayanna Mixson, 621 42nd St E, Williston, ND 58801 ✅
- Entry #2: Sandy Benzin, 1000 Eaton, Cleveland, OH 44122 ✅
- Entry #3: Ralla Ramirez, Tampa, FL 33613 ✅ (street missing in OCR)
- Entry #7: Tashayanna E. Mixson, Mishawaka, IN 46545 ✅ (street missing in OCR)
- Entry #8: Ramier Property Management, 1331 Alrgort Freeway Ste 312, Euless, TX 76040 ✅
- Entry #16: Echo Design, 10 E 40th Street, New York, NY 10016 ✅

## ❌ WRONG Entries (Need Fixing)

### Entry #4: Jordyn Smith
**Current Output:** Norcross, GA 30071-2936
**Problem:** Missing street address "5995 Financial Drive"
**OCR Text:** `norcross ga 30071-2936, co62, 5995 financial drive, notifii llc, jordyn smith...`
**Should Be:** 5995 Financial Drive, Norcross, GA 30071-2936

### Entry #5: Dsnielle Mills
**Current Output:** Blvd Suite 230, Harvey, LA 70058-3310
**Problem:** Incomplete street - should be "2700 Whitney Ave"
**OCR Text:** `2700 whitney ave, blvd suite 230, emerald pointe apartment homes...`
**Should Be:** 2700 Whitney Ave, Harvey, LA 70058-3310

### Entry #6: New York Ny
**Current Output:** Allen And Overy. 20th Floor, Roseville, CA 95661
**Problem:** Wrong name (city extracted as name), wrong address (sender address)
**OCR Text:** `1221 avenue of the americas, ship, 9410 8, priority mail 2- day, 900 0659 3262 67, p, srra college blvd suite 230, allen and overy. 20th floor, 10020-1001, usps signature tracking, blangs, roseville ca 95661, new york ny, carlos gonzales...`
**Should Be:** Carlos Gonzales, 1221 Avenue of the Americas, New York, NY 10020

### Entry #9: Com Pispice
**Current Output:** Chicago, IL 60611-7445
**Problem:** Wrong name, missing street "530 N. Lake Shore Drive Ofc 2"
**OCR Text:** `chicago il 60611-7445, one 7 regional rate box a, llc, co34, notifii l, i, ship, 8 postaqe fees paid, 0628000ww, 9410 8116 9900 0728 4497 29, priority mail 2-day, t0., 530 n. lake shore drive ofc 2, com pispice...`
**Should Be:** Jhoanna Cochico-Adorno, 530 N. Lake Shore Drive Ofc 2, Chicago, IL 60611

### Entry #10: null
**Current Output:** Co02, Webster, TX 77598
**Problem:** "Co02" is not a street, missing real name
**OCR Text:** `priority mail 3-day, co02, 9410 8116 9900 0838 6568 64, webster tx 77598 -2032, 110 magellan cir, olympus, colquitt, patricia...`
**Should Be:** Patricia Colquitt, 110 Magellan Cir, Webster, TX 77598

### Entry #11: Rams Village
**Current Output:** 379624, Fort Collins, CO 80521-3397
**Problem:** "379624" is not a street, missing "Constitution Ave"
**OCR Text:** `c100, notifii llc, 379624, 8150 srra college blvd suite 230, p, fort collins co 80521-3397, 9780201, 900, roseville ca 95661, shp, rams village, nicole mizer, constitution ave...`
**Should Be:** Nicole Mizer, Constitution Ave, Fort Collins, CO 80521

### Entry #12: Hold At Following Location:
**Current Output:** Folsom, CA 95630
**Problem:** Wrong name (instruction text), missing real name and street
**OCR Text:** `hold at following location:, shipper, nier amor-eddmerde, ral rec ipient address, folsom ca 95630, 9611358 782 1093 7444941 9, fedx intercept 3 03 rth label 5819 6244 at o962, 96630, bt 251, ashok kandipati, hal, 1850 prairie city rd...`
**Should Be:** Ashok Kandipati, 1850 Prairie City Rd, Folsom, CA 95630

### Entry #13: Anery Pamgano Beach
**Current Output:** Sute 230, Pumgiana Beach, FL 33062
**Problem:** Wrong name, incomplete street
**OCR Text:** `p, 275 n federal hwy, sute 230, usps tracking, pumgiana beach fl 33062 4343...`
**Should Be:** (Unknown name), 275 N Federal Hwy Suite 230, Pompano Beach, FL 33062

### Entry #14: Al Raie Paooed Envelope
**Current Output:** 6250007582, North Bethesda, MD 20852-7301
**Problem:** Wrong name, "6250007582" is not a street, missing "5405 Tuckerman Lane"
**OCR Text:** `endick, llc, c046, 5405 tuckerman lane, 6250007582, al raie paooed envelope, casrispica, ship, 9405 5116 9900 0670 2810 09, 8150 srra college blvd suite 230, p, usps tracking, us postage fees paid, stan, notifil, roseville ca 95661, north bethesda md 20852-7301, inigos crossing, priority mail 2-daym, mustata kamel...`
**Should Be:** Mustafa Kamel, 5405 Tuckerman Lane, North Bethesda, MD 20852

### Entry #15: null
**Current Output:** null, null
**Problem:** No address found
**OCR Text:** `co02, andrea colagrande, notif llc, 8150 srra coll...`
**Should Be:** Andrea Colagrande, 25 Mason Street, San Francisco, CA 94102

## Root Causes

1. **Numbers mistaken for streets** (379624, 6250007582, Co02)
2. **Street addresses appearing BEFORE city/state/ZIP** in the text
3. **Names appearing in wrong positions**
4. **Instruction text mistaken for names** ("Hold At Following Location")
5. **OCR errors in names** ("Com Pispice", "Al Raie Paooed Envelope")
