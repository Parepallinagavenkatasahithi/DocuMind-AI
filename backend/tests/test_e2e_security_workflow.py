import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_e2e_multi_tenant_workflow_and_rbac(client: AsyncClient):
    # Org A registers, uploads, searches, asks assistant, summarizes, classifies, and reads audit logs
    await client.post(
        "/api/auth/register",
        json={
            "email": "e2ea@doc.io",
            "password": "password123",
            "full_name": "E2E A",
            "organization_name": "E2E Org A",
        },
    )
    tok_a = (
        await client.post(
            "/api/auth/login", json={"email": "e2ea@doc.io", "password": "password123"}
        )
    ).json()["access_token"]
    ha = {"Authorization": f"Bearer {tok_a}"}

    doc_a = (
        await client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "policy.txt",
                    io.BytesIO(b"Employee handbook: 24 days annual leave."),
                    "text/plain",
                )
            },
            headers=ha,
        )
    ).json()
    assert doc_a["status"] == "READY"

    assert (await client.post("/api/search", json={"query": "annual leave"}, headers=ha)).json()[
        "total_results"
    ] == 1
    assert (
        await client.post("/api/assistant/chat", json={"query": "how much leave"}, headers=ha)
    ).status_code == 200
    assert (
        await client.post(
            "/api/intelligence/summarize", json={"document_id": doc_a["id"]}, headers=ha
        )
    ).status_code == 200
    assert (await client.get("/api/audit/logs", headers=ha)).status_code == 200

    # Org B cannot read, search, or delete Org A's document
    await client.post(
        "/api/auth/register",
        json={
            "email": "e2eb@doc.io",
            "password": "password123",
            "full_name": "E2E B",
            "organization_name": "E2E Org B",
        },
    )
    tok_b = (
        await client.post(
            "/api/auth/login", json={"email": "e2eb@doc.io", "password": "password123"}
        )
    ).json()["access_token"]
    hb = {"Authorization": f"Bearer {tok_b}"}

    assert (await client.get(f"/api/documents/{doc_a['id']}", headers=hb)).status_code == 404
    assert (await client.delete(f"/api/documents/{doc_a['id']}", headers=hb)).status_code == 404
    assert (await client.post("/api/search", json={"query": "annual leave"}, headers=hb)).json()[
        "total_results"
    ] == 0
