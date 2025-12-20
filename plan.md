# 📌 Invoice Extraction System – Scrum Sprint Plan & Task Tracker

## Purpose of This File

This **PLAN.md** acts as a **Scrum Master–style development tracker** for the zero‑cost, multi‑language invoice extraction system.

It defines:

* Development order (BE first → FE)
* Sprint‑wise task planning
* Task ownership
* Status tracking (TODO / IN‑PROGRESS / DONE / BLOCKED)
* Issue & risk tracking

This file must be **updated continuously** during development.

---

## 🧭 Development Strategy (IMPORTANT)

### Correct Order of Development

1️⃣ **Backend first (Core logic)**
2️⃣ OCR & extraction accuracy validation
3️⃣ API stabilization
4️⃣ Frontend integration
5️⃣ UX + manual correction flow

👉 Frontend MUST NOT be built before backend extraction stabilizes.

---

## 🧑‍🤝‍🧑 Scrum Roles

| Role          | Responsibility                  |
| ------------- | ------------------------------- |
| Product Owner | Defines required invoice fields |
| Scrum Master  | Sprint planning & tracking      |
| Backend Dev   | OCR, rules, extraction, API     |
| Frontend Dev  | Upload UI, preview, correction  |
| QA            | Validation, edge cases          |

---

## 📦 Sprint Breakdown

Each sprint = **1 week**

---

# 🚀 SPRINT 1 – Project Foundation & OCR

**Goal:** Local OCR pipeline working with bounding boxes

### Tasks

| ID   | Task                          | Owner | Status | Notes              |
| ---- | ----------------------------- | ----- | ------ | ------------------ |
| S1‑1 | Setup repo & folder structure | BE    | DONE   | Python + React     |
| S1‑2 | Image preprocessing (OpenCV)  | BE    | DONE   | Deskew, threshold  |
| S1‑3 | PaddleOCR integration         | BE    | DONE   | Multi‑language     |
| S1‑4 | OCR output normalization      | BE    | DONE   | Text + bbox        |
| S1‑5 | Sample invoice OCR test       | QA    | DONE   | Multiple languages |
| S1‑6 | Docker setup (BE + FE)        | BE    | DONE   | docker-compose     |

### Risks

* OCR accuracy on low‑quality scans

---

# 🚀 SPRINT 2 – Language Detection & Keyword Normalization

**Goal:** Language‑agnostic text understanding

### Tasks

| ID   | Task                        | Owner | Status | Notes             |
| ---- | --------------------------- | ----- | ------ | ----------------- |
| S2‑1 | Language keyword dictionary | BE    | DONE   | JSON‑based        |
| S2‑2 | Language detection logic    | BE    | DONE   | Keyword frequency |
| S2‑3 | Keyword normalization layer | BE    | DONE   | Internal keys     |
| S2‑4 | Unit tests for languages    | QA    | DONE   | EN, HI, TA, AR, ID|

### Risks

* Mixed‑language invoices

---

# 🚀 SPRINT 3 – Core Field Extraction Engine

**Goal:** Extract header‑level invoice fields

### Tasks

| ID   | Task                        | Owner | Status | Notes            |
| ---- | --------------------------- | ----- | ------ | ---------------- |
| S3‑1 | Invoice number extraction   | BE    | DONE   | Regex + position |
| S3‑2 | Date extraction & normalize | BE    | DONE   | Multi‑format     |
| S3‑3 | Vendor name detection       | BE    | DONE   | Header block     |
| S3‑4 | Tax & total extraction      | BE    | DONE   | Layout‑based     |
| S3‑5 | Validation rules            | BE    | DONE   | Totals match     |

### Risks

* Incorrect total detection in uncommon layouts

---

# 🚀 SPRINT 4 – Line Item Table Extraction

**Goal:** Reliable item table parsing

### Tasks

