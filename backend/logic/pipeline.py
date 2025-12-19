import os
from typing import Dict, List, Optional

class ExtractionPipeline:
    def __init__(self):
        # Heavy imports moved inside to allow testing without all dependencies installed
        from normalize.ocr_normalizer import OCRNormalizer
        from language.detector import LanguageDetector
        from normalize.keyword_normalizer import KeywordNormalizer
        
        try:
            from ocr.paddle_engine import OCREngine
            self.ocr_engine = OCREngine()
        except ImportError:
            self.ocr_engine = None
            print("Warning: OCREngine not loaded (paddleocr missing)")

        self.ocr_normalizer = OCRNormalizer()
        self.lang_detector = LanguageDetector()
        self.keyword_normalizer = KeywordNormalizer()

    def process_image(self, image_path: str) -> Dict:
        """
        Runs the full extraction pipeline from image to structured JSON.
        """
        from logic.logger import get_logger, log_audit
        import time
        
        logger = get_logger("pipeline")
        start_time = time.time()
        
        if not os.path.exists(image_path):
            logger.error(f"Image not found: {image_path}")
            raise FileNotFoundError(f"Image not found: {image_path}")

        logger.info(f"Starting extraction for: {image_path}")
        
        try:
            # 1. OCR
            if not self.ocr_engine:
                 raise RuntimeError("OCR Engine is not initialized. Please ensure paddleocr is installed.")
            raw_ocr = self.ocr_engine.extract_text(image_path)
            logger.info(f"OCR step complete. Items found: {len(raw_ocr)}")
            
            # 2. OCR Normalization
            normalized_ocr = self.ocr_normalizer.normalize(raw_ocr)
            
            # 3. Language Detection
            all_texts = [item["text"] for item in normalized_ocr]
            detected_lang = self.lang_detector.detect(all_texts)
            logger.info(f"Language detected: {detected_lang}")
            
            # 4. Header Field Extraction (includes confidence and audit)
            from extractors.header_extractor import HeaderExtractor
            header_extractor = HeaderExtractor(normalized_ocr, detected_lang)
            document_data = header_extractor.extract_all()
            
            # 5. Table Extraction
            from extractors.table_extractor import TableExtractor
            table_extractor = TableExtractor(normalized_ocr, detected_lang)
            line_items = table_extractor.get_table_data()
            logger.info(f"Table extraction complete. Rows: {len(line_items)}")
            
            # 6. Final Assembly
            from validators.basic_validator import BasicValidator
            final_output = {
                "document": {
                    "language": detected_lang,
                    "vendor": document_data.get("vendor"),
                    "invoice_number": document_data.get("invoice_number"),
                    "date": document_data.get("date"),
                    "totals": {
                        "total_amount": document_data.get("total_amount", {}).get("value"),
                        "tax_amount": document_data.get("tax_amount", {}).get("value")
                    },
                    "line_items": line_items
                },
                "validation": BasicValidator.validate({
                    "total_amount": document_data.get("total_amount", {}).get("value"),
                    "tax_amount": document_data.get("tax_amount", {}).get("value")
                }),
                "overall_confidence": document_data.get("overall_confidence", 0.0)
            }
            
            duration = time.time() - start_time
            log_audit("EXTRACTION_SUCCESS", {"image": image_path, "duration": duration, "lang": detected_lang})
            
            return final_output
        except Exception as e:
            logger.error(f"Extraction failed: {str(e)}")
            log_audit("EXTRACTION_FAILURE", {"image": image_path, "error": str(e)})
            raise
