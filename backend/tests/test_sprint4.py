import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from extractors.table_extractor import TableExtractor

def test_table_extraction():
    print("--- Sprint 4 Table Extraction Tests ---")
    
    # Test Case 1: Standard Table
    ocr_data = [
        {"text": "Description", "bbox": [[50, 100], [200, 100], [200, 120], [50, 120]]},
        {"text": "Qty", "bbox": [[250, 100], [300, 100], [300, 120], [250, 120]]},
        {"text": "Price", "bbox": [[350, 100], [400, 100], [400, 120], [350, 120]]},
        {"text": "Laptop", "bbox": [[50, 130], [150, 130], [150, 150], [50, 150]]},
        {"text": "1", "bbox": [[250, 130], [260, 130], [260, 150], [250, 150]]},
        {"text": "1200.00", "bbox": [[350, 130], [420, 130], [420, 150], [350, 150]]},
        {"text": "Mouse", "bbox": [[50, 160], [120, 160], [120, 180], [50, 180]]},
        {"text": "2", "bbox": [[250, 160], [260, 160], [260, 180], [250, 180]]},
        {"text": "25.00", "bbox": [[350, 160], [400, 160], [400, 180], [350, 180]]},
        {"text": "Total", "bbox": [[50, 200], [100, 200], [100, 220], [50, 220]]},
        {"text": "1250.00", "bbox": [[350, 200], [420, 200], [420, 220], [350, 220]]}
    ]
    
    extractor = TableExtractor(ocr_data, "en")
    table_data = extractor.get_table_data()
    print(f"Extracted Table Rows: {len(table_data)}")
    for i, row in enumerate(table_data):
        print(f"  Row {i+1}: {row}")

    # Test Case 2: Hindi Table
    ocr_hi = [
        {"text": "विवरण", "bbox": [[50, 100], [200, 100], [200, 120], [50, 120]]},
        {"text": "मूल्य", "bbox": [[350, 100], [400, 100], [400, 120], [350, 120]]},
        {"text": "फल", "bbox": [[50, 130], [100, 130], [100, 150], [50, 150]]},
        {"text": "500", "bbox": [[350, 130], [390, 130], [390, 150], [350, 150]]}
    ]
    extractor_hi = TableExtractor(ocr_hi, "hi")
    table_hi = extractor_hi.get_table_data()
    print(f"Extracted HI Table Rows: {len(table_hi)}")
    for i, row in enumerate(table_hi):
        print(f"  Row {i+1}: {row}")
    
    print("---------------------------------------")

if __name__ == "__main__":
    test_table_extraction()
