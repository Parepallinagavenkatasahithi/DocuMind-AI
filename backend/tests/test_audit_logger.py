import pytest
from app.audit.logger import AuditLogger
from app.models.audit import AuditAction, AuditLog
from sqlalchemy import select


@pytest.mark.asyncio
async def test_audit_logger(db_session):
    log_entry = await AuditLogger.log_event(
        db=db_session,
        action=AuditAction.DOCUMENT_UPLOAD,
        resource_type="document",
        resource_id="doc_123",
        workspace_id="ws_123",
        user_id="usr_123",
        details={"filename": "test.pdf"}
    )
    assert log_entry.id is not None
    assert log_entry.action == AuditAction.DOCUMENT_UPLOAD
