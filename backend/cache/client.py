"""
NutriSync AI — Redis Cache Client
Connection URL and password come from .env (never hardcoded).
"""

from typing import Optional
import redis.asyncio as aioredis
from loguru import logger
from config import get_settings

settings = get_settings()

_redis: Optional[aioredis.Redis] = None
_mock_mode: bool = False

# Default TTLs (seconds)
TTL_FOOD_ITEM     = 60 * 60 * 24   # 24 h  — food data is stable
TTL_METABOLIC     = 60 * 15        # 15 min — bio state refreshes frequently
TTL_MEAL_SUMMARY  = 60 * 60        # 1 h
TTL_NUDGE         = 60 * 5         # 5 min — nudges are time-sensitive


async def init_cache() -> None:
    """Open the Redis connection on application startup."""
    global _redis, _mock_mode
    logger.info("🔴 Connecting to Redis...")
    try:
        _redis = aioredis.from_url(
            settings.redis_url,
            password=settings.redis_password or None,
            encoding="utf-8",
            decode_responses=True,
        )
        await _redis.ping()
        logger.info("✅ Redis connection ready")
    except Exception as e:
        logger.error(f"❌ Redis connection failed: {e}. Switching to MOCK MODE.")
        _mock_mode = True


async def close_cache() -> None:
    """Close the Redis connection on shutdown."""
    global _redis
    if _redis:
        await _redis.aclose()
        logger.info("🔴 Redis connection closed")


def get_cache() -> Optional[aioredis.Redis]:
    if _mock_mode:
        return None
    if _redis is None:
        raise RuntimeError("Redis not initialised — call init_cache() first")
    return _redis


# ── Convenience helpers ───────────────────────────────────────────────────────

async def cache_get(key: str) -> Optional[str]:
    if _mock_mode: return None
    return await get_cache().get(key)


async def cache_set(key: str, value: str, ttl: int = TTL_FOOD_ITEM) -> None:
    if _mock_mode: return
    await get_cache().set(key, value, ex=ttl)


async def cache_delete(key: str) -> None:
    if _mock_mode: return
    await get_cache().delete(key)
