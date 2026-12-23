import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_conversation_message_count_rename_and_delete(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "convmgmt@documind.ai",
            "password": "password123",
            "full_name": "Conv Mgmt",
            "organization_name": "Conv Mgmt Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "convmgmt@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    msg = (
        await client.post(
            "/api/assistant/chat", json={"query": "Initial question"}, headers=headers
        )
    ).json()
    conv_id = msg["conversation_id"]

    listed = (await client.get("/api/assistant/conversations", headers=headers)).json()
    assert listed[0]["message_count"] == 2

    renamed = await client.patch(
        f"/api/assistant/conversations/{conv_id}",
        json={"title": "Renamed Thread"},
        headers=headers,
    )
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "Renamed Thread"

    deleted = await client.delete(f"/api/assistant/conversations/{conv_id}", headers=headers)
    assert deleted.status_code == 200
    assert (
        await client.get(f"/api/assistant/conversations/{conv_id}", headers=headers)
    ).status_code == 404
