import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.audit.logger import AuditLogger
from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.audit import AuditAction
from app.models.organization import Organization, Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User, UserSession
from app.schemas.auth import Token, UserLogin, UserRegister, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RefreshRequest(BaseModel):
    refresh_token: str


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _create_unique_refresh_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return jwt.encode(
        {
            "exp": expire,
            "sub": str(subject),
            "type": "refresh",
            "jti": str(uuid.uuid4()),
            "iat": datetime.now(timezone.utc),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(req: UserRegister, db: AsyncSession = Depends(get_db)):
    if (await db.execute(select(User).where(User.email == req.email.lower()))).scalar_one_or_none():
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
    org = Organization(name=org_name, slug=f"{org_name.lower().replace(' ', '-')}-{user.id[:8]}")
    db.add(org)
    await db.flush()
    ws = Workspace(
        organization_id=org.id, name="Main Workspace", slug="main-workspace", description="Default"
    )
    db.add(ws)
    await db.flush()
    db.add(WorkspaceMember(workspace_id=ws.id, user_id=user.id, role=WorkspaceRole.OWNER))
    await AuditLogger.log_event(
        db=db,
        action=AuditAction.USER_REGISTER,
        resource_type="user",
        resource_id=user.id,
        workspace_id=ws.id,
        user_id=user.id,
        details={"email": user.email},
    )
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=Token)
async def login(req: UserLogin, db: AsyncSession = Depends(get_db)):
    user = (
        await db.execute(select(User).where(User.email == req.email.lower()))
    ).scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password."
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User account is deactivated."
        )
    membership = (
        (await db.execute(select(WorkspaceMember).where(WorkspaceMember.user_id == user.id)))
        .scalars()
        .first()
    )
    access_token = create_access_token(
        subject=user.id,
        workspace_id=membership.workspace_id if membership else None,
        role=membership.role.value if membership else "VIEWER",
    )
    refresh_token = _create_unique_refresh_token(user.id)
    db.add(
        UserSession(
            user_id=user.id,
            token=_hash_token(refresh_token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    await db.commit()
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=Token)
async def refresh_session(req: RefreshRequest, db: AsyncSession = Depends(get_db)):
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token."
        )
    token_hash = _hash_token(req.refresh_token)
    session = (
        await db.execute(
            select(UserSession).where(
                UserSession.token == token_hash,
                UserSession.is_revoked.is_(False),
            )
        )
    ).scalar_one_or_none()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Session revoked or not found."
        )
    session.is_revoked = True
    user_id = payload["sub"]
    new_refresh = _create_unique_refresh_token(user_id)
    db.add(
        UserSession(
            user_id=user_id,
            token=_hash_token(new_refresh),
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    await db.commit()
    return Token(
        access_token=create_access_token(subject=user_id),
        refresh_token=new_refresh,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    sessions = (
        (
            await db.execute(
                select(UserSession).where(
                    UserSession.user_id == current_user.id,
                    UserSession.is_revoked.is_(False),
                )
            )
        )
        .scalars()
        .all()
    )
    for s in sessions:
        s.is_revoked = True
    await db.commit()
    return {"message": "Successfully logged out."}
