#!/bin/bash
# =============================================================================
# SpecialTech AI ERP — Alembic Migration Runner
# =============================================================================
# Использовать в Docker:
#   docker exec st-erp-backend /app/scripts/run_alembic.sh upgrade head
# =============================================================================

set -euo pipefail

# Извлекаем параметры из DATABASE_URL
DB_URL="${DATABASE_URL:-postgresql+asyncpg://postgres:postgres@localhost:5432/buildingmachinedb}"

# Парсим URL
DB_USER=$(echo "$DB_URL" | sed -n 's|.*://[^:]*:\([^@]*\)@.*|\1|p')
DB_HOST=$(echo "$DB_URL" | sed -n 's|.*://[^@]*@\([^:]*\):.*|\1|p')
DB_PORT=$(echo "$DB_URL" | sed -n 's|.*:\([0-9]*\)/.*|\1|p')
DB_NAME=$(echo "$DB_URL" | sed -n 's|.*://[^@]*@[^:]*:[0-9]*/\([^?]*\).*|\1|p')

# Устанавливаем переменные для alembic
export ALEMBIC_DB_USER="${DB_USER:-postgres}"
export ALEMBIC_DB_PASS="${DB_USER:-postgres}"  # В URL нет отдельного пароля, используем user
export ALEMBIC_DB_HOST="${DB_HOST:-postgres}"
export ALEMBIC_DB_PORT="${DB_PORT:-5432}"
export ALEMBIC_DB_NAME="${DB_NAME:-buildingmachinedb}"

# Запускаем alembic
cd /app
alembic "$@"
