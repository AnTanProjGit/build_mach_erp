from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Literal, Optional

from pydantic import Field

from app.schemas.base import (
    AccountingSubjectId,
    CamelModel,
    EquipmentType,
    LegalDocStatus,
    SystemRoleId,
)


# ---------------------------------------------------------------------------
# Maintenance (ТО и ремонт)
# ---------------------------------------------------------------------------
MaintenanceTypeLiteral = Literal[
    "scheduled_to", "breakdown_repair", "inspection", "modernization"
]


class ServiceScheduleUpsert(CamelModel):
    branch_id: str
    interval_hours: Decimal = Field(default=Decimal("250.0"), gt=0)
    last_service_hours: Decimal = Field(default=Decimal("0.0"), ge=0)
    next_service_hours: Optional[Decimal] = Field(default=None, ge=0)
    warning_threshold_hours: Decimal = Field(default=Decimal("25.0"), ge=0)


class ServiceScheduleResponse(CamelModel):
    id: str
    branch_id: str
    equipment_id: str
    equipment_name: Optional[str] = None
    inventory_number: Optional[str] = None
    current_hours: Optional[Decimal] = None
    remaining_hours: Optional[Decimal] = None
    interval_hours: Decimal
    last_service_hours: Decimal
    next_service_hours: Decimal
    warning_threshold_hours: Decimal


class SparePartUsageItem(CamelModel):
    part_name: str = Field(..., min_length=1, max_length=255)
    part_sku: Optional[str] = Field(default=None, max_length=80)
    quantity: Decimal = Field(default=Decimal("1.0"), gt=0)
    total_cost_rub: Decimal = Field(default=Decimal("0.00"), ge=0)


class SparePartUsageResponse(SparePartUsageItem):
    id: str
    doc_date: date


class MaintenanceLogCreate(CamelModel):
    branch_id: str
    equipment_id: str
    doc_date: date
    maintenance_type: MaintenanceTypeLiteral
    engine_hours_at_service: Decimal = Field(..., ge=0)
    description: str = Field(..., min_length=2)
    parts_cost: Decimal = Field(default=Decimal("0.00"), ge=0)
    labor_cost: Decimal = Field(default=Decimal("0.00"), ge=0)
    service_contractor: Optional[str] = Field(default=None, max_length=200)
    downtime_hours: Decimal = Field(default=Decimal("0.0"), ge=0)
    spare_parts: List[SparePartUsageItem] = Field(default_factory=list)


class MaintenanceLogResponse(CamelModel):
    id: str
    branch_id: str
    equipment_id: str
    equipment_name: Optional[str] = None
    doc_date: date
    maintenance_type: MaintenanceTypeLiteral
    engine_hours_at_service: Decimal
    description: str
    parts_cost: Decimal
    labor_cost: Decimal
    service_contractor: Optional[str] = None
    downtime_hours: Decimal
    spare_parts: List[SparePartUsageResponse] = Field(default_factory=list)
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Subrent (Субаренда / частные владельцы спецтехники)
# ---------------------------------------------------------------------------
ContractorLegalFormLiteral = Literal["individual", "self_employed", "ip", "ooo"]


class PrivateContractorCreate(CamelModel):
    branch_id: str
    name: str = Field(..., min_length=2, max_length=255)
    legal_form: ContractorLegalFormLiteral
    inn: Optional[str] = Field(default=None, max_length=12)
    phone: str = Field(..., min_length=5, max_length=40)
    bank_requisites: Optional[str] = None


class PrivateContractorResponse(PrivateContractorCreate):
    id: str


class SubrentContractCreate(CamelModel):
    branch_id: str
    contractor_id: str
    accounting_subject: AccountingSubjectId = AccountingSubjectId.OOO_SPECIALTECH
    contract_number: str = Field(..., min_length=2, max_length=64)
    doc_date: date
    hourly_cost_rub: Decimal = Field(..., gt=0)
    payment_terms: Optional[str] = None


class SubrentContractResponse(SubrentContractCreate):
    id: str
    contractor_name: Optional[str] = None


class SubrentEquipmentCreate(CamelModel):
    branch_id: str
    contractor_id: str
    equipment_id: str
    purchase_hourly_rate_rub: Decimal = Field(..., gt=0)
    target_margin_delta_rub: Decimal = Field(default=Decimal("500.00"), ge=0)


class SubrentEquipmentResponse(SubrentEquipmentCreate):
    id: str
    contractor_name: Optional[str] = None
    equipment_name: Optional[str] = None


class SubrentShiftCreate(CamelModel):
    branch_id: str
    subrent_contract_id: str
    equipment_id: str
    doc_date: date
    worked_hours: Decimal = Field(..., gt=0)
    subcontract_cost_rub: Optional[Decimal] = Field(default=None, ge=0)


class SubrentShiftResponse(CamelModel):
    id: str
    branch_id: str
    subrent_contract_id: str
    contract_number: Optional[str] = None
    equipment_id: str
    equipment_name: Optional[str] = None
    doc_date: date
    worked_hours: Decimal
    subcontract_cost_rub: Decimal


class SubrentSettlementResponse(CamelModel):
    id: str
    branch_id: str
    contractor_id: str
    contractor_name: Optional[str] = None
    subrent_contract_id: str
    contract_number: Optional[str] = None
    period_month: int
    period_year: int
    accrued_rub: Decimal
    paid_rub: Decimal
    debt_rub: Decimal


class SubrentSettlementPayRequest(CamelModel):
    amount_rub: Decimal = Field(..., gt=0)


