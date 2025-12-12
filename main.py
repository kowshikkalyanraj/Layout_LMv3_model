import argparse
import json
import os
from ocr_utils import perform_ocr
from model_handler import LayoutLMv3Extractor
from rules_extractor import RuleBasedExtractor

def main():
    parser = argparse.ArgumentParser(description="LayoutLMv3 Information Extraction")
    parser.add_argument("--image_path", type=str, help="Path to the input image")
    parser.add_argument("--text_input", type=str, help="Raw OCR text input (skips OCR and Model, uses Rules)")
    parser.add_argument("--method", choices=["model", "rules"], default="model", help="Extraction method")
    parser.add_argument("--model_path", type=str, default="microsoft/layoutlmv3-base", help="Path to fine-tuned model")
    
    args = parser.parse_args()

    result = {
        "recipient_name": None,
        "address": None
    }

    if args.text_input:
        # Direct text input mode (uses Rules only)
        print("Processing raw text input with RuleBasedExtractor...")
        extractor = RuleBasedExtractor()
        result = extractor.extract(args.text_input)
    
    elif args.image_path:
        if not os.path.exists(args.image_path):
            print(f"Error: Image not found at {args.image_path}")
            return

        print(f"Processing image: {args.image_path}")
        
        # 1. OCR
        print("Running OCR...")
        image, words, boxes = perform_ocr(args.image_path)
        raw_text = " ".join(words)
        print(f"OCR Text: {raw_text[:100]}...")

        if args.method == "model":
            # 2. LayoutLMv3 Inference
            print(f"Running LayoutLMv3 inference using {args.model_path}...")
            print("WARNING: Using base model without fine-tuning will yield random results.")
            extractor = LayoutLMv3Extractor(model_path=args.model_path)
            result = extractor.extract(image, words, boxes)
        else:
            # Use Rules on OCR text
            print("Running RuleBasedExtractor on OCR text...")
            extractor = RuleBasedExtractor()
            result = extractor.extract(raw_text)

    else:
        print("Please provide --image_path or --text_input")
        return

    # Output JSON
    print("\n=== Extraction Result ===")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
