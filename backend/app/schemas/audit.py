from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel
from app.models.audit import AuditAction


class AuditLogResponse(BaseModel):
    id: str
    workspace_id: Optional[str]
    user_id: Optional[str]
    user_email: Optional[str] = None
    action: AuditAction
    resource_type: str
    resource_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    details: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    id: str
    user_id: str
    workspace_id: Optional[str]
    title: str
    message: str
    notification_type: str
    is_read: bool
    link_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ReportResponse(BaseModel):
    id: str
    workspace_id: str
    title: str
    report_type: str
    parameters: Dict[str, Any]
    data_summary: Dict[str, Any]
    created_by_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
