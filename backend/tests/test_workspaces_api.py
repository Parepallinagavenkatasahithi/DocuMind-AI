import pytest
from httpx import AsyncClient

from app.models.organization import WorkspaceMember, WorkspaceRole


@pytest.mark.asyncio
async def test_list_workspace_members_eagerly_loads_users_and_isolates_workspace(
    client: AsyncClient, db_session
):
    u1_reg = await client.post(
        "/api/auth/register",
        json={
            "email": "m1@ws.io",
            "password": "password123",
            "full_name": "Member One",
            "organization_name": "WS Perf Org",
        },
    )
    u2_reg = await client.post(
        "/api/auth/register",
        json={
            "email": "m2@ws.io",
            "password": "password123",
            "full_name": "Member Two",
            "organization_name": "Other WS Org",
        },
    )
    assert u1_reg.status_code == 201
    assert u2_reg.status_code == 201

    token_1 = (
        await client.post("/api/auth/login", json={"email": "m1@ws.io", "password": "password123"})
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token_1}"}
    ws_id = (await client.get("/api/workspaces", headers=headers)).json()[0]["id"]

    db_session.add(
        WorkspaceMember(workspace_id=ws_id, user_id=u2_reg.json()["id"], role=WorkspaceRole.EDITOR)
    )
    await db_session.commit()

    resp = await client.get(
        "/api/workspaces/members",
        headers={**headers, "X-Workspace-Id": ws_id},
    )
    assert resp.status_code == 200
    members = resp.json()
    assert len(members) == 2
    emails = {m["user"]["email"] for m in members}
    assert emails == {"m1@ws.io", "m2@ws.io"}
