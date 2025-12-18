from typing import List, Dict

class OCRNormalizer:
    @staticmethod
    def normalize(ocr_results: List[Dict]) -> List[Dict]:
        """
        Normalizes OCR results:
        - Strips whitespace
        - Removes empty strings
        - Ensures consistent coordinate types (int)
        """
        normalized_data = []
        for item in ocr_results:
            text = item.get("text", "").strip()
            if not text:
                continue
                
            bbox = item.get("bbox", [])
            # Convert bbox coordinates to integers for easier processing
            normalized_bbox = [[int(coord[0]), int(coord[1])] for coord in bbox]
            
            normalized_data.append({
                "text": text,
                "confidence": round(float(item.get("confidence", 0)), 4),
                "bbox": normalized_bbox
            })
            
        return normalized_data

if __name__ == "__main__":
    # Test block
    sample_ocr = [
        {"text": "  INVOICE  ", "confidence": 0.998, "bbox": [[10.5, 10.5], [100.5, 10.5], [100.5, 50.5], [10.5, 50.5]]},
        {"text": "", "confidence": 0.5, "bbox": [[0, 0], [10, 0], [10, 10], [0, 10]]}
    ]
    normalizer = OCRNormalizer()
    print(normalizer.normalize(sample_ocr))
