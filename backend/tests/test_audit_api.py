import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_audit_logs_filtering_and_pagination(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "auditfilter@documind.ai",
            "password": "password123",
            "full_name": "Audit Filter",
            "organization_name": "Audit Filter Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "auditfilter@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Generate two collection audit entries
    await client.post("/api/collections", json={"name": "C1"}, headers=headers)
    await client.post("/api/collections", json={"name": "C2"}, headers=headers)

    filtered = (
        await client.get(
            "/api/audit/logs?action=COLLECTION_CREATE&resource_type=collection",
            headers=headers,
        )
    ).json()
    assert len(filtered) == 2
    assert all(entry["action"] == "COLLECTION_CREATE" for entry in filtered)

    paged = (
        await client.get(
            "/api/audit/logs?action=COLLECTION_CREATE&limit=1&offset=1",
            headers=headers,
        )
    ).json()
    assert len(paged) == 1

    empty = (await client.get("/api/audit/logs?offset=999", headers=headers)).json()
    assert empty == []
