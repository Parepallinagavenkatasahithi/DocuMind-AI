import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.routes import auth, reports, workspaces
from app.core.database import get_db


@pytest.mark.asyncio
async def test_reports_generate_list_and_delete(db_session):
    mini = FastAPI()
    mini.include_router(auth.router, prefix="/api")
    mini.include_router(workspaces.router, prefix="/api")
    mini.include_router(reports.router, prefix="/api")

    async def _override():
        yield db_session

    mini.dependency_overrides[get_db] = _override
    async with AsyncClient(transport=ASGITransport(app=mini), base_url="http://test") as c:
        await c.post(
            "/api/auth/register",
            json={"email": "rep@doc.io", "password": "password123", "full_name": "Rep User"},
        )
        tok = (
            await c.post("/api/auth/login", json={"email": "rep@doc.io", "password": "password123"})
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {tok}"}

        gen = await c.post(
            "/api/reports/generate",
            json={"title": "Q4 Audit", "report_type": "COMPLIANCE"},
            headers=headers,
        )
        assert gen.status_code == 201
        rep_id = gen.json()["id"]

        listed = (await c.get("/api/reports", headers=headers)).json()
        assert len(listed) == 1 and listed[0]["id"] == rep_id

        assert (await c.delete(f"/api/reports/{rep_id}", headers=headers)).status_code == 200
