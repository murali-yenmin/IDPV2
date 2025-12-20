# 📄 Zero‑Cost Multi‑Language Invoice Extraction System

## Purpose of This Document

This document is a **clear, implementation‑ready specification** intended to be used as a **development prompt in Antigravity (or any AI dev agent)** to build a **zero‑cost, non‑LLM, offline invoice extraction application**.

The system must handle:

* Multiple invoice formats
* Multiple languages
* Batch uploads
* Structured JSON & Excel export

No paid APIs. No LLMs. No cloud dependency.

---

## 1. Core Problem Statement

Build an application that converts **invoice images or PDFs** into a **standardized JSON format** and **Excel output**, using only:

* OCR
* Layout analysis
* Rule‑based logic

The system must work reliably across:

* Different vendors
* Different invoice layouts
* Different languages

---

## 2. Constraints (MANDATORY)

* ❌ No LLMs (Gemini, GPT, Claude, etc.)
* ❌ No paid APIs or services
* ❌ No cloud dependency
* ✅ Fully local execution
* ✅ Open‑source libraries only
* ✅ Deterministic and auditable logic

---

## 3. High‑Level Architecture

```
Invoice (PDF / Image)
        ↓
Image Pre‑Processing (OpenCV)
        ↓
Multi‑Language OCR (PaddleOCR)
        ↓
Text + Bounding Boxes
        ↓
Language Detection
        ↓
Keyword Normalization
        ↓
Layout‑Based Rule Engine
        ↓
Validation & Confidence Scoring
        ↓
Standard JSON Output
        ↓
Excel Export
```

---

## 4. Technology Stack

### Backend

* Python 3.10+
* PaddleOCR (multi‑language)
* OpenCV
* Regex (re module)
* FastAPI (API layer)

### Frontend

* React.js
* File upload (single & batch)
* Extracted field preview
* Manual correction UI
* Excel download

---

## 5. OCR & Image Processing

### OCR Engine

Use **PaddleOCR** because it provides:

* Multi‑language support
* Text + bounding box coordinates

### Image Pre‑Processing

Apply before OCR:

* Grayscale conversion
* Thresholding
* Deskewing
* Noise removal

Purpose: Improve OCR accuracy without AI.

---

## 6. Language Detection Strategy (No External Library)

Language is detected **after OCR**, using keyword frequency.

### Example Keyword Map

```json
{
  "en": ["Invoice", "Total", "Tax"],
  "hi": ["चालान", "कुल"],
  "ta": ["விலைப்பட்டியல்"],
  "ar": ["فاتورة", "المجموع"]
}
```

The language with the highest keyword match count is selected.

---

## 7. Keyword Normalization Layer (CRITICAL)

All language‑specific keywords must map to **one internal field key**.

### Example

```json
{
  "invoice_number": [
    "Invoice No",
    "Invoice Number",
    "Factura No",
    "فاتورة رقم",
    "चालान संख्या"
  ],
  "total_amount": [
    "Total",
    "Grand Total",
    "Amount Due",
    "कुल",
    "المجموع"
  ]
}
```

The extractor must **only work with internal keys**, never raw language text.

---

## 8. Layout‑Based Extraction Rules

### Key Principle

Layout and position are more reliable than language.

### Field Extraction Logic

* Locate normalized keyword
* Use bounding box proximity
* Extract nearest numeric/text value

### Example Rule

```
Find keyword: TOTAL
Extract nearest number to the right or below
```

---

## 9. Line Item Table Extraction (No AI)

### Detection Strategy

1. Detect table header row
2. Identify column X‑axis ranges
3. Extract rows until TOTAL keyword

### Column Mapping

| Column      | Detection Logic       |
| ----------- | --------------------- |
| Description | Widest text column    |
| Qty         | Small numeric column  |
| Rate        | Numeric, mid‑right    |
| Amount      | Right‑aligned numeric |

Language is irrelevant here.

---

## 10. Vendor / Layout Detection (Optional but Recommended)

Detect vendor using:

* GST number
* Logo text
* Header patterns

Apply vendor‑specific rules if detected.
Fallback to generic rules if unknown.

---

## 11. Confidence Scoring

Every extracted field must include a confidence score.

### Example

```json
{
  "total_amount": {
    "value": "12450.00",
    "confidence": 0.92
  }
}
```

Low confidence fields must be flagged for manual review.

---

## 12. Output Format (STANDARD)

### JSON Schema

```json
{
  "invoice_number": "",
  "invoice_date": "",
  "vendor_name": "",
  "tax_details": {},
  "line_items": [],
  "total_amount": "",
  "confidence": {}
}
```

### Excel Export

* One row per invoice
* Separate sheet for line items
* Error / warning report sheet

---

## 13. Batch Upload Flow

1. Upload multiple invoices
2. Process asynchronously
3. Extract → Validate → Score
4. Generate JSON + Excel
5. Highlight errors

---

## 14. Folder Structure

```
invoice-extractor/
 ├── preprocess/
 ├── ocr/
 ├── language/
 ├── normalize/
 ├── rules/
 ├── extractors/
 ├── validators/
 ├── exporters/
 └── api/
```

---

## 15. FINAL PROMPT FOR ANTIGRAVITY (COPY‑PASTE)

```
You are a senior backend & computer‑vision engineer.

Build a zero‑cost, offline invoice extraction system with NO LLM usage.

Requirements:
- Use PaddleOCR for multi‑language OCR
- Support multiple invoice formats and languages
- Extract structured data using rule‑based and layout‑based logic
- Normalize multi‑language keywords into internal field keys
- Implement table‑based line item extraction using bounding box positions
- Add confidence scoring for each extracted field
- Output standardized JSON and Excel files
- Provide batch invoice processing support
- Use Python + FastAPI for backend
- Use React for frontend upload and review UI
- No paid APIs, no cloud services

The solution must be deterministic, auditable, scalable, and production‑ready.
```

---

## 16. Expected Outcome

A fully functional invoice extraction system that:

* Works with mixed languages
* Works with unknown layouts
* Requires zero AI cost
* Can later integrate AI as an optional enhancement

---

End of document.
