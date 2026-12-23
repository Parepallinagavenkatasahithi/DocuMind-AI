import re

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.audit.logger import AuditLogger
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    validate_password_strength,
    verify_password,
)
from app.models.audit import AuditAction
from app.models.organization import Organization, Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.schemas.auth import Token, TokenRefreshRequest, UserLogin, UserRegister, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "organization"


async def _generate_unique_org_slug(db: AsyncSession, name: str) -> str:
    base_slug = _slugify(name)
    candidate = base_slug
    counter = 1
    while True:
        existing = await db.execute(select(Organization.id).where(Organization.slug == candidate))
        if existing.scalar_one_or_none() is None:
            return candidate
        counter += 1
        candidate = f"{base_slug}-{counter}"


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(req: UserRegister, db: AsyncSession = Depends(get_db)):
    """Registers a new user, creates their initial organization and default workspace."""
    if not validate_password_strength(req.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password does not meet minimum strength requirements (at least 8 characters).",
        )

    stmt = select(User).where(User.email == req.email.lower())
    res = await db.execute(stmt)
    if res.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists.",
        )

    user = User(
        email=req.email.lower(),
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
    )
    db.add(user)
    await db.flush()

    org_name = req.organization_name or f"{req.full_name}'s Org"
    org_slug = await _generate_unique_org_slug(db, org_name)
    org = Organization(name=org_name, slug=org_slug)
    db.add(org)
    await db.flush()

    ws = Workspace(
        organization_id=org.id,
        name="Main Workspace",
        slug="main-workspace",
        description="Default enterprise document workspace",
    )
    db.add(ws)
    await db.flush()

    member = WorkspaceMember(
        workspace_id=ws.id,
        user_id=user.id,
        role=WorkspaceRole.OWNER,
    )
    db.add(member)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.USER_REGISTER,
        resource_type="user",
        resource_id=user.id,
        workspace_id=ws.id,
        user_id=user.id,
        details={"email": user.email, "org_name": org_name},
    )

    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=Token)
async def login(req: UserLogin, db: AsyncSession = Depends(get_db)):
    """Authenticates user credentials and returns JWT access & refresh tokens."""
    stmt = select(User).where(User.email == req.email.lower())
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is deactivated.",
        )

    ws_stmt = select(WorkspaceMember).where(WorkspaceMember.user_id == user.id)
    membership = (await db.execute(ws_stmt)).scalars().first()
    workspace_id = membership.workspace_id if membership else None
    role = membership.role.value if membership else "VIEWER"

    access_token = create_access_token(subject=user.id, workspace_id=workspace_id, role=role)
    refresh_token = create_refresh_token(subject=user.id)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.USER_LOGIN,
        resource_type="user",
        resource_id=user.id,
        workspace_id=workspace_id,
        user_id=user.id,
    )

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=Token)
async def refresh_access_token(req: TokenRefreshRequest, db: AsyncSession = Depends(get_db)):
    """Issues a fresh access and refresh token pair from a valid refresh token."""
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload.",
        )

    stmt = select(User).where(User.id == user_id, User.is_active)
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or deactivated.",
        )

    ws_stmt = select(WorkspaceMember).where(WorkspaceMember.user_id == user.id)
    membership = (await db.execute(ws_stmt)).scalars().first()
    workspace_id = membership.workspace_id if membership else None
    role = membership.role.value if membership else "VIEWER"

    return Token(
        access_token=create_access_token(subject=user.id, workspace_id=workspace_id, role=role),
        refresh_token=create_refresh_token(subject=user.id),
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Returns profile information of currently authenticated user."""
    return current_user


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Logs out current user session."""
    await AuditLogger.log_event(
        db=db,
        action=AuditAction.USER_LOGOUT,
        resource_type="user",
        resource_id=current_user.id,
        user_id=current_user.id,
    )
    return {"message": "Successfully logged out."}
