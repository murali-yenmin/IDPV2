from typing import List, Dict, Optional
from .base_extractor import BaseExtractor
from normalize.keyword_normalizer import KeywordNormalizer

class TableExtractor(BaseExtractor):
    def __init__(self, ocr_data: List[Dict], lang: str):
        super().__init__(ocr_data)
        self.lang = lang
        self.normalizer = KeywordNormalizer()

    def find_table_header(self) -> Optional[Dict]:
        """
        Detects the table header row by looking for multiple table-related keywords 
        on the same horizontal line.
        """
        # Group items by Y coordinate (approximate lines)
        lines = {}
        for item in self.ocr_data:
            y_center = (item["bbox"][0][1] + item["bbox"][2][1]) // 2
            # Allow for slight variations in line height
            found_line = False
            for line_y in lines.keys():
                if abs(line_y - y_center) < 10:
                    lines[line_y].append(item)
                    found_line = True
                    break
            if not found_line:
                lines[y_center] = [item]

        # Scan each line for table keywords
        for line_y, items in lines.items():
            table_keys_found = {}
            for item in items:
                normalized = self.normalizer.normalize(item["text"], self.lang)
                if normalized and normalized.startswith("table_"):
                    table_keys_found[normalized] = item["bbox"]
            
            # If we found at least 2 table header keywords on the same line, it's likely our header
            if len(table_keys_found) >= 2:
                return {
                    "y_coordinate": line_y,
                    "columns": table_keys_found
                }
        return None

    def extract_rows(self, header_info: Dict) -> List[Dict]:
        """
        Extracts table rows below the detected header.
        Uses column boundary logic based on header positions.
        """
        rows = []
        header_y = header_info["y_coordinate"]
        columns = header_info["columns"]
        
        # Define x-axis ranges for each column
        # Map internal keys to x-ranges: { key: (x_start, x_end) }
        col_ranges = {}
        sorted_cols = sorted(columns.items(), key=lambda x: x[1][0][0])
        
        for i, (key, bbox) in enumerate(sorted_cols):
            x_start = bbox[0][0]
            # If there's a next column, end here. Otherwise, extend a bit.
            if i < len(sorted_cols) - 1:
                x_end = sorted_cols[i+1][1][0][0] - 5
            else:
                x_end = x_start + 1000 # Large value for last column
            col_ranges[key] = (x_start, x_end)

        # Get all items below the header
        items_below = [item for item in self.ocr_data if item["bbox"][0][1] > header_y + 15]
        # Sort by Y-coordinate
        items_below.sort(key=lambda x: x["bbox"][0][1])

        # Simple grouping into rows by Y-proximity
        current_row = {}
        current_y = -1
        
        for item in items_below:
            # Check for stop keywords (Total, Amount Due, etc.)
            normalized = self.normalizer.normalize(item["text"], self.lang)
            if normalized in ["total_amount", "tax_amount"]:
                break

            y_center = (item["bbox"][0][1] + item["bbox"][2][1]) // 2
            
            # If it's a new line
            if current_y == -1 or abs(y_center - current_y) > 15:
                if current_row:
                    rows.append(current_row)
                current_row = {key: "" for key in col_ranges.keys()}
                current_y = y_center
            
            # Assign item to the correct column based on x-coordinate
            x_center = (item["bbox"][0][0] + item["bbox"][1][0]) // 2
            for key, (x_start, x_end) in col_ranges.items():
                if x_start - 50 <= x_center <= x_end + 50:
                    current_row[key] = (current_row[key] + " " + item["text"]).strip()
                    break

        if current_row and any(current_row.values()):
            rows.append(current_row)

        return rows

    def get_table_data(self) -> List[Dict]:
        header = self.find_table_header()
        if not header:
            return []
        return self.extract_rows(header)

if __name__ == "__main__":
    # Internal test
    sample_ocr = [
        {"text": "Description", "bbox": [[10, 100], [100, 100], [100, 120], [10, 120]]},
        {"text": "Quantity", "bbox": [[110, 100], [180, 100], [180, 120], [110, 120]]},
        {"text": "Price", "bbox": [[200, 100], [250, 100], [250, 120], [200, 120]]},
        {"text": "Apples", "bbox": [[10, 130], [80, 130], [80, 150], [10, 150]]},
        {"text": "10", "bbox": [[110, 130], [130, 130], [130, 150], [110, 150]]},
        {"text": "1.50", "bbox": [[200, 130], [240, 130], [240, 150], [200, 150]]},
        {"text": "Oranges", "bbox": [[10, 160], [80, 160], [80, 180], [10, 180]]},
        {"text": "5", "bbox": [[110, 160], [125, 160], [125, 180], [110, 180]]},
        {"text": "2.00", "bbox": [[200, 160], [240, 160], [240, 180], [200, 180]]},
        {"text": "Total:", "bbox": [[10, 200], [60, 200], [60, 220], [10, 220]]},
        {"text": "25.00", "bbox": [[200, 200], [240, 200], [240, 220], [200, 220]]}
    ]
    extractor = TableExtractor(sample_ocr, "en")
    print(extractor.get_table_data())
