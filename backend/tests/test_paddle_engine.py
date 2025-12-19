import unittest
import os
from unittest.mock import MagicMock, patch
from backend.ocr.paddle_engine import OCREngine

class TestOCREngine(unittest.TestCase):

    def setUp(self):
        # Create a dummy file for image_path
        self.image_path = "dummy_image.png"
        with open(self.image_path, "w") as f:
            f.write("dummy image data")

    def tearDown(self):
        # Remove the dummy file
        os.remove(self.image_path)

    @patch('paddleocr.PaddleOCR')
    def test_extract_text_standard(self, mock_paddle_ocr):
        # Case 1: Standard PaddleOCR output
        standard_result = [[
            [[[10, 10], [100, 10], [100, 50], [10, 50]], ("INVOICE", 0.99)]
        ]]
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = standard_result
        mock_paddle_ocr.return_value = mock_ocr_instance

        engine = OCREngine()
        extracted_data = engine.extract_text(self.image_path)

        self.assertEqual(len(extracted_data), 1)
        self.assertEqual(extracted_data[0]['text'], "INVOICE")
        self.assertEqual(extracted_data[0]['confidence'], 0.99)

    @patch('paddleocr.PaddleOCR')
    def test_extract_text_missing_confidence(self, mock_paddle_ocr):
        # Case 2: Missing confidence
        buggy_result = [[
            [[[10, 10], [100, 10], [100, 50], [10, 50]], ("INVOICE",)]
        ]]
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = buggy_result
        mock_paddle_ocr.return_value = mock_ocr_instance

        engine = OCREngine()
        extracted_data = engine.extract_text(self.image_path)

        self.assertEqual(len(extracted_data), 1)
        self.assertEqual(extracted_data[0]['text'], "INVOICE")
        self.assertEqual(extracted_data[0]['confidence'], 0.0)

    @patch('paddleocr.PaddleOCR')
    def test_extract_text_string_content(self, mock_paddle_ocr):
        # Case 3: Result is just a string in line[1]
        buggy_result_2 = [[
            [[[10, 10], [100, 10], [100, 50], [10, 50]], "I"]
        ]]
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = buggy_result_2
        mock_paddle_ocr.return_value = mock_ocr_instance

        engine = OCREngine()
        extracted_data = engine.extract_text(self.image_path)

        self.assertEqual(len(extracted_data), 1)
        self.assertEqual(extracted_data[0]['text'], "I")
        self.assertEqual(extracted_data[0]['confidence'], 0.0)

    @patch('paddleocr.PaddleOCR')
    def test_extract_text_list_with_one_element(self, mock_paddle_ocr):
        # Case 4: line[1] is a list with 1 element
        buggy_result_3 = [[
            [[[10, 10], [100, 10], [100, 50], [10, 50]], ["INVOICE"]]
        ]]
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = buggy_result_3
        mock_paddle_ocr.return_value = mock_ocr_instance

        engine = OCREngine()
        extracted_data = engine.extract_text(self.image_path)

        self.assertEqual(len(extracted_data), 1)
        self.assertEqual(extracted_data[0]['text'], "INVOICE")
        self.assertEqual(extracted_data[0]['confidence'], 0.0)

if __name__ == '__main__':
    unittest.main()
