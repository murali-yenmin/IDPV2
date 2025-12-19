from typing import List, Dict, Optional

class BaseExtractor:
    def __init__(self, ocr_data: List[Dict]):
        self.ocr_data = ocr_data

    @staticmethod
    def is_near(bbox1, bbox2, tolerance_x=500, tolerance_y=30):
        """
        Check if bbox2 is near bbox1.
        Default tolerance is generous for x (to the right) and narrow for y (same line).
        """
        # bbox format: [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
        y1_center = (bbox1[0][1] + bbox1[2][1]) / 2
        y2_center = (bbox2[0][1] + bbox2[2][1]) / 2
        
        # Check vertical proximity
        if abs(y1_center - y2_center) > tolerance_y:
            return False
            
        # Check horizontal proximity (look to the right)
        x1_right = bbox1[1][0]
        x2_left = bbox2[0][0]
        
        if 0 <= (x2_left - x1_right) <= tolerance_x:
            return True
            
        return False

    def get_text_near(self, anchor_bbox, tolerance_x=500, tolerance_y=30) -> Optional[str]:
        """Finds text in OCR data that is near the anchor bbox."""
        for item in self.ocr_data:
            if self.is_near(anchor_bbox, item["bbox"], tolerance_x, tolerance_y):
                return item["text"]
        return None

    def get_text_below(self, anchor_bbox, tolerance_x=50, tolerance_y=100) -> Optional[str]:
        """Finds text in OCR data that is below the anchor bbox."""
        x1_center = (anchor_bbox[0][0] + anchor_bbox[1][0]) / 2
        y1_bottom = anchor_bbox[2][1]
        
        for item in self.ocr_data:
            x2_center = (item["bbox"][0][0] + item["bbox"][1][0]) / 2
            y2_top = item["bbox"][0][1]
            
            if abs(x1_center - x2_center) <= tolerance_x and 0 <= (y2_top - y1_bottom) <= tolerance_y:
                return item["text"]
        return None
