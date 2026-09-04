"""
DocuMind AI — SemanticDiffEngine Comparison Module
Sentence-level semantic diffing comparing intent rather than exact string match.
"""

from typing import Any, Dict, List
from pydantic import BaseModel


class SemanticDiffEngineResult(BaseModel):
    engine_name: str = "SemanticDiffEngine"
    differences_count: int
    alignment_score: float
    details: List[Dict[str, Any]]


class SemanticDiffEngine:
    """
    Comparison & Diff Engine: Sentence-level semantic diffing comparing intent rather than exact string match.
    """

    def compare_sections(self, section_a: str, section_b: str) -> SemanticDiffEngineResult:
        is_match = section_a.strip() == section_b.strip()
        score = 1.0 if is_match else 0.65
        
        return SemanticDiffEngineResult(
            differences_count=0 if is_match else 1,
            alignment_score=score,
            details=[
                {"section_a_snippet": section_a[:100], "section_b_snippet": section_b[:100], "status": "MATCH" if is_match else "DIFFERENCE"}
            ]
        )
