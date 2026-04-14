"""
Router: Health Check
GET /api/v1/health — liveness probe
GET /api/v1/health/ready — readiness probe (checks DB + Redis)
"""

from fastapi import APIRouter, HTTPException
from loguru import logger
from db.client import get_pool
from cache.client import get_cache

router = APIRouter(prefix="/health")


@router.get("", summary="Liveness probe")
async def liveness():
    return {"status": "alive"}


@router.get("/ready", summary="Readiness probe — checks DB + Redis")
async def readiness():
    results: dict = {}

    # Check PostgreSQL
    try:
        pool = get_pool()
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        results["database"] = "ok"
    except Exception as exc:
        logger.error(f"DB health check failed: {exc}")
        results["database"] = f"error: {exc}"

    # Check Redis
    try:
        cache = get_cache()
        await cache.ping()
        results["cache"] = "ok"
    except Exception as exc:
        logger.error(f"Redis health check failed: {exc}")
        results["cache"] = f"error: {exc}"

    all_ok = all(v == "ok" for v in results.values())
    if not all_ok:
        raise HTTPException(status_code=503, detail=results)

    return {"status": "ready", "checks": results}
