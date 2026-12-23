import pytest
import io
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_document_category_update_and_archive(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "docmeta@documind.ai",
            "password": "password123",
            "full_name": "Doc Meta",
            "organization_name": "Doc Meta Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "docmeta@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    doc = (
        await client.post(
            "/api/documents/upload",
            files={"file": ("memo.txt", io.BytesIO(b"General memo text."), "text/plain")},
            headers=headers,
        )
    ).json()
    doc_id = doc["id"]

    cat_resp = await client.patch(
        f"/api/documents/{doc_id}/category",
        json={"category": "LEGAL"},
        headers=headers,
    )
    assert cat_resp.status_code == 200
    assert cat_resp.json()["category"] == "LEGAL"

    arch_resp = await client.post(f"/api/documents/{doc_id}/archive", headers=headers)
    assert arch_resp.status_code == 200
    assert arch_resp.json()["is_archived"] is True

    default_list = (await client.get("/api/documents", headers=headers)).json()
    assert all(d["id"] != doc_id for d in default_list)

    all_list = (await client.get("/api/documents?include_archived=true", headers=headers)).json()
    assert any(d["id"] == doc_id for d in all_list)

    unarch_resp = await client.post(
        f"/api/documents/{doc_id}/archive?archived=false", headers=headers
    )
    assert unarch_resp.status_code == 200
    assert unarch_resp.json()["is_archived"] is False
