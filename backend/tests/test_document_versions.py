import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_document_version_upload_and_download(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "docver@documind.ai",
            "password": "password123",
            "full_name": "Doc Ver",
            "organization_name": "Doc Ver Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "docver@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    v1 = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("policy.txt", io.BytesIO(b"Version one content."), "text/plain")},
            headers=headers,
        )
    ).json()
    doc_id = v1["id"]
    assert v1["current_version_number"] == 1

    v2_resp = await client.post(
        f"/api/documents/{doc_id}/versions",
        files={
            "file": ("policy_v2.txt", io.BytesIO(b"Version two updated content."), "text/plain")
        },
        data={"change_summary": "Updated policy text"},
        headers=headers,
    )
    assert v2_resp.status_code == 201
    v2 = v2_resp.json()
    assert v2["version_number"] == 2
    assert v2["change_summary"] == "Updated policy text"

    dl_v1 = await client.get(f"/api/documents/{doc_id}/versions/1/download", headers=headers)
    assert dl_v1.status_code == 200
    assert dl_v1.content == b"Version one content."

    detail = (await client.get(f"/api/documents/{doc_id}", headers=headers)).json()
    assert detail["current_version_number"] == 2
    assert len(detail["versions"]) == 2
    assert "Version two updated content." in detail["chunks_preview"][0]["content"]
