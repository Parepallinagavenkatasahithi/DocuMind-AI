import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_search_returns_collection_name_and_history(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "shist@documind.ai",
            "password": "password123",
            "full_name": "Search Hist",
            "organization_name": "Search Hist Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "shist@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    col = (
        await client.post("/api/collections", json={"name": "Legal Vault"}, headers=headers)
    ).json()
    doc = (
        await client.post(
            "/api/documents/upload",
            files={
                "file": ("nda.txt", io.BytesIO(b"Confidentiality clause applies."), "text/plain")
            },
            headers=headers,
        )
    ).json()
    await client.post(
        f"/api/collections/{col['id']}/documents",
        json={"document_ids": [doc["id"]]},
        headers=headers,
    )

    search_resp = (
        await client.post("/api/search", json={"query": "confidentiality"}, headers=headers)
    ).json()
    assert search_resp["results"][0]["collection_name"] == "Legal Vault"

    history = (await client.get("/api/search/history", headers=headers)).json()
    assert len(history) == 1
    assert history[0]["query_text"] == "confidentiality"
