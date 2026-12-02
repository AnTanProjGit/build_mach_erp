"""
SpecialTech AI ERP — Lazy Workspace Endpoints
==============================================
Разбивает один большой /workspace/bootstrap на отдельные endpoint'ы
для lazy loading и уменьшения нагрузки на БД.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import enforce_branch_scope, get_current_user
from app.models.admin import User
from app.models.audit import AnomalyAlert
from app.models.branch import Branch
from app.models.crm import CRMDeal, ClientCommunication, MaxCustomerBotConfig
from app.models.erp import Contract, LegalHistory, RentalOrder, StatusNotification, StatusNotificationSettings
from app.models.fleet import Equipment
from app.models.forms import ShiftReport
from app.models.rag import KnowledgeDocument
from app.schemas.admin_legal import MaxCustomerBotConfigSchema, WorkspaceBootstrapResponse
from app.schemas.base import CamelModel
from app.services.analytics_service import serialize_equipment
from app.services.branch_cascade import serialize_branch
from app.services.closing_docs_service import serialize_closing_doc
from app.services.crm_service import apply_deal_retention_48h, serialize_deal
from app.services.serializers import (
    build_driver_profiles,
    load_admin_config,
    load_one_c_config,
    serialize_chat_message,
    serialize_knowledge_doc,
    serialize_legal_doc,
    serialize_legal_history,
    serialize_notification,
    serialize_notification_settings,
    serialize_order,
)
from app.services.timesheets_service import serialize_shift

router = APIRouter(prefix="/workspace", tags=["Workspace Lazy Loading"])


# ────────────────────────────────────────────────────────────────────────────
# Отдельные endpoint'ы для lazy loading
# ────────────────────────────────────────────────────────────────────────────

@router.get("/branches")
async def get_branches(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить список всех филиалов."""
    branches = (
        await db.execute(select(Branch).order_by(Branch.is_headquarters.desc(), Branch.code))
    ).scalars().all()
    return [serialize_branch(b) for b in branches]


