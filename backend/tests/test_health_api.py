import pytest
from httpx import AsyncClient

from app.core.database import get_db
from app.main import app


@pytest.mark.asyncio
async def test_health_and_live_endpoints(client: AsyncClient):
    health_resp = await client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json()["status"] == "ok"

    live_resp = await client.get("/api/health/live")
    assert live_resp.status_code == 200
    assert live_resp.json() == {"status": "live"}


@pytest.mark.asyncio
async def test_ready_endpoint_healthy(client: AsyncClient):
    resp = await client.get("/api/health/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready", "database": "connected"}


@pytest.mark.asyncio
async def test_ready_endpoint_returns_503_on_db_failure(client: AsyncClient):
    class BrokenSession:
        async def execute(self, *_args, **_kwargs):
            raise RuntimeError("sensitive internal connection string")

    async def _broken_db():
        yield BrokenSession()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = _broken_db
    try:
        resp = await client.get("/api/health/ready")
    finally:
        if previous_override is not None:
            app.dependency_overrides[get_db] = previous_override
        else:
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 503
    assert resp.json() == {"detail": "Database unavailable."}
    assert "sensitive" not in resp.text
