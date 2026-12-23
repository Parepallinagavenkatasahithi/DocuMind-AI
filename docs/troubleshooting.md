# Troubleshooting DocuMind AI

## CI & Formatting
- GitHub Actions checks changed Python files with `black --check` and `ruff check` (excluding generated `backend/app/domain/` modules).
- Ensure `email-validator` is installed (`pip install -r requirements.txt`) when running pytest locally.

## Uploads & Ingestion
- Empty (0-byte) files and spoofed binary extensions (`.pdf`, `.docx`, `.xlsx`) are rejected with HTTP `400`.
- Use `GET /api/documents/{id}/chunks?page=<n>` to inspect pages beyond the 20-chunk preview.

## Authentication & RBAC
- Only `OWNER` and `ADMIN` roles can access `/api/audit/logs` or manage workspace member roles.
- Only `OWNER`/`ADMIN`/`EDITOR` roles can upload, rename, archive, or delete documents and manage collections.
- `VIEWER` accounts retain read and authenticated download access.
