import pytest
from httpx import AsyncClient

from app.core.config import settings


@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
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

    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "testuser@documind.ai", "password": "password123"},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
    assert token_data["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    me_resp = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Test User"


@pytest.mark.asyncio
async def test_refresh_token_flow_and_rejects_access_token(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "email": "refresh@documind.ai",
            "password": "password123",
            "full_name": "Refresh User",
            "organization_name": "Duplicate Corp",
        },
    )
    login_data = (
        await client.post(
            "/api/auth/login",
            json={"email": "refresh@documind.ai", "password": "password123"},
        )
    ).json()

    # Valid refresh token issues new token pair
    refresh_resp = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": login_data["refresh_token"]},
    )
    assert refresh_resp.status_code == 200
    new_tokens = refresh_resp.json()
    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"]

    # Access token must be rejected by /auth/refresh
    bad_resp = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": login_data["access_token"]},
    )
    assert bad_resp.status_code == 401


@pytest.mark.asyncio
async def test_duplicate_organization_name_generates_unique_slug(client: AsyncClient):
    r1 = await client.post(
        "/api/auth/register",
        json={
            "email": "slug1@documind.ai",
            "password": "password123",
            "full_name": "Slug One",
            "organization_name": "Acme & Co.",
        },
    )
    r2 = await client.post(
        "/api/auth/register",
        json={
            "email": "slug2@documind.ai",
            "password": "password123",
            "full_name": "Slug Two",
            "organization_name": "Acme & Co.",
        },
    )
    assert r1.status_code == 201
    assert r2.status_code == 201
