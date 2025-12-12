from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification
import torch

class LayoutLMv3Extractor:
    def __init__(self, model_path="microsoft/layoutlmv3-base", num_labels=5):
        # In a real scenario, you would load a fine-tuned model path
        # For this example, we initialize the base model with a classification head
        # Note: The base model weights will be loaded, but the head will be random if not fine-tuned.
        
        self.processor = LayoutLMv3Processor.from_pretrained("microsoft/layoutlmv3-base")
        
        # Define label mapping (Example)
        self.id2label = {
            0: "O",
            1: "B-NAME",
            2: "I-NAME",
            3: "B-ADDRESS",
            4: "I-ADDRESS"
        }
        self.label2id = {v: k for k, v in self.id2label.items()}
        
        self.model = LayoutLMv3ForTokenClassification.from_pretrained(
            model_path,
            num_labels=len(self.id2label),
            id2label=self.id2label,
            label2id=self.label2id
        )
        self.model.eval()

    def extract(self, image, words, boxes):
        # Prepare inputs
        encoding = self.processor(
            image,
            words,
            boxes=boxes,
            return_tensors="pt",
            truncation=True,
            padding="max_length"
        )

        with torch.no_grad():
            outputs = self.model(**encoding)
        
        logits = outputs.logits
        predictions = logits.argmax(-1).squeeze().tolist()
        
        # Align predictions with words
        # The processor might split words into subwords, so we need to map back
        # However, for simplicity here, we'll try to map token predictions to words
        # A more robust way is to use the word_ids from the encoding
        
        word_ids = encoding.word_ids()
        
        extracted_data = {
            "recipient_name": [],
            "address": []
        }
        
        current_label = None
        current_text = []
        
        # Iterate through tokens and reconstruct entities
        # This is a simplified reconstruction.
        
        aligned_labels = []
        for i, word_id in enumerate(word_ids):
            if word_id is None:
                continue
            
            # We only take the label of the first subword of a word
            if i > 0 and word_id == word_ids[i-1]:
                continue
                
            pred_label = self.id2label[predictions[i]]
            aligned_labels.append((words[word_id], pred_label))

        return self._post_process(aligned_labels)

    def _post_process(self, aligned_labels):
        # Convert BIO tags to strings
        name_parts = []
        address_parts = []
        
        for word, label in aligned_labels:
            if label == "B-NAME" or label == "I-NAME":
                name_parts.append(word)
            elif label == "B-ADDRESS" or label == "I-ADDRESS":
                address_parts.append(word)
        
        # Join and clean
        # Note: This simple join doesn't handle spacing perfectly if OCR split words weirdly
        # but it's a starting point.
        
        recipient_name = " ".join(name_parts) if name_parts else None
        address = " ".join(address_parts) if address_parts else None
        
        return {
            "recipient_name": recipient_name,
            "address": address
        }
