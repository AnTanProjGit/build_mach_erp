import ipaddress
from datetime import datetime, timezone
from typing import List, Literal, Optional
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.admin import User
from app.models.enums import AccountingSubjectEnum, ClientTypeEnum, SystemRoleEnum
from app.models.erp import AccountingSubject, OneCSyncLog
from app.schemas.admin_legal import OneCIntegrationConfig
from app.schemas.base import AccountingSubjectId, CamelModel
from app.services.serializers import load_one_c_config

router = APIRouter(prefix="/integrations/1c", tags=["1C Accounting Integration (OOO & IP)"])


class OneCTestConnectionRequest(CamelModel):
    subject_id: AccountingSubjectId
    entity_name: Optional[str] = None
    odata_url: str
    api_login: Optional[str] = ""
    exchange_format: Literal["odata_v3", "rest_http_service"] = "odata_v3"


class OneCRouteResolveRequest(CamelModel):
    client_type: ClientTypeEnum
    has_contract: bool = True


class OneCSyncRequest(CamelModel):
    branch_id: str
    accounting_subject: AccountingSubjectId
    entity_type: str
    entity_ids: List[str]
    onec_department_code: str = "00-000001"


def _is_safe_probe_url(raw_url: str) -> bool:
    try:
        parsed = urlparse(raw_url.strip())
    except Exception:
        return False
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in {"0.0.0.0", "metadata.google.internal", "169.254.169.254"}:
        return False
    allow_lan = get_settings().allow_local_network_probes
    if host in {"localhost", "127.0.0.1", "::1"} and not allow_lan:
        return False
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_multicast or ip.is_unspecified:
            return False
        if (ip.is_loopback or ip.is_private) and not allow_lan:
            return False
    except ValueError:
        pass
    return True


