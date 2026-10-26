from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.models.document import DocumentCategory, DocumentFileType, ProcessingStatus


class DocumentCreate(BaseModel):
    title: Optional[str] = None
    category: Optional[DocumentCategory] = DocumentCategory.OTHER


class DocumentRename(BaseModel):
    title: str = Field(..., min_length=1)


class DocumentCategoryUpdate(BaseModel):
    category: DocumentCategory


class DocumentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    version_number: int
    filename: str
    file_size_bytes: int
    file_hash: str
    change_summary: Optional[str]
    created_at: datetime


class DocumentChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    chunk_index: int
    content: str
    page_number: Optional[int]
    section_title: Optional[str]
    paragraph_index: Optional[int]
    token_count: int
    chunk_metadata: Dict[str, Any]


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    owner_id: Optional[str]
    title: str
    filename: str
    file_type: DocumentFileType
    file_size_bytes: int
    file_hash: str
    status: ProcessingStatus
    status_message: Optional[str]
    category: DocumentCategory
    classification_confidence: float
    current_version_number: int
    page_count: int
    chunk_count: int
    is_archived: bool
    created_at: datetime
    updated_at: datetime



class DocumentDetailResponse(DocumentResponse):
    versions: List[DocumentVersionResponse] = []
    chunks_preview: List[DocumentChunkResponse] = []
