# Детальный план замены Decimal на float

## Контекст
Данные Decimal избыточен - достаточно float.

## Правила миграции

### Что менять:
1. from decimal import Decimal - УДАЛИТЬ
2. Mapped[Decimal] - Mapped[float]
3. Numeric(precision, scale) - Float
4. Decimal quotes - 0.0
5. .quantize() - round(..., 2)
6. sum with Decimal init - sum with 0.0

### Что НЕ менять:
- Mapped[int] - счетnye velichiny (trips, hours_requested, planned_hours)
- Mapped[str], Mapped[bool], Mapped[date], Mapped[datetime] - ne chislovye tipy
- Float v rag.py (embedding) - uze float
- SmallInteger, Integer - uze tselochislennye tipy

---
## ФАЙЛ 1: backend/app/models/fleet.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 14: Numeric - УДАЛИТЬ из импортов
- Line 75: purchase_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal(0.00))
  -> purchase_price: Mapped[float] = mapped_column(Float, default=0.0)
- Line 76: current_value: Mapped[Decimal] -> Mapped[float]
- Line 87: current_hours: Mapped[Decimal] -> Mapped[float]
- Line 88: month_hours: Mapped[Decimal] -> Mapped[float]
- Line 89: mileage_km_month: Mapped[Optional[Decimal]] -> Mapped[Optional[float]]
- Line 91: hourly_rate: Mapped[Decimal] -> Mapped[float]
- Line 92: fuel_rate_hour: Mapped[Decimal] -> Mapped[float]
- Line 93-98: fuel_cost_month, driver_salary_month, repair_cost_month,
  transport_cost_month, subcontract_cost_month, overheads_allocated -> float
- Line 99: revenue_month: Mapped[Decimal] -> Mapped[float]
- Line 100: downtime_hours_month: Mapped[Decimal] -> Mapped[float]
- Line 101: next_maintenance_in_hours: Mapped[Decimal] -> Mapped[float]
- Line 117-119: EquipmentTariff - hourly_rate_rub, shift_rate_rub, fuel_norm_l_hour -> float
- Line 145-148: EquipmentTelemetryDaily - can_engine_hours, gps_mileage_km,
  dut_fuel_consumed_l, dut_fuel_drained_l -> float

Итого: ~20 строк в моделях + 1 import

---
## ФАЙЛ 2: backend/app/models/erp.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 14: Numeric - УДАЛИТЬ из импортов
- Line 96-97: amount_rub, dispute_amount_rub -> float
- Line 124: claim_amount_rub -> float
- Line 197-199: actual_hours, closed_volume_hours, hourly_rate -> float
- Line 206-207: paid_amount, total_amount -> float
- Line 240-248: CostAllocationMonthly - revenue_rub, fuel_cost_rub,
  driver_salary_rub, repair_cost_rub, transport_cost_rub, subcontract_cost_rub,
  overheads_allocated_rub, operating_profit_rub -> float

Итого: ~15 строк в моделях + 1 import

---
## ФАЙЛ 3: backend/app/models/crm.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 14: Numeric - УДАЛИТЬ из импортов
- Line 73-74: hourly_rate_agreed, estimated_amount -> float
- Line 80-81: debt_amount, paid_amount -> float
- Line 94-95: closed_shift_hours_total, closed_volume_hours -> float
- Line 144: DealShiftLog.hours -> float

Итого: ~8 строк в моделях + 1 import

---
## ФАЙЛ 4: backend/app/models/forms.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 14: Numeric - УДАЛИТЬ из импортов
- Line 72-81: ShiftReport - relocation_hours, start_hours, end_hours,
  work_hours, downtime_hours, mileage_km, fuel_liters_added, fuel_hourly_calculated -> float
- Line 86-87: payment_amount_rub, subcontract_cost_rub -> float
- Line 99: calculated_salary -> float
- Line 129-133: Waybill - odometer_start_km, odometer_end_km, fuel_start_l,
  fuel_refueled_l, fuel_end_l -> float
- Line 175-178: ClosingDocument - quantity, rate_rub, total_amount_rub, vat_amount_rub -> float
- Line 189: paid_amount_rub -> float
- Line 208-210: Claim - quantity, rate_rub, line_amount_rub -> float

Итого: ~20 строк в моделях + 1 import

