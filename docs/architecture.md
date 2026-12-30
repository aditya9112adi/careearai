# Architecture Overview

## Layers

1. **Presentation Layer (`frontend/`)**
   - React 18 + Vite + Tailwind CSS + React Router + Axios + Recharts + Lucide React.
   - Zero hardcoded analytics: every KPI, chart, table, and roadmap is hydrated from `/api/v1/*`.
2. **API Layer (`backend/app/api/v1/`)**
   - FastAPI routers for `auth`, `dashboard`, `resumes`, `skills`, `careers`, `learning`, `bookmarks`, and `admin`.
   - Middleware attaches `X-Correlation-ID` to every response and formats errors consistently with `code`, `status`, `message`, `correlation_id`, and `remediation`.
3. **AI/ML Engine (`backend/app/ai_engine/`)**
   - `resume_parser/`: Binary signature validation (`%PDF-`, DOCX `word/document.xml`), `pdfplumber` scanned-PDF detection, `python-docx` parsing, Unicode & line-wrap preprocessing.
   - `skill_extraction/`: Taxonomy-backed canonical skill matching, alias normalization, technical token preservation (`C++`, `C#`, `.NET`, `Node.js`), optional LLM extraction with deterministic fallback.
   - `evaluation/`: Weighted 7-section completeness rubric (100 points total).
   - `embeddings/`: PII-minimized candidate representation, L2-normalized embeddings (Sentence-BERT or TF-IDF fallback), FAISS `IndexIDMap` (or NumPy cosine fallback).
   - `skill_gap/`: Deterministic exact matching (`MATCHED`), related-skill graph (`PARTIALLY MATCHED`), and `MISSING`.
   - `explainability/`: Hybrid rule-based insights and exact weight-derived feature attributions.
   - `learning_recommendation/`: Sequential roadmap ordering (Foundational Required → Required → Preferred).
4. **Persistence Layer (`backend/app/models/`, `backend/app/database/`)**
   - SQLAlchemy 2.0 ORM with portable `JSONB` (PostgreSQL native / SQLite JSON variant) and `Uuid` primary keys.
   - Alembic migrations configured via `backend/alembic/`.
