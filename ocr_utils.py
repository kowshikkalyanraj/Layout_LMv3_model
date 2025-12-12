import pytesseract
from PIL import Image
import numpy as np

def normalize_box(box, width, height):
    return [
        int(1000 * (box[0] / width)),
        int(1000 * (box[1] / height)),
        int(1000 * (box[2] / width)),
        int(1000 * (box[3] / height)),
    ]

def perform_ocr(image_path):
    image = Image.open(image_path).convert("RGB")
    width, height = image.size

    # Get OCR data
    ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

    words = []
    boxes = []
    
    n_boxes = len(ocr_data['text'])
    for i in range(n_boxes):
        if int(ocr_data['conf'][i]) > 0: # Filter out low confidence or empty text
            word = ocr_data['text'][i]
            if word.strip() == "":
                continue
                
            x, y, w, h = (ocr_data['left'][i], ocr_data['top'][i], 
                          ocr_data['width'][i], ocr_data['height'][i])
            
            # LayoutLMv3 expects [x1, y1, x2, y2]
            box = [x, y, x + w, y + h]
            normalized_box = normalize_box(box, width, height)
            
            words.append(word)
            boxes.append(normalized_box)

    return image, words, boxes
