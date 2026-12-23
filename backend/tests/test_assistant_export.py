import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_export_conversation_markdown_and_json(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "export@documind.ai",
            "password": "password123",
            "full_name": "Export User",
            "organization_name": "Export Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "export@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    await client.post(
        "/api/documents/upload",
        files={"file": ("src.txt", io.BytesIO(b"Retention policy is 7 years."), "text/plain")},
        headers=headers,
    )
    msg = (
        await client.post(
            "/api/assistant/chat", json={"query": "retention policy"}, headers=headers
        )
    ).json()
    conv_id = msg["conversation_id"]

    md_resp = await client.get(
        f"/api/assistant/conversations/{conv_id}/export?format=md", headers=headers
    )
    assert md_resp.status_code == 200
    assert "## USER" in md_resp.text and "Sources:" in md_resp.text

    json_resp = await client.get(
        f"/api/assistant/conversations/{conv_id}/export?format=json", headers=headers
    )
    assert json_resp.status_code == 200
    assert len(json_resp.json()["messages"]) == 2
