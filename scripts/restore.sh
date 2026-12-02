#!/bin/bash
# =============================================================================
# SpecialTech AI ERP — PostgreSQL Restore Script
# =============================================================================
# Использовать:
#   docker exec -i st-erp-postgres /app/scripts/restore.sh < backup.sql.gz
# Или:
#   zcat /path/to/backup.sql.gz | docker exec -i st-erp-postgres /app/scripts/restore.sh
# =============================================================================

set -euo pipefail

DB_NAME="${POSTGRES_DB:-buildingmachinedb}"
DB_USER="${POSTGRES_USER:-postgres}"

echo "[$(date)] Starting restore of ${DB_NAME}..."

# ── Detect compression ──────────────────────────────────────────────────────
if file - | grep -q gzip; then
    echo "[$(date)] Detected gzip compression, decompressing..."
    gunzip -c | psql -U "${DB_USER}" -d "${DB_NAME}"
else
    psql -U "${DB_USER}" -d "${DB_NAME}"
fi

echo "[$(date)] Restore completed."
