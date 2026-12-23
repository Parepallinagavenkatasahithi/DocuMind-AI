from unittest.mock import MagicMock, patch

import pytest

from app.rag.llm_provider import (
    GeminiLLMProvider,
    MockLLMProvider,
    OpenAILLMProvider,
    get_llm_provider,
)


def test_mock_llm_provider_grounded_output_and_fallback():
    provider = MockLLMProvider()
    assert "couldn't find enough information" in provider.generate("q", [])
    out = provider.generate(
        "leave",
        [{"document_title": "Handbook.pdf", "content": "24 days annual leave."}],
    )
    assert "[1]" in out
    assert "24 days annual leave." in out
    assert isinstance(get_llm_provider("mock"), MockLLMProvider)


def test_openai_and_gemini_llm_adapters():
    with pytest.raises(ValueError):
        OpenAILLMProvider("")
    with pytest.raises(ValueError):
        GeminiLLMProvider("")

    oa_resp = MagicMock()
    oa_resp.json.return_value = {"choices": [{"message": {"content": "Answer [1]."}}]}
    oa_resp.raise_for_status.return_value = None
    with patch("app.rag.llm_provider.httpx.post", return_value=oa_resp):
        assert OpenAILLMProvider("k").generate("q", [{"content": "c"}]) == "Answer [1]."

    gm_resp = MagicMock()
    gm_resp.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "Gemini answer [1]."}]}}]
    }
    gm_resp.raise_for_status.return_value = None
    with patch("app.rag.llm_provider.httpx.post", return_value=gm_resp):
        assert GeminiLLMProvider("k").generate("q", [{"content": "c"}]) == "Gemini answer [1]."
