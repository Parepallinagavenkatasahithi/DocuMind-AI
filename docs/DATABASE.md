# Database Schema & Entity Relationships

DocuMind AI uses SQLAlchemy ORM models with async support (`sqlite+aiosqlite` for local dev/testing, `postgresql+asyncpg` for production).

## Core Entities

- `User`: Email, hashed password, system role, timestamps
- `Organization`: Enterprise tenant record
- `Workspace`: Workspace entity under Organization
- `WorkspaceMember`: Links User to Workspace with role (`OWNER`, `ADMIN`, `EDITOR`, `VIEWER`)
- `Document`: File metadata, title, format, category, processing status
- `DocumentVersion`: History of replaced files
- `DocumentChunk`: Page number, section header, text content, token count
- `DocumentEmbedding`: Vector data array & dimensions
- `Collection`: Folder grouping documents
- `AIConversation`: Conversation thread
- `AIMessage`: Grounded answer & confidence score
- `Citation`: Page & chunk attribution
- `AuditLog`: Security audit trail
