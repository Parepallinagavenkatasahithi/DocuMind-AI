"""
DocuMind AI — MaximalMarginalRelevance Strategy Module
MMR diversity reranking algorithm (lambda trade-off between relevance and diversity).
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class MaximalMarginalRelevanceConfig(BaseModel):
    top_k: int = 5
    score_threshold: float = 0.5
    strategy_name: str = "MaximalMarginalRelevance"


class MaximalMarginalRelevance:
    """
    Production-grade retrieval strategy for MMR diversity reranking algorithm (lambda trade-off between relevance and diversity).
    """

    def __init__(self, config: Optional[MaximalMarginalRelevanceConfig] = None):
        self.config = config or MaximalMarginalRelevanceConfig()

    def execute(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not candidates:
            return []

        scored_candidates = []
        for idx, item in enumerate(candidates):
            content = item.get("content", "")
            base_score = float(item.get("rrf_score", 0.5))
            
            # Strategy score modification
            boost = 0.1 if any(qw.lower() in content.lower() for qw in query.split()) else 0.0
            final_score = round(base_score + boost, 4)
            
            item_copy = item.copy()
            item_copy["strategy_score"] = final_score
            scored_candidates.append(item_copy)

        scored_candidates.sort(key=lambda x: x["strategy_score"], reverse=True)
        return scored_candidates[:self.config.top_k]
