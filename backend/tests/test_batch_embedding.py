import io
from unittest.mock import patch

import pytest
from httpx import AsyncClient

from app.retrieval.embeddings.provider import MockEmbeddingProvider


@pytest.mark.asyncio
async def test_upload_document_uses_embed_batch_once(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "batch@documind.ai",
            "password": "password123",
            "full_name": "Batch User",
            "organization_name": "Batch Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "batch@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    provider = MockEmbeddingProvider()
    with patch.object(provider, "embed_batch", wraps=provider.embed_batch) as spy:
        with patch("app.api.routes.documents.get_embedding_provider", return_value=provider):
            r = await client.post(
                "/api/documents/upload",
                files={
                    "file": (
                        "multi.txt",
                        io.BytesIO(b"Paragraph one.\n\nParagraph two.\n\nParagraph three."),
                        "text/plain",
                    )
                },
                headers=headers,
            )
    assert r.status_code == 201
    assert spy.call_count == 1
    assert len(spy.call_args[0][0]) == 3
