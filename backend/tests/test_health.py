"""Tests for /api/v1/health endpoint."""

import pytest


class TestHealthEndpoint:
    """Verify the health check returns correct structure."""

    @pytest.mark.asyncio
    async def test_health_returns_200(self, client: AsyncClient) -> None:
        """GET /api/v1/health should return 200 OK."""
        resp = await client.get("/api/v1/health")
        assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_health_response_structure(self, client: AsyncClient) -> None:
        """Health response must contain required fields."""
        resp = await client.get("/api/v1/health")
        data = resp.json()

        assert "status" in data
        assert data["status"] == "ok"
        assert "service" in data
        assert data["service"] == "SpecialTech AI ERP API"
        assert "version" in data
        assert "database" in data

    @pytest.mark.asyncio
    async def test_health_database_status(self, client: AsyncClient) -> None:
        """Health check should report database connection status."""
        resp = await client.get("/api/v1/health")
        data = resp.json()

        # Database may be "ok" or "error" depending on connection
        assert "database" in data
        assert isinstance(data["database"], dict)
        assert "connected" in data["database"] or "status" in data["database"]
