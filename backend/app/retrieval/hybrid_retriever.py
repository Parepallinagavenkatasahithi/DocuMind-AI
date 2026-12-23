from typing import Any, Dict, List, Optional

from app.retrieval.embeddings.provider import get_embedding_provider
from app.retrieval.keyword_search import KeywordSearchEngine
from app.retrieval.vector_store import VectorStore


class HybridRetriever:
    def __init__(self, rrf_k: int = 60):
        self.embedding_provider = get_embedding_provider()
        self.vector_store = VectorStore()
        self.keyword_search = KeywordSearchEngine()
        self.rrf_k = rrf_k

    def retrieve(
        self,
        query: str,
        chunk_records: List[Dict[str, Any]],
        top_k: int = 5,
        vector_weight: float = 0.5,
        filter_document_ids: Optional[List[str]] = None,
        min_score: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """Executes hybrid retrieval with RRF fusion, normalized scores, and threshold filter."""
        if not (0.0 <= vector_weight <= 1.0):
            raise ValueError("vector_weight must be between 0.0 and 1.0.")

        if filter_document_ids is not None:
            allowed_ids = set(filter_document_ids)
            chunk_records = [c for c in chunk_records if c.get("document_id") in allowed_ids]

        if not chunk_records or top_k <= 0:
            return []

        rrf_scores: Dict[str, float] = {}
        chunks_map: Dict[str, Dict[str, Any]] = {}
        matched_terms_map: Dict[str, List[str]] = {}

        if vector_weight > 0.0:
            query_vector = self.embedding_provider.embed_text(query)
            vector_results = self.vector_store.search(query_vector, chunk_records, top_k=top_k * 2)
            for rank, (record, _score) in enumerate(vector_results):
                cid = record["id"]
                chunks_map[cid] = record
                rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (
                    vector_weight * (1.0 / (self.rrf_k + rank + 1))
                )

        if vector_weight < 1.0:
            keyword_results = self.keyword_search.search(query, chunk_records, top_k=top_k * 2)
            for rank, (record, _score, terms) in enumerate(keyword_results):
                cid = record["id"]
                chunks_map[cid] = record
                matched_terms_map[cid] = terms
                rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (
                    (1.0 - vector_weight) * (1.0 / (self.rrf_k + rank + 1))
                )

        max_possible = 1.0 / (self.rrf_k + 1)
        sorted_cids = sorted(rrf_scores.keys(), key=lambda cid: rrf_scores[cid], reverse=True)

        final_results = []
        for cid in sorted_cids:
            raw_score = rrf_scores[cid]
            normalized = round(min(1.0, raw_score / max_possible), 4)
            if normalized < min_score:
                continue
            chunk = chunks_map[cid].copy()
            chunk["rrf_score"] = raw_score
            chunk["normalized_score"] = normalized
            chunk["matched_terms"] = matched_terms_map.get(cid, [])
            final_results.append(chunk)
            if len(final_results) >= top_k:
                break

        return final_results
