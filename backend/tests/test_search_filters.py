import io

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_search_applies_category_and_file_type_filters(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "sfilter@documind.ai",
            "password": "password123",
            "full_name": "Search Filter",
            "organization_name": "Search Filter Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "sfilter@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    await client.post(
        "/api/documents/upload",
        files={
            "file": (
                "hr_policy.txt",
                io.BytesIO(b"Employee handbook annual leave vacation salary policy."),
                "text/plain",
            )
        },
        headers=headers,
    )
    await client.post(
        "/api/documents/upload",
        files={
            "file": (
                "eng_spec.txt",
                io.BytesIO(b"Database architecture software api deployment policy."),
                "text/plain",
            )
        },
        headers=headers,
    )

    hr_res = (
        await client.post(
            "/api/search",
            json={"query": "policy", "filters": {"categories": ["HR"], "file_types": ["TXT"]}},
            headers=headers,
        )
    ).json()
    assert hr_res["total_results"] == 1
    assert "hr_policy" in hr_res["results"][0]["document_title"]

    no_pdf = (
        await client.post(
            "/api/search",
            json={"query": "policy", "filters": {"file_types": ["PDF"]}},
            headers=headers,
        )
    ).json()
    assert no_pdf["total_results"] == 0
