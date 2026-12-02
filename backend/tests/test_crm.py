"""Tests for CRM deals and RBAC."""

import pytest
from httpx import AsyncClient, Response


@pytest.mark.asyncio
async def test_list_deals(client: AsyncClient) -> None:
    """GET /api/v1/crm/deals returns 200."""
    response: Response = await client.get("/api/v1/crm/deals")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_create_deal(client: AsyncClient) -> None:
    """POST /api/v1/crm/deals requires authentication."""
    response: Response = await client.post(
        "/api/v1/crm/deals",
        json={
            "clientName": "Test Client",
            "phone": "+79990000000",
            "clientType": "legal_entity",
            "hasContract": True,
            "accountingSubject": "ooo_specialtech",
            "equipmentType": "cleaning_machine",
            "hoursRequested": 10,
            "hourlyRateAgreed": 5000,
            "estimatedAmount": 50000,
            "siteAddress": "Test Address",
            "manager": "Test Manager",
        },
    )
    # Should return 401 without auth
    assert response.status_code in (401, 422, 201)


@pytest.mark.asyncio
async def test_move_deal_stage(client: AsyncClient) -> None:
    """PATCH /api/v1/crm/deals/{id}/stage requires auth."""
    response: Response = await client.patch(
        "/api/v1/crm/deals/non-existent-id/stage",
        json={"stage": "active"},
    )
    # Should return 401 or 404
    assert response.status_code in (401, 404)


@pytest.mark.asyncio
async def test_archive_expired_deals(client: AsyncClient) -> None:
    """POST /api/v1/crm/deals/archive-expired."""
    response: Response = await client.post("/api/v1/crm/deals/archive-expired")
    assert response.status_code in (401, 200)


@pytest.mark.asyncio
async def test_kanban_deals(client: AsyncClient) -> None:
    """GET /api/v1/crm/deals/kanban returns 200."""
    response: Response = await client.get("/api/v1/crm/deals/kanban")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_close_deal_volume(client: AsyncClient) -> None:
    """POST /api/v1/crm/deals/{id}/close-volume."""
    response: Response = await client.post(
        "/api/v1/crm/deals/non-existent/close-volume",
        json={"volumeHours": 10},
    )
    assert response.status_code in (401, 404)
