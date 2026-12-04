# ==============================================================================
# DEPRECATED — DO NOT USE
# ==============================================================================
# This script is a duplicate of the Alembic migration:
#   backend/alembic/versions/0001_float_migration.py
#
# Use Alembic instead:
#   cd backend && alembic upgrade head
#
# This file is kept only as a last-resort fallback. It will be removed
# after the Alembic migration has been verified on production.
# ==============================================================================

"""Direct migration: DECIMAL -> DOUBLE PRECISION (DEPRECATED)

Executes ALTER TABLE directly to avoid Alembic async view dependency issues.
"""
import psycopg2
import psycopg2.extras
import os

# Get DB URL from env or use default
db_url = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/buildingmachinedb"
)

# Parse simple URL
from urllib.parse import urlparse
parsed = urlparse(db_url)
host = parsed.hostname or "localhost"
port = parsed.port or 5432
dbname = parsed.path.lstrip("/")
user = parsed.username or "postgres"
password = parsed.password or "postgres"

tables_columns = [
    ("fleet", "equipment", [
        "purchase_price", "current_value", "current_hours", "month_hours",
        "mileage_km_month", "hourly_rate", "fuel_rate_hour", "fuel_cost_month",
        "driver_salary_month", "repair_cost_month", "transport_cost_month",
        "subcontract_cost_month", "overheads_allocated", "revenue_month",
        "downtime_hours_month", "next_maintenance_in_hours",
    ]),
    ("fleet", "equipment_tariffs", [
        "hourly_rate_rub", "shift_rate_rub", "fuel_norm_l_hour",
    ]),
    ("fleet", "equipment_telemetry_daily", [
        "can_engine_hours", "gps_mileage_km", "dut_fuel_consumed_l",
        "dut_fuel_drained_l",
    ]),
    ("erp", "contracts", ["amount_rub", "dispute_amount_rub"]),
    ("erp", "legal_disputes", ["claim_amount_rub"]),
    ("erp", "rental_orders", [
        "actual_hours", "closed_volume_hours", "hourly_rate",
        "paid_amount", "total_amount",
    ]),
    ("erp", "cost_allocations_monthly", [
        "revenue_rub", "fuel_cost_rub", "driver_salary_rub",
        "repair_cost_rub", "transport_cost_rub", "subcontract_cost_rub",
        "overheads_allocated_rub",
    ]),
    ("crm", "deals", [
        "hourly_rate_agreed", "estimated_amount", "debt_amount",
        "paid_amount", "closed_shift_hours_total", "closed_volume_hours",
    ]),
    ("crm", "deal_shift_logs", ["hours"]),
    ("forms", "shift_reports", [
        "relocation_hours", "start_hours", "end_hours", "work_hours",
        "downtime_hours", "mileage_km", "fuel_liters_added",
        "fuel_hourly_calculated", "payment_amount_rub",
        "subcontract_cost_rub", "calculated_salary",
    ]),
    ("forms", "waybills", [
        "odometer_start_km", "odometer_end_km", "fuel_start_l",
        "fuel_refueled_l", "fuel_end_l",
    ]),
    ("forms", "closing_documents", [
        "quantity", "rate_rub", "total_amount_rub", "vat_amount_rub",
        "paid_amount_rub",
    ]),
    ("forms", "work_act_items", ["quantity", "rate_rub", "line_amount_rub"]),
    ("driver", "driver_timesheet_days", ["worked_hours"]),
    ("driver", "driver_cards", ["monthly_limit_rub"]),
    ("driver", "driver_card_transactions", ["liters", "amount_rub"]),
    ("driver", "driver_payroll_monthly", [
        "total_hours", "accrued_salary_rub", "card_balance_rub",
        "fuel_discrepancy_rub",
    ]),
    ("branch", "branch_fixed_overheads", ["monthly_amount_rub"]),
    ("branch", "branch_overhead_details", ["amount_rub"]),
    ("branch", "branch_period_ledgers", ["planned_revenue_rub"]),
    ("maintenance", "service_schedules", [
        "interval_hours", "last_service_hours", "next_service_hours",
        "warning_threshold_hours",
    ]),
    ("maintenance", "maintenance_logs", [
        "engine_hours_at_service", "parts_cost", "labor_cost",
        "downtime_hours",
    ]),
    ("maintenance", "spare_parts_usage", ["quantity", "total_cost_rub"]),
    ("customer", "clients", ["credit_limit", "current_debt"]),
    ("customer", "construction_sites", ["geo_lat", "geo_lng"]),
    ("customer", "client_balances_monthly", [
        "opening_debt_rub", "accrued_rub", "paid_rub", "closing_debt_rub",
    ]),
    ("audit", "anomaly_alerts", ["impact_rubles"]),
    ("audit", "fuel_audit_logs", [
        "norm_liters", "fact_liters", "deviation_rub",
    ]),
    ("subrent", "subrent_contracts", ["hourly_cost_rub"]),
    ("subrent", "subrent_equipment", [
        "purchase_hourly_rate_rub", "target_margin_delta_rub",
    ]),
    ("subrent", "subrent_shifts", ["worked_hours", "subcontract_cost_rub"]),
    ("subrent", "subrent_settlements", ["accrued_rub", "paid_rub"]),
]

def main():
    conn = psycopg2.connect(
        host=host, port=port, dbname=dbname, user=user, password=password
    )
    conn.autocommit = True
    cur = conn.cursor()
    
    total = 0
    errors = []
    
    for schema, table, columns in tables_columns:
        for col in columns:
            try:
                cur.execute(
                    f"ALTER TABLE {schema}.{table} ALTER COLUMN {col} TYPE DOUBLE PRECISION"
                )
                total += 1
            except Exception as e:
                errors.append(f"  {schema}.{table}.{col}: {e}")
    
    print(f"Completed: {total} columns converted to DOUBLE PRECISION")
    if errors:
        print(f"\nErrors ({len(errors)}):")
        for err in errors:
            print(err)
    else:
        print("All columns converted successfully!")
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
