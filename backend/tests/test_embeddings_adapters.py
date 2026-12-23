from unittest.mock import MagicMock, patch

import pytest

from app.retrieval.embeddings.provider import (
    GeminiEmbeddingProvider,
    MockEmbeddingProvider,
    OpenAIEmbeddingProvider,
    get_embedding_provider,
)


def test_embedding_factory_defaults_to_mock():
    assert isinstance(get_embedding_provider("mock"), MockEmbeddingProvider)


def test_openai_embedding_adapter_validates_key_and_parses_batch():
    with pytest.raises(ValueError):
        OpenAIEmbeddingProvider(api_key="")

    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "data": [
            {"index": 1, "embedding": [0.2, 0.3]},
            {"index": 0, "embedding": [0.1, 0.9]},
        ]
    }
    mock_resp.raise_for_status.return_value = None
    with patch("app.retrieval.embeddings.provider.httpx.post", return_value=mock_resp):
        out = OpenAIEmbeddingProvider(api_key="test-key").embed_batch(["a", "b"])
    assert out == [[0.1, 0.9], [0.2, 0.3]]


def test_gemini_embedding_adapter_validates_key_and_parses_response():
    with pytest.raises(ValueError):
        GeminiEmbeddingProvider(api_key="")

    mock_resp = MagicMock()
    mock_resp.json.return_value = {"embedding": {"values": [0.4, 0.6]}}
    mock_resp.raise_for_status.return_value = None
    with patch("app.retrieval.embeddings.provider.httpx.post", return_value=mock_resp):
        out = GeminiEmbeddingProvider(api_key="test-key").embed_text("hello")
    assert out == [0.4, 0.6]
