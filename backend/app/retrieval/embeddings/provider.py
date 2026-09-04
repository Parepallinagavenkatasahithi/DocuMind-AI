import hashlib
import numpy as np
from abc import ABC, abstractmethod
from typing import List
from app.core.config import settings


class BaseEmbeddingProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generates an embedding vector for a single text string."""
        pass

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generates embedding vectors for a batch of text strings."""
        pass


class MockEmbeddingProvider(BaseEmbeddingProvider):
    """Deterministic 128-dimensional mock embedding provider for tests & keyless local runs."""
    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def _hash_vector(self, text: str) -> List[float]:
        # Generate deterministic vector based on SHA256 of text
        hasher = hashlib.sha256(text.encode("utf-8"))
        seed = int(hasher.hexdigest()[:8], 16)
        rng = np.random.RandomState(seed)
        vec = rng.randn(self.dimension)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def embed_text(self, text: str) -> List[float]:
        return self._hash_vector(text)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_vector(t) for t in texts]


def get_embedding_provider() -> BaseEmbeddingProvider:
    """Factory function returning active embedding provider."""
    provider_name = settings.EMBEDDING_PROVIDER.lower()
    # Default to Mock for dev and testing
    return MockEmbeddingProvider()