---
## ФАЙЛ 5: backend/app/models/driver.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 13: Numeric - УДАЛИТЬ из импортов
- Line 96: DriverTimesheetDay.worked_hours -> float
- Line 111: DriverCard.monthly_limit_rub -> float
- Line 144-145: DriverTransaction - liters, amount_rub -> float
- Line 166-169: DriverSummary - total_hours, accrued_salary_rub,
  card_balance_rub, fuel_discrepancy_rub -> float

Итого: ~8 строк в моделях + 1 import

---
## ФАЙЛ 6: backend/app/models/branch.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 12: Numeric - УДАЛИТЬ из импортов
- Line 91: BranchFixedOverhead.monthly_amount_rub -> float
- Line 113: BranchOverheadDetail.amount_rub -> float
- Line 132: BranchPeriodLedger.planned_revenue_rub -> float

Итого: ~5 строк в моделях + 1 import

---
## ФАЙЛ 7: backend/app/models/maintenance.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 22-25: ServiceSchedule - interval_hours, last_service_hours,
  next_service_hours, warning_threshold_hours -> float
- Line 48: MaintenanceLog.engine_hours_at_service -> float
- Line 50-51: parts_cost, labor_cost -> float
- Line 53: downtime_hours -> float
- Line 79-80: SparePartUsage - quantity, total_cost_rub -> float

Итого: ~8 строк в моделях + 1 import

---
## ФАЙЛ 8: backend/app/models/customer.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 13: Numeric - УДАЛИТЬ из импортов
- Line 58-59: Client - credit_limit, current_debt -> float
- Line 114-118: ClientBalanceMonthly - opening_debt_rub, accrued_rub,
  paid_rub, closing_debt_rub -> float

Итого: ~6 строк в моделях + 1 import

---
## ФАЙЛ 9: backend/app/models/audit.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 13: Numeric - УДАЛИТЬ из импортов
- Line 57: AnomalyAlert.impact_rubles -> float
- Line 84-85: FuelAuditLog - norm_liters, fact_liters -> float
- Line 89: deviation_rub -> float

Итого: ~5 строк в моделях + 1 import

---
## ФАЙЛ 10: backend/app/models/subrent.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 62: SubrentContract.hourly_cost_rub -> float
- Line 76-77: purchase_hourly_rate_rub, target_margin_delta_rub -> float
- Line 100-101: SubrentSettlement.worked_hours, subcontract_cost_rub -> float
- Line 121-122: accrued_rub, paid_rub -> float

Итого: ~7 строк в моделях + 1 import

---
## ФАЙЛ 11: backend/app/schemas/maintenance_subrent.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 26-29: ServiceScheduleUpsert - interval_hours, last_service_hours,
  next_service_hours, warning_threshold_hours -> float
- Line 38-43: ServiceScheduleResponse - current_hours, remaining_hours,
  interval_hours, last_service_hours, next_service_hours, warning_threshold_hours -> float
- Line 49-50: SparePartUsage - quantity, total_cost_rub -> float
- Line 63-68: MaintenanceLogCreate - engine_hours_at_service, parts_cost,
  labor_cost, downtime_hours -> float
- Line 79-84: MaintenanceLogResponse - engine_hours_at_service, parts_cost,
  labor_cost, downtime_hours -> float
- Line 114: SubrentContractCreate - hourly_cost_rub -> float
- Line 127-128: SubrentContractUpsert - purchase_hourly_rate_rub, target_margin_delta_rub -> float
- Line 142-143: SubrentSettlementCreate - worked_hours, subcontract_cost_rub -> float
- Line 154-155: SubrentSettlementResponse - worked_hours, subcontract_cost_rub -> float
- Line 167-169: SubrentSettlementRow - accrued_rub, paid_rub, debt_rub -> float
- Line 173: SubrentPayment - amount_rub -> float
- Line 195-196: CustomerSite - geo_lat, geo_lng -> float
- Line 206-207: CustomerSiteCreate - geo_lat, geo_lng -> float
- Line 226-229: ClientBalanceMonthlyRow - opening_debt_rub, accrued_rub,
  paid_rub, closing_debt_rub -> float
- Line 244-246: EquipmentTariff - hourly_rate_rub, shift_rate_rub, fuel_norm_l_hour -> float
- Line 264: BranchPeriodLedgerResponse - planned_revenue_rub -> float
- Line 272: BranchPeriodLedgerUpsert - planned_revenue_rub -> float
- Line 286-289: DriverSummaryResponse - total_hours, accrued_salary_rub,
  card_balance_rub, fuel_discrepancy_rub -> float
