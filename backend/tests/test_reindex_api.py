import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_reindex_document_rebuilds_chunks_and_recovers_status(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "reindex@documind.ai",
            "password": "password123",
            "full_name": "Reindex User",
            "organization_name": "Reindex Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "reindex@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    doc = (
        await client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "doc.txt",
                    io.BytesIO(b"First paragraph.\n\nSecond paragraph."),
                    "text/plain",
                )
            },
            headers=headers,
        )
    ).json()
    doc_id = doc["id"]

    resp = await client.post(f"/api/documents/{doc_id}/reindex", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "READY"
    assert resp.json()["chunk_count"] == 2
