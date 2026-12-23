import pytest
import io
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_documents_pagination_and_chunks_endpoint(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "docpage@documind.ai",
            "password": "password123",
            "full_name": "Doc Page",
            "organization_name": "Doc Page Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "docpage@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    doc_ids = []
    for i in range(3):
        body = "\n\n".join([f"Paragraph {j} of doc {i}." for j in range(1, 28)])
        r = await client.post(
            "/api/documents/upload",
            files={"file": (f"doc{i}.txt", io.BytesIO(body.encode()), "text/plain")},
            headers=headers,
        )
        assert r.status_code == 201
        doc_ids.append(r.json()["id"])

    page1 = (await client.get("/api/documents?limit=2&offset=0", headers=headers)).json()
    page2 = (await client.get("/api/documents?limit=2&offset=2", headers=headers)).json()
    assert len(page1) == 2
    assert len(page2) == 1

    # Chunks endpoint supports page filter and offset past 20
    chunks_p2 = (
        await client.get(f"/api/documents/{doc_ids[0]}/chunks?page=2&limit=50", headers=headers)
    ).json()
    assert len(chunks_p2) > 0
    assert all(c["page_number"] == 2 for c in chunks_p2)

    chunks_tail = (
        await client.get(f"/api/documents/{doc_ids[0]}/chunks?offset=20&limit=20", headers=headers)
    ).json()
    assert len(chunks_tail) >= 5
