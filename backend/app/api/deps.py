from typing import Callable, Optional, Sequence

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models.organization import Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme),
    authorization: Optional[str] = Header(None),
) -> User:
    """Dependency ensuring caller is authenticated and returns active User."""
    actual_token = token
    if not actual_token and authorization and authorization.startswith("Bearer "):
        actual_token = authorization.split(" ", 1)[1]

    if not actual_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
        )

    payload = decode_token(actual_token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    stmt = select(User).where(User.id == user_id, User.is_active)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or deactivated.",
        )

    return user


async def get_current_workspace(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    x_workspace_id: Optional[str] = Header(None),
) -> Workspace:
    """Dependency retrieving active workspace with user membership check."""
    stmt = select(WorkspaceMember).where(WorkspaceMember.user_id == user.id)
    res = await db.execute(stmt)
    memberships = res.scalars().all()

    if not memberships:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not belong to any workspace.",
        )

    target_ws_id = x_workspace_id or memberships[0].workspace_id

    user_ws_member = next((m for m in memberships if m.workspace_id == target_ws_id), None)
    if not user_ws_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to requested workspace.",
        )

    ws_stmt = select(Workspace).where(Workspace.id == target_ws_id)
    ws_res = await db.execute(ws_stmt)
    workspace = ws_res.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found.",
        )

    return workspace


def require_workspace_role(allowed_roles: Sequence[WorkspaceRole]) -> Callable:
    """Dependency factory enforcing workspace RBAC membership role checks."""
    allowed_set = set(allowed_roles)

    async def _checker(
        db: AsyncSession = Depends(get_db),
        user: User = Depends(get_current_user),
        workspace: Workspace = Depends(get_current_workspace),
    ) -> WorkspaceMember:
        stmt = select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace.id,
            WorkspaceMember.user_id == user.id,
        )
        res = await db.execute(stmt)
        membership = res.scalar_one_or_none()

        if not membership or membership.role not in allowed_set:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient workspace permissions for this action.",
            )

        return membership

    return _checker
