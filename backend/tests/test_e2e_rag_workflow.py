import io
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_full_rag_e2e_workflow(client: AsyncClient):
    # 1. Register User
    reg_resp = await client.post(
        "/api/auth/register",
        json={
            "email": "e2e_user@documind.ai",
            "password": "password123",
            "full_name": "E2E Tester",
            "organization_name": "E2E Corp",
        },
    )
    assert reg_resp.status_code == 201

    # 2. Login User
    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "e2e_user@documind.ai", "password": "password123"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Upload Document
    file_bytes = b"SECTION 1: VACATION\nEmployees get 24 days annual leave."
    files = {"file": ("e2e_handbook.txt", io.BytesIO(file_bytes), "text/plain")}
    data = {"title": "E2E Employee Handbook", "category": "HR"}

    upload_resp = await client.post("/api/documents/upload", headers=headers, files=files, data=data)
    assert upload_resp.status_code == 201
    doc_data = upload_resp.json()
    assert doc_data["status"] == "READY"
    doc_id = doc_data["id"]

    # 4. Hybrid Search
    search_resp = await client.post(
        "/api/search",
        headers=headers,
        json={"query": "vacation annual leave", "top_k": 3},
    )
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert search_data["total_results"] >= 1

    # 5. Ask Grounded AI Assistant
    chat_resp = await client.post(
        "/api/assistant/chat",
        headers=headers,
        json={"query": "How many days of annual leave do employees get?"},
    )
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert chat_data["is_grounded"] is True
    assert len(chat_data["citations"]) >= 1
    assert chat_data["citations"][0]["document_id"] == doc_id

    # 6. Fetch Document Detail (simulating clicking citation)
    doc_detail_resp = await client.get(f"/api/documents/{doc_id}", headers=headers)
    assert doc_detail_resp.status_code == 200
    assert doc_detail_resp.json()["title"] == "E2E Employee Handbook"

    # 7. Logout
    logout_resp = await client.post("/api/auth/logout", headers=headers)
    assert logout_resp.status_code == 200
