import hashlib
from abc import ABC, abstractmethod
from typing import List, Optional

import httpx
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
    """Deterministic 128-dimensional mock embedding provider for tests & keyless local runs."""

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def _hash_vector(self, text: str) -> List[float]:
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


class OpenAIEmbeddingProvider(BaseEmbeddingProvider):
    """HTTPX adapter for OpenAI Embeddings API."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small", timeout: float = 30.0):
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAIEmbeddingProvider.")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def embed_text(self, text: str) -> List[float]:
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        resp = httpx.post(
            "https://api.openai.com/v1/embeddings",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "input": texts},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = sorted(resp.json()["data"], key=lambda item: item["index"])
        return [item["embedding"] for item in data]


class GeminiEmbeddingProvider(BaseEmbeddingProvider):
    """HTTPX adapter for Google Gemini Embeddings API."""

    def __init__(self, api_key: str, model: str = "text-embedding-004", timeout: float = 30.0):
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for GeminiEmbeddingProvider.")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def embed_text(self, text: str) -> List[float]:
        resp = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:embedContent",
            params={"key": self.api_key},
            json={"content": {"parts": [{"text": text}]}},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["embedding"]["values"]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_text(t) for t in texts]


def get_embedding_provider(provider_override: Optional[str] = None) -> BaseEmbeddingProvider:
    """Factory returning the configured embedding provider with safe mock fallback."""
    provider_name = (provider_override or settings.EMBEDDING_PROVIDER or "mock").lower()
    if provider_name == "openai" and settings.OPENAI_API_KEY:
        return OpenAIEmbeddingProvider(api_key=settings.OPENAI_API_KEY)
    if provider_name == "gemini" and settings.GEMINI_API_KEY:
        return GeminiEmbeddingProvider(api_key=settings.GEMINI_API_KEY)
    return MockEmbeddingProvider()
