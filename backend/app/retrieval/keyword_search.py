import math
import re
from typing import Any, Dict, List, Tuple

_STOPWORDS = {
    "a",
    "an",
    "the",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "in",
    "on",
    "at",
    "to",
    "for",
    "of",
    "with",
    "by",
    "from",
    "as",
    "and",
    "or",
    "but",
    "not",
    "do",
    "does",
    "did",
    "what",
    "when",
    "where",
    "who",
    "how",
    "which",
    "this",
    "that",
    "these",
    "those",
    "it",
    "its",
}


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    """Tokenizes text into lowercase alphanumeric/hyphenated terms with optional stopword filter."""
    tokens = re.findall(r"\b[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*\b", (text or "").lower())
    if not remove_stopwords:
        return tokens
    filtered = [t for t in tokens if t not in _STOPWORDS]
    return filtered if filtered else tokens


class KeywordSearchEngine:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    def search(
        self,
        query: str,
        chunk_records: List[Dict[str, Any]],
        top_k: int = 5,
    ) -> List[Tuple[Dict[str, Any], float, List[str]]]:
        """Executes BM25 keyword search over chunk_records."""
        query_tokens = tokenize(query, remove_stopwords=True)
        if not query_tokens or not chunk_records or top_k <= 0:
            return []

        doc_count = len(chunk_records)
        doc_tokens_list = [
            tokenize(record.get("content", ""), remove_stopwords=False) for record in chunk_records
        ]
        doc_lengths = [len(tokens) for tokens in doc_tokens_list]
        avg_doc_length = sum(doc_lengths) / max(1, doc_count)

        doc_freqs: Dict[str, int] = {}
        for tokens in doc_tokens_list:
            for t in set(tokens):
                doc_freqs[t] = doc_freqs.get(t, 0) + 1

        unique_query_terms = list(dict.fromkeys(query_tokens))
        results = []
        for idx, record in enumerate(chunk_records):
            tokens = doc_tokens_list[idx]
            doc_len = doc_lengths[idx]
            token_counts: Dict[str, int] = {}
            for t in tokens:
                token_counts[t] = token_counts.get(t, 0) + 1

            score = 0.0
            matched_terms = []
            for q_term in unique_query_terms:
                if q_term in token_counts:
                    matched_terms.append(q_term)
                    tf = token_counts[q_term]
                    df = doc_freqs.get(q_term, 0)
                    idf = math.log((doc_count - df + 0.5) / (df + 0.5) + 1.0)
                    num = tf * (self.k1 + 1.0)
                    den = tf + self.k1 * (
                        1.0 - self.b + self.b * (doc_len / max(1.0, avg_doc_length))
                    )
                    score += idf * (num / den)

            if score > 0:
                results.append((record, score, matched_terms))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
