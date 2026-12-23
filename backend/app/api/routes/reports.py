from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_workspace, get_db, require_workspace_role
from app.models.audit import Report
from app.models.document import Document
from app.models.organization import Workspace, WorkspaceRole
from app.models.user import User

router = APIRouter(prefix="/reports", tags=["Reports"])


class ReportGenerateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    report_type: str = Field(default="WORKSPACE_SUMMARY")
    parameters: Dict[str, Any] = Field(default_factory=dict)


@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_report(
    req: ReportGenerateRequest,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.EDITOR])
    ),
    db: AsyncSession = Depends(get_db),
):
    doc_count, total_bytes = (
        await db.execute(
            select(func.count(Document.id), func.sum(Document.file_size_bytes)).where(
                Document.workspace_id == current_ws.id
            )
        )
    ).fetchone() or (0, 0)
    report = Report(
        workspace_id=current_ws.id,
        title=req.title,
        report_type=req.report_type,
        parameters=req.parameters,
        data_summary={
            "document_count": int(doc_count or 0),
            "total_storage_bytes": int(total_bytes or 0),
        },
        created_by_id=current_user.id,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return {
        "id": report.id,
        "title": report.title,
        "report_type": report.report_type,
        "data_summary": report.data_summary,
        "created_at": report.created_at,
    }


@router.get("", response_model=List[Dict[str, Any]])
async def list_reports(
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        (
            await db.execute(
                select(Report)
                .where(Report.workspace_id == current_ws.id)
                .order_by(Report.created_at.desc())
            )
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "report_type": r.report_type,
            "data_summary": r.data_summary,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.delete("/{report_id}", status_code=status.HTTP_200_OK)
async def delete_report(
    report_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    report = (
        await db.execute(
            select(Report).where(Report.id == report_id, Report.workspace_id == current_ws.id)
        )
    ).scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    await db.delete(report)
    await db.commit()
    return {"message": "Report deleted."}
