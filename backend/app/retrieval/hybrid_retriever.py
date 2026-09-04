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
    ) -> List[Dict[str, Any]]:
        """
        Executes hybrid retrieval combining Vector Cosine and BM25 Keyword Search using RRF.
        Permission filtering MUST be applied prior to RRF or passed via chunk_records.
        """
        if filter_document_ids is not None:
            allowed_ids = set(filter_document_ids)
            chunk_records = [c for c in chunk_records if c.get("document_id") in allowed_ids]

        if not chunk_records:
            return []

        # 1. Vector Search
        query_vector = self.embedding_provider.embed_text(query)
        vector_results = self.vector_store.search(query_vector, chunk_records, top_k=top_k * 2)

        # 2. Keyword Search
        keyword_results = self.keyword_search.search(query, chunk_records, top_k=top_k * 2)

        # 3. Reciprocal Rank Fusion (RRF)
        rrf_scores: Dict[str, float] = {}
        chunks_map: Dict[str, Dict[str, Any]] = {}
        matched_terms_map: Dict[str, List[str]] = {}

        # Process vector ranks
        for rank, (record, score) in enumerate(vector_results):
            cid = record["id"]
            chunks_map[cid] = record
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (vector_weight * (1.0 / (self.rrf_k + rank + 1)))

        # Process keyword ranks
        for rank, (record, score, terms) in enumerate(keyword_results):
            cid = record["id"]
            chunks_map[cid] = record
            matched_terms_map[cid] = terms
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + ((1.0 - vector_weight) * (1.0 / (self.rrf_k + rank + 1)))

        # Sort combined results
        sorted_cids = sorted(rrf_scores.keys(), key=lambda cid: rrf_scores[cid], reverse=True)

        final_results = []
        for cid in sorted_cids[:top_k]:
            chunk = chunks_map[cid].copy()
            chunk["rrf_score"] = rrf_scores[cid]
            chunk["matched_terms"] = matched_terms_map.get(cid, [])
            final_results.append(chunk)

        return final_results
