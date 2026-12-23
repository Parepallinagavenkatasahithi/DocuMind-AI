import io

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.routes import auth, document_permissions, documents
from app.core.database import get_db


@pytest.mark.asyncio
async def test_document_permission_grant_list_and_revoke(db_session):
    mini = FastAPI()
    mini.include_router(auth.router, prefix="/api")
    mini.include_router(documents.router, prefix="/api")
    mini.include_router(document_permissions.router, prefix="/api")

    async def _override():
        yield db_session

    mini.dependency_overrides[get_db] = _override
    async with AsyncClient(transport=ASGITransport(app=mini), base_url="http://test") as c:
        reg = (
            await c.post(
                "/api/auth/register",
                json={"email": "perm@doc.io", "password": "password123", "full_name": "Perm Owner"},
            )
        ).json()
        tok = (
            await c.post(
                "/api/auth/login", json={"email": "perm@doc.io", "password": "password123"}
            )
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {tok}"}

        doc = (
            await c.post(
                "/api/documents/upload",
                files={"file": ("p.txt", io.BytesIO(b"secret doc"), "text/plain")},
                headers=headers,
            )
        ).json()

        grant = await c.post(
            f"/api/document-permissions/{doc['id']}",
            json={"user_id": reg["id"], "role_granted": "EDITOR"},
            headers=headers,
        )
        assert grant.status_code == 201
        listed = (await c.get(f"/api/document-permissions/{doc['id']}", headers=headers)).json()
        assert len(listed) == 1 and listed[0]["role_granted"] == "EDITOR"

        rev = await c.delete(f"/api/document-permissions/{doc['id']}/{reg['id']}", headers=headers)
        assert rev.status_code == 200
