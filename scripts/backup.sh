#!/bin/bash
# =============================================================================
# SpecialTech AI ERP — PostgreSQL Backup Script
# =============================================================================
# Использовать:
#   docker exec st-erp-postgres /app/scripts/backup.sh
# Или добавить в cron на хост-машине:
#   0 2 * * * /path/to/backup.sh >> /var/log/erp-backup.log 2>&1
# =============================================================================

set -euo pipefail

# ── Configuration ────────────────────────────────────────────────────────────
BACKUP_DIR="${BACKUP_DIR:-/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"
COMPRESS="${COMPRESS:-true}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_NAME="${POSTGRES_DB:-buildingmachinedb}"
DB_USER="${POSTGRES_USER:-postgres}"

# ── Create backup directory ─────────────────────────────────────────────────
mkdir -p "${BACKUP_DIR}"

# ── Backup filename ─────────────────────────────────────────────────────────
BACKUP_FILE="${BACKUP_DIR}/postgres_backup_${TIMESTAMP}.sql"

echo "[$(date)] Starting backup of ${DB_NAME}..."

# ── Run pg_dump ─────────────────────────────────────────────────────────────
if [ "${COMPRESS}" = "true" ]; then
    BACKUP_FILE="${BACKUP_FILE}.gz"
    pg_dump -U "${DB_USER}" -d "${DB_NAME}" --no-owner --no-privileges \
        | gzip > "${BACKUP_FILE}"
    echo "[$(date)] Backup created: ${BACKUP_FILE}"
    echo "[$(date)] Size: $(du -h "${BACKUP_FILE}" | cut -f1)"
else
    pg_dump -U "${DB_USER}" -d "${DB_NAME}" --no-owner --no-privileges \
        > "${BACKUP_FILE}"
    echo "[$(date)] Backup created: ${BACKUP_FILE}"
    echo "[$(date)] Size: $(du -h "${BACKUP_FILE}" | cut -f1)"
fi

# ── Cleanup old backups ─────────────────────────────────────────────────────
echo "[$(date)] Removing backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "postgres_backup_*.sql*" -mtime +"${RETENTION_DAYS}" -delete 2>/dev/null || true

echo "[$(date)] Backup completed successfully."
