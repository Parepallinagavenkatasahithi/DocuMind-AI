# Changelog

All notable changes to DocuMind AI are documented in this file.

## [Unreleased] — 100-PR Quality & Feature Milestone
### Security & Multi-Tenancy
- Enforced workspace RBAC across documents, collections, workspaces, and audit logs.
- Fixed cross-tenant collection associations, assistant conversation ownership checks, and analytics workspace scoping.
- Hardened upload validation (empty-file & magic-byte checks), prompt-injection delimiter escaping, and Docker Compose secret handling.

### RAG, Search & Document Processing
- Loaded persisted `DocumentEmbedding` vectors during hybrid search and batched embeddings on upload.
- Added pagination and page-filtered chunk retrieval (`/api/documents/{id}/chunks`).
- Upgraded PDF/DOCX/TXT/Spreadsheet parsers, added Markdown & JSON parsers, OCR hook protocol, and character-offset/sentence-aware chunking.
- Added search filters, modes (`HYBRID`/`KEYWORD`/`VECTOR`), search history, reindex endpoint, and pluggable LLM/embedding adapters.

### Frontend, UX & Testing
- Hardened `api.ts` (204 handling, blob downloads, single-flight token refresh) and `AuthContext`.
- Added ErrorBoundary, ConfirmDialog, CreateWorkspaceModal, Cmd/Ctrl+K search shortcut, responsive sidebar, lazy-loaded routes, and improved accessibility.
- Added focused pytest suites across security, parsers, chunking, RAG, APIs, and E2E multi-tenant workflows.
