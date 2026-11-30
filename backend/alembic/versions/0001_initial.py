"""create initial schema — 12 domains, 56 tables, 22 enums, 3 views

Revision ID: 0001_initial
Revises: 
Create Date: 2026-01-01 00:00:00.000000

Полная схема SpecialTech AI ERP v2.1.0:
- 12 доменных схем: branch, customer, fleet, maintenance, driver, subrent,
  crm, erp, forms, audit, rag, meta
- 56 таблиц с foreign keys
- 22 ENUM типов
- 3 аналитических SQL view
"""

from alembic import op
import sqlalchemy as sa
import os

# revision identifiers
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def _read_schema_sql() -> str:
    """Read db/schema.sql relative to this migration file."""
    # Always use the absolute path from /app (Docker) or project root (dev)
    migration_file = os.path.abspath(__file__)
    # /app/alembic/versions/0001_initial.py → /app/db/schema.sql
    schema_path = os.path.join(os.path.dirname(migration_file), '..', '..', 'db', 'schema.sql')
    schema_path = os.path.normpath(schema_path)
    with open(schema_path, 'r', encoding='utf-8') as f:
        return f.read()


def upgrade() -> None:
    """Apply full schema from db/schema.sql."""
    sql = _read_schema_sql()
    
    # Execute the entire schema — it uses IF NOT EXISTS everywhere
    op.execute(sql)


def downgrade() -> None:
    """Drop all objects in reverse dependency order."""
    # Drop tables (reverse FK order)
    tables_reverse = [
        ('meta', 'table_registry'),
        ('meta', 'system_admin_config'),
        ('meta', 'role_access_policies'),
        ('meta', 'users'),
        ('rag', 'retrieval_logs'),
        ('rag', 'document_chunks'),
        ('rag', 'knowledge_documents'),
        ('audit', 'fuel_audit_logs'),
        ('audit', 'anomaly_alerts'),
        ('forms', 'work_act_items'),
        ('forms', 'closing_documents'),
        ('forms', 'waybills'),
        ('forms', 'shift_reports'),
        ('erp', 'status_notifications'),
        ('erp', 'status_notification_settings'),
        ('erp', 'onec_sync_logs'),
        ('erp', 'cost_allocations_monthly'),
        ('erp', 'rental_orders'),
        ('erp', 'legal_history'),
        ('erp', 'legal_disputes'),
        ('erp', 'contracts'),
        ('erp', 'accounting_subjects'),
        ('crm', 'max_customer_bot_configs'),
        ('crm', 'deal_confirmations'),
        ('crm', 'client_communications'),
        ('crm', 'deal_stage_history'),
        ('crm', 'deal_shift_logs'),
        ('crm', 'deals'),
        ('subrent', 'subrent_settlements'),
        ('subrent', 'subrent_shifts'),
        ('subrent', 'subrent_equipment'),
        ('subrent', 'subrent_contracts'),
        ('subrent', 'private_contractors'),
        ('driver', 'driver_payroll_monthly'),
        ('driver', 'driver_card_transactions'),
        ('driver', 'driver_cards'),
        ('driver', 'driver_timesheet_days'),
        ('driver', 'driver_equipment_bindings'),
        ('driver', 'drivers'),
        ('fleet', 'equipment_telemetry_daily'),
        ('fleet', 'equipment_telemetry_bindings'),
        ('fleet', 'equipment_tariffs'),
        ('fleet', 'equipment_categories'),
        ('fleet', 'equipment'),
        ('maintenance', 'spare_parts_usage'),
        ('maintenance', 'maintenance_logs'),
        ('maintenance', 'service_schedules'),
        ('customer', 'client_balances_monthly'),
        ('customer', 'construction_sites'),
        ('customer', 'client_contacts'),
        ('customer', 'clients'),
        ('branch', 'branch_period_ledgers'),
        ('branch', 'branch_overhead_details'),
        ('branch', 'branch_fixed_overheads'),
        ('branch', 'branch_document_flows'),
        ('branch', 'branches'),
    ]

    for schema, table in tables_reverse:
        try:
            op.execute(f'DROP TABLE IF EXISTS {schema}.{table} CASCADE')
        except Exception:
            pass

    # Drop schemas
    for schema in ['meta', 'rag', 'audit', 'forms', 'erp', 'crm', 'subrent',
                   'driver', 'fleet', 'maintenance', 'customer', 'branch']:
        try:
            op.execute(f'DROP SCHEMA IF EXISTS {schema} CASCADE')
        except Exception:
            pass

    # Drop enums
    enums = [
        'system_role_enum', 'page_access_level_enum', 'equipment_type_enum',
        'equipment_status_enum', 'equipment_ownership_enum', 'crm_stage_enum',
        'order_status_enum', 'shift_status_enum', 'payment_category_enum',
        'client_type_enum', 'accounting_subject_enum', 'overhead_category_enum',
        'closing_doc_kind_enum', 'invoice_status_enum', 'notification_category_enum',
        'sync_status_enum', 'maintenance_kind_enum', 'legal_doc_kind_enum',
        'legal_doc_status_enum', 'dispute_status_enum', 'payout_status_enum',
        'kb_category_enum',
    ]
    for enum_name in enums:
        try:
            op.execute(f'DROP TYPE IF EXISTS {enum_name}')
        except Exception:
            pass

    # Drop extensions
    for ext in ['citext', 'pgcrypto', 'uuid-ossp']:
        try:
            op.execute(f'DROP EXTENSION IF EXISTS "{ext}"')
        except Exception:
            pass
