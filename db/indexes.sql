-- =============================================================================
-- SpecialTech AI ERP — Database Indexes for Production
-- =============================================================================
-- Запустить:
--   docker exec -i st-erp-postgres psql -U postgres -d buildingmachinedb < indexes.sql
-- =============================================================================

-- ── Fleet Schema ────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_fleet_equipment_branch_id ON fleet.equipment(branch_id);
CREATE INDEX IF NOT EXISTS idx_fleet_equipment_status ON fleet.equipment(status);
CREATE INDEX IF NOT EXISTS idx_fleet_equipment_type ON fleet.equipment(equipment_type);
CREATE INDEX IF NOT EXISTS idx_fleet_telemetry_daily_equipment_date ON fleet.equipment_telemetry_daily(equipment_id, doc_date);
CREATE INDEX IF NOT EXISTS idx_fleet_telemetry_daily_branch_date ON fleet.equipment_telemetry_daily(branch_id, doc_date);

-- ── CRM Schema ──────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_crm_deals_branch_id ON crm.deals(branch_id);
CREATE INDEX IF NOT EXISTS idx_crm_deals_stage ON crm.deals(stage);
CREATE INDEX IF NOT EXISTS idx_crm_deals_archived_at ON crm.deals(archived_at) WHERE archived_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_crm_communications_branch_id ON crm.client_communications(branch_id);
CREATE INDEX IF NOT EXISTS idx_crm_communications_deal_id ON crm.client_communications(deal_id);
CREATE INDEX IF NOT EXISTS idx_crm_stage_history_deal_id ON crm.deal_stage_history(deal_id);

-- ── ERP Schema ──────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_erp_contracts_branch_id ON erp.contracts(branch_id);
CREATE INDEX IF NOT EXISTS idx_erp_contracts_counterparty ON erp.contracts(counterparty);
CREATE INDEX IF NOT EXISTS idx_erp_contracts_status ON erp.contracts(status);
CREATE INDEX IF NOT EXISTS idx_erp_contracts_doc_date ON erp.contracts(doc_date);
CREATE INDEX IF NOT EXISTS idx_erp_rental_orders_branch_id ON erp.rental_orders(branch_id);
CREATE INDEX IF NOT EXISTS idx_erp_rental_orders_status ON erp.rental_orders(status);
CREATE INDEX IF NOT EXISTS idx_erp_rental_orders_deal_id ON erp.rental_orders(deal_id);
CREATE INDEX IF NOT EXISTS idx_erp_rental_orders_doc_date ON erp.rental_orders(doc_date);
CREATE INDEX IF NOT EXISTS idx_erp_closing_docs_branch_id ON erp.closing_documents(branch_id);
CREATE INDEX IF NOT EXISTS idx_erp_closing_docs_kind ON erp.closing_documents(kind);
CREATE INDEX IF NOT EXISTS idx_erp_closing_docs_doc_number ON erp.closing_documents(doc_number);
CREATE INDEX IF NOT EXISTS idx_erp_legal_history_document_id ON erp.legal_history(document_id);
CREATE INDEX IF NOT EXISTS idx_erp_legal_history_created_at ON erp.legal_history(created_at);
CREATE INDEX IF NOT EXISTS idx_erp_notifications_branch_id ON erp.status_notifications(branch_id);
CREATE INDEX IF NOT EXISTS idx_erp_notifications_is_read ON erp.status_notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_erp_notifications_created_at ON erp.status_notifications(created_at);
CREATE INDEX IF NOT EXISTS idx_erp_notifications_category ON erp.status_notifications(category);

-- ── Audit Schema ────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_audit_anomalies_branch_id ON audit.anomaly_alerts(branch_id);
CREATE INDEX IF NOT EXISTS idx_audit_anomalies_resolved ON audit.anomaly_alerts(resolved);
CREATE INDEX IF NOT EXISTS idx_audit_anomalies_created_at ON audit.anomaly_alerts(created_at);
CREATE INDEX IF NOT EXISTS idx_audit_fuel_logs_branch_id ON audit.fuel_audit_logs(branch_id);
CREATE INDEX IF NOT EXISTS idx_audit_fuel_logs_created_at ON audit.fuel_audit_logs(created_at);

-- ── Branch Schema ───────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_branch_sites_branch_id ON branch.construction_sites(branch_id);

-- ── Customer Schema ─────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_customer_clients_branch_id ON customer.clients(branch_id);
CREATE INDEX IF NOT EXISTS idx_customer_clients_type ON customer.clients(client_type);

-- ── Driver Schema ───────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_driver_bindings_driver_id ON driver.driver_equipment_bindings(driver_id);
CREATE INDEX IF NOT EXISTS idx_driver_bindings_equipment_id ON driver.driver_equipment_bindings(equipment_id);
CREATE INDEX IF NOT EXISTS idx_driver_timesheet_day_driver_date ON driver.driver_timesheet_days(driver_id, doc_date);
CREATE INDEX IF NOT EXISTS idx_driver_payroll_monthly_driver_month ON driver.driver_payroll_monthly(driver_id, period_year, period_month);

-- ── Forms Schema ────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_forms_shift_reports_branch_id ON forms.shift_reports(branch_id);
CREATE INDEX IF NOT EXISTS idx_forms_shift_reports_doc_date ON forms.shift_reports(doc_date);
CREATE INDEX IF NOT EXISTS idx_forms_shift_reports_equipment_id ON forms.shift_reports(equipment_id);
CREATE INDEX IF NOT EXISTS idx_forms_shift_reports_status ON forms.shift_reports(status);

-- ── RAG Schema ──────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_rag_knowledge_docs_category ON rag.knowledge_documents(category);
CREATE INDEX IF NOT EXISTS idx_rag_document_chunks_doc_id ON rag.document_chunks(document_id);

-- ── Subrent Schema ──────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_subrent_private_contractors_branch_id ON subrent.private_contractors(branch_id);
CREATE INDEX IF NOT EXISTS idx_subrent_equipment_branch_id ON subrent.equipment(branch_id);

-- ── Unique constraints for document numbers (per branch) ────────────────────
-- Closing documents already have (branch_id, kind, doc_number) unique constraint
-- This is correct — same doc_number can exist across different branches

-- ── Verify indexes created ──────────────────────────────────────────────────
SELECT schemaname, tablename, indexname 
FROM pg_indexes 
WHERE schemaname IN ('fleet', 'crm', 'erp', 'audit', 'branch', 'customer', 'driver', 'forms', 'rag', 'subrent')
ORDER BY schemaname, tablename, indexname;
