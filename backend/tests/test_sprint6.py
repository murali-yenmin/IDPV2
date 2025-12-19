import sys
import os
from fastapi.testclient import TestClient

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from api.main import app

client = TestClient(app)

def test_extract_endpoint_mock():
    print("--- Sprint 6: API Integration Test (Mocked) ---")
    
    # We will mock the pipeline processing since real OCR requires a GPU/heavy setup
    # and we want to verify the API plumbing.
    
    from unittest.mock import patch
    
    mock_response = {
        "document": {
            "language": "en",
            "vendor": {"value": "MOCK VENDOR", "confidence": 0.9, "method": "mock"},
            "invoice_number": {"value": "INV-123", "confidence": 0.95, "method": "mock"},
            "date": {"value": "2023-12-18", "confidence": 0.8, "method": "mock"},
            "totals": {"total_amount": 1000.0, "tax_amount": 50.0},
            "line_items": []
        },
        "validation": {"is_valid": True, "warnings": []},
        "overall_confidence": 0.92
    }
    
    with patch("logic.pipeline.ExtractionPipeline.process_image", return_value=mock_response):
        # Create a dummy image file
        with open("test_dummy.png", "wb") as f:
            f.write(b"fake image data")
            
        with open("test_dummy.png", "rb") as f:
            response = client.post("/extract", files={"file": ("test_dummy.png", f, "image/png")})
            
        os.remove("test_dummy.png")
        
        assert response.status_code == 200
        data = response.json()
        assert data["document"]["vendor"]["value"] == "MOCK VENDOR"
        print("✅ API Endpoint /extract integration verified with mock pipeline.")
        print(f"Response: {data}")

if __name__ == "__main__":
    test_extract_endpoint_mock()
