from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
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
    WorkspaceMemberAdd,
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
    return (await db.execute(stmt)).scalars().all()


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

    db.add(WorkspaceMember(workspace_id=ws.id, user_id=current_user.id, role=WorkspaceRole.OWNER))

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
    members = (await db.execute(stmt)).scalars().all()
    for m in members:
        m.user = (await db.execute(select(User).where(User.id == m.user_id))).scalar_one_or_none()
    return members


@router.post(
    "/members", response_model=WorkspaceMemberResponse, status_code=status.HTTP_201_CREATED
)
async def add_workspace_member(
    req: WorkspaceMemberAdd,
    current_ws: Workspace = Depends(get_current_workspace),
    caller_membership: WorkspaceMember = Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Adds an existing active user to the workspace by email."""
    if caller_membership.role == WorkspaceRole.ADMIN and req.role == WorkspaceRole.OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owners can invite with the OWNER role.",
        )

    user = (
        await db.execute(select(User).where(User.email == req.email.lower(), User.is_active))
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active user found with that email address.",
        )

    existing = (
        await db.execute(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == current_ws.id,
                WorkspaceMember.user_id == user.id,
            )
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this workspace.",
        )

    member = WorkspaceMember(workspace_id=current_ws.id, user_id=user.id, role=req.role)
    db.add(member)
    await db.commit()
    refreshed = (
        await db.execute(select(WorkspaceMember).where(WorkspaceMember.id == member.id))
    ).scalar_one()
    refreshed.user = user
    return refreshed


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
    member = (
        await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.id == member_id,
                WorkspaceMember.workspace_id == current_ws.id,
            )
        )
    ).scalar_one_or_none()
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
    refreshed = (
        await db.execute(select(WorkspaceMember).where(WorkspaceMember.id == member.id))
    ).scalar_one()
    refreshed.user = (
        await db.execute(select(User).where(User.id == refreshed.user_id))
    ).scalar_one_or_none()
    return refreshed


@router.delete("/members/{member_id}", status_code=status.HTTP_200_OK)
async def remove_workspace_member(
    member_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    caller_membership: WorkspaceMember = Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Removes a member from the workspace, preventing removal of the last OWNER."""
    member = (
        await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.id == member_id,
                WorkspaceMember.workspace_id == current_ws.id,
            )
        )
    ).scalar_one_or_none()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member record not found.",
        )

    if member.role == WorkspaceRole.OWNER:
        if caller_membership.role != WorkspaceRole.OWNER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only workspace owners can remove an OWNER.",
            )
        owner_count = (
            await db.execute(
                select(func.count(WorkspaceMember.id)).where(
                    WorkspaceMember.workspace_id == current_ws.id,
                    WorkspaceMember.role == WorkspaceRole.OWNER,
                )
            )
        ).scalar() or 0
        if owner_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last OWNER from a workspace.",
            )

    await db.delete(member)
    await db.commit()
    return {"message": "Member removed from workspace."}
