from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import settings
from app.rag.prompt_builder import SYSTEM_PROMPT, build_grounded_prompt


class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        """Generates a grounded answer with inline citations [1], [2]."""


class MockLLMProvider(BaseLLMProvider):
    """Deterministic extractive grounded synthesizer requiring no external API key."""

    def generate(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        if not chunks:
            return (
                "I couldn't find enough information in the available documents to answer this "
                "confidently."
            )
        citations = " ".join(f"[{idx}]" for idx in range(1, min(3, len(chunks)) + 1))
        top_snippet = chunks[0].get("content", "")[:250].strip()
        title = chunks[0].get("document_title", "Document")
        return f"Based on your documents {citations}: {top_snippet} For further details, refer to '{title}'."


class OpenAILLMProvider(BaseLLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", timeout: float = 30.0):
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAILLMProvider.")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def generate(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        prompt = build_grounded_prompt(query, chunks)
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.1,
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()


class GeminiLLMProvider(BaseLLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash", timeout: float = 30.0):
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for GeminiLLMProvider.")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def generate(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        prompt = f"{SYSTEM_PROMPT}\n\n{build_grounded_prompt(query, chunks)}"
        resp = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
            params={"key": self.api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


def get_llm_provider(provider_override: Optional[str] = None) -> BaseLLMProvider:
    name = (provider_override or settings.LLM_PROVIDER or "mock").lower()
    if name == "openai" and settings.OPENAI_API_KEY:
        return OpenAILLMProvider(api_key=settings.OPENAI_API_KEY)
    if name == "gemini" and settings.GEMINI_API_KEY:
        return GeminiLLMProvider(api_key=settings.GEMINI_API_KEY)
    return MockLLMProvider()
