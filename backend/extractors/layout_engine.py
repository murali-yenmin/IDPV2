
import re
from thefuzz import fuzz
from config.mapping import KEYWORD_MAP, TABLE_HEADERS

class LayoutEngine:
    def __init__(self, ocr_results):
        """
        ocr_results: List of dicts [{"text": str, "bbox": [x1, y1, x2, y2], "conf": float}]
        """
        self.ocr_results = ocr_results

    def find_keyword(self, internal_key, threshold=80):
        keywords = KEYWORD_MAP.get(internal_key, [])
        best_match = None
        highest_score = 0
        
        for item in self.ocr_results:
            text = item["text"].strip()
            for kw in keywords:
                score = fuzz.ratio(text.lower(), kw.lower())
                if score > highest_score and score >= threshold:
                    highest_score = score
                    best_match = item
        
        return best_match

    def get_value_proximate(self, keyword_item):
        if not keyword_item:
            return None, 0
        
        kw_bbox = keyword_item["bbox"]
        kw_height = kw_bbox[3] - kw_bbox[1]
        kw_center_y = (kw_bbox[1] + kw_bbox[3]) / 2
        
        candidates = []
        
        for item in self.ocr_results:
            if item == keyword_item: continue
            
            it_bbox = item["bbox"]
            it_center_y = (it_bbox[1] + it_bbox[3]) / 2
            
            # Check Right (Same vertical level, with tolerance based on kw height)
            if abs(it_center_y - kw_center_y) < kw_height * 0.7:
                if it_bbox[0] > kw_bbox[0]: # To the right
                    dist = it_bbox[0] - kw_bbox[2]
                    if dist < 600:
                        candidates.append((item, dist, "right"))
            
            # Check Down (Directly below)
            kw_center_x = (kw_bbox[0] + kw_bbox[2]) / 2
            it_center_x = (it_bbox[0] + it_bbox[2]) / 2
            if abs(it_center_x - kw_center_x) < (kw_bbox[2] - kw_bbox[0]) * 1.5:
                if it_bbox[1] > kw_bbox[1]: # Below
                    dist = it_bbox[1] - kw_bbox[3]
                    if dist < kw_height * 2.5: # Relative distance
                        candidates.append((item, dist, "down"))

        if not candidates:
            return None, 0
            
        candidates.sort(key=lambda x: x[1])
        return candidates[0][0]["text"], 0.95

    def extract_field(self, internal_key):
        kw_item = self.find_keyword(internal_key)
        if kw_item:
            return self.get_value_proximate(kw_item)
        return None, 0

    def extract_table(self):
        header_items = {}
        for internal_key, kws in TABLE_HEADERS.items():
            for kw in kws:
                match = self.find_keyword_by_text(kw)
                if match:
                    header_items[internal_key] = match
                    break
        
        if not header_items:
            return []
            
        header_y_max = max(item["bbox"][3] for item in header_items.values())
        header_height = sum(i["bbox"][3]-i["bbox"][1] for i in header_items.values()) / len(header_items)
        
        # 1. Group items by Y with a more generous tolerance for multi-line
        potential_items = [item for item in self.ocr_results if item["bbox"][1] > header_y_max]
        
        # Pre-filter: ignore items that look like footers (based on keywords)
        footer_keywords = ["TOTAL", "SUBTOTAL", "TAX", "GST", "VAT", "THANK YOU"]
        filtered_items = []
        for item in potential_items:
            if any(fk in item["text"].upper() for fk in footer_keywords):
                break # Stop at footer
            filtered_items.append(item)

        rows = []
        # Group items that are vertically aligned
        y_groups = []
        for item in filtered_items:
            found = False
            for group in y_groups:
                # Use a sliding window for row height
                avg_y = sum(i["bbox"][1] for i in group) / len(group)
                if abs(item["bbox"][1] - avg_y) < header_height * 0.5:
                    group.append(item)
                    found = True
                    break
            if not found:
                y_groups.append([item])
                
        # 2. Map groups to row objects
        for group in y_groups:
            row_data = {}
            for col_name, h_item in header_items.items():
                h_bbox = h_item["bbox"]
                best_matches = []
                for g_item in group:
                    g_bbox = g_item["bbox"]
                    g_center_x = (g_bbox[0] + g_bbox[2]) / 2
                    if h_bbox[0] - 25 <= g_center_x <= h_bbox[2] + 25:
                        best_matches.append(g_item["text"])
                
                row_data[col_name] = " ".join(best_matches).strip()
            
            if any(row_data.values()):
                # Merging multi-line description if subsequent columns are empty
                if rows and not row_data.get("qty") and not row_data.get("amount") and row_data.get("description"):
                    rows[-1]["description"] += " " + row_data["description"]
                else:
                    rows.append(row_data)
                
        return rows

    def extract_vendor(self):
        # Heuristic: Largest text near the top is probably the vendor
        candidates = [item for item in self.ocr_results if item["bbox"][1] < 300]
        if not candidates: return "Unknown Vendor"
        
        # Sort by text height (proxy for font size)
        candidates.sort(key=lambda x: (x["bbox"][3] - x["bbox"][1]), reverse=True)
        return candidates[0]["text"]

    def find_keyword_by_text(self, text_to_find, search_results=None):
        if search_results is None:
            search_results = self.ocr_results
        for item in search_results:
            if fuzz.ratio(item["text"].lower(), text_to_find.lower()) > 90:
                return item
        return None

    def parse_all(self):
        results = {}
        confidences = {}
        
        for key in KEYWORD_MAP.keys():
            val, conf = self.extract_field(key)
            results[key] = val
            confidences[key] = conf
            
        table_data = self.extract_table()
            
        return results, confidences, table_data