@router.get("/equipment")
async def get_equipment(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить оборудование с фильтрацией по филиалу."""
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(Equipment)
    if scoped and scoped != "all":
        stmt = stmt.where(Equipment.branch_id == scoped)
    eq_rows = (await db.execute(stmt)).scalars().all()
    return [serialize_equipment(e) for e in eq_rows]


@router.get("/deals")
async def get_deals(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить сделки CRM."""
    await apply_deal_retention_48h(db)
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(CRMDeal)
    if scoped and scoped != "all":
        stmt = stmt.where(CRMDeal.branch_id == scoped)
    deal_rows = (await db.execute(stmt)).scalars().all()
    return [serialize_deal(d) for d in deal_rows if d.archived_at is None]


@router.get("/orders")
async def get_orders(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить договоры аренды."""
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(RentalOrder)
    if scoped and scoped != "all":
        stmt = stmt.where(RentalOrder.branch_id == scoped)
    order_rows = (await db.execute(stmt)).scalars().all()
    eq_name_map = {}
    if scoped and scoped != "all":
        eq_rows = (await db.execute(select(Equipment).where(Equipment.branch_id == scoped))).scalars().all()
        eq_name_map = {e.id: e.name for e in eq_rows}
    return [serialize_order(o, eq_name_map.get(o.equipment_id)) for o in order_rows]


@router.get("/closing-docs")
async def get_closing_docs(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить закрывающие документы."""
    scoped = enforce_branch_scope(current_user, branch_id)
    from app.models.erp import ClosingDocument
    stmt = select(ClosingDocument)
    if scoped and scoped != "all":
        stmt = stmt.where(ClosingDocument.branch_id == scoped)
    cdoc_rows = (await db.execute(stmt)).scalars().all()
    return [serialize_closing_doc(c) for c in cdoc_rows]


@router.get("/shifts")
async def get_shifts(
    branch_id: Optional[str] = Query(default=None),
    period_start: Optional[str] = Query(default=None),
    period_end: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить табели смен с фильтрацией по периоду."""
    from datetime import date as date_type
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(ShiftReport)
    if scoped and scoped != "all":
        stmt = stmt.where(ShiftReport.branch_id == scoped)
    if period_start:
        stmt = stmt.where(ShiftReport.doc_date >= date_type.fromisoformat(period_start))
    if period_end:
        stmt = stmt.where(ShiftReport.doc_date <= date_type.fromisoformat(period_end))
    shift_rows = (await db.execute(stmt)).scalars().all()
    eq_name_map = {}
    if scoped and scoped != "all":
        eq_rows = (await db.execute(select(Equipment).where(Equipment.branch_id == scoped))).scalars().all()
        eq_name_map = {e.id: e.name for e in eq_rows}
    return [serialize_shift(s, eq_name_map.get(s.equipment_id, "")) for s in shift_rows]


@router.get("/anomalies")
async def get_anomalies(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить аномалии."""
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(AnomalyAlert)
    if scoped and scoped != "all":
        stmt = stmt.where(AnomalyAlert.branch_id == scoped)
    ano_rows = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": a.id,
            "branchId": a.branch_id,
            "severity": a.severity.value,
            "category": a.category.value,
            "title": a.title,
            "description": a.description,
            "equipmentName": a.equipment_name or "",
            "date": a.doc_date.isoformat(),
            "impactRubles": float(a.impact_rubles or 0),
            "resolved": a.resolved,
        }
        for a in ano_rows
    ]


@router.get("/chat")
async def get_chat_messages(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить сообщения чата."""
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(ClientCommunication).order_by(ClientCommunication.created_at.asc())
    if scoped and scoped != "all":
        stmt = stmt.where(ClientCommunication.branch_id == scoped)
    chat_rows = (await db.execute(stmt)).scalars().all()
    return [serialize_chat_message(m) for m in chat_rows]


@router.get("/notifications")
async def get_notifications(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить уведомления."""
    scoped = enforce_branch_scope(current_user, branch_id)
    stmt = select(StatusNotification).order_by(StatusNotification.created_at.desc())
    if scoped and scoped != "all":
        stmt = stmt.where(StatusNotification.branch_id == scoped)
    notif_rows = (await db.execute(stmt)).scalars().all()
    return [serialize_notification(n) for n in notif_rows]


@router.get("/drivers")
async def get_drivers(
    branch_id: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Получить профили водителей и замены."""
    scoped = enforce_branch_scope(current_user, branch_id)
    return await build_driver_profiles(db, scoped if scoped and scoped != "all" else None)


@router.get("/legal-documents")
async def get_legal_documents(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить юридические документы (Contour B — centralized)."""
    legal_rows = (
        await db.execute(select(Contract).order_by(Contract.updated_at.desc()))
    ).scalars().all()
    return [serialize_legal_doc(c) for c in legal_rows]


@router.get("/legal-history")
async def get_legal_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить историю изменений юридических документов."""
    history_rows = (
        await db.execute(select(LegalHistory).order_by(LegalHistory.created_at.desc()))
    ).scalars().all()
    return [serialize_legal_history(h) for h in history_rows]


@router.get("/knowledge-docs")
async def get_knowledge_docs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Получить документы базы знаний."""
    kb_rows = (await db.execute(select(KnowledgeDocument))).scalars().all()
    return [serialize_knowledge_doc(k) for k in kb_rows]


@router.get("/max-bot-configs")
async def get_max_bot_configs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Получить конфигурации MAX bot."""
    max_cfg_rows = (await db.execute(select(MaxCustomerBotConfig))).scalars().all()
    return {
        m.branch_id: MaxCustomerBotConfigSchema(
            enabled=m.enabled,
            allow_new_rental_requests=m.allow_new_rental_requests,
            allow_shift_hour_confirmation=m.allow_shift_hour_confirmation,
            allow_site_chat_and_photos=m.allow_site_chat_and_photos,
            autoRouteTo1C=m.auto_route_to_1c,
            require_manager_moderation=m.require_manager_moderation,
        )
        for m in max_cfg_rows
    }


@router.get("/notification-settings")
async def get_notification_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Получить настройки уведомлений."""
    notif_settings_row = (
        await db.execute(select(StatusNotificationSettings).where(StatusNotificationSettings.id == 1))
    ).scalar_one_or_none()
    return serialize_notification_settings(notif_settings_row)


@router.get("/onec-config")
async def get_onec_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Получить конфигурацию 1C."""
    return await load_one_c_config(db)


@router.get("/admin-config")
async def get_admin_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Получить административные настройки."""
    return await load_admin_config(db)
