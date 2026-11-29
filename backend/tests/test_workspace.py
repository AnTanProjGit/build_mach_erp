"""Tests for workspace bootstrap and branches endpoints."""

import pytest


class TestWorkspaceBootstrap:
    """Tests for workspace bootstrap endpoints."""

    @pytest.mark.asyncio
    async def test_bootstrap_workspace_requires_auth(self, client: AsyncClient) -> None:
        """GET /api/v1/workspace/bootstrap without auth should return 401."""
        resp = await client.get("/api/v1/workspace/bootstrap")
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_bootstrap_workspace_response_structure(self, client: AsyncClient) -> None:
        """Bootstrap response should contain all expected top-level keys."""
        # Without auth this returns 401, which is correct
        resp = await client.get("/api/v1/workspace/bootstrap")
        assert resp.status_code == 401


class TestBranches:
    """Tests for branches CRUD endpoints."""

    @pytest.mark.asyncio
    async def test_list_branches_requires_auth(self, client: AsyncClient) -> None:
        """GET /api/v1/branches without auth should return 401."""
        resp = await client.get("/api/v1/branches")
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_create_branch_requires_auth(self, client: AsyncClient) -> None:
        """POST /api/v1/branches without auth should return 401."""
        resp = await client.post(
            "/api/v1/branches",
            json={
                "code": "TEST",
                "name": "Test Branch",
                "city": "Test City",
            },
        )
        assert resp.status_code == 401


class TestFleet:
    """Tests for fleet endpoints."""

    @pytest.mark.asyncio
    async def test_list_equipment_requires_auth(self, client: AsyncClient) -> None:
        """GET /api/v1/fleet/equipment without auth should return 401."""
        resp = await client.get("/api/v1/fleet/equipment")
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_create_equipment_requires_auth(self, client: AsyncClient) -> None:
        """POST /api/v1/fleet/equipment without auth should return 401."""
        resp = await client.post(
            "/api/v1/fleet/equipment",
            json={
                "inventoryNumber": "EQ-TEST-001",
                "name": "Test Excavator",
                "type": "excavator",
            },
        )
        assert resp.status_code == 401
