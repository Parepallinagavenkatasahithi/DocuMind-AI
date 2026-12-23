import io

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.models.organization import WorkspaceMember, WorkspaceRole
from app.models.user import User


def test_workspace_roles():
    roles = [r.value for r in WorkspaceRole]
    assert "OWNER" in roles
    assert "ADMIN" in roles
    assert "EDITOR" in roles
    assert "VIEWER" in roles


async def _register_and_login(
    client: AsyncClient, email: str, org_name: str
) -> tuple[str, str, str]:
    reg = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": email.split("@")[0],
            "organization_name": org_name,
        },
    )
    assert reg.status_code == 201
    user_id = reg.json()["id"]
    login = await client.post("/api/auth/login", json={"email": email, "password": "password123"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    ws_resp = await client.get("/api/workspaces", headers={"Authorization": f"Bearer {token}"})
    ws_id = ws_resp.json()[0]["id"]
    return user_id, token, ws_id


@pytest.mark.asyncio
async def test_viewer_cannot_escalate_role_or_mutate_resources(client: AsyncClient, db_session):
    _, owner_token, ws_id = await _register_and_login(client, "owner@rbac.io", "RBAC Org")
    owner_headers = {"Authorization": f"Bearer {owner_token}", "X-Workspace-Id": ws_id}

    viewer_id, viewer_token, _ = await _register_and_login(client, "viewer@rbac.io", "Viewer Org")
    db_session.add(
        WorkspaceMember(workspace_id=ws_id, user_id=viewer_id, role=WorkspaceRole.VIEWER)
    )
    await db_session.commit()

    viewer_headers = {"Authorization": f"Bearer {viewer_token}", "X-Workspace-Id": ws_id}

    member_res = await db_session.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == ws_id,
            WorkspaceMember.user_id == viewer_id,
        )
    )
    viewer_member = member_res.scalar_one()

    # Viewer cannot promote themselves to OWNER
    role_resp = await client.put(
        f"/api/workspaces/members/{viewer_member.id}/role",
        json={"role": "OWNER"},
        headers=viewer_headers,
    )
    assert role_resp.status_code == 403

    # Viewer cannot read audit logs
    audit_resp = await client.get("/api/audit/logs", headers=viewer_headers)
    assert audit_resp.status_code == 403

    # Viewer cannot upload documents or create collections
    files = {"file": ("note.txt", io.BytesIO(b"hello"), "text/plain")}
    upload_resp = await client.post("/api/documents/upload", files=files, headers=viewer_headers)
    assert upload_resp.status_code == 403

    col_resp = await client.post(
        "/api/collections", json={"name": "Blocked"}, headers=viewer_headers
    )
    assert col_resp.status_code == 403

    # Owner can read audit logs and promote viewer to ADMIN
    assert (await client.get("/api/audit/logs", headers=owner_headers)).status_code == 200
    promote_resp = await client.put(
        f"/api/workspaces/members/{viewer_member.id}/role",
        json={"role": "ADMIN"},
        headers=owner_headers,
    )
    assert promote_resp.status_code == 200
    assert promote_resp.json()["role"] == "ADMIN"

    # Admin still cannot promote themselves to OWNER
    admin_self = await client.put(
        f"/api/workspaces/members/{viewer_member.id}/role",
        json={"role": "OWNER"},
        headers=viewer_headers,
    )
    assert admin_self.status_code == 403


@pytest.mark.asyncio
async def test_collection_rejects_cross_tenant_document_and_deduplicates(client: AsyncClient):
    _, token_a, ws_a = await _register_and_login(client, "col_a@tenant.io", "Tenant A")
    _, token_b, ws_b = await _register_and_login(client, "col_b@tenant.io", "Tenant B")
    headers_a = {"Authorization": f"Bearer {token_a}", "X-Workspace-Id": ws_a}
    headers_b = {"Authorization": f"Bearer {token_b}", "X-Workspace-Id": ws_b}

    doc_b_resp = await client.post(
        "/api/documents/upload",
        files={"file": ("secret.txt", io.BytesIO(b"secret tenant B"), "text/plain")},
        headers=headers_b,
    )
    assert doc_b_resp.status_code == 201
    doc_b_id = doc_b_resp.json()["id"]

    col_a_resp = await client.post("/api/collections", json={"name": "Col A"}, headers=headers_a)
    assert col_a_resp.status_code == 201
    col_a_id = col_a_resp.json()["id"]

    cross_add = await client.post(
        f"/api/collections/{col_a_id}/documents",
        json={"document_ids": [doc_b_id]},
        headers=headers_a,
    )
    assert cross_add.status_code == 404

    doc_a_resp = await client.post(
        "/api/documents/upload",
        files={"file": ("own.txt", io.BytesIO(b"tenant A doc"), "text/plain")},
        headers=headers_a,
    )
    doc_a_id = doc_a_resp.json()["id"]

    first = await client.post(
        f"/api/collections/{col_a_id}/documents",
        json={"document_ids": [doc_a_id, doc_a_id]},
        headers=headers_a,
    )
    assert first.status_code == 200
    assert "added 1" in first.json()["message"]

    second = await client.post(
        f"/api/collections/{col_a_id}/documents",
        json={"document_ids": [doc_a_id]},
        headers=headers_a,
    )
    assert second.status_code == 200
    assert "added 0" in second.json()["message"]


@pytest.mark.asyncio
async def test_conversation_is_scoped_to_owner_user(client: AsyncClient, db_session):
    _, token_a, ws_a = await _register_and_login(client, "chat_a@tenant.io", "Chat Org")
    user_b_id, token_b, _ = await _register_and_login(client, "chat_b@tenant.io", "Chat B Org")

    db_session.add(WorkspaceMember(workspace_id=ws_a, user_id=user_b_id, role=WorkspaceRole.EDITOR))
    await db_session.commit()

    headers_a = {"Authorization": f"Bearer {token_a}", "X-Workspace-Id": ws_a}
    headers_b = {"Authorization": f"Bearer {token_b}", "X-Workspace-Id": ws_a}

    chat_resp = await client.post(
        "/api/assistant/chat",
        json={"query": "Private question"},
        headers=headers_a,
    )
    assert chat_resp.status_code == 200
    conv_id = chat_resp.json()["conversation_id"]

    # Another user in the same workspace cannot read or append to user A's conversation
    assert (
        await client.get(f"/api/assistant/conversations/{conv_id}", headers=headers_b)
    ).status_code == 404
    assert (
        await client.post(
            "/api/assistant/chat",
            json={"conversation_id": conv_id, "query": "Injected follow-up"},
            headers=headers_b,
        )
    ).status_code == 404

    # Ensure User import is verified clean
    assert (await db_session.execute(select(User.id).where(User.id == user_b_id))).scalar_one()
