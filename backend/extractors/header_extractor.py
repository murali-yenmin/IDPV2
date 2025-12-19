from typing import List, Dict, Optional
from .base_extractor import BaseExtractor
from rules.regex_patterns import INVOICE_NUMBER_REGEX, DATE_REGEX, find_match
from normalize.keyword_normalizer import KeywordNormalizer

class HeaderExtractor(BaseExtractor):
    def __init__(self, ocr_data: List[Dict], lang: str):
        super().__init__(ocr_data)
        self.lang = lang
        self.normalizer = KeywordNormalizer()

    def extract_invoice_number(self) -> Optional[str]:
        """
        Extracts invoice number using regex on full text or proximity to keywords.
        """
        # Strategy 1: Search in text items containing normalized 'invoice_number' keywords
        for item in self.ocr_data:
            normalized = self.normalizer.normalize(item["text"], self.lang)
            if normalized == "invoice_number":
                # Check text to the right FIRST (most reliable for split labels)
                near_text = self.get_text_near(item["bbox"])
                if near_text:
                    # Clean the near text
                    clean_text = near_text.strip(": \t\r\n")
                    if len(clean_text) >= 3:
                        return clean_text

                # Check if the number is in the same text item (e.g., "Invoice No: INV-123")
                match = find_match(item["text"], INVOICE_NUMBER_REGEX)
                # Ensure we don't just return "No" or the keyword itself
                if match and len(match) >= 3:
                    return match

        # Strategy 2: Global regex search on joined text
        all_text = " ".join([item["text"] for item in self.ocr_data])
        return find_match(all_text, INVOICE_NUMBER_REGEX)

    def extract_vendor_name(self) -> Optional[str]:
        """
        Identifies vendor name. Usually the first few bold/large text blocks at the top.
        For now, we'll take the first non-numeric, non-keyword block at the top.
        """
        # Exclude common keywords
        keywords = ["invoice", "bill", "tax", "date", "number"]
        
        # Sort by Y coordinate (top to bottom)
        sorted_ocr = sorted(self.ocr_data, key=lambda x: x["bbox"][0][1])
        
        for item in sorted_ocr:
            text = item["text"].strip()
            # Skip if empty, numeric, or one of the keywords
            if not text or text.isnumeric() or len(text) < 3:
                continue
            
            # Skip if it is a keyword label
            if self.normalizer.normalize(text, self.lang):
                continue
                
            # If it's in the top 20% of the page
            page_top = sorted_ocr[0]["bbox"][0][1]
            if item["bbox"][0][1] < page_top + 200: # 200px threshold
                return text
                
        return None

    def extract_date(self) -> Optional[str]:
        """
        Extracts invoice date using regex and proximity.
        """
        for item in self.ocr_data:
            normalized = self.normalizer.normalize(item["text"], self.lang)
            if normalized == "invoice_date":
                match = find_match(item["text"], DATE_REGEX)
                if match: return match
                
                near_text = self.get_text_near(item["bbox"])
                if near_text:
                    match = find_match(near_text, DATE_REGEX)
                    if match: return match

        all_text = " ".join([item["text"] for item in self.ocr_data])
        return find_match(all_text, DATE_REGEX)

    def _extract_amount_near_keyword(self, keyword_type: str) -> Optional[float]:
        """Helper to find numeric amounts near keywords."""
        from rules.regex_patterns import AMOUNT_REGEX
        import re
        
        for item in self.ocr_data:
            normalized = self.normalizer.normalize(item["text"], self.lang)
            if normalized == keyword_type:
                # Check same box (e.g. "Total: 123.45")
                match = re.search(AMOUNT_REGEX, item["text"])
                if match:
                    return float(match.group(1).replace(",", ""))
                
                # Check near boxes (right or below)
                near_text = self.get_text_near(item["bbox"])
                if not near_text:
                    near_text = self.get_text_below(item["bbox"])
                
                if near_text:
                    match = re.search(AMOUNT_REGEX, near_text)
                    if match:
                        return float(match.group(1).replace(",", ""))
        return None

    def extract_total_amount(self) -> Optional[float]:
        return self._extract_amount_near_keyword("total_amount")

    def extract_tax_amount(self) -> Optional[float]:
        return self._extract_amount_near_keyword("tax_amount")

    def extract_all(self) -> Dict:
        """
        Runs all extractors and returns a unified document object with confidence scores.
        """
        from logic.confidence_scorer import ConfidenceScorer
        from rules.rules_engine import RulesEngine
        
        vendor = self.extract_vendor_name()
        
        # Check for vendor-specific rules
        re = RulesEngine()
        vendor_rules = re.get_vendor_rules(vendor) if vendor else None
        
        extracted_data = {
            "vendor": {"value": vendor, "confidence": 0.8, "method": "top_block_analysis"},
            "invoice_number": self._extract_field_with_metadata("invoice_number", vendor_rules),
            "date": self._extract_field_with_metadata("date", vendor_rules),
            "total_amount": {"value": self.extract_total_amount(), "confidence": 0.85, "method": "layout_proximity"},
            "tax_amount": {"value": self.extract_tax_amount(), "confidence": 0.85, "method": "layout_proximity"}
        }
        
        # Add overall confidence
        field_scores = {k: v["confidence"] for k, v in extracted_data.items() if isinstance(v, dict) and "confidence" in v}
        extracted_data["overall_confidence"] = ConfidenceScorer.get_overall_confidence(field_scores)
        
        return extracted_data

    def _extract_field_with_metadata(self, field_type: str, vendor_rules: Optional[Dict]) -> Dict:
        from logic.confidence_scorer import ConfidenceScorer
        
        value = None
        method = "default_regex"
        
        # Try vendor override first
        if vendor_rules and field_type == "invoice_number":
            import re
            patterns = vendor_rules.get("invoice_number_patterns", [])
            all_text = " ".join([item["text"] for item in self.ocr_data])
            for p in patterns:
                m = re.search(p, all_text)
                if m:
                    value = m.group(0)
                    method = "vendor_specific_rule"
                    break
        
        if not value:
            if field_type == "invoice_number":
                value = self.extract_invoice_number()
            elif field_type == "date":
                value = self.extract_date()
                method = "date_regex"

        conf = ConfidenceScorer.calculate_field_confidence(value, method=method)
        return {"value": value, "confidence": conf, "method": method}
