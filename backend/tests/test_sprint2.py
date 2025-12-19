import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from language.detector import LanguageDetector
from normalize.keyword_normalizer import KeywordNormalizer

def run_tests():
    detector = LanguageDetector()
    normalizer = KeywordNormalizer()
    
    print("--- Sprint 2 Integration Tests ---")
    
    # Test 1: English Detection & Normalization
    en_texts = ["INVOICE", "GRAND TOTAL", "DATE: 2023-01-01", "INV-001"]
    en_lang = detector.detect(en_texts)
    print(f"Test 1 (EN) - Detected Language: {en_lang}")
    print(f"  Normalization 'GRAND TOTAL': {normalizer.normalize('GRAND TOTAL', en_lang)}")
    print(f"  Normalization 'DATE': {normalizer.normalize('DATE', en_lang)}")
    
    # Test 2: Hindi Detection & Normalization
    hi_texts = ["चालान", "कुल राशि", "दिनांक: 2023-01-01"]
    hi_lang = detector.detect(hi_texts)
    print(f"Test 2 (HI) - Detected Language: {hi_lang}")
    print(f"  Normalization 'कुल राशि': {normalizer.normalize('कुल राशि', hi_lang)}")
    print(f"  Normalization 'दिनांक': {normalizer.normalize('दिनांक', hi_lang)}")
    
    # Test 3: Arabic Detection & Normalization
    ar_texts = ["فاتورة", "المجموع", "التاريخ"]
    ar_lang = detector.detect(ar_texts)
    print(f"Test 3 (AR) - Detected Language: {ar_lang}")
    print(f"  Normalization 'المجموع': {normalizer.normalize('المجموع', ar_lang)}")
    print(f"  Normalization 'فاتورة رقم': {normalizer.normalize('فاتورة رقم', ar_lang)}")
    
    # Test 4: Indonesian Detection & Normalization
    id_texts = ["FAKTUR", "TOTAL BAYAR", "TANGGAL"]
    id_lang = detector.detect(id_texts)
    print(f"Test 4 (ID) - Detected Language: {id_lang}")
    print(f"  Normalization 'TOTAL BAYAR': {normalizer.normalize('TOTAL BAYAR', id_lang)}")
    
    print("----------------------------------")

if __name__ == "__main__":
    run_tests()
