import io
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_tenant_workspace_isolation(client: AsyncClient):
    # 1. Register User A in Org A
    user_a = await client.post(
        "/api/auth/register",
        json={"email": "usera@org-a.com", "password": "password123", "full_name": "User A", "organization_name": "Org A"},
    )
    token_a = (await client.post("/api/auth/login", json={"email": "usera@org-a.com", "password": "password123"})).json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # User A uploads Document A
    files = {"file": ("secret_a.txt", io.BytesIO(b"Org A Secret Financial Data"), "text/plain")}
    doc_a = (await client.post("/api/documents/upload", headers=headers_a, files=files, data={"title": "Doc A"})).json()

    # 2. Register User B in Org B
    user_b = await client.post(
        "/api/auth/register",
        json={"email": "userb@org-b.com", "password": "password123", "full_name": "User B", "organization_name": "Org B"},
    )
    token_b = (await client.post("/api/auth/login", json={"email": "userb@org-b.com", "password": "password123"})).json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 3. User B attempts to access User A's document
    forbidden_resp = await client.get(f"/api/documents/{doc_a['id']}", headers=headers_b)
    assert forbidden_resp.status_code == 404  # Isolated, doc not found in User B's workspace

    # 4. User B attempts search for User A's secret
    search_resp = await client.post("/api/search", headers=headers_b, json={"query": "Org A Secret Financial Data"})
    assert search_resp.json()["total_results"] == 0  # Tenant isolation verified
