# DocuMind AI — API Quick Reference

## Core Endpoints
- `GET /health`, `GET /api/health/live`, `GET /api/health/ready` (`503` on DB failure)
- `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/refresh`, `POST /api/auth/logout`, `GET /api/auth/me`
- `GET/POST /api/workspaces`, `GET /api/workspaces/members`, `PUT /api/workspaces/members/{id}/role` (`OWNER`/`ADMIN`)
- `POST /api/documents/upload`, `GET /api/documents?limit=&offset=`, `GET /api/documents/{id}`, `GET /api/documents/{id}/chunks?page=&limit=&offset=`, `GET /api/documents/{id}/download`, `PUT /api/documents/{id}/rename`, `DELETE /api/documents/{id}`
- `GET/POST /api/collections`, `GET/DELETE /api/collections/{id}`, `POST /api/collections/{id}/documents`
- `POST /api/search` (supports `filters` and `search_type`: `HYBRID|KEYWORD|VECTOR`)
- `POST /api/assistant/chat`, `GET /api/assistant/conversations`, `GET /api/assistant/conversations/{id}`
- `POST /api/intelligence/summarize|extract|compare|classify`
- `GET /api/analytics/dashboard`
- `GET /api/audit/logs` (`OWNER`/`ADMIN`)

## RBAC Matrix
| Role | Read/Download | Upload/Edit/Delete | Role Mgmt & Audit |
|---|---|---|---|
| `OWNER` | Yes | Yes | Yes (incl. `OWNER`) |
| `ADMIN` | Yes | Yes | Yes (except `OWNER`) |
| `EDITOR` | Yes | Yes | No |
| `VIEWER` | Yes | No | No |
