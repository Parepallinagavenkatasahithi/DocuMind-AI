import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
    # 1. Register User
    reg_resp = await client.post(
        "/api/auth/register",
        json={
            "email": "testuser@documind.ai",
            "password": "password123",
            "full_name": "Test User",
            "organization_name": "Test Corp",
        },
    )
    assert reg_resp.status_code == 201
    user_data = reg_resp.json()
    assert user_data["email"] == "testuser@documind.ai"

    # 2. Login User
    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "testuser@documind.ai", "password": "password123"},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    assert "access_token" in token_data

    # 3. Get Me profile
    me_resp = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Test User"
