import json
import os
from typing import List, Dict

class LanguageDetector:
    def __init__(self, keywords_path: str = None):
        if keywords_path is None:
            keywords_path = os.path.join(os.path.dirname(__file__), "keywords.json")
        
        with open(keywords_path, "r", encoding="utf-8") as f:
            self.keywords = json.load(f)

    def detect(self, text_list: List[str]) -> str:
        """
        Detects the language based on keyword frequency.
        Returns language code (e.g., 'en', 'hi', 'ar', 'id', 'ta').
        Defaults to 'en' if no matches found.
        """
        scores = {lang: 0 for lang in self.keywords.keys()}
        
        # Normalize text for matching
        combined_text = " ".join(text_list).lower()
        
        for lang, categories in self.keywords.items():
            for category, keywords in categories.items():
                for kw in keywords:
                    # Simple check for keyword existence in the text
                    # Could be improved with regex for better boundary matching
                    if kw.lower() in combined_text:
                        scores[lang] += 1
        
        # Get language with highest score
        detected_lang = max(scores, key=scores.get)
        
        # If all scores are 0, return 'en' as fallback
        if scores[detected_lang] == 0:
            return "en"
            
        return detected_lang

if __name__ == "__main__":
    # Test
    detector = LanguageDetector()
    test_text = ["INVOICE", "TOTAL AMOUNT", "123.45"]
    print(f"Detected: {detector.detect(test_text)}")
    
    test_hi = ["चालान", "कुल राशि", "100.00"]
    print(f"Detected (HI): {detector.detect(test_hi)}")
    
    test_ar = ["فاتورة", "المجموع", "50"]
    print(f"Detected (AR): {detector.detect(test_ar)}")
