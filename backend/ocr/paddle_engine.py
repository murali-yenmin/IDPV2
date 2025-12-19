from paddleocr import PaddleOCR
import os

class OCREngine:
    def __init__(self, use_gpu: bool = False, lang: str = 'en'):
        """
        Initializes the PaddleOCR engine.
        - use_gpu: Whether to use GPU for inference.
        - lang: Default language for OCR. 'ch', 'en', 'hi', 'ta', 'ar', etc.
        """
        # Note: PaddleOCR supports multiple languages by passing a list or a single string.
        # For multi-language support, we can use 'multilingual' or specific language codes.
        self.ocr = PaddleOCR(lang=lang)

    def extract_text(self, image_path: str):
        """
        Extracts text and bounding boxes from an image.
        Returns a list of dictionaries with text and box coordinates.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")

        result = self.ocr.ocr(image_path)
        
        extracted_data = []
        if result and result[0]:
            for line in result[0]:
                try:
                    box = line[0]
                    # Defensive check for text and confidence unpacking
                    content = line[1]
                    if isinstance(content, (list, tuple)) and len(content) >= 2:
                        text, confidence = content[0], content[1]
                    elif isinstance(content, (list, tuple)) and len(content) == 1:
                        text, confidence = content[0], 0.0
                    else:
                        text, confidence = content, 0.0
                        
                    extracted_data.append({
                        "text": text,
                        "confidence": float(confidence),
                        "bbox": box
                    })
                except Exception as e:
                    print(f"Caught unexpected error: {e}")
                    return None
        return extracted_data

if __name__ == "__main__":
    # Test block
    import sys
    import json
    if len(sys.argv) > 1:
        test_path = sys.argv[1]
        try:
            engine = OCREngine(lang='en') # Can be changed to 'hi', 'ta' etc.
            data = engine.extract_text(test_path)
            print(json.dumps(data, indent=2))
        except Exception as e:
            print(f"Error: {e}")
