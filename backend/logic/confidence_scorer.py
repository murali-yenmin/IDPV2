from typing import Dict, List, Optional

class ConfidenceScorer:
    """
    Calculates confidence scores for extracted fields based on OCR confidence,
    regex match quality, and cross-field validation.
    """
    
    @staticmethod
    def calculate_field_confidence(
        extracted_value: Optional[str],
        ocr_confidence: float = 0.8,  # Default if not provided
        method: str = "regex",
        is_validated: bool = False
    ) -> float:
        """
        Calculates a score between 0.0 and 1.0.
        """
        if not extracted_value:
            return 0.0
            
        score = ocr_confidence
        
        # Boost based on extraction method
        if method == "exact_keyword_match":
            score += 0.1
        elif method == "regex_pattern":
            score += 0.05
            
        # Significant boost for validated fields
        if is_validated:
            score += 0.15
            
        # Cap at 1.0
        return min(1.0, score)

    @staticmethod
    def get_overall_confidence(field_scores: Dict[str, float]) -> float:
        """Calculates simple average of all field scores."""
        if not field_scores:
            return 0.0
        return sum(field_scores.values()) / len(field_scores)
