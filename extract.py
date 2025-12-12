import json
import os
from rules_extractor import RuleBasedExtractor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def generate_pdf(results, output_path="results.pdf"):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    y = height - 50
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Extraction Results")
    y -= 30
    
    c.setFont("Helvetica", 12)
    
    for i, res in enumerate(results):
        if y < 100:
            c.showPage()
            y = height - 50
            
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, f"Entry #{i+1}")
        y -= 20
        
        c.setFont("Helvetica", 10)
        
        # Input snippet
        input_preview = res['input'][:80] + "..." if len(res['input']) > 80 else res['input']
        c.setFillColor(colors.gray)
        c.drawString(50, y, f"Input: {input_preview}")
        c.setFillColor(colors.black)
        y -= 20
        
        # Extracted Data
        c.drawString(50, y, f"Recipient Name: {res['data']['recipient_name']}")
        y -= 15
        c.drawString(50, y, f"Address: {res['data']['address']}")
        y -= 30
        
        # Draw line
        c.line(50, y, width - 50, y)
        y -= 20

    c.save()
    print(f"\nPDF Report saved to: {os.path.abspath(output_path)}")

def main():
    input_file = "input_ocr.txt"
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Please create it with your OCR text.")
        return

    print(f"Reading from {input_file}...")
    
    with open(input_file, "r") as f:
        content = f.read()
        
    # Split by delimiter '---'
    raw_entries = [e.strip() for e in content.split('---') if e.strip()]
    
    if not raw_entries:
        print("No entries found. Make sure to separate entries with '---'.")
        return
        
    extractor = RuleBasedExtractor()
    results = []
    
    print(f"\nFound {len(raw_entries)} entries. Processing...")
    print("-" * 40)
    
    for i, entry in enumerate(raw_entries):
        print(f"\nProcessing Entry #{i+1}...")
        data = extractor.extract(entry)
        
        # Print to terminal
        print(json.dumps(data, indent=2))
        
        results.append({
            "input": entry,
            "data": data
        })
        
    # Save to Text File
    output_txt = "output_results.txt"
    with open(output_txt, "w") as f:
        for res in results:
            f.write(f"Input: {res['input']}\n")
            f.write(f"Recipient Name: {res['data']['recipient_name']}\n")
            f.write(f"Address: {res['data']['address']}\n")
            f.write("-" * 40 + "\n")
            
    print(f"Results saved to text file: {os.path.abspath(output_txt)}")

    # Generate PDF (Optional, keeping it as it's useful)
    generate_pdf(results)

if __name__ == "__main__":
    main()
