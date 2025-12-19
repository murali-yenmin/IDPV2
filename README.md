# Invoice Data Extraction Engine (IDP v2.0)

A robust, multi-language invoice extraction system using PaddleOCR and a custom rule-based engine. No LLMs, no paid APIs - 100% sovereign and efficient.

## Key Features
- **OCR Engine**: High-accuracy text detection using PaddleOCR.
- **Multi-Language Support**: English, Hindi, Tamil, Arabic, and Indonesian.
- **Rule-Based Extraction**: Custom spatial and regex logic for highly reliable header and table extraction.
- **Intelligence Dashboard**: Premium React/Vite frontend with real-time confidence scoring and CSV export.
- **Enterprise Hardened**: Central logging, rate limiting, and security sanitization.

## Quick Start (Docker)

Ensure you have Docker and Docker Compose installed.

```bash
docker-compose up --build
```

- **Frontend**: [http://localhost](http://localhost) (mapped from port 4173)
- **API (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)

## API Reference

### POST `/extract`
Accepts an image file and returns structured extraction metadata.

**Request:** `multipart/form-data` with `file`.

**Response:**
```json
{
  "document": {
    "language": "en",
    "vendor": { "value": "...", "confidence": 0.9, "method": "..." },
    "invoice_number": { "value": "...", "confidence": 0.95, "method": "..." },
    "line_items": [...]
  },
  "overall_confidence": 0.92
}
```

## Local Development

### Backend
1. `cd backend`
2. `python -m venv venv`
3. `source venv/bin/activate`
4. `pip install -r requirements.txt`
5. `uvicorn api.main:app --reload`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`

## Deployment & Scaling
The backend is designed for horizontal scaling. For production, use a GPU-enabled Docker base image for faster OCR inference.
