import json
import os
from typing import Dict, Optional

class KeywordNormalizer:
    def __init__(self, mapping_path: str = None):
        if mapping_path is None:
            mapping_path = os.path.join(os.path.dirname(__file__), "keyword_mapping.json")
        
        with open(mapping_path, "r", encoding="utf-8") as f:
            self.mapping = json.load(f)

    def normalize(self, text: str, lang: str) -> Optional[str]:
        """
        Normalizes a text string to an internal field key based on the language.
        Returns the internal key or None if no match.
        """
        text_lower = text.lower().strip()
        
        for internal_key, lang_mappings in self.mapping.items():
            if lang in lang_mappings:
                for keyword in lang_mappings[lang]:
                    if keyword.lower() == text_lower:
                        return internal_key
                    # Partial match for cases like "Invoice No: 123" if text is just "Invoice No"
                    if keyword.lower() in text_lower:
                        return internal_key
                        
        return None

if __name__ == "__main__":
    # Test
    normalizer = KeywordNormalizer()
    print(f"Normalized (en): {normalizer.normalize('Grand Total', 'en')}")
    print(f"Normalized (hi): {normalizer.normalize('कुल राशि', 'hi')}")
    print(f"Normalized (ar): {normalizer.normalize('رقم الفاتورة', 'ar')}")