- Line 307-308: ClaimCreate - quantity, rate_rub -> float
- Line 315: ClaimCreate.line_amount_rub -> float
- Line 326: ClaimUpsert.claim_amount_rub -> float
- Line 332: ClaimUpsert.claim_amount_rub -> float

Итого: ~35 строк в схемах + 1 import

---
## ФАЙЛ 12: backend/app/schemas/crm_erp.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 58: DealShiftLog.hours -> float
- Line 65: CloseDealShiftRequest.hours -> float
- Line 86: CRMDealCreate.hourly_rate_agreed -> float
- Line 109-112: CRMDealUpdate - hourly_rate_agreed, estimated_amount,
  debt_amount, paid_amount -> float
- Line 124-127: CRMDealResponse - estimated_amount, debt_amount,
  paid_amount -> float
- Line 130-131: closed_shift_hours_total, closed_volume_hours -> float
- Line 162: RentalOrderCreate.hourly_rate -> float
- Line 180-185: RentalOrderResponse - actual_hours, closed_volume_hours,
  hourly_rate, total_amount, paid_amount, debt_amount -> float
- Line 219-222: ClosingDocumentRecord - quantity, rate_rub, total_amount_rub,
  vat_amount_rub -> float
- Line 227: paid_amount_rub -> float
- Line 241-245: CloseVolumeRequest - quantity, rate_rub -> float
- Line 255-259: IssueInvoiceRequest - quantity, rate_rub, paid_amount_rub -> float
- Line 261: paid_amount_rub -> float
- Line 266: UpdateInvoiceStatusRequest.paid_amount_rub -> float
- Line 298-324: BranchPeriodFinancials - hours, downtime_hours, mileage_km,
  revenue, fuel_cost, salary_cost, repair_cost, transport_cost,
  subcontract_cost, direct_costs, fixed_overheads_total, fixed_by_category,
  equipment_overheads, total_overheads, total_expenses, gross_profit,
  operating_profit, profit_per_unit, revenue_per_hour,
  total_cost_per_hour, direct_cost_per_hour -> float
- Line 356-365: BranchCustomerRowResponse - total_hours_worked, turnover_rub,
  paid_rub, debt_rub -> float

Итого: ~30 строк в схемах + 1 import

---
## ФАЙЛ 13: backend/app/schemas/timesheets.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 26-28: ShiftReportCreate - relocation_hours, start_hours, end_hours -> float
- Line 29: downtime_hours -> float
- Line 31: mileage_km -> float
- Line 33: fuel_liters_added -> float
- Line 36-37: payment_amount_rub, subcontract_cost_rub -> float
- Line 47-50: ShiftModerateRequest - work_hours, downtime_hours,
  fuel_liters_added, calculated_salary -> float
- Line 75-78: ShiftReportResponse - relocation_hours, start_hours,
  end_hours, work_hours, downtime_hours -> float
- Line 81: mileage_km -> float
- Line 83-84: fuel_liters_added, fuel_hourly_calculated -> float
- Line 87-88: payment_amount_rub, subcontract_cost_rub -> float
- Line 96: calculated_salary -> float

Итого: ~15 строк в схемах + 1 import

---
## ФАЙЛ 14: backend/app/schemas/fleet.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 20-23: EquipmentCreate - purchase_price, current_value,
  hourly_rate, fuel_rate_hour -> float
- Line 32-33: current_hours, next_maintenance_in_hours -> float
- Line 43-46: EquipmentUpdate - hourly_rate, fuel_rate_hour,
  current_hours, month_hours, mileage_km_month -> float
- Line 49-56: fuel_cost_month, driver_salary_month, repair_cost_month,
  transport_cost_month, subcontract_cost_month, overheads_allocated,
  downtime_hours_month, next_maintenance_in_hours -> float
- Line 68-74: EquipmentFinancials - fuel_cost_month, driver_salary_month,
  repair_cost_month, transport_cost_month, subcontract_cost_month,
  overheads_allocated, revenue_month -> float

Итого: ~18 строк в схемах + 1 import

---
## ФАЙЛ 15: backend/app/schemas/branches.py

Изменения:
- Line 1: from decimal import Decimal - УДАЛИТЬ
- Line 31: BranchOverheadDetailRow.amount_rub -> float
- Line 38: BranchFixedOverheadItem.monthly_amount_rub -> float
- Line 76: FleetBranchResponse.fixed_overheads_total_rub -> float

Итого: ~4 строки в схемах + 1 import

---
## ФАЙЛ 16: backend/app/schemas/admin_legal.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 42: LegalDocSummary.amount_rub -> float
- Line 43: dispute_amount_rub -> float
- Line 53: LegalDocUpdate.amount_rub -> float
- Line 54: dispute_amount_rub -> float

