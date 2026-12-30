# CareerPath AI
## Efficient Resume-Based Re-Education for Career Recommendation in Rapidly Evolving Job Market

A full-stack, AI-powered career guidance platform built with **React + Vite + Tailwind CSS**, **FastAPI + SQLAlchemy + Alembic**, **PostgreSQL** (with SQLite local dev fallback), and a modular NLP/ML recommendation engine.

> **Decision-Support Principle**: CareerPath AI acts as a transparent career guidance tool, never an automated hiring rejection system. Semantic match scores reflect profile-to-role vector similarity, not calibrated hiring probabilities.

---

## Core Features

- **Role-Based Authentication**: JWT access tokens, bcrypt password hashing, Candidate & Administrator roles, strict resource ownership checks.
- **Secure Resume Upload & Parsing**: Drag-and-drop PDF/DOCX uploads with extension, MIME, size, and magic-byte signature validation (`%PDF-`, DOCX `word/document.xml`), `pdfplumber` scanned-PDF detection (`ocr_required`), and `python-docx` parsing.
- **Skill Taxonomy & Alias Normalization**: Preserves `C++`, `C#`, `.NET`, `Node.js` and normalizes aliases (`sklearn → scikit-learn`, `tf2 → TensorFlow`, `pg → PostgreSQL`) against a DB-backed taxonomy editable by admins.
- **Evidence-Based Resume Evaluation**: Weighted 7-section completeness rubric (Personal Info, Summary, Skills, Education, Experience, Projects, Certifications) with editable extracted fields.
- **Semantic Career Recommendation**: L2-normalized embeddings (Sentence-BERT `all-MiniLM-L6-v2` + FAISS `IndexIDMap` when installed; honest TF-IDF L2 + NumPy cosine fallback otherwise).
- **Skill-Gap Analysis & Explainable AI**: Deterministic `MATCHED`, `PARTIALLY MATCHED`, and `MISSING` classification for Required vs Preferred skills with weight-derived attribution charts.
- **Sequential Personalized Re-Education**: Prioritized learning roadmaps mapped to 57 verified official documentation & course URLs, with progress tracking, bookmarks, and downloadable PDF advisory reports.
- **Iterative Re-Analysis & Comparison**: Upload updated resume versions to track newly acquired skills, completeness deltas, and role readiness improvements.
- **Admin Console**: Live analytics, candidate management, job role CRUD (with automatic vector index rebuild), skill taxonomy & learning resource management, and PII-free audit logs.

---

## Quick Start (Local Development)

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Seed database (creates admin account, 72 canonical skills, 15 IT roles, 57 verified resources, vector index)
cd ..
.\backend\.venv\Scripts\python.exe scripts\seed_database.py

# Start FastAPI server
cd backend
..\backend\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

- Swagger API Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### 2. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### 3. Default Seeded Admin Account

- **Email**: `admin@careerpath.ai`
- **Password**: `Admin@12345`

*(Override `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `SECRET_KEY` via `backend/.env` in production.)*

---

## Running with PostgreSQL (Production)

```powershell
docker compose up -d
```

Copy `backend/.env.example` to `backend/.env` and set:

```env
DATABASE_URL=postgresql+psycopg2://career_user:career_pass@localhost:5432/career_ai
```

To enable full **Sentence-BERT + FAISS** mode (requires Python 3.10–3.12 with PyTorch/faiss wheels):

```bash
pip install sentence-transformers faiss-cpu spacy
```

When those packages are not installed, the backend transparently uses scikit-learn TF-IDF (unigram+bigram) with L2 normalization and NumPy cosine search, and reports the exact active backend in API responses and the Admin Console.

---

## Running Automated Tests

```powershell
.\backend\.venv\Scripts\pytest.exe backend\tests\test_platform.py -v
```
