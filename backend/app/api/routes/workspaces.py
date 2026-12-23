from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import (
    get_current_user,
    get_current_workspace,
    get_db,
    require_workspace_role,
)
from app.audit.logger import AuditLogger
from app.models.audit import AuditAction
from app.models.organization import Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceMemberResponse,
    WorkspaceMemberUpdate,
    WorkspaceResponse,
)

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.get("", response_model=List[WorkspaceResponse])
async def list_user_workspaces(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Lists all workspaces accessible by the current user."""
    stmt = (
        select(Workspace)
        .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
        .where(WorkspaceMember.user_id == current_user.id)
    )
    res = await db.execute(stmt)
    return res.scalars().all()


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    req: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Creates a new workspace inside user's active organization."""
    slug = req.name.lower().replace(" ", "-")
    ws = Workspace(
        organization_id=current_ws.organization_id,
        name=req.name,
        slug=slug,
        description=req.description,
    )
    db.add(ws)
    await db.flush()

    member = WorkspaceMember(workspace_id=ws.id, user_id=current_user.id, role=WorkspaceRole.OWNER)
    db.add(member)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.WORKSPACE_CREATE,
        resource_type="workspace",
        resource_id=ws.id,
        workspace_id=ws.id,
        user_id=current_user.id,
        details={"workspace_name": ws.name},
    )

    await db.commit()
    return ws


@router.get("/members", response_model=List[WorkspaceMemberResponse])
async def list_workspace_members(
    current_ws: Workspace = Depends(get_current_workspace), db: AsyncSession = Depends(get_db)
):
    """Lists all members and assigned roles in current workspace."""
    stmt = select(WorkspaceMember).where(WorkspaceMember.workspace_id == current_ws.id)
    res = await db.execute(stmt)
    members = res.scalars().all()

    # Load user details for each member
    for m in members:
        user_stmt = select(User).where(User.id == m.user_id)
        user_res = await db.execute(user_stmt)
        m.user = user_res.scalar_one_or_none()

    return members


@router.put("/members/{member_id}/role", response_model=WorkspaceMemberResponse)
async def update_member_role(
    member_id: str,
    req: WorkspaceMemberUpdate,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    caller_membership: WorkspaceMember = Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Updates a workspace member's assigned role (requires OWNER or ADMIN)."""
    stmt = select(WorkspaceMember).where(
        WorkspaceMember.id == member_id,
        WorkspaceMember.workspace_id == current_ws.id,
    )
    res = await db.execute(stmt)
    member = res.scalar_one_or_none()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member record not found.",
        )

    if caller_membership.role == WorkspaceRole.ADMIN and (
        member.role == WorkspaceRole.OWNER or req.role == WorkspaceRole.OWNER
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owners can assign or modify the OWNER role.",
        )

    old_role = member.role.value
    member.role = req.role

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.MEMBER_ROLE_CHANGE,
        resource_type="workspace_member",
        resource_id=member.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={
            "old_role": old_role,
            "new_role": req.role.value,
            "target_user_id": member.user_id,
        },
    )

    await db.commit()
    member_stmt = select(WorkspaceMember).where(WorkspaceMember.id == member.id)
    refreshed = (await db.execute(member_stmt)).scalar_one()
    user_res = await db.execute(select(User).where(User.id == refreshed.user_id))
    refreshed.user = user_res.scalar_one_or_none()
    return refreshed