Итого: ~6 строк в схемах + 1 import

---
## ФАЙЛ 17: backend/app/schemas/drivers.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 22: DriverCardCreate.card_limit_rub -> float
- Line 39: DriverCardUpdate.card_limit_rub -> float
- Line 78-79: DriverTransactionCreate - liters, amount_rub -> float
- Line 88-89: DriverTransfer - source_driver_balance_rub,
  target_driver_balance_rub -> float
- Line 129: ClientBalanceUpsert.credit_limit -> float
- Line 136-137: ClientBalanceResponse - credit_limit, current_debt -> float

Итого: ~9 строк в схемах + 1 import

---
## ФАЙЛ 18: backend/app/api/v1/analytics.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 57: mult = Decimal(_period_multiplier(...)) -> mult = float(_period_multiplier(...))
- Line 65: sum(..., Decimal(0.0)) -> sum(..., 0.0)
- Line 66: mileage_km or Decimal(0.0) -> mileage_km or 0.0
- Line 68: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 70-71: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 71: / Decimal(30) -> / 30.0
- Line 75-76: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 78-79: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 82: Decimal(100) -> 100.0
- Line 118: Decimal(0.0333) -> 0.0333
- Line 120-126: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 127: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 129-135: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 154: Decimal(_period_multiplier(...)) -> float(...)
- Line 163: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 157: Decimal(0.00) -> 0.0

Итого: ~25 строк + 1 import

---
## ФАЙЛ 19: backend/app/api/v1/crm.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 48: volume_hours: Decimal -> volume_hours: float
- Line 115: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 138-139: Decimal(0.00) -> 0.0
- Line 254: .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~6 строк + 1 import

---
## ФАЙЛ 20: backend/app/api/v1/closing_docs.py

Изменения:
- Line 5: from decimal import Decimal - УДАЛИТЬ
- Line 124: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 250: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 308: Decimal(0.00) -> 0.0
- Line 321: Decimal(0.00) -> 0.0
- Line 447-448: Decimal(0.00) -> 0.0
- Line 451: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 472: .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~9 строк + 1 import

---
## ФАЙЛ 21: backend/app/api/v1/drivers.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 92: Decimal(150000.00) -> 150000.0
- Line 110: Decimal(10.00) -> 10.0, Decimal(0.00) -> 0.0
- Line 170: Decimal(150000.00) -> 150000.0
- Line 205: Decimal(10.00) -> 10.0, Decimal(0.00) -> 0.0
- Line 301: Decimal(10.00) -> 10.0, Decimal(0.00) -> 0.0
- Line 446-451: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 450: .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~10 строк + 1 import

---
## ФАЙЛ 22: backend/app/api/v1/branches.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 84: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 173: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 218: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 348: sum(..., Decimal(0.00)) -> sum(..., 0.0)

Итого: ~5 строк + 1 import

---
## ФАЙЛ 23: backend/app/api/v1/maintenance.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 46: Decimal(0.0) -> 0.0
- Line 105: Decimal(0.0) -> 0.0
- Line 115: Decimal(0.0) -> 0.0
- Line 204: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 247: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 256: Decimal(0.0) -> 0.0
- Line 258: Decimal(250.0) -> 250.0

Итого: ~8 строк + 1 import

---
## ФАЙЛ 24: backend/app/api/v1/telemetry.py

Изменения:
- Line 4: from decimal import Decimal - УДАЛИТЬ
- Line 34-37: can_engine_hours, gps_mileage_km, dut_fuel_consumed_l,
  dut_fuel_drained_l - default=Decimal(0.00) -> default=0.0
- Line 201: Decimal(str(...)) -> float(...), Decimal(15.0) -> 15.0
- Line 216: Decimal(65.00) -> 65.0, .quantize(Decimal(0.01)) -> round(..., 2)
- Line 224: Decimal(0.00) -> 0.0
- Line 226: Decimal(65.00) -> 65.0, .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~8 строк + 1 import

---
## ФАЙЛ 25: backend/app/api/v1/chat.py

Изменения:
- Line 5: from decimal import Decimal - УДАЛИТЬ
- Line 78: Decimal(3400.00) -> 3400.0
- Line 392: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 394-395: Decimal(0.00) -> 0.0

Итого: ~5 строк + 1 import

---
## ФАЙЛ 26: backend/app/api/v1/rentals.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 92: Decimal(0.0) -> 0.0
- Line 94: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 95: Decimal(0.00) -> 0.0

