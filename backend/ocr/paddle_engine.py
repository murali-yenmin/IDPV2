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
        self.ocr = PaddleOCR(use_angle_cls=True, lang=lang, use_gpu=use_gpu, show_log=False)

    def extract_text(self, image_path: str):
        """
        Extracts text and bounding boxes from an image.
        Returns a list of dictionaries with text and box coordinates.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")

        result = self.ocr.ocr(image_path, cls=True)
        
        # result is a list of lists (one for each page/image)
        # Each item in the inner list is [[box], (text, confidence)]
        
        extracted_data = []
        if result and result[0]:
            for line in result[0]:
                box = line[0]
                text, confidence = line[1]
                
                # box is [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
                extracted_data.append({
                    "text": text,
                    "confidence": float(confidence),
                    "bbox": box
                })
        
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
