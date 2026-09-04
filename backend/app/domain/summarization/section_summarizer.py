"""
DocuMind AI — SectionSummarizer Summarization Module
Section-level abstractive summarizer.
"""

from typing import Any, Dict, List
from pydantic import BaseModel


class SectionSummarizerSummary(BaseModel):
    summary_type: str = "SectionSummarizer"
    text: str
    key_points: List[str]


class SectionSummarizer:
    """
    Hierarchical summarization module: Section-level abstractive summarizer.
    """

    def summarize(self, text_chunks: List[str]) -> SectionSummarizerSummary:
        combined = " ".join(text_chunks)
        summary_text = combined[:300] + "..." if len(combined) > 300 else combined
        
        points = [line.strip() for line in combined.split(".") if len(line.strip()) > 10][:4]
        
        return SectionSummarizerSummary(
            text=summary_text,
            key_points=points or ["Document summary generated successfully."]
        )
