# DocuMind AI — Enterprise Document Intelligence & Grounded Workspace

DocuMind AI is a production-grade enterprise document intelligence platform providing grounded AI answers, page-level citations, tabular intelligence, multi-document comparison, hierarchical summarization, schema-driven structured extraction, document versioning, collections, and security audit logging.

---

## Key Features

- **Grounded AI Assistant**: Zero-hallucination answers backed exclusively by document evidence with clickable inline citations (`[1]`, `[2]`).
- **Page & Section Deep Links**: Click citations to open the interactive document viewer at the exact page number and section title with highlighted evidence.
- **Multi-Format Ingestion**: Process PDF (`pypdf`), DOCX (`python-docx`), TXT, XLSX, and CSV (`pandas`/`openpyxl`) with real-time status timelines.
- **Enterprise Hybrid Search**: Combined Reciprocal Rank Fusion (BM25 Keyword Search + Vector Cosine Similarity) with workspace RBAC permission filtering.
- **Spreadsheet & Tabular Intelligence**: Automatic sheet detection, column data types, row previews, and deterministic statistical processing.
- **Multi-Document Comparison**: Side-by-side clause diffing highlighting matching, differing, added, and removed obligations.
- **Hierarchical Summarization**: Section-by-section summaries aggregated into executive summaries, key highlights, dates, and risks.
- **Structured Extraction**: Schema-driven JSON extraction returning typed tables with source citations.
- **Security & Multi-Tenancy**: Organization and workspace isolation, Argon2id/bcrypt password hashing, JWT session security, prompt injection defenses, and full audit logging.
- **Warm Editorial UI Aesthetics**: Designed with a warm ivory background (`#F7F5F0`), charcoal typography (`#242321`), olive primary accent (`#6F7650`), and terracotta secondary accent (`#A66A4C`). **No dominant blue, cyan, neon, or purple gradients**.

---

## Tech Stack

- **Backend**: Python 3.11, FastAPI, Pydantic, SQLAlchemy Async, Alembic, PyPDF, Python-DOCX, Pandas, OpenPyXL, Pytest
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, Lucide Icons, React Router
- **Database**: SQLite / PostgreSQL with asyncpg/aiosqlite
- **DevOps**: Docker, Docker Compose, GitHub Actions CI

---

## Quick Start Guide

### 1. Requirements
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional for containerized deployment)

### 2. Environment Setup
Copy the example environment file:
```bash
cp .env.example .env
```

### 3. Backend Installation & Running
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Seed development database with sample documents
python scripts/seed_db.py

# Run FastAPI backend server
cd backend
uvicorn app.main:app --reload --port 8000
```
API Documentation available at `http://localhost:8000/docs`.

### 4. Frontend Installation & Running
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.
Default login: `demo@documind.ai` / `password123`.

---

## Docker Deployment

To launch the full production stack using Docker Compose:
```bash
docker-compose up -d --build
```
Access the application at `http://localhost:8000`.

---

## Testing & Quality Audits

### Run Backend Pytest Suite (23 Test Files)
```bash
cd backend
pytest --cov=app --cov-report=term-missing
```

### Run RAG Benchmarks & Trainplex Audit Script
```bash
python scripts/evaluate_retrieval.py
python scripts/evaluate_grounding.py
python scripts/evaluate_citations.py
python scripts/project_audit.py
```

---

## License

Proprietary enterprise document intelligence platform. All rights reserved.
