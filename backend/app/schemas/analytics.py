from typing import Dict, List, Optional
from pydantic import BaseModel


class CategoryBreakdown(BaseModel):
    category: str
    count: int
    storage_bytes: int


class DashboardAnalytics(BaseModel):
    total_documents: int
    processed_documents: int
    processing_failures: int
    total_storage_bytes: int
    total_questions_asked: int
    total_searches_performed: int
    active_users_count: int
    top_collections_count: int
    average_processing_time_ms: float
    retrieval_latency_ms: float
    ai_response_latency_ms: float
    citation_coverage_rate: float
    grounding_validation_rate: float
    category_breakdown: List[CategoryBreakdown] = []
    file_type_breakdown: Dict[str, int] = {}
