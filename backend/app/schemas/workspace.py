from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.organization import WorkspaceRole
from app.schemas.auth import UserResponse


class OrgCreate(BaseModel):
    name: str = Field(..., min_length=2)
    domain: Optional[str] = None


class OrgResponse(BaseModel):
    id: str
    name: str
    slug: str
    domain: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=2)
    description: Optional[str] = None


class WorkspaceResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    slug: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class WorkspaceMemberAdd(BaseModel):
    email: str
    role: WorkspaceRole = WorkspaceRole.VIEWER


class WorkspaceMemberUpdate(BaseModel):
    role: WorkspaceRole


class WorkspaceMemberResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    role: WorkspaceRole
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True
