# Text Extraction Engine

This tool extracts **Recipient Names** and **Addresses** from raw text (e.g., OCR output) and generates a PDF report.

## Features
- **Input**: Text file containing raw OCR data (entries separated by `---`).
- **Output**: JSON results in Terminal + formatted PDF report.
- **Method**: Robust Rule-Based Extraction (Regex/Heuristics).

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements_text.txt
   ```

## Usage

1. **Prepare Input**:
   Edit `input_ocr.txt` and paste your raw text entries. Separate multiple entries with `---`.

   Example `input_ocr.txt`:
   ```text
   8150 srra colleqe blvd suite 230, ralla ramirez, tampa fl 33613-4722, usps tracking
   ---
   notifii llc, tashayanna mixson, 621 42nd st e, williston nd 58801-6810, postage fees paid
   ```

2. **Run Extraction**:
   ```bash
   python extract.py
   ```

3. **View Results**:
   - Check the Terminal for JSON output.
   - Open `results.pdf` for the report.

## Project Files
- `extract.py`: Main script.
- `rules_extractor.py`: Extraction logic.
- `input_ocr.txt`: Input data file.
