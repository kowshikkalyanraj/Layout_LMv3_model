# Correct Answers for OCR Extraction

## Entry #2
**OCR Text:** `boulevard, 9410 8116 9900 0132 2248 20, 1000 eaton, ship, notifi llc, sandy benzin, eaton corporation, 8150 srra colle ge blvd suite 230, p, priority mail 2-- day, cleveland oh 44122-6058, usps signature tracking, roseville ca 95661, co28, t0`

**Current Output:**
- Name: Sandy Benzin ✅
- Address: 8150 Srra College Blvd Suite 230, Cleveland, OH 44122-6058 ❌

**CORRECT Output Should Be:**
- Name: Sandy Benzin
- Address: 1000 Eaton Boulevard, Cleveland, OH 44122-6058
- Reason: "1000 eaton boulevard" is the recipient address, "8150 sierra college" is sender (Notifii LLC)

---

## Entry #3
**OCR Text:** `p, priority mail 2-day, tampa fl 33613-4722, 9410 8116 9900 0520 658 27, 8150 s8rr collede buid sute 230, station 42, 201 monticella sardens piace, ralla ramirez, usps signature tracing`

**Current Output:**
- Name: Ralla Ramirez ✅
- Address: Tampa, FL 33613-4722 ❌ (missing street)

**CORRECT Output Should Be:**
- Name: Ralla Ramirez
- Address: 201 Monticella Gardens Place, Tampa, FL 33613-4722
- Reason: "201 monticella gardens place" appears before the name

---

## Entry #4
**OCR Text:** `norcross ga 30071-2936, co62, 5995 financial drive, notifii llc, jordyn smith, ship, 9410 8116 9900 0805 6075 09, 8150 srra college blvd suite 230, prigrity uail, p, priority mail 2- daym, victory world church, usps signature tracking, roseville ca 95661, to, postase  fees paid, 20ne  regional rate boxa, us`

**Current Output:**
- Name: Jordyn Smith ✅
- Address: 8150 Srra College Blvd Suite 230, Roseville, CA 95661 ❌ (sender address)

**CORRECT Output Should Be:**
- Name: Jordyn Smith
- Address: 5995 Financial Drive, Norcross, GA 30071-2936
- Reason: "5995 financial drive" appears with the recipient name, before sender info

---

## Pattern Analysis

Looking at the OCR text structure, I notice:
1. **Sender address is ALWAYS:** "8150 Sierra College Blvd Suite 230, Roseville CA 95661" (Notifii LLC)
2. **Recipient info appears BEFORE sender info** in most cases
3. The recipient address often appears **near the recipient name**
4. Multiple ZIP codes appear - need to identify which is recipient vs sender

## Solution Needed

The code needs to:
1. **Strongly penalize** "8150 Sierra College" addresses (sender)
2. **Look for addresses that appear NEAR the recipient name** in the text
3. **Prefer addresses that come BEFORE known sender patterns**
4. **Extract street addresses that appear in the first half of the text**
