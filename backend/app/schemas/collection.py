from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.document import DocumentResponse


class CollectionCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    color_accent: Optional[str] = "#6F7650"


class CollectionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    color_accent: Optional[str] = None


class CollectionDocumentAdd(BaseModel):
    document_ids: List[str]


class CollectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    name: str
    description: Optional[str]
    color_accent: Optional[str]
    created_by_id: Optional[str]
    document_count: int = 0
    created_at: datetime


class CollectionDetailResponse(CollectionResponse):
    documents: List[DocumentResponse] = []
