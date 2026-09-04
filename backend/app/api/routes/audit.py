from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_workspace, get_db
from app.models.audit import AuditLog
from app.models.organization import Workspace
from app.schemas.audit import AuditLogResponse

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("/logs", response_model=List[AuditLogResponse])
async def list_audit_logs(
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Retrieves security and operation audit logs for current workspace."""
    stmt = (
        select(AuditLog)
        .where(AuditLog.workspace_id == current_ws.id)
        .order_by(AuditLog.created_at.desc())
        .limit(100)
    )
    res = await db.execute(stmt)
    return res.scalars().all()
