from contextlib import asynccontextmanager
import logging

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.database import engine, get_db
from app.middleware.logging import setup_logging
from app.middleware.request_id import RequestIdMiddleware
from app.middleware.rate_limit import RateLimitMiddleware

settings = get_settings()

# Configure structured logging
setup_logging("INFO" if settings.app_env == "production" else "DEBUG")
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="SpecialTech AI ERP — FastAPI + PostgreSQL 17 backend (2-contour branch isolation & 5-link driver accountability)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
)

# Production middleware (order matters: outer to inner)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(RateLimitMiddleware, rate_limit=100, rate_window=60)

app.include_router(api_v1_router)
app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")


@app.get("/api/v1/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)) -> dict:
    """Liveness probe — просто проверяет, жив ли процесс."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
    }


@app.get("/api/v1/health/ready", tags=["Health"])
async def readiness_check(db: AsyncSession = Depends(get_db)) -> dict:
    """Readiness probe — проверяет все критичные зависимости."""
    checks = {}

    # 1. PostgreSQL
    db_ok = False
    try:
        res = await db.execute(text("SELECT 1"))
        db_ok = res.scalar_one() == 1
    except Exception:
        db_ok = False
    checks["database"] = "ok" if db_ok else "error"

    # 2. Redis (optional — degraded if unavailable)
    redis_ok = False
    try:
        from app.services.redis_cache import is_redis_available
        redis_ok = await is_redis_available()
    except Exception:
        redis_ok = False
    checks["redis"] = "ok" if redis_ok else "degraded"

    # Итоговый статус
    all_ok = all(v == "ok" for v in checks.values())
    return {
        "status": "ok" if all_ok else ("degraded" if redis_ok else "error"),
        "checks": checks,
    }


dist_root = settings.dist_path
dist_index = dist_root / "index.html"
dist_assets = dist_root / "assets"
if dist_assets.is_dir():
    app.mount("/assets", StaticFiles(directory=str(dist_assets)), name="spa-assets")


@app.get("/{full_path:path}", include_in_schema=False)
async def serve_spa_offline(full_path: str):
    if full_path.startswith(("api/", "uploads/")) or full_path in ("api", "uploads"):
        raise HTTPException(status_code=404, detail="Not Found")
    if not dist_index.is_file():
        return {
            "service": settings.app_name,
            "mode": "api_only",
            "hint": "Выполните 'npm run build' в корне проекта, чтобы FastAPI отдавал интерфейс локально без Node.js.",
        }
    if full_path:
        candidate = (dist_root / full_path).resolve()
        try:
            candidate.relative_to(dist_root)
            if candidate.is_file():
                return FileResponse(str(candidate))
        except ValueError:
            raise HTTPException(status_code=404, detail="Not Found")
    return FileResponse(str(dist_index))
