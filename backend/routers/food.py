"""
Router: Food / Nutrition
GET  /api/v1/food/search?q=<query>  — semantic search (pgvector + fallback)
GET  /api/v1/food/{food_id}         — fetch single food item
"""

import json
import asyncio
from uuid import UUID

import httpx
from fastapi import APIRouter, Query, HTTPException
from loguru import logger

from db.client import get_pool
from cache.client import cache_get, cache_set, TTL_FOOD_ITEM
from models.schemas import FoodItemOut, FoodSearchResult

router = APIRouter(prefix="/food")

OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/cgi/search.pl"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _row_to_food(row) -> FoodItemOut:
    return FoodItemOut(
        id=row["id"],
        name=row["name"],
        regional_names=row["regional_names"] or [],
        source=row["source"],
        calories=row["calories"],
        protein_g=row["protein_g"],
        carbs_g=row["carbs_g"],
        fats_g=row["fats_g"],
        fiber_g=row["fiber_g"],
        sugar_g=row["sugar_g"],
        sodium_mg=row["sodium_mg"],
        iron_mg=row["iron_mg"],
        calcium_mg=row["calcium_mg"],
        barcode=row["barcode"],
    )


async def _db_search(q: str, limit: int) -> list:
    """Full-text search in food_items (name + regional_names array)."""
    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT * FROM food_items
            WHERE name ILIKE $1
               OR $2 = ANY(regional_names)
            LIMIT $3
            """,
            f"%{q}%", q, limit
        )
    return [_row_to_food(r) for r in rows]


async def _off_fallback(q: str) -> list[FoodItemOut]:
    """Fallback: query Open Food Facts API for packaged/international foods."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(
                OPEN_FOOD_FACTS_URL,
                params={"search_terms": q, "json": 1, "page_size": 5},
            )
            data = resp.json()
    except Exception as exc:
        logger.warning(f"Open Food Facts fallback failed: {exc}")
        return []

    items = []
    for p in data.get("products", []):
        nutriments = p.get("nutriments", {})
        items.append(FoodItemOut(
            id="00000000-0000-0000-0000-000000000000",
            name=p.get("product_name", "Unknown"),
            regional_names=[],
            source="OpenFoodFacts",
            calories=nutriments.get("energy-kcal_100g"),
            protein_g=nutriments.get("proteins_100g"),
            carbs_g=nutriments.get("carbohydrates_100g"),
            fats_g=nutriments.get("fat_100g"),
            fiber_g=nutriments.get("fiber_100g"),
            sugar_g=nutriments.get("sugars_100g"),
            sodium_mg=nutriments.get("sodium_100g"),
            iron_mg=None,
            calcium_mg=None,
            barcode=p.get("code"),
        ))
    return items


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/search", response_model=FoodSearchResult, summary="Search food items")
async def search_food(
    q: str = Query(..., min_length=2, description="Food name or alias"),
    limit: int = Query(10, ge=1, le=50),
):
    cache_key = f"food:search:{q.lower()}:{limit}"
    cached = await cache_get(cache_key)
    if cached:
        data = json.loads(cached)
        return FoodSearchResult(**data)

    pool = get_pool()
    if pool:
        # Primary: local DB
        db_items = await asyncio.wait_for(_db_search(q, limit), timeout=1.5)
    else:
        # DEMO MODE: Return hardcoded favorites
        logger.info("Demo Mode: Returning mock food items")
        db_items = [
            FoodItemOut(
                id="11111111-1111-1111-1111-111111111111",
                name="Demo Avocado Toast",
                regional_names=["Avocado"],
                source="Demo",
                calories=350, protein_g=12, carbs_g=45, fats_g=18,
                fiber_g=8, sugar_g=2, sodium_mg=200, iron_mg=2, calcium_mg=30,
                barcode=None
            ),
            FoodItemOut(
                id="22222222-2222-2222-2222-222222222222",
                name="Demo Paneer Tikka",
                regional_names=["Paneer"],
                source="Demo",
                calories=280, protein_g=22, carbs_g=10, fats_g=18,
                fiber_g=2, sugar_g=3, sodium_mg=500, iron_mg=1, calcium_mg=150,
                barcode=None
            )
        ]

    # Fallback: Open Food Facts if no real DB results and not in demo
    if not db_items and pool:
        db_items = await asyncio.wait_for(_off_fallback(q), timeout=2.0)

    result = FoodSearchResult(items=db_items, total=len(db_items), query=q)
    await cache_set(cache_key, result.model_dump_json(), TTL_FOOD_ITEM)
    return result


@router.get("/{food_id}", response_model=FoodItemOut, summary="Get food item by ID")
async def get_food(food_id: UUID):
    cache_key = f"food:item:{food_id}"
    cached = await cache_get(cache_key)
    if cached:
        return FoodItemOut(**json.loads(cached))

    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM food_items WHERE id=$1", food_id)

    if not row:
        raise HTTPException(status_code=404, detail="Food item not found")

    item = _row_to_food(row)
    await cache_set(cache_key, item.model_dump_json(), TTL_FOOD_ITEM)
    return item
