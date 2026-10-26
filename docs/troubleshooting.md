# DocuMind AI — Troubleshooting Guide

## Common Diagnostics & Resolutions

### 1. Database Connection & Migration Issues
- **Symptom**: `OperationalError: no such table` or database locking.
- **Cause**: Database has not run startup initialization or concurrency lock on SQLite.
- **Resolution**:
  - Run database migration/initialization: `python -c "import asyncio; from app.core.database import init_db; asyncio.run(init_db())"`
  - For PostgreSQL production deployment, verify `DATABASE_URL` in environment variables and verify connection pool parameters in `app/core/config.py`.

### 2. Frontend Dependency & Build Errors
- **Symptom**: `'tsc' is not recognized as an internal or external command` or missing Vite plugins.
- **Cause**: Fresh checkout without local `node_modules`.
- **Resolution**:
  - Run `npm install` inside `frontend/`.
  - Re-run production build: `npm run build`.

### 3. Document Parsing & OCR Fallback
- **Symptom**: Scanned PDF or corrupt DOCX returns `[Scanned or Empty Document]`.
- **Cause**: Selected file does not contain an embedded text layer.
- **Resolution**:
  - Ensure Tesseract OCR or OCR preprocessing filters in `backend/app/domain/advanced_parsers/ocr_skew_correction/` are enabled.
  - Verify file MIME signature with `file-type` header inspection.

### 4. Grounding & Citation Validation
- **Symptom**: AI Assistant returns empty citations or flags ungrounded answer.
- **Cause**: Retrieved passages fell below the strict cosine similarity threshold (`CONFIDENCE_THRESHOLD = 0.85`).
- **Resolution**:
  - Adjust top_k or enable Multi-Query / HyDE retrieval strategy in `backend/app/retrieval/strategies/`.
  - Check the grounding confidence report in `/api/analytics/dashboard`.
