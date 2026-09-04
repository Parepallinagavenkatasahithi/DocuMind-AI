# DocuMind AI Security Architecture

## Tenant Isolation & Authorization

1. **Multi-Tenancy**: Organization and Workspace IDs are enforced on all database entities (`Document`, `DocumentChunk`, `AIConversation`, `AuditLog`).
2. **Permission Filtering**: Document access is validated in database queries before chunks enter the vector retrieval pipeline.
3. **Role-Based Access Control (RBAC)**: Workspace roles (`OWNER`, `ADMIN`, `EDITOR`, `VIEWER`) determine write, update, and deletion rights.

## Password & Token Security

- Password Hashing: Argon2id with Bcrypt fallback. Plaintext passwords are never stored.
- Session Tokens: Signed JWTs with configurable expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`).

## Audit Logging

Every critical event (`USER_LOGIN`, `DOCUMENT_UPLOAD`, `DOCUMENT_DELETE`, `SEARCH_EXECUTE`, `AI_QUERY`) is recorded in the structured `AuditLog` table.
