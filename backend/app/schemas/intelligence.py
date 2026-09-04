from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.models.document import DocumentCategory
from app.schemas.assistant import CitationResponse


class SummarizeRequest(BaseModel):
    document_id: str
    detail_level: str = "EXECUTIVE"  # EXECUTIVE | DETAILED | BULLETS


class KeyPoint(BaseModel):
    title: str
    description: str
    citation: Optional[CitationResponse] = None


class SummarizeResponse(BaseModel):
    document_id: str
    document_title: str
    executive_summary: str
    key_points: List[KeyPoint] = []
    important_dates: List[Dict[str, Any]] = []
    important_entities: List[Dict[str, Any]] = []
    risks_and_obligations: List[str] = []
    citations: List[CitationResponse] = []


class ExtractFieldSchema(BaseModel):
    field_name: str
    field_description: str
    expected_type: str = "string"


class ExtractRequest(BaseModel):
    document_id: str
    target_fields: List[ExtractFieldSchema]


class ExtractedFieldResult(BaseModel):
    field_name: str
    value: Any
    confidence: float
    citation: Optional[CitationResponse] = None


class ExtractResponse(BaseModel):
    document_id: str
    extracted_fields: List[ExtractedFieldResult]


class CompareRequest(BaseModel):
    document_a_id: str
    document_b_id: str


class ClauseComparison(BaseModel):
    topic: str
    doc_a_content: str
    doc_b_content: str
    status: str  # MATCH | DIFFERENCE | ADDED | REMOVED
    citation_a: Optional[CitationResponse] = None
    citation_b: Optional[CitationResponse] = None


class CompareResponse(BaseModel):
    document_a_id: str
    document_a_title: str
    document_b_id: str
    document_b_title: str
    similarity_score: float
    summary_of_differences: str
    comparisons: List[ClauseComparison] = []


class ClassifyRequest(BaseModel):
    document_id: str


class ClassifyResponse(BaseModel):
    document_id: str
    category: DocumentCategory
    confidence: float
    reasoning: str
