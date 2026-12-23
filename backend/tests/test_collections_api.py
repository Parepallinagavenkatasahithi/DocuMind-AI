import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_collections_returns_grouped_document_counts(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "colperf@documind.ai",
            "password": "password123",
            "full_name": "Col Perf",
            "organization_name": "Col Perf Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "colperf@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    c_empty = (
        await client.post("/api/collections", json={"name": "Empty"}, headers=headers)
    ).json()
    c_two = (
        await client.post("/api/collections", json={"name": "Two Docs"}, headers=headers)
    ).json()

    d1 = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("d1.txt", io.BytesIO(b"doc one"), "text/plain")},
            headers=headers,
        )
    ).json()["id"]
    d2 = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("d2.txt", io.BytesIO(b"doc two"), "text/plain")},
            headers=headers,
        )
    ).json()["id"]

    await client.post(
        f"/api/collections/{c_two['id']}/documents",
        json={"document_ids": [d1, d2]},
        headers=headers,
    )

    listed = (await client.get("/api/collections", headers=headers)).json()
    counts = {c["id"]: c["document_count"] for c in listed}
    assert counts[c_empty["id"]] == 0
    assert counts[c_two["id"]] == 2
