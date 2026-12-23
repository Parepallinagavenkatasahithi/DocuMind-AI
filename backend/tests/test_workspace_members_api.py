import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_add_duplicate_and_remove_workspace_member_with_last_owner_guard(
    client: AsyncClient,
):
    await client.post(
        "/api/auth/register",
        json={
            "email": "lead@mem.io",
            "password": "password123",
            "full_name": "Lead Owner",
            "organization_name": "Mem Org",
        },
    )
    await client.post(
        "/api/auth/register",
        json={
            "email": "guest@mem.io",
            "password": "password123",
            "full_name": "Guest User",
            "organization_name": "Guest Org",
        },
    )
    lead_tok = (
        await client.post(
            "/api/auth/login", json={"email": "lead@mem.io", "password": "password123"}
        )
    ).json()["access_token"]
    lead_headers = {"Authorization": f"Bearer {lead_tok}"}

    members_initial = (await client.get("/api/workspaces/members", headers=lead_headers)).json()
    owner_member_id = members_initial[0]["id"]

    # Cannot remove the sole OWNER
    last_owner = await client.delete(
        f"/api/workspaces/members/{owner_member_id}", headers=lead_headers
    )
    assert last_owner.status_code == 400

    # Add guest member
    added = await client.post(
        "/api/workspaces/members",
        json={"email": "guest@mem.io", "role": "EDITOR"},
        headers=lead_headers,
    )
    assert added.status_code == 201
    guest_member_id = added.json()["id"]
    assert added.json()["user"]["email"] == "guest@mem.io"

    # Duplicate rejected with 409
    dup = await client.post(
        "/api/workspaces/members",
        json={"email": "guest@mem.io", "role": "VIEWER"},
        headers=lead_headers,
    )
    assert dup.status_code == 409

    # Remove guest succeeds
    rem = await client.delete(f"/api/workspaces/members/{guest_member_id}", headers=lead_headers)
    assert rem.status_code == 200
