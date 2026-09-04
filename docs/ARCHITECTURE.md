# DocuMind AI Architecture Overview

DocuMind AI is an enterprise-grade document intelligence platform designed around strict grounding, multi-tenancy, vector retrieval, tabular intelligence, document versioning, and zero-hallucination citation validation.

```
                    ┌──────────────────────────────────────────────┐
                    │               React Frontend                 │
                    │   (Vite + TypeScript + Editorial Tailwind)   │
                    └──────────────────────┬───────────────────────┘
                                           │ REST API (JWT)
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │                FastAPI Backend               │
                    │  Auth Middleware • RBAC • Session Security   │
                    └──────┬───────────────┬───────────────┬───────┘
                           │               │               │
                           ▼               ▼               ▼
           ┌──────────────────┐ ┌────────────────┐ ┌──────────────┐
           │ Ingestion Engine │ │ Hybrid Retriever│ │  RAG Engine  │
           │ Parsers/Chunkers │ │ BM25 + Cosine  │ │ Grounding    │
           └────────┬─────────┘ └───────┬────────┘ └──────┬───────┘
                    │                   │                 │
                    ▼                   ▼                 ▼
           ┌──────────────────────────────────────────────────────┐
           │                 PostgreSQL / SQLite                  │
           │  Org • Workspace • Document • Chunk • Citation • Audit│
           └──────────────────────────────────────────────────────┘
```

## Core Subsystems

### 1. Document Ingestion Pipeline
Uploaded documents pass through a deterministic modular pipeline:
`UPLOADED` -> `VALIDATING` -> `EXTRACTING` -> `PARSING` -> `STRUCTURING` -> `CHUNKING` -> `EMBEDDING` -> `INDEXING` -> `READY`.
Supported formats include PDF (`pypdf`), DOCX (`python-docx`), TXT, XLSX/CSV (`pandas`/`openpyxl`).

### 2. Structural Chunker & Location Tracker
Preserves exact page numbers, section headers, and paragraph offsets for page-level citation verification.

### 3. Hybrid Search & Vector RAG Engine
Combines BM25 keyword search and vector cosine distance matching using Reciprocal Rank Fusion (RRF) with workspace RBAC permission filtering.

### 4. Zero-Hallucination Grounding Validator
Validates answer statements against retrieved chunk text to guarantee answers remain strictly document-grounded.