@router.get("/config", response_model=OneCIntegrationConfig)
async def get_1c_config(
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OneCIntegrationConfig:
    return await load_one_c_config(db)


@router.put("/config", response_model=OneCIntegrationConfig)
async def save_1c_config(
    payload: OneCIntegrationConfig,
    _user: User = Depends(require_roles(SystemRoleEnum.admin, SystemRoleEnum.top_manager, SystemRoleEnum.accountant)),
    db: AsyncSession = Depends(get_db),
) -> OneCIntegrationConfig:
    routing_json = payload.routing.model_dump(by_alias=True)
    for sid, sub_cfg in payload.subjects.items():
        enum_id = AccountingSubjectEnum(sid.value)
        row = (await db.execute(select(AccountingSubject).where(AccountingSubject.id == enum_id))).scalar_one_or_none()
        if not row:
            row = AccountingSubject(id=enum_id)
            db.add(row)
        row.entity_name = sub_cfg.entity_name
        row.short_name = sub_cfg.short_name
        row.tax_system = sub_cfg.tax_system
        row.inn = sub_cfg.inn
        row.odata_url = sub_cfg.odata_url
        row.api_login = sub_cfg.api_login
        row.exchange_format = sub_cfg.exchange_format
        row.auto_sync_docs = sub_cfg.auto_sync_docs
        row.enabled = sub_cfg.enabled
        row.connection_status = sub_cfg.connection_status
        row.routing_rules = routing_json
    await db.commit()
    return await load_one_c_config(db)


@router.post("/test-connection")
async def test_1c_connection(
    payload: OneCTestConnectionRequest,
    _user: User = Depends(get_current_user),
) -> dict:
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    if not _is_safe_probe_url(payload.odata_url):
        return {
            "connected": False,
            "checkedAt": checked_at,
            "message": f"Некорректный или запрещённый URL публикации 1С для {payload.entity_name or payload.subject_id.value}. Укажите внешний/корпоративный https://...",
        }
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            probe = await client.head(payload.odata_url)
        ok = probe.is_success or probe.status_code == 401
        return {
            "connected": ok,
            "checkedAt": checked_at,
            "message": (
                f"Узел 1С ({payload.entity_name}) ответил HTTP {probe.status_code} ({payload.exchange_format}). Логин: {payload.api_login or 'не задан'}."
                if ok
                else f"Сервер 1С ({payload.entity_name}) вернул HTTP {probe.status_code}."
            ),
        }
    except httpx.ConnectTimeout:
        return {
            "connected": False,
            "checkedAt": checked_at,
            "message": f"Таймаут подключения к 1С ({payload.entity_name}). Проверьте сеть/VPN.",
        }
    except httpx.ConnectError:
        return {
            "connected": False,
            "checkedAt": checked_at,
            "message": f"Не удалось подключиться к 1С ({payload.entity_name}). Проверьте URL и сеть.",
        }
    except Exception as e:
        return {
            "connected": False,
            "checkedAt": checked_at,
            "message": f"Ошибка подключения к 1С ({payload.entity_name}): {str(e)[:200]}",
        }


@router.post("/routing/resolve")
async def resolve_1c_routing(
    payload: OneCRouteResolveRequest,
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    cfg = await load_one_c_config(db)
    if payload.client_type == ClientTypeEnum.legal_entity:
        if cfg.routing.require_contract_for_legal_entity and not payload.has_contract:
            raise HTTPException(status_code=422, detail="Для юридического лица требуется наличие договора")
        return {
            "subject_id": cfg.routing.legal_entity_target.value,
            "reason": "Юридическое лицо по договору -> ОСНО с НДС 20%",
            "document_package": ["Договор", "Счёт", "КС-2", "КС-3", "Акт", "УПД"],
        }
    target = (
        cfg.routing.individual_with_contract_target.value
        if payload.has_contract
        else cfg.routing.individual_without_contract_target.value
    )
    return {
        "subject_id": target,
        "reason": "Физическое лицо -> ИП УСН 6% без НДС",
        "document_package": ["Счёт-оферта", "Акт услуг", "Чек 54-ФЗ"] if not payload.has_contract else ["Договор", "Акт", "Счёт"],
    }


@router.post("/sync")
async def sync_entities_to_1c(
    payload: OneCSyncRequest,
    _user: User = Depends(require_roles(SystemRoleEnum.admin, SystemRoleEnum.top_manager, SystemRoleEnum.accountant)),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Синхронизация с 1C с graceful degradation.
    Если 1C недоступен — логируем и возвращает статус, не блокируя работу ERP.
    """
    # Загружаем конфигурацию 1C
    cfg = await load_one_c_config(db)
    subject_cfg = cfg.subjects.get(payload.accounting_subject)
    
    if not subject_cfg or not subject_cfg.enabled:
        # 1C отключён — логируем и возвращаем OK (ERP работает автономно)
        db.add(
            OneCSyncLog(
                branch_id=payload.branch_id,
                accounting_subject=AccountingSubjectEnum(payload.accounting_subject.value),
                entity_type=payload.entity_type,
                entity_id="batch",
                onec_department_code=payload.onec_department_code,
                sync_status="skipped_disabled",
                response_payload={"reason": "1C integration disabled"},
            )
        )
        await db.commit()
        return {
            "synced": 0,
            "subject": payload.accounting_subject.value,
            "status": "disabled",
            "message": "Интеграция с 1C отключена. ERP работает автономно.",
        }
    
    if not subject_cfg.odata_url:
        db.add(
            OneCSyncLog(
                branch_id=payload.branch_id,
                accounting_subject=AccountingSubjectEnum(payload.accounting_subject.value),
                entity_type=payload.entity_type,
                entity_id="batch",
                onec_department_code=payload.onec_department_code,
                sync_status="skipped_no_url",
                response_payload={"reason": "No OData URL configured"},
            )
        )
        await db.commit()
        return {
            "synced": 0,
            "subject": payload.accounting_subject.value,
            "status": "no_url",
            "message": "Не настроен OData URL для 1C. Проверьте конфигурацию.",
        }
    
    # Пробуем синхронизировать с 1C
    synced = 0
    failed = 0
    error_msg = ""
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            for eid in payload.entity_ids:
                try:
                    # Отправляем данные в 1C (OData v3)
                    odata_url = f"{subject_cfg.odata_url.rstrip('/')}/{payload.entity_type}"
                    
                    response = await client.post(
                        odata_url,
                        json={
                            "entity_id": eid,
                            "branch_id": payload.branch_id,
                            "department_code": payload.onec_department_code,
                        },
                        auth=httpx.BasicAuth(
                            subject_cfg.api_login or "",
                            subject_cfg.api_secret or ""
                        ) if subject_cfg.api_login else None,
                        headers={"Content-Type": "application/json"},
                    )
                    
                    if response.is_success:
                        db.add(
                            OneCSyncLog(
                                branch_id=payload.branch_id,
                                accounting_subject=AccountingSubjectEnum(payload.accounting_subject.value),
                                entity_type=payload.entity_type,
                                entity_id=eid,
                                onec_department_code=payload.onec_department_code,
                                sync_status="synced",
                                response_payload=response.json() if response.content else {"status": "ok"},
                            )
                        )
                        synced += 1
                    else:
                        db.add(
                            OneCSyncLog(
                                branch_id=payload.branch_id,
                                accounting_subject=AccountingSubjectEnum(payload.accounting_subject.value),
                                entity_type=payload.entity_type,
                                entity_id=eid,
                                onec_department_code=payload.onec_department_code,
                                sync_status="error",
                                response_payload={"status_code": response.status_code, "error": response.text[:500]},
                            )
                        )
                        failed += 1
                        
                except Exception as e:
                    failed += 1
                    error_msg = str(e)[:200]
                    
    except httpx.ConnectTimeout:
        error_msg = "Таймаут подключения к 1C"
    except httpx.ConnectError:
        error_msg = "Не удалось подключиться к 1C. Проверьте сеть/VPN."
    except Exception as e:
        error_msg = f"Ошибка подключения: {str(e)[:200]}"
    
    # Если все запросы упали — логируем как disabled
    if failed > 0 and synced == 0:
        # Логируем ошибку
        for eid in payload.entity_ids:
            db.add(
                OneCSyncLog(
                    branch_id=payload.branch_id,
                    accounting_subject=AccountingSubjectEnum(payload.accounting_subject.value),
                    entity_type=payload.entity_type,
                    entity_id=eid,
                    onec_department_code=payload.onec_department_code,
                    sync_status="error",
                    response_payload={"error": error_msg},
                )
            )
    
    await db.commit()
    
    return {
        "synced": synced,
        "failed": failed,
        "subject": payload.accounting_subject.value,
        "status": "partial" if synced > 0 and failed > 0 else ("ok" if failed == 0 else "error"),
        "message": error_msg if failed > 0 and synced == 0 else "Синхронизация завершена",
    }


@router.get("/sync-logs")
async def list_1c_sync_logs(
    branch_id: Optional[str] = Query(default=None),
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    stmt = select(OneCSyncLog).order_by(OneCSyncLog.created_at.desc())
    if branch_id and branch_id != "all":
        stmt = stmt.where(OneCSyncLog.branch_id == branch_id)
    rows = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": str(r.id),
            "branchId": r.branch_id,
            "accountingSubject": r.accounting_subject.value,
            "entityType": r.entity_type,
            "entityId": r.entity_id,
            "oneCDepartmentCode": r.onec_department_code,
            "syncStatus": r.sync_status,
            "createdAt": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
