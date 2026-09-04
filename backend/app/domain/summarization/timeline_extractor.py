"""
DocuMind AI — TimelineExtractor Summarization Module
Chronological event and milestone timeline builder.
"""

from typing import Any, Dict, List
from pydantic import BaseModel


class TimelineExtractorSummary(BaseModel):
    summary_type: str = "TimelineExtractor"
    text: str
    key_points: List[str]


class TimelineExtractor:
    """
    Hierarchical summarization module: Chronological event and milestone timeline builder.
    """

    def summarize(self, text_chunks: List[str]) -> TimelineExtractorSummary:
        combined = " ".join(text_chunks)
        summary_text = combined[:300] + "..." if len(combined) > 300 else combined
        
        points = [line.strip() for line in combined.split(".") if len(line.strip()) > 10][:4]
        
        return TimelineExtractorSummary(
            text=summary_text,
            key_points=points or ["Document summary generated successfully."]
        )
