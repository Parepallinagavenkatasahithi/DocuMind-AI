from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_workspace, get_db, require_workspace_role
from app.models.collection import DocumentPermission
from app.models.document import Document
from app.models.organization import Workspace, WorkspaceMember, WorkspaceRole

router = APIRouter(prefix="/document-permissions", tags=["Document Permissions"])


class PermissionGrantRequest(BaseModel):
    user_id: str
    role_granted: str = "VIEWER"


@router.get("/{document_id}", response_model=List[Dict[str, Any]])
async def list_document_permissions(
    document_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    doc = (
        await db.execute(
            select(Document.id).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    rows = (
        (
            await db.execute(
                select(DocumentPermission).where(DocumentPermission.document_id == document_id)
            )
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": r.id,
            "document_id": r.document_id,
            "user_id": r.user_id,
            "role_granted": r.role_granted,
        }
        for r in rows
    ]


@router.post("/{document_id}", status_code=status.HTTP_201_CREATED)
async def grant_document_permission(
    document_id: str,
    req: PermissionGrantRequest,
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    if req.role_granted not in ("VIEWER", "EDITOR", "ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role_granted value."
        )
    doc = (
        await db.execute(
            select(Document.id).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    member = (
        await db.execute(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == current_ws.id,
                WorkspaceMember.user_id == req.user_id,
            )
        )
    ).scalar_one_or_none()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Target user is not in this workspace."
        )

    existing = (
        await db.execute(
            select(DocumentPermission).where(
                DocumentPermission.document_id == document_id,
                DocumentPermission.user_id == req.user_id,
            )
        )
    ).scalar_one_or_none()
    if existing:
        existing.role_granted = req.role_granted
        perm = existing
    else:
        perm = DocumentPermission(
            document_id=document_id, user_id=req.user_id, role_granted=req.role_granted
        )
        db.add(perm)
    await db.commit()
    await db.refresh(perm)
    return {
        "id": perm.id,
        "document_id": perm.document_id,
        "user_id": perm.user_id,
        "role_granted": perm.role_granted,
    }


@router.delete("/{document_id}/{user_id}", status_code=status.HTTP_200_OK)
async def revoke_document_permission(
    document_id: str,
    user_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    doc = (
        await db.execute(
            select(Document.id).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    perm = (
        await db.execute(
            select(DocumentPermission).where(
                DocumentPermission.document_id == document_id,
                DocumentPermission.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if not perm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Permission override not found."
        )
    await db.delete(perm)
    await db.commit()
    return {"message": "Permission revoked."}
