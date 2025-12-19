import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from extractors.header_extractor import HeaderExtractor

def test_extraction():
    print("--- Sprint 3 Extraction Tests ---")
    
    # Test Case 1: English Invoice
    en_ocr = [
        {"text": "ACME CORP", "bbox": [[10, 0], [150, 0], [150, 30], [10, 30]]},
        {"text": "Invoice No.", "bbox": [[10, 50], [90, 50], [90, 70], [10, 70]]},
        {"text": "2023/ABC/99", "bbox": [[100, 50], [250, 50], [250, 70], [100, 70]]},
        {"text": "Dated:", "bbox": [[10, 80], [60, 80], [60, 100], [10, 100]]},
        {"text": "15-12-2023", "bbox": [[70, 80], [180, 80], [180, 100], [70, 100]]},
        {"text": "Total Amount:", "bbox": [[10, 120], [150, 120], [150, 140], [10, 140]]},
        {"text": "1,250.50", "bbox": [[160, 120], [250, 120], [250, 140], [160, 140]]},
        {"text": "GST:", "bbox": [[10, 150], [50, 150], [50, 170], [10, 170]]},
        {"text": "150.00", "bbox": [[160, 150], [250, 150], [250, 170], [160, 170]]}
    ]
    extractor_en = HeaderExtractor(en_ocr, "en")
    data_en = {
        "vendor": extractor_en.extract_vendor_name(),
        "invoice_number": extractor_en.extract_invoice_number(),
        "date": extractor_en.extract_date(),
        "total_amount": extractor_en.extract_total_amount(),
        "tax_amount": extractor_en.extract_tax_amount()
    }
    print(f"EN - Data: {data_en}")
    from validators.basic_validator import BasicValidator
    print(f"EN - Validation: {BasicValidator.validate(data_en)}")
    
    # Test Case 2: Hindi Invoice
    hi_ocr = [
        {"text": "हिन्दी ट्रेडर्स", "bbox": [[10, 0], [150, 0], [150, 30], [10, 30]]},
        {"text": "चालान संख्या", "bbox": [[10, 50], [100, 50], [100, 70], [10, 70]]},
        {"text": "HI-999-24", "bbox": [[110, 50], [220, 50], [220, 70], [110, 50]]},
        {"text": "दिनांक", "bbox": [[10, 80], [60, 80], [60, 100], [10, 100]]},
        {"text": "27/10/2023", "bbox": [[70, 80], [180, 80], [180, 100], [70, 100]]},
        {"text": "कुल राशि: 5000.00", "bbox": [[10, 120], [250, 120], [250, 140], [10, 140]]}
    ]
    extractor_hi = HeaderExtractor(hi_ocr, "hi")
    data_hi = {
        "vendor": extractor_hi.extract_vendor_name(),
        "invoice_number": extractor_hi.extract_invoice_number(),
        "date": extractor_hi.extract_date(),
        "total_amount": extractor_hi.extract_total_amount(),
    }
    print(f"HI - Data: {data_hi}")
    print(f"HI - Validation: {BasicValidator.validate(data_hi)}")

    # Test Case 3: Global Regex Fallback (Merged text)
    merged_ocr = [
        {"text": "Tax Invoice: INV-777 Date: 01 Jan 2024", "bbox": [[10, 10], [500, 10], [500, 30], [10, 30]]}
    ]
    extractor_merged = HeaderExtractor(merged_ocr, "en")
    print(f"Merged - Invoice Number: {extractor_merged.extract_invoice_number()}")
    print(f"Merged - Date: {extractor_merged.extract_date()}")
    
    print("---------------------------------")

if __name__ == "__main__":
    test_extraction()
