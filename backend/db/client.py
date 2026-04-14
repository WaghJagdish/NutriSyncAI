"""
NutriSync AI — Supabase / AsyncPG Database Client
All connection details come from config.py (sourced from .env).
"""

from typing import Optional
import asyncpg
from loguru import logger
from config import get_settings

settings = get_settings()

_pool: Optional[asyncpg.Pool] = None


async def init_db() -> None:
    """Create the asyncpg connection pool on application startup."""
    global _pool
    logger.info("🗄️  Connecting to PostgreSQL (Supabase)...")
    _pool = await asyncpg.create_pool(
        dsn=settings.database_url,
        min_size=2,
        max_size=10,
        command_timeout=10,
    )
    logger.info("✅ Database pool ready")


async def close_db() -> None:
    """Gracefully close the connection pool on shutdown."""
    global _pool
    if _pool:
        await _pool.close()
        logger.info("🗄️  Database pool closed")


def get_pool() -> asyncpg.Pool:
    if _pool is None:
        raise RuntimeError("Database pool not initialised — call init_db() first")
    return _pool
