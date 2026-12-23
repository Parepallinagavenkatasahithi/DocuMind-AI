import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_search_honors_search_type_modes_and_rejects_invalid(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "smode@documind.ai",
            "password": "password123",
            "full_name": "Search Mode",
            "organization_name": "Search Mode Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "smode@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    await client.post(
        "/api/documents/upload",
        files={
            "file": ("sla.txt", io.BytesIO(b"Monthly uptime guarantee is 99.9%."), "text/plain")
        },
        headers=headers,
    )

    for mode in ("HYBRID", "KEYWORD", "VECTOR"):
        r = await client.post(
            "/api/search",
            json={"query": "uptime guarantee", "search_type": mode},
            headers=headers,
        )
        assert r.status_code == 200
        assert r.json()["total_results"] == 1

    bad = await client.post(
        "/api/search",
        json={"query": "uptime", "search_type": "INVALID"},
        headers=headers,
    )
    assert bad.status_code == 400
