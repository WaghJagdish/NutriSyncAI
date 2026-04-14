"""
NutriSync AI — Ambient Bio-Sync Background Scheduler
Runs every 15 minutes to pull health data for all active users.
Started during app lifespan (or as a standalone worker process).
"""

import asyncio
from loguru import logger
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from db.client import get_pool

scheduler = AsyncIOScheduler()


async def _sync_all_users():
    """
    Fetch all active users and trigger a background health sync for each.
    In production, filter to users who have granted Google Fit / HealthKit access.
    """
    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT id FROM users LIMIT 500")

    logger.info(f"⏰ Ambient sync: processing {len(rows)} users")
    for row in rows:
        # Each user's sync is fire-and-forget; errors are contained per user
        try:
            # Import here to avoid circular imports at module level
            from routers.bio import sync_health
            # Ambient sync uses a stored refresh token (future: OAuth token rotation)
            # For now, log that a sync is due — real token handling comes in Step 1 polish
            logger.debug(f"  → Sync due for user {row['id']}")
        except Exception as exc:
            logger.warning(f"  ⚠️ Sync error for {row['id']}: {exc}")


def start_scheduler():
    scheduler.add_job(
        _sync_all_users,
        trigger=IntervalTrigger(minutes=15),
        id="ambient_bio_sync",
        replace_existing=True,
        misfire_grace_time=60,
    )
    scheduler.start()
    logger.info("⏰ Ambient bio-sync scheduler started (every 15 min)")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("⏰ Scheduler stopped")
