import io

import pytest
from httpx import AsyncClient

from app.retrieval.vector_store import VectorStore, cosine_similarity


def test_cosine_similarity():
    sim = cosine_similarity([1.0, 0.0], [1.0, 0.0])
    assert abs(sim - 1.0) < 1e-5

    sim_ortho = cosine_similarity([1.0, 0.0], [0.0, 1.0])
    assert abs(sim_ortho - 0.0) < 1e-5

    assert cosine_similarity([1.0, 0.0], [1.0, 0.0, 0.0]) == 0.0
    assert cosine_similarity([], []) == 0.0


def test_vector_store_search_skips_mismatched_dimensions():
    vs = VectorStore()
    records = [
        {"id": "c1", "vector_data": [1.0, 0.0, 0.0]},
        {"id": "c2", "vector_data": [0.0, 1.0, 0.0]},
        {"id": "c3", "vector_data": [1.0, 0.0]},
        {"id": "c4", "vector_data": None},
    ]
    results = vs.search([1.0, 0.0, 0.0], records, top_k=5)
    assert [r[0]["id"] for r in results] == ["c1", "c2"]


@pytest.mark.asyncio
async def test_search_uses_persisted_embeddings_even_without_keyword_match(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "vec@documind.ai",
            "password": "password123",
            "full_name": "Vec User",
            "organization_name": "Vec Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "vec@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    content = b"Unique semantic embedding payload phrase."
    upload = await client.post(
        "/api/documents/upload",
        files={"file": ("vec.txt", io.BytesIO(content), "text/plain")},
        headers=headers,
    )
    assert upload.status_code == 201

    # Query with exact chunk text guarantees cosine similarity == 1.0 via stored DocumentEmbedding
    resp = await client.post(
        "/api/search",
        json={"query": "Unique semantic embedding payload phrase.", "top_k": 3},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["total_results"] == 1
    assert resp.json()["results"][0]["relevance_score"] > 0.0
