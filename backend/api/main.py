from fastapi import FastAPI, UploadFile, File, HTTPException, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import tempfile
import time
from logic.pipeline import ExtractionPipeline
from logic.logger import get_logger

app = FastAPI(title="Invoice Extraction System API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = ExtractionPipeline()
logger = get_logger("api")

# Simple In-Memory Rate Limiting
rate_limit_store = {}

@app.middleware("http")
async def rate_limit_middleware(request, call_next):
    client_ip = request.client.host
    now = time.time()
    
    if client_ip in rate_limit_store:
        last_request, count = rate_limit_store[client_ip]
        if now - last_request < 60:
            if count >= 10:  # 10 requests per minute
                return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
            rate_limit_store[client_ip] = (last_request, count + 1)
        else:
            rate_limit_store[client_ip] = (now, 1)
    else:
        rate_limit_store[client_ip] = (now, 1)
        
    return await call_next(request)

@app.get("/")
async def root():
    return {"message": "Invoice Extraction System API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/extract")
async def extract_invoice(file: UploadFile = File(...)):
    # 1. Basic Sanitization & Limits
    if not file.content_type.startswith("image/"):
        logger.warning(f"Rejected file with type: {file.content_type}")
        raise HTTPException(status_code=400, detail="Only image files are supported.")
    
    # Check file size (e.g., 5MB limit)
    MAX_SIZE = 5 * 1024 * 1024
    file.file.seek(0, os.SEEK_END)
    size = file.file.tell()
    file.file.seek(0)
    
    if size > MAX_SIZE:
        logger.warning(f"File too large: {size} bytes")
        raise HTTPException(status_code=400, detail="File too large (limit 5MB)")

    # Save uploaded file to temp directory
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        results = pipeline.process_image(tmp_path)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
