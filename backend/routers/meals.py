"""
Router: Meal Logs
POST /api/v1/meals/        — log a meal
GET  /api/v1/meals/{user_id} — get recent meal logs for a user
PATCH /api/v1/meals/{meal_id}/vibe — submit vibe-check (actual_impact)
"""

import json
from uuid import UUID
from typing import List

from fastapi import APIRouter, HTTPException
from loguru import logger

from db.client import get_pool
from cache.client import cache_get, cache_set, cache_delete, TTL_MEAL_SUMMARY
from models.schemas import MealLogCreate, MealLogOut

router = APIRouter(prefix="/meals")


@router.post("/", response_model=MealLogOut, status_code=201, summary="Log a meal")
async def log_meal(payload: MealLogCreate):
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO meal_logs
                (user_id, food_id, quantity_g, context_location, actual_impact)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING *
            """,
            payload.user_id,
            payload.food_id,
            payload.quantity_g,
            payload.context_location,
            payload.actual_impact,
        )

    # Invalidate user's meal summary cache
    await cache_delete(f"meals:user:{payload.user_id}")
    return MealLogOut(**dict(row))


@router.get("/{user_id}", response_model=List[MealLogOut], summary="Get recent meal logs")
async def get_meals(user_id: UUID, limit: int = 20):
    cache_key = f"meals:user:{user_id}"
    cached = await cache_get(cache_key)
    if cached:
        return [MealLogOut(**m) for m in json.loads(cached)]

    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT * FROM meal_logs
            WHERE user_id = $1
            ORDER BY logged_at DESC
            LIMIT $2
            """,
            user_id, limit
        )

    meals = [MealLogOut(**dict(r)) for r in rows]
    await cache_set(cache_key, json.dumps([m.model_dump(mode="json") for m in meals]), TTL_MEAL_SUMMARY)
    return meals


@router.patch("/{meal_id}/vibe", response_model=MealLogOut, summary="Submit vibe check")
async def vibe_check(meal_id: UUID, actual_impact: str):
    allowed = {"felt_great", "felt_okay", "felt_bad"}
    if actual_impact not in allowed:
        raise HTTPException(status_code=422, detail=f"actual_impact must be one of {allowed}")

    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "UPDATE meal_logs SET actual_impact=$1 WHERE id=$2 RETURNING *",
            actual_impact, meal_id
        )

    if not row:
        raise HTTPException(status_code=404, detail="Meal log not found")

    return MealLogOut(**dict(row))
