# DocuMind AI REST API Reference

FastAPI automatically generates interactive OpenAPI documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Primary API Routes

### Authentication (`/api/auth`)
- `POST /api/auth/register` — Register user & workspace
- `POST /api/auth/login` — Obtain JWT access token
- `GET /api/auth/me` — Current user profile
- `POST /api/auth/logout` — Revoke session

### Documents (`/api/documents`)
- `POST /api/documents/upload` — Ingest document
- `GET /api/documents` — List workspace documents
- `GET /api/documents/{id}` — Get document detail & chunks
- `GET /api/documents/{id}/download` — Download original file
- `DELETE /api/documents/{id}` — Delete document

### Search & Assistant (`/api/search`, `/api/assistant`)
- `POST /api/search` — Execute hybrid search query
- `POST /api/assistant/chat` — Grounded RAG query
- `GET /api/assistant/conversations` — Chat history

### Document Intelligence (`/api/intelligence`)
- `POST /api/intelligence/summarize` — Hierarchical summary
- `POST /api/intelligence/extract` — Structured JSON extraction
- `POST /api/intelligence/compare` — Multi-document diff
- `POST /api/intelligence/classify` — Category classification
