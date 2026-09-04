from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, get_db
from app.audit.logger import AuditLogger
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.models.audit import AuditAction
from app.models.organization import Organization, Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.schemas.auth import Token, UserLogin, UserRegister, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(req: UserRegister, db: AsyncSession = Depends(get_db)):
    """Registers a new user, creates their initial organization and default workspace."""
    stmt = select(User).where(User.email == req.email.lower())
    res = await db.execute(stmt)
    if res.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )

    # 1. Create User
    user = User(
        email=req.email.lower(),
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
    )
    db.add(user)
    await db.flush()

    # 2. Create Organization
    org_name = req.organization_name or f"{req.full_name}'s Org"
    org_slug = org_name.lower().replace(" ", "-").replace("'", "")
    org = Organization(name=org_name, slug=org_slug)
    db.add(org)
    await db.flush()

    # 3. Create Default Workspace
    ws = Workspace(
        organization_id=org.id,
        name="Main Workspace",
        slug="main-workspace",
        description="Default enterprise document workspace"
    )
    db.add(ws)
    await db.flush()

    # 4. Assign Owner Role
    member = WorkspaceMember(
        workspace_id=ws.id,
        user_id=user.id,
        role=WorkspaceRole.OWNER
    )
    db.add(member)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.USER_REGISTER,
        resource_type="user",
        resource_id=user.id,
        workspace_id=ws.id,
        user_id=user.id,
        details={"email": user.email, "org_name": org_name}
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
            detail="Incorrect email or password."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is deactivated."
        )

    # Find user's primary workspace
    ws_stmt = select(WorkspaceMember).where(WorkspaceMember.user_id == user.id)
    ws_res = await db.execute(ws_stmt)
    membership = ws_res.scalars().first()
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
        expires_in=7200,
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Returns profile information of currently authenticated user."""
    return current_user


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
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