Итого: ~4 строки + 1 import

---
## ФАЙЛ 27: backend/app/api/v1/subrent.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 337: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 373: Decimal(0.00) -> 0.0
- Line 425: Decimal(0.00) -> 0.0
- Line 448: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 469: Decimal(0.00) -> 0.0

Итого: ~6 строк + 1 import

---
## ФАЙЛ 28: backend/app/api/v1/driver_bot.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 183: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 254-256: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 257: Decimal(0.00) -> 0.0

Итого: ~5 строк + 1 import

---
## ФАЙЛ 29: backend/app/api/v1/exchange_excel.py

Изменения:
- Line 4: from decimal import Decimal - УДАЛИТЬ
- Line 243: Decimal(str(...)) -> float(...), Decimal(0.0) -> 0.0

Итого: ~2 строки + 1 import

---
## ФАЙЛ 30: backend/app/services/timesheets_service.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 31: _parse_time_diff_hours - return Decimal(0.00) -> return 0.0
- Line 33: Decimal(0.00) -> 0.0
- Line 39: Decimal(diff_min) / Decimal(60) -> float(diff_min) / 60.0
- Line 39: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 42: Decimal(0.00) -> 0.0
- Line 182: Decimal(0.00) -> 0.0
- Line 188-189: Decimal(700.00) -> 700.0, Decimal(550.00) -> 550.0
- Line 189: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 191: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 193: Decimal(0.00) -> 0.0
- Line 200: Decimal(24) -> 24.0
- Line 205: Decimal(1.2) -> 1.2
- Line 210: Decimal(2) -> 2.0
- Line 282: Decimal(65.00) -> 65.0, .quantize(Decimal(0.01)) -> round(..., 2)
- Line 286: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 287: Decimal(0.0) -> 0.0
- Line 288: Decimal(0.0) -> 0.0
- Line 290: Decimal(0.00) -> 0.0
- Line 357: Decimal(15000.00) -> 15000.0
- Line 361: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 371: Decimal(0.00) -> 0.0, Decimal(65.00) -> 65.0
- Line 438-439: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 441: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 450: .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~28 строк + 1 import

---
## ФАЙЛ 31: backend/app/services/closing_docs_service.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 32: def calculate_vat(total_amount: Decimal, ...) -> Decimal:
  -> def calculate_vat(total_amount: float, ...) -> float:
- Line 34: Decimal(20) / Decimal(120) -> 20.0 / 120.0
- Line 34: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 35: Decimal(0.00) -> 0.0
- Line 237: Decimal(0.00) -> 0.0
- Line 238: Decimal(0.00) -> 0.0

Итого: ~7 строк + 1 import

---
## ФАЙЛ 32: backend/app/services/analytics_service.py

Изменения:
- Line 1: from decimal import Decimal - УДАЛИТЬ
- Line 24: Decimal(100) -> 100.0, .quantize(Decimal(0.1)) -> round(..., 1)
- Line 77: Decimal(max(1, ...)) -> float(max(1, ...))
- Line 79-80: Decimal(0.00) -> 0.0
- Line 86-97: sum(..., Decimal(0.0)) -> sum(..., 0.0)
- Line 99-100: Decimal(0.00) -> 0.0
- Line 107: sum(..., Decimal(0.00)) -> sum(..., 0.0)
- Line 113-114: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 149-152: .quantize(Decimal(0.01)) -> round(..., 2)
- Line 158: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 163: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 170-180: sum(..., Decimal(0.0)) -> sum(..., 0.0)
- Line 191-200: sum(..., Decimal(0.0)) -> sum(..., 0.0)
- Line 208: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 210: .quantize(Decimal(0.1)) -> round(..., 1)
- Line 213-216: .quantize(Decimal(0.01)) -> round(..., 2)

Итого: ~25 строк + 1 import

---
## ФАЙЛ 33: backend/app/services/serializers.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 47: Decimal(0.00) -> 0.0
- Line 48: Decimal(0.00) -> 0.0
- Line 49: Decimal(0.00) -> 0.0
- Line 237: Decimal(150000.00) -> 150000.0

Итого: ~5 строк + 1 import

---
## ФАЙЛ 34: backend/app/services/crm_service.py

Изменения:
- Line 3: from decimal import Decimal - УДАЛИТЬ
- Line 183: Decimal(0.00) -> 0.0

Итого: ~2 строки + 1 import

---
## ФАЙЛ 35: backend/app/services/branch_cascade.py

