"""Tests for /api/v1/auth endpoints."""

import pytest


class TestAuthLogin:
    """Tests for POST /api/v1/auth/login."""

    @pytest.mark.asyncio
    async def test_login_missing_fields(self, client: AsyncClient) -> None:
        """Login without username/password should return 422."""
        resp = await client.post("/api/v1/auth/login", json={})
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client: AsyncClient) -> None:
        """Login with wrong password should return 401."""
        resp = await client.post(
            "/api/v1/auth/login",
            json={"username": "admin@specialtech.ru", "password": "wrong_password"},
        )
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient) -> None:
        """Login with non-existent user should return 401."""
        resp = await client.post(
            "/api/v1/auth/login",
            json={"username": "nonexistent@test.com", "password": "any"},
        )
        assert resp.status_code == 401


class TestAuthMe:
    """Tests for GET /api/v1/auth/me."""

    @pytest.mark.asyncio
    async def test_me_without_token(self, client: AsyncClient) -> None:
        """GET /api/v1/auth/me without auth token should return 401."""
        resp = await client.get("/api/v1/auth/me")
        assert resp.status_code == 401


class TestAuthBootstrap:
    """Tests for bootstrap endpoints."""

    @pytest.mark.asyncio
    async def test_bootstrap_status(self, client: AsyncClient) -> None:
        """GET /api/v1/auth/bootstrap-status should return 200."""
        resp = await client.get("/api/v1/auth/bootstrap-status")
        assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_bootstrap_status_response(self, client: AsyncClient) -> None:
        """Bootstrap status response should contain bootstrap_enabled and users_count."""
        resp = await client.get("/api/v1/auth/bootstrap-status")
        data = resp.json()

        assert "bootstrap_enabled" in data
        assert "users_count" in data
        assert isinstance(data["bootstrap_enabled"], bool)
        assert isinstance(data["users_count"], int)
