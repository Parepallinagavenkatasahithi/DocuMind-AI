import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.routes import auth, notifications
from app.core.database import get_db
from app.models.audit import Notification


@pytest.mark.asyncio
async def test_notifications_list_and_mark_read(db_session):
    mini = FastAPI()
    mini.include_router(auth.router, prefix="/api")
    mini.include_router(notifications.router, prefix="/api")

    async def _override():
        yield db_session

    mini.dependency_overrides[get_db] = _override
    async with AsyncClient(transport=ASGITransport(app=mini), base_url="http://test") as c:
        reg = (
            await c.post(
                "/api/auth/register",
                json={
                    "email": "notif@doc.io",
                    "password": "password123",
                    "full_name": "Notif User",
                },
            )
        ).json()
        tok = (
            await c.post(
                "/api/auth/login", json={"email": "notif@doc.io", "password": "password123"}
            )
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {tok}"}

        n1 = Notification(user_id=reg["id"], title="Ready", message="Doc indexed")
        n2 = Notification(user_id=reg["id"], title="Alert", message="Check quota")
        db_session.add_all([n1, n2])
        await db_session.commit()

        listed = (await c.get("/api/notifications", headers=headers)).json()
        assert len(listed) == 2

        await c.post(f"/api/notifications/{n1.id}/read", headers=headers)
        await c.post("/api/notifications/read-all", headers=headers)
        after = (await c.get("/api/notifications", headers=headers)).json()
        assert all(item["is_read"] is True for item in after)
