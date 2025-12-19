import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from extractors.header_extractor import HeaderExtractor

def test_sprint5():
    print("--- Sprint 5: Confidence & Rules Test ---")
    
    # Test Case 1: Vendor with specific rule (ACME CORP)
    # The rule specifies pattern "INV-[0-9]{4}-[0-9]{3}"
    acme_ocr = [
        {"text": "ACME CORP", "bbox": [[10, 0], [150, 0], [150, 30], [10, 30]]},
        {"text": "Ref:", "bbox": [[10, 50], [40, 50], [40, 70], [10, 70]]},
        {"text": "INV-2024-001", "bbox": [[50, 50], [200, 50], [200, 70], [50, 70]]},
    ]
    
    extractor = HeaderExtractor(acme_ocr, "en")
    results = extractor.extract_all()
    
    print(f"Vendor: {results['vendor']['value']}")
    print(f"Invoice No (Rule Match): {results['invoice_number']['value']}")
    print(f"Method: {results['invoice_number']['method']}")
    print(f"Confidence: {results['invoice_number']['confidence']}")
    print(f"Overall Confidence: {results['overall_confidence']}")
    
    assert results['invoice_number']['method'] == "vendor_specific_rule"
    print("✅ Vendor specific rule applied correctly.")

    # Test Case 2: Generic Invoice
    generic_ocr = [
        {"text": "Global Tech", "bbox": [[10, 0], [150, 0], [150, 30], [10, 30]]},
        {"text": "Invoice: 998877", "bbox": [[10, 50], [200, 50], [200, 70], [10, 70]]},
    ]
    extractor2 = HeaderExtractor(generic_ocr, "en")
    results2 = extractor2.extract_all()
    print(f"Generic Invoice No: {results2['invoice_number']['value']}")
    print(f"Method: {results2['invoice_number']['method']}")
    
    print("-----------------------------------------")

if __name__ == "__main__":
    test_sprint5()