# ---------------------------------------------------------------------------
# Customers Extras (Contacts, Construction Sites, Monthly Balances)
# ---------------------------------------------------------------------------
class ClientContactCreate(CamelModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    role_title: Optional[str] = Field(default=None, max_length=100)
    phone: str = Field(..., min_length=5, max_length=40)
    max_user_id: Optional[str] = Field(default=None, max_length=100)
    is_primary: bool = False


class ClientContactResponse(ClientContactCreate):
    id: str
    client_id: str


class ConstructionSiteCreate(CamelModel):
    name: str = Field(..., min_length=2, max_length=255)
    address: str = Field(..., min_length=3)
    geo_lat: Optional[Decimal] = None
    geo_lng: Optional[Decimal] = None
    geofence_radius_m: int = Field(default=250, ge=20, le=10000)
    site_manager_name: Optional[str] = Field(default=None, max_length=150)
    site_manager_phone: Optional[str] = Field(default=None, max_length=40)
    requires_pass_system: bool = False


class ConstructionSiteUpdate(CamelModel):
    name: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = None
    geo_lat: Optional[Decimal] = None
    geo_lng: Optional[Decimal] = None
    geofence_radius_m: Optional[int] = Field(default=None, ge=20, le=10000)
    site_manager_name: Optional[str] = Field(default=None, max_length=150)
    site_manager_phone: Optional[str] = Field(default=None, max_length=40)
    requires_pass_system: Optional[bool] = None


class ConstructionSiteResponse(ConstructionSiteCreate):
    id: str
    branch_id: str
    client_id: str


class ClientBalanceMonthlyResponse(CamelModel):
    id: str
    branch_id: str
    client_id: str
    period_month: int
    period_year: int
    opening_debt_rub: Decimal
    accrued_rub: Decimal
    paid_rub: Decimal
    closing_debt_rub: Decimal


# ---------------------------------------------------------------------------
# Fleet Categories & Tariffs
# ---------------------------------------------------------------------------
class EquipmentCategoryResponse(CamelModel):
    id: str
    code: EquipmentType
    name_ru: str
    description: Optional[str] = None


class EquipmentTariffCreate(CamelModel):
    valid_from: date
    hourly_rate_rub: Decimal = Field(..., ge=0)
    shift_rate_rub: Optional[Decimal] = Field(default=None, ge=0)
    fuel_norm_l_hour: Decimal = Field(..., ge=0)
    is_active: bool = True


class EquipmentTariffResponse(EquipmentTariffCreate):
    id: str
    equipment_id: str


# ---------------------------------------------------------------------------
# Analytics Period Ledgers & Close
# ---------------------------------------------------------------------------
class BranchPeriodLedgerResponse(CamelModel):
    id: str
    branch_id: str
    period_month: int
    period_year: int
    status: str
    planned_revenue_rub: Decimal
    closed_at: Optional[datetime] = None


class PeriodCloseRequest(CamelModel):
    branch_id: str
    period_year: int = Field(..., ge=2020, le=2050)
    period_month: int = Field(..., ge=1, le=12)
    planned_revenue_rub: Optional[Decimal] = Field(default=None, ge=0)
    close_ledger: bool = True


# ---------------------------------------------------------------------------
# Drivers Monthly Payroll
# ---------------------------------------------------------------------------
class DriverPayrollMonthlyResponse(CamelModel):
    id: str
    branch_id: str
    driver_id: str
    driver_name: Optional[str] = None
    period_month: int
    period_year: int
    total_hours: Decimal
    accrued_salary_rub: Decimal
    card_balance_rub: Decimal
    fuel_discrepancy_rub: Decimal
    reconciled: bool


class PayrollRecalculateRequest(CamelModel):
    branch_id: str
    period_year: int = Field(..., ge=2020, le=2050)
    period_month: int = Field(..., ge=1, le=12)
    mark_reconciled: bool = False


# ---------------------------------------------------------------------------
# Closing Docs Work Act Items
# ---------------------------------------------------------------------------
class WorkActItemUpsert(CamelModel):
    shift_report_id: Optional[str] = None
    waybill_id: Optional[str] = None
    equipment_id: Optional[str] = None
    quantity: Decimal = Field(..., gt=0)
    rate_rub: Decimal = Field(..., ge=0)


class WorkActItemResponse(WorkActItemUpsert):
    id: str
    branch_id: str
    closing_document_id: str
    line_amount_rub: Decimal


# ---------------------------------------------------------------------------
# Legal Disputes
# ---------------------------------------------------------------------------
class LegalDisputeCreate(CamelModel):
    branch_id: Optional[str] = None
    contract_id: Optional[str] = None
    client_id: Optional[str] = None
    doc_date: date
    claim_amount_rub: Decimal = Field(..., ge=0)
    reason: str = Field(..., min_length=3)
    status: LegalDocStatus = LegalDocStatus.DISPUTE


class LegalDisputeUpdate(CamelModel):
    claim_amount_rub: Optional[Decimal] = Field(default=None, ge=0)
    reason: Optional[str] = None
    status: Optional[LegalDocStatus] = None


class LegalDisputeResponse(LegalDisputeCreate):
    id: str


# ---------------------------------------------------------------------------
# Admin Users & Table Registry
# ---------------------------------------------------------------------------
class AdminUserResponse(CamelModel):
    id: str
    branch_id: Optional[str] = None
    email: str
    full_name: str
    role: SystemRoleId
    phone: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None


class AdminUserUpdate(CamelModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    role: Optional[SystemRoleId] = None
    branch_id: Optional[str] = None
    phone: Optional[str] = Field(default=None, max_length=40)
    is_active: Optional[bool] = None


class AdminResetPasswordRequest(CamelModel):
    new_password: str = Field(..., min_length=8)


class TableRegistryEntryResponse(CamelModel):
    id: int
    schema_name: str
    table_name: str
    full_table_name: str
    contour: str
    hierarchy_slice: str
    description: str
