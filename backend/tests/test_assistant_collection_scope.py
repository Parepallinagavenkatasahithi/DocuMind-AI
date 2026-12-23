import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_chat_query_scoped_to_collection_id(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "colchat@documind.ai",
            "password": "password123",
            "full_name": "Col Chat",
            "organization_name": "Col Chat Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "colchat@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    col = (await client.post("/api/collections", json={"name": "HR Only"}, headers=headers)).json()
    d_in = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("hr.txt", io.BytesIO(b"Vacation allowance is 24 days."), "text/plain")},
            headers=headers,
        )
    ).json()
    await client.post(
        "/api/documents/upload",
        files={"file": ("other.txt", io.BytesIO(b"Secret launch date is 2030."), "text/plain")},
        headers=headers,
    )
    await client.post(
        f"/api/collections/{col['id']}/documents",
        json={"document_ids": [d_in["id"]]},
        headers=headers,
    )

    resp = await client.post(
        "/api/assistant/chat",
        json={"query": "vacation allowance", "collection_id": col["id"]},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["citations"][0]["document_id"] == d_in["id"]

    # Nonexistent collection returns 404
    miss = await client.post(
        "/api/assistant/chat",
        json={"query": "vacation", "collection_id": "missing-id"},
        headers=headers,
    )
    assert miss.status_code == 404
