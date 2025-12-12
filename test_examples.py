from rules_extractor import RuleBasedExtractor
import json

def test():
    extractor = RuleBasedExtractor()
    
    examples = [
        {
            "input": "8150 srra colleqe blvd suite 230, ralla ramirez, tampa fl 33613-4722, usps tracking",
            "expected_name": "Ralla Ramirez",
            "expected_addr_part": "8150 Srra Colleqe Blvd Suite 230" 
        },
        {
            "input": "notifii llc, tashayanna mixson, 621 42nd st e, williston nd 58801-6810, postage fees paid",
            "expected_name": "Tashayanna Mixson",
            "expected_addr_part": "621 42nd St E"
        }
    ]
    
    print("Running tests...")
    for ex in examples:
        res = extractor.extract(ex["input"])
        print(f"Input: {ex['input']}")
        print(f"Result: {json.dumps(res, indent=2)}")
        
        if res["recipient_name"] == ex["expected_name"]:
            print("Name: PASS")
        else:
            print(f"Name: FAIL (Expected {ex['expected_name']})")
            
if __name__ == "__main__":
    test()
