import os
import cv2
import re
import numpy as np
import tempfile
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from paddleocr import PaddleOCR
from pdf2image import convert_from_path
from extractors.layout_engine import LayoutEngine
import pandas as pd
import io
from fastapi.responses import StreamingResponse

# -------------------------------------------------
# Initialize OCR (CPU SAFE)
# -------------------------------------------------
ocr = PaddleOCR(
    use_angle_cls=True,
    lang="en",
    use_gpu=False   # IMPORTANT: keep False inside Docker
)

# -------------------------------------------------
# FastAPI App
# -------------------------------------------------
app = FastAPI(title="Invoice Extraction Engine")

# -------------------------------------------------
# CORS FIX (IMPORTANT)
# -------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # change to ["http://localhost:5173"] in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------
# Utilities
# -------------------------------------------------
def ensure_bgr(image):
    if image is None:
        raise ValueError("Invalid image")

    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    elif image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
    return image


def pdf_to_image(pdf_path):
    pages = convert_from_path(pdf_path, dpi=300)
    image = np.array(pages[0])
    return ensure_bgr(image)


def extract_text(image):
    result = ocr.ocr(image, cls=True)
    structured_results = []
    if result:
        for block in result:
            if not block: continue
            for item in block:
                # item: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]], (text, confidence)
                coords = item[0]
                text = item[1][0]
                conf = item[1][1]
                
                # Simplified bbox: [xmin, ymin, xmax, ymax]
                xmin = min(p[0] for p in coords)
                ymin = min(p[1] for p in coords)
                xmax = max(p[0] for p in coords)
                ymax = max(p[1] for p in coords)
                
                structured_results.append({
                    "text": text,
                    "bbox": [xmin, ymin, xmax, ymax],
                    "confidence": conf
                })
    return structured_results


def process_invoice(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        image = pdf_to_image(file_path)
    else:
        image = cv2.imread(file_path)
        image = ensure_bgr(image)

    ocr_results = extract_text(image)
    engine = LayoutEngine(ocr_results)
    
    extracted_data, confidences, table_data = engine.parse_all()
    
    # ---------------- Vendor Fallback ----------------
    vendor = extracted_data.get("vendor_name")
    if not vendor or vendor == "Unknown":
        vendor = engine.extract_vendor()

    # ---------------- Basic Cleanups ----------------
    def clean_amt(val):
        if not val: return "0.00"
        return re.sub(r'[^\d.]', '', val.replace(',', '.'))

    return {
        "invoice_no": extracted_data.get("invoice_no"),
        "date": extracted_data.get("invoice_date"),
        "vendor": vendor,
        "total_amount": clean_amt(extracted_data.get("total_amount")),
        "line_items": table_data,
        "raw_text": "\n".join([item["text"] for item in ocr_results]),
        "confidence": confidences
    }


# -------------------------------------------------
# API ENDPOINT
# -------------------------------------------------
@app.post("/extract")
async def extract_invoice(file: UploadFile = File(...)):
    try:
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        data = process_invoice(tmp_path)
        os.remove(tmp_path)

        return {
            "success": True,
            "data": data
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


@app.post("/export")
async def export_to_excel(data: dict):
    try:
        # data: { "invoice": {...}, "line_items": [...] }
        invoice = data.get("invoice", {})
        line_items = data.get("line_items", [])

        # Create Excel in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Sheet 1: Summary
            df_summary = pd.DataFrame([invoice])
            df_summary.to_excel(writer, index=False, sheet_name='Invoice Summary')
            
            # Sheet 2: Line Items
            if line_items:
                df_items = pd.DataFrame(line_items)
                df_items.to_excel(writer, index=False, sheet_name='Line Items')

        output.seek(0)
        
        headers = {
            'Content-Disposition': f'attachment; filename="invoice_{invoice.get("invoice_no", "export")}.xlsx"'
        }
        
        return StreamingResponse(
            output,
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers=headers
        )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )
