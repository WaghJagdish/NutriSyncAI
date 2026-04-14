"""
Router: Bio-Context (Step 1 — Bio-Sync)
GET  /api/v1/bio/state/{user_id}  — get latest metabolic state
POST /api/v1/bio/sync/{user_id}   — trigger manual sync
GET  /api/v1/bio/callback         — Google Fit OAuth2 callback
"""

import json
import asyncio
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Request
from loguru import logger

from config import get_settings
from db.client import get_pool
from cache.client import cache_get, cache_set, TTL_METABOLIC
from models.schemas import MetabolicStateLog, MetabolicStateOut

router = APIRouter(prefix="/bio")
settings = get_settings()

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_FIT_DATASOURCES = "https://www.googleapis.com/fitness/v1/users/me/dataSources"


# ── Internal helpers ──────────────────────────────────────────────────────────

def _classify_baseline(hrv: float | None, sleep: float | None, steps: int | None) -> str:
    """Simple rule-based metabolic baseline classifier."""
    if hrv and hrv > 60 and sleep and sleep > 75:
        return "optimal"
    if sleep and sleep < 50:
        return "fatigued"
    if steps and steps < 2000:
        return "recovery"
    return "fasted"


async def _fetch_google_fit_data(access_token: str) -> dict:
    """
    Stub: call Google Fit REST API to pull aggregated health metrics.
    Returns a dict with hrv, sleep_score, steps, glucose.
    In production, replace stub values with real aggregation API calls.
    """
    headers = {"Authorization": f"Bearer {access_token}"}
    # TODO: Replace with real Google Fit Aggregate API calls
    # Stub response for development
    return {
        "hrv": 55.0,
        "sleep_score": 72.0,
        "steps": 6800,
        "glucose": None,
    }


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/state/{user_id}", response_model=MetabolicStateOut, summary="Get metabolic state")
async def get_metabolic_state(user_id: UUID):
    cache_key = f"bio:state:{user_id}"
    cached = await cache_get(cache_key)
    if cached:
        return MetabolicStateOut(**json.loads(cached))

    pool = get_pool()
    if pool:
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT * FROM metabolic_state_logs
                WHERE user_id = $1
                ORDER BY synced_at DESC
                LIMIT 1
                """,
                user_id,
            )
        if not row:
            raise HTTPException(status_code=404, detail="No metabolic state found for user")
        state = MetabolicStateOut(**dict(row))
    else:
        # DEMO MODE
        logger.info("Demo Mode: Returning mock metabolic state")
        from datetime import datetime
        state = MetabolicStateOut(
            id="33333333-3333-3333-3333-333333333333",
            user_id=user_id,
            hrv=62.5,
            sleep_score=84.0,
            steps=12450,
            glucose=95.0,
            baseline_tag="optimal",
            synced_at=datetime.now()
        )

    await cache_set(cache_key, state.model_dump_json(), TTL_METABOLIC)
    return state


@router.post("/sync/{user_id}", response_model=MetabolicStateOut, summary="Trigger health sync")
async def sync_health(user_id: UUID, access_token: str):
    """
    Accepts a short-lived Google Fit / HealthKit access token from the mobile client,
    pulls health metrics, persists to DB, updates cache.
    """
    try:
        raw = await asyncio.wait_for(
            _fetch_google_fit_data(access_token), timeout=4.0
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Health data fetch timed out")

    baseline = _classify_baseline(raw["hrv"], raw["sleep_score"], raw["steps"])

    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO metabolic_state_logs
                (user_id, hrv, sleep_score, steps, glucose, baseline_tag)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
            """,
            user_id,
            raw["hrv"],
            raw["sleep_score"],
            raw["steps"],
            raw["glucose"],
            baseline,
        )

    state = MetabolicStateOut(**dict(row))
    # Update cache immediately so the next read is fresh
    await cache_set(f"bio:state:{user_id}", state.model_dump_json(), TTL_METABOLIC)
    return state


@router.get("/callback", summary="Google Fit OAuth2 callback")
async def google_fit_callback(code: str, state: str | None = None):
    """
    Exchange the OAuth2 authorization code for tokens.
    Return value is consumed by the mobile client to store the access_token.
    """
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.google_fit_client_id,
                "client_secret": settings.google_fit_client_secret,
                "redirect_uri": settings.google_fit_redirect_uri,
                "grant_type": "authorization_code",
            },
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail="Token exchange failed")

    return resp.json()