| ID   | Task                      | Owner | Status | Notes             |
| ---- | ------------------------- | ----- | ------ | ----------------- |
| S4‑1 | Table header detection    | BE    | DONE   | Keyword + Y‑axis  |
| S4‑2 | Column boundary detection | BE    | DONE   | X‑axis clustering |
| S4‑3 | Row grouping logic        | BE    | DONE   | Y proximity       |
| S4‑4 | Line item JSON mapping    | BE    | DONE   | Qty, rate, amt    |
| S4‑5 | Table extraction tests    | QA    | DONE   | Multi layouts     |

---

# 🚀 SPRINT 5 – Confidence Scoring & Vendor Rules

**Goal:** Accuracy control and adaptability

### Tasks

| ID   | Task                        | Owner | Status | Notes        |
| ---- | --------------------------- | ----- | ------ | ------------ |
| S5‑1 | Confidence scoring logic | BE    | DONE   | Per-field score   |
| S5‑2 | Vendor specific rules     | BE    | DONE   | Overrides         |
| S5‑3 | Basic audit log           | BE    | DONE   | Extraction trail  |
| S5‑4 | Confidence tests          | QA    | DONE   | Edge cases        |

### Risks

* Incorrect total detection in uncommon layouts

---

# 🚀 SPRINT 6 – Backend API & Batch Processing

**Goal:** Production‑ready backend

### Tasks

| ID   | Task                      | Owner | Status | Notes             |
| ---- | ------------------------- | ----- | ------ | ----------------- |
| S6‑1 | Unified API endpoint      | BE    | DONE   | FastAPI           |
| S6‑2 | Pipeline orchestration    | BE    | DONE   | OCR -> Lang -> Ex |
| S6‑3 | JSON response schema      | BE    | DONE   | Standard output   |
| S6‑4 | Error handling & logging  | BE    | DONE   | Try‑except        |
| S6‑5 | Integrated system tests   | QA    | DONE   | E2E verify        |

---

# 🚀 SPRINT 7 – Frontend Development (React)

**Goal:** Usable UI for business users

### Tasks

| ID   | Task                      | Owner | Status | Notes             |
| ---- | ------------------------- | ----- | ------ | ----------------- |
| S7‑1 | Drag & drop upload      | FE    | DONE   | React-dropzone    |
| S7‑2 | Real-time extraction    | FE    | DONE   | API integration   |
| S7‑3 | Item table component    | FE    | DONE   | Dynamic rows      |
| S7‑4 | Confidence visualizer   | FE    | DONE   | Color-coded chips |
| S7‑5 | Export to Excel/CSV     | FE    | DONE   | Client-side export|

---

# 🚀 SPRINT 8 – QA, Error Tracking & Hardening

**Goal:** Stability & edge cases

### Tasks

| ID   | Task                     | Owner | Status | Notes           |
| ---- | ------------------------ | ----- | ------ | --------------- |
| S8‑1 | Central logging service  | BE    | DONE   | JSON logs         |
| S8‑2 | Input sanitization       | BE    | DONE   | Filename/size     |
| S8‑3 | Performance profiling    | BE    | DONE   | Extract timings   |
| S8‑4 | Final end-to-end tests   | QA    | DONE   | Stress testing    |
| S8‑5 | Product documentation    | DEV   | DONE   | README/API docs   |

---

## 🐞 Issue & Risk Tracker

| ID  | Issue                    | Severity | Status | Resolution            |
| --- | ------------------------ | -------- | ------ | --------------------- |
| I‑1 | OCR misreads totals      | HIGH     | OPEN   | Improve preprocessing |
| I‑2 | Table split across pages | MEDIUM   | OPEN   | Page merge logic      |

---

## 📊 Overall Progress Summary

| Sprint   | Status    |
| -------- | --------- |
| Sprint 1 | ✅ Completed |
| Sprint 2 | ✅ Completed |
| Sprint 3 | ✅ Completed |
| Sprint 4 | ✅ Completed |
| Sprint 5 | ✅ Completed |
| Sprint 6 | ✅ Completed |
| Sprint 7 | ✅ Completed |
| Sprint 8 | ✅ Completed |

---

## 🔁 How to Use This File

* Update task status daily
* Add blockers immediately
* Do NOT start FE sprints before Sprint 6
* Use confidence scores to guide QA

---

**This file is the single source of truth for project execution.**
