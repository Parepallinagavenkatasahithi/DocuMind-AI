from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.assistant import MessageRole
from app.models.document import DocumentFileType


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    query: str = Field(..., min_length=1)
    collection_id: Optional[str] = None
    document_ids: Optional[List[str]] = None


class CitationResponse(BaseModel):
    id: str
    citation_number: int
    document_id: str
    document_title: str
    document_type: DocumentFileType
    page_number: Optional[int]
    section_title: Optional[str]
    snippet: str
    relevance_score: float

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: MessageRole
    content: str
    is_grounded: bool
    confidence_score: float
    citations: List[CitationResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class ConversationDetailResponse(ConversationResponse):
    messages: List[MessageResponse] = []
