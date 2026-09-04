import numpy as np
from typing import Any, Dict, List, Tuple


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Computes cosine similarity between two float vectors."""
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


class VectorStore:
    def __init__(self):
        pass

    def search(
        self,
        query_vector: List[float],
        chunk_records: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Searches chunk_records for top_k most similar chunks using cosine similarity.
        Each item in chunk_records must contain 'vector_data' and metadata.
        """
        scored_results = []
        for record in chunk_records:
            vector_data = record.get("vector_data")
            if not vector_data:
                continue
            sim = cosine_similarity(query_vector, vector_data)
            scored_results.append((record, sim))

        # Sort descending by similarity
        scored_results.sort(key=lambda x: x[1], reverse=True)
        return scored_results[:top_k]
