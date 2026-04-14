"""
NutriSync AI — Database Migration Runner
Run this once after setting up Supabase to create all tables.

Usage:
    python migrate.py
"""

import asyncio
from loguru import logger
from db.client import init_db, close_db, get_pool
from db.schema import run_migrations


async def main():
    logger.info("🚀 Running NutriSync AI database migrations...")
    await init_db()
    pool = get_pool()
    await run_migrations(pool)
    await close_db()
    logger.info("✅ Migrations complete")


if __name__ == "__main__":
    asyncio.run(main())
