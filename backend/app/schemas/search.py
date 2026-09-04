from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.models.document import DocumentCategory, DocumentFileType


class SearchFilter(BaseModel):
    collection_id: Optional[str] = None
    file_types: Optional[List[DocumentFileType]] = None
    categories: Optional[List[DocumentCategory]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    owner_id: Optional[str] = None


class SearchQueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    filters: Optional[SearchFilter] = None
    top_k: int = Field(default=5, ge=1, le=50)
    search_type: str = Field(default="HYBRID")  # HYBRID | KEYWORD | VECTOR


class SearchResultItem(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    document_type: DocumentFileType
    snippet: str
    page_number: Optional[int]
    section_title: Optional[str]
    relevance_score: float
    matched_terms: List[str] = []
    collection_name: Optional[str] = None
    created_at: datetime


class SearchResponse(BaseModel):
    query: str
    total_results: int
    latency_ms: float
    results: List[SearchResultItem]
