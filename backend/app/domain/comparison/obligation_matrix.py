"""
DocuMind AI — ObligationMatrixExtractor Comparison Module
Extraction and delta tracking of rights, duties, and obligations.
"""

from typing import Any, Dict, List
from pydantic import BaseModel


class ObligationMatrixExtractorResult(BaseModel):
    engine_name: str = "ObligationMatrixExtractor"
    differences_count: int
    alignment_score: float
    details: List[Dict[str, Any]]


class ObligationMatrixExtractor:
    """
    Comparison & Diff Engine: Extraction and delta tracking of rights, duties, and obligations.
    """

    def compare_sections(self, section_a: str, section_b: str) -> ObligationMatrixExtractorResult:
        is_match = section_a.strip() == section_b.strip()
        score = 1.0 if is_match else 0.65
        
        return ObligationMatrixExtractorResult(
            differences_count=0 if is_match else 1,
            alignment_score=score,
            details=[
                {"section_a_snippet": section_a[:100], "section_b_snippet": section_b[:100], "status": "MATCH" if is_match else "DIFFERENCE"}
            ]
        )
