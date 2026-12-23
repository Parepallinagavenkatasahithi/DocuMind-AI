import hashlib
import re
from abc import ABC, abstractmethod
from typing import List

import numpy as np

from app.core.config import settings


class BaseEmbeddingProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generates an embedding vector for a single text string."""

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generates embedding vectors for a batch of text strings."""


class MockEmbeddingProvider(BaseEmbeddingProvider):
    """Deterministic feature-hashed embedding provider preserving lexical similarity."""

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def _add_feature(self, vec: np.ndarray, feature: str, weight: float) -> None:
        digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        h = int.from_bytes(digest, "little")
        idx = h % self.dimension
        sign = 1.0 if ((h >> 8) & 1) == 0 else -1.0
        vec[idx] += sign * weight

    def _embed(self, text: str) -> List[float]:
        vec = np.zeros(self.dimension, dtype=np.float32)
        lowered = (text or "").lower()
        tokens = re.findall(r"\b[a-z0-9]+\b", lowered)
        for token in tokens:
            self._add_feature(vec, f"w:{token}", 2.0)
            if len(token) >= 4:
                for i in range(len(token) - 2):
                    self._add_feature(vec, f"c:{token[i : i + 3]}", 0.5)
        norm = float(np.linalg.norm(vec))
        if norm > 0.0:
            vec = vec / norm
        return vec.tolist()

    def embed_text(self, text: str) -> List[float]:
        return self._embed(text)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(t) for t in texts]


def get_embedding_provider() -> BaseEmbeddingProvider:
    """Factory function returning active embedding provider."""
    _ = settings.EMBEDDING_PROVIDER.lower()
    return MockEmbeddingProvider()
