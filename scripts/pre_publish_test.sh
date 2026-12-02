#!/bin/bash
# =============================================================================
# SpecialTech AI ERP — Pre-Publication Test Script
# =============================================================================
# Запуск: bash scripts/pre_publish_test.sh
# Проверяет:
#   1. Docker services healthy
#   2. Backend API endpoints
#   3. Database connectivity
#   4. Redis connectivity
#   5. Frontend build
#   6. Security headers
# =============================================================================

set -euo pipefail

PASS=0
FAIL=0
WARN=0

pass() { echo -e "\033[32m✅ PASS\033[0m: $1"; ((PASS++)); }
fail() { echo -e "\033[31m❌ FAIL\033[0m: $1"; ((FAIL++)); }
warn() { echo -e "\033[33m⚠️  WARN\033[0m: $1"; ((WARN++)); }

echo "============================================"
echo "SpecialTech AI ERP — Pre-Publication Test"
echo "============================================"
echo ""

# ── 1. Docker Services ──────────────────────────────────────────────────────
echo "📦 Checking Docker services..."

if docker compose ps | grep -q "st-erp-postgres.*healthy"; then
    pass "PostgreSQL is healthy"
else
    fail "PostgreSQL is not healthy or not running"
fi

if docker compose ps | grep -q "st-erp-redis.*Up"; then
    pass "Redis is running"
else
    warn "Redis is not running (will use fallback)"
fi

if docker compose ps | grep -q "st-erp-backend.*Up"; then
    pass "Backend is running"
else
    fail "Backend is not running"
fi

# ── 2. Backend API ──────────────────────────────────────────────────────────
echo ""
echo "🔌 Checking Backend API endpoints..."

# Health check
if curl -sf http://localhost:8000/api/v1/health > /dev/null; then
    pass "Health endpoint responds"
else
    fail "Health endpoint not responding"
fi

# Readiness check
if curl -sf http://localhost:8000/api/v1/health/ready > /dev/null; then
    pass "Readiness endpoint responds"
else
    fail "Readiness endpoint not responding"
fi

# Check Redis in readiness
REDIS_STATUS=$(curl -sf http://localhost:8000/api/v1/health/ready 2>/dev/null | python3 -c "import sys,json; print(json.load(sys.stdin)['checks'].get('redis','unknown'))" 2>/dev/null || echo "unknown")
if [ "$REDIS_STATUS" = "ok" ]; then
    pass "Redis connected to backend"
elif [ "$REDIS_STATUS" = "degraded" ]; then
    warn "Redis connected but degraded"
else
    warn "Redis status unknown"
fi

# ── 3. Database ─────────────────────────────────────────────────────────────
echo ""
echo "🗄️  Checking Database..."

DB_CHECK=$(docker exec st-erp-postgres psql -U postgres -d buildingmachinedb -c "SELECT count(*) FROM pg_tables WHERE schemaname IN ('fleet','crm','erp','audit','branch','customer','driver','forms','rag','subrent');" 2>/dev/null | tail -1 | tr -d ' ')
if [ "$DB_CHECK" -gt 0 ] 2>/dev/null; then
    pass "Database has $DB_CHECK tables"
else
    fail "Database tables check failed"
fi

# Check indexes
INDEX_COUNT=$(docker exec st-erp-postgres psql -U postgres -d buildingmachinedb -c "SELECT count(*) FROM pg_indexes WHERE schemaname IN ('fleet','crm','erp','audit','branch','customer','driver','forms','rag','subrent');" 2>/dev/null | tail -1 | tr -d ' ')
if [ "$INDEX_COUNT" -gt 10 ] 2>/dev/null; then
    pass "Database has $INDEX_COUNT indexes"
else
    warn "Database has only $INDEX_COUNT indexes (expected 40+)"
fi

# ── 4. Frontend ─────────────────────────────────────────────────────────────
echo ""
echo "🌐 Checking Frontend..."

if [ -d "dist" ] && [ -f "dist/index.html" ]; then
    pass "Frontend build exists"
else
    warn "Frontend not built (run: npm run build)"
fi

# ── 5. Security ─────────────────────────────────────────────────────────────
echo ""
echo "🔒 Checking Security..."

# Check CORS
CORS_ORIGINS=$(grep -A1 "cors_origins" backend/app/core/config.py | tail -1 | grep -c '"\*"' || echo "0")
if [ "$CORS_ORIGINS" -eq 0 ]; then
    pass "CORS wildcard '*' removed"
else
    fail "CORS still has wildcard '*'"
fi

# Check JWT secret
if grep -q "JWT_SECRET_KEY.*CHANGE_ME" .env 2>/dev/null || grep -q "JWT_SECRET_KEY.*CHANGE_ME" backend/.env 2>/dev/null; then
    warn "JWT_SECRET_KEY still has default value"
else
    pass "JWT_SECRET_KEY changed from default"
fi

# Check POSTGRES_PASSWORD
if grep -q "POSTGRES_PASSWORD.*CHANGE_ME" .env 2>/dev/null || grep -q "POSTGRES_PASSWORD.*CHANGE_ME" docker-compose.yml 2>/dev/null; then
    warn "POSTGRES_PASSWORD still has default value"
else
    pass "POSTGRES_PASSWORD changed from default"
fi

# ── 6. Files ────────────────────────────────────────────────────────────────
echo ""
echo "📁 Checking Files..."

if [ -f "scripts/backup.sh" ]; then
    pass "Backup script exists"
else
    fail "Backup script missing"
fi

if [ -f "db/indexes.sql" ]; then
    pass "Indexes SQL exists"
else
    fail "Indexes SQL missing"
fi

if [ -f "scripts/run_alembic.sh" ]; then
    pass "Alembic runner script exists"
else
    warn "Alembic runner script missing"
fi

# ── Summary ─────────────────────────────────────────────────────────────────
echo ""
echo "============================================"
echo "RESULTS:"
echo -e "  \033[32m✅ Passed: $PASS\033[0m"
echo -e "  \033[31m❌ Failed: $FAIL\033[0m"
echo -e "  \033[33m⚠️  Warnings: $WARN\033[0m"
echo "============================================"

if [ $FAIL -gt 0 ]; then
    echo -e "\033[31m❌ TESTS FAILED — Do NOT publish!\033[0m"
    exit 1
elif [ $WARN -gt 0 ]; then
    echo -e "\033[33m⚠️  WARNINGS PRESENT — Review before publishing\033[0m"
    exit 0
else
    echo -e "\033[32m✅ ALL TESTS PASSED — Ready to publish!\033[0m"
    exit 0
fi
