import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_upload_rejects_empty_and_spoofed_files(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "uploadval@documind.ai",
            "password": "password123",
            "full_name": "Upload Val",
            "organization_name": "Upload Val Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "uploadval@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Empty TXT file must be rejected
    empty_resp = await client.post(
        "/api/documents/upload",
        files={"file": ("empty.txt", io.BytesIO(b""), "text/plain")},
        headers=headers,
    )
    assert empty_resp.status_code == 400
    assert "empty" in empty_resp.json()["detail"].lower()

    # Plain text masquerading as PDF must be rejected
    spoof_pdf = await client.post(
        "/api/documents/upload",
        files={"file": ("fake.pdf", io.BytesIO(b"not really a pdf"), "application/pdf")},
        headers=headers,
    )
    assert spoof_pdf.status_code == 400
    assert "pdf" in spoof_pdf.json()["detail"].lower()

    # Plain text masquerading as DOCX must be rejected
    spoof_docx = await client.post(
        "/api/documents/upload",
        files={
            "file": (
                "fake.docx",
                io.BytesIO(b"not a zip archive"),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers=headers,
    )
    assert spoof_docx.status_code == 400
    assert "docx" in spoof_docx.json()["detail"].lower()

    # Valid TXT still succeeds
    ok_resp = await client.post(
        "/api/documents/upload",
        files={"file": ("ok.txt", io.BytesIO(b"Valid content."), "text/plain")},
        headers=headers,
    )
    assert ok_resp.status_code == 201
