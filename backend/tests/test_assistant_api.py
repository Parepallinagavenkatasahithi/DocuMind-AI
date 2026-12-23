import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_conversation_detail_batches_citations_and_doc_types(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "asstperf@documind.ai",
            "password": "password123",
            "full_name": "Asst Perf",
            "organization_name": "Asst Perf Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "asstperf@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    doc = (
        await client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "policy.txt",
                    io.BytesIO(b"Employees receive 24 days of annual leave each year."),
                    "text/plain",
                )
            },
            headers=headers,
        )
    ).json()

    chat1 = (
        await client.post(
            "/api/assistant/chat",
            json={"query": "annual leave", "document_ids": [doc["id"]]},
            headers=headers,
        )
    ).json()
    conv_id = chat1["conversation_id"]

    await client.post(
        "/api/assistant/chat",
        json={"conversation_id": conv_id, "query": "how many days", "document_ids": [doc["id"]]},
        headers=headers,
    )

    detail = await client.get(f"/api/assistant/conversations/{conv_id}", headers=headers)
    assert detail.status_code == 200
    messages = detail.json()["messages"]
    assert len(messages) == 4
    asst_msgs = [m for m in messages if m["role"] == "ASSISTANT"]
    assert all(m["citations"][0]["document_type"] == "TXT" for m in asst_msgs if m["citations"])
