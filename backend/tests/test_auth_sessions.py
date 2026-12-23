import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_refresh_rotation_and_logout_revocation(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "sess@documind.ai",
            "password": "password123",
            "full_name": "Session User",
            "organization_name": "Session Org",
        },
    )
    login = (
        await client.post(
            "/api/auth/login", json={"email": "sess@documind.ai", "password": "password123"}
        )
    ).json()
    old_refresh = login["refresh_token"]

    rotated = await client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert rotated.status_code == 200
    new_refresh = rotated.json()["refresh_token"]

    # Old refresh token must be rejected after rotation
    reused = await client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert reused.status_code == 401

    # Logout revokes active sessions
    await client.post(
        "/api/auth/logout", headers={"Authorization": f"Bearer {rotated.json()['access_token']}"}
    )
    after_logout = await client.post("/api/auth/refresh", json={"refresh_token": new_refresh})
    assert after_logout.status_code == 401