Изменения:
- Line 2: from decimal import Decimal - УДАЛИТЬ
- Line 48: Decimal(0.00) -> 0.0
- Line 59: sum(..., Decimal(0.00)) -> sum(..., 0.0)

Итого: ~3 строки + 1 import

---
## ИТОГОВАЯ СВОДКА

### Всего файлов для изменения: 35

### Разбивка по категориям:

#### Модели (models/) - 10 файлов, ~95 строк
1. fleet.py - ~20 строк
2. erp.py - ~15 строк
3. crm.py - ~8 строк
4. forms.py - ~20 строк
5. driver.py - ~8 строк
6. branch.py - ~5 строк
7. maintenance.py - ~8 строк
8. customer.py - ~6 строк
9. audit.py - ~5 строк
10. subrent.py - ~7 строк

#### Схемы (schemas/) - 8 файлов, ~110 строк
11. maintenance_subrent.py - ~35 строк
12. crm_erp.py - ~30 строк
13. timesheets.py - ~15 строк
14. fleet.py - ~18 строк
15. branches.py - ~4 строки
16. admin_legal.py - ~6 строк
17. drivers.py - ~9 строк

#### API (api/v1/) - 11 файлов, ~70 строк
18. analytics.py - ~25 строк
19. crm.py - ~6 строк
20. closing_docs.py - ~9 строк
21. drivers.py - ~10 строк
22. branches.py - ~5 строк
23. maintenance.py - ~8 строк
24. telemetry.py - ~8 строк
25. chat.py - ~5 строк
26. rentals.py - ~4 строки
27. subrent.py - ~6 строк
28. driver_bot.py - ~5 строк
29. exchange_excel.py - ~2 строки

#### Сервисы (services/) - 6 файлов, ~55 строк
30. timesheets_service.py - ~28 строк
31. closing_docs_service.py - ~7 строк
32. analytics_service.py - ~25 строк
33. serializers.py - ~5 строк
34. crm_service.py - ~2 строки
35. branch_cascade.py - ~3 строки

### Итого: ~330 строк для изменения

### Порядок выполнения (приоритетность):

### Шаг 1: Модели (models/)
- Заменить Decimal->float, Numeric->Float в SQLAlchemy моделях
- Удалить from decimal import Decimal

### Шаг 2: Схемы (schemas/)
- Заменить Decimal->float в Pydantic схемах
- Удалить from decimal import Decimal

### Шаг 3: API (api/v1/)
- Заменить Decimal literals на float
- Заменить .quantize() на round()
- Заменить sum(..., Decimal(...)) на sum(..., 0.0)

### Шаг 4: Сервисы (services/)
- Заменить Decimal literals на float
- Заменить .quantize() на round()
- Обновить сигнатуры функций (Decimal->float)

### Шаг 5: Проверка
- Запустить приложение и проверить все эндпоинты
- Проверить frontend (TypeScript типы)
- Убедиться что все расчеты корректны

---
## ДОПОЛНИТЕЛЬНО: Frontend TypeScript файлы

После замены Decimal->float на бэкенде, нужно обновить TypeScript типы:

### src/types/
- Все поля с Decimal -> number
- decimal.Decimal -> number | null

### src/services/api.ts
- Проверить что все числовые поля сериализуются корректно
- Убедиться что round() на бэкенде дает совместимые числа

### src/components/
- Проверить форматирование чисел (Intl.NumberFormat)
- Убедиться что Decimal.toPrecision() заменен на number.toFixed()

---

## ВАЖНЫЕ ПРЕДУПРЕЖДЕНИЯ

1. round() в Python vs quantize():
   round(1.5, 2) == 1.5 (float)
   Decimal(1.5).quantize(Decimal(0.01)) == 1.50 (Decimal)
   При сериализации в JSON оба дают одинаковый результат

2. Суммирование float:
   sum([0.1, 0.2]) == 0.30000000000000004
   sum([Decimal(0.1), Decimal(0.2)]) == Decimal(0.3)
   Рекомендуется round(sum(...), 2) для финансовых полей

3. JSON сериализация:
   float(1.5) -> 1.5 в JSON
   Decimal(1.50) -> 1.5 через json.dumps()
   Разницы нет, frontend получает одинаковые числа

4. PostgreSQL изменения:
   Numeric(14, 2) -> Float8 (double precision)
   Float8 имеет 15 значащих цифр - достаточно для аналитики
   Нужно создать Alembic-миграцию для изменения типов колонок

---
