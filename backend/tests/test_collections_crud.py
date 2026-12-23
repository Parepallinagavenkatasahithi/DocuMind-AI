import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_collection_update_conflict_and_remove_document(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "colcrud@documind.ai",
            "password": "password123",
            "full_name": "Col Crud",
            "organization_name": "Col Crud Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "colcrud@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    c1 = (await client.post("/api/collections", json={"name": "Alpha"}, headers=headers)).json()
    await client.post("/api/collections", json={"name": "Beta"}, headers=headers)

    updated = await client.patch(
        f"/api/collections/{c1['id']}",
        json={"name": "Alpha Renamed", "color_accent": "#A66A4C"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Alpha Renamed"
    assert updated.json()["color_accent"] == "#A66A4C"

    conflict = await client.patch(
        f"/api/collections/{c1['id']}",
        json={"name": "Beta"},
        headers=headers,
    )
    assert conflict.status_code == 409

    doc = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("item.txt", io.BytesIO(b"hello collection"), "text/plain")},
            headers=headers,
        )
    ).json()
    await client.post(
        f"/api/collections/{c1['id']}/documents",
        json={"document_ids": [doc["id"]]},
        headers=headers,
    )

    rem = await client.delete(f"/api/collections/{c1['id']}/documents/{doc['id']}", headers=headers)
    assert rem.status_code == 200
    # Underlying document remains intact
    assert (await client.get(f"/api/documents/{doc['id']}", headers=headers)).status_code == 200
