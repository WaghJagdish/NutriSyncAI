"""
Router: Nudge / Habit Agent (Step 3)
POST /api/v1/nudge/evaluate      — evaluate nudge rules for a user
POST /api/v1/nudge/push/{user_id} — send push notification via Expo
"""

import asyncio
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException
from loguru import logger

from config import get_settings
from cache.client import cache_get, cache_set, TTL_NUDGE
from models.schemas import NudgeRequest, NudgeOut

router = APIRouter(prefix="/nudge")
settings = get_settings()

EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"


# ── Rule engine ───────────────────────────────────────────────────────────────

NUDGE_RULES = [
    {
        "trigger":   "morning_fast",
        "condition": lambda r: (
            r.time_of_day in ("morning",)
            and r.metabolic_state
            and (r.metabolic_state.baseline_tag == "fasted"
                 or (r.metabolic_state.glucose or 100) < 80)
        ),
        "message":   "Good morning! Your body is in fasted state. A balanced breakfast with protein will kick-start your metabolism. 🌅",
        "urgency":   "high",
    },
    {
        "trigger":   "post_workout",
        "condition": lambda r: (
            r.metabolic_state
            and (r.metabolic_state.steps or 0) > 8000
            and (r.metabolic_state.hrv or 0) > 55
        ),
        "message":   "Great workout! Refuel with a high-protein snack in the next 30 minutes to maximise recovery. 💪",
        "urgency":   "medium",
    },
    {
        "trigger":   "recovery_mode",
        "condition": lambda r: (
            r.metabolic_state
            and (r.metabolic_state.sleep_score or 100) < 60
        ),
        "message":   "Your sleep score is low. Anti-inflammatory foods like turmeric milk or a handful of nuts can support recovery. 😴",
        "urgency":   "low",
    },
    {
        "trigger":   "social_eating",
        "condition": lambda r: (
            r.location_context
            and "restaurant" in r.location_context.lower()
        ),
        "message":   "Dining out? Pre-log your meal and check our healthy swap suggestions before ordering! 🍽️",
        "urgency":   "medium",
    },
]


def _evaluate_rules(request: NudgeRequest) -> NudgeOut | None:
    for rule in NUDGE_RULES:
        try:
            if rule["condition"](request):
                return NudgeOut(
                    message=rule["message"],
                    recommended_food_ids=[],
                    urgency_level=rule["urgency"],
                    trigger=rule["trigger"],
                )
        except Exception as exc:
            logger.warning(f"Rule {rule['trigger']} evaluation error: {exc}")
    return None


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/evaluate", response_model=NudgeOut, summary="Evaluate nudge rules")
async def evaluate_nudge(payload: NudgeRequest):
    cache_key = f"nudge:{payload.user_id}:{payload.time_of_day}:{payload.location_context}"
    cached = await cache_get(cache_key)
    if cached:
        import json
        return NudgeOut(**json.loads(cached))

    nudge = _evaluate_rules(payload)
    if not nudge:
        nudge = NudgeOut(
            message="You're on track! Keep logging your meals for personalised insights. ✨",
            recommended_food_ids=[],
            urgency_level="low",
            trigger="default",
        )

    await cache_set(cache_key, nudge.model_dump_json(), TTL_NUDGE)
    return nudge


@router.post("/push/{user_id}", summary="Send Expo push notification")
async def send_push(user_id: UUID, expo_push_token: str, nudge: NudgeOut):
    """
    Sends a push notification to the user's device via Expo Push API.
    The Expo push access token is read from settings (never from the request body).
    """
    headers = {
        "Authorization": f"Bearer {settings.expo_push_access_token}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
    }
    body = {
        "to":    expo_push_token,
        "title": "NutriSync AI 🥗",
        "body":  nudge.message,
        "data":  {
            "trigger":    nudge.trigger,
            "urgency":    nudge.urgency_level,
            "food_ids":   [str(fid) for fid in nudge.recommended_food_ids],
        },
        "priority": "high" if nudge.urgency_level == "high" else "default",
    }

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.post(EXPO_PUSH_URL, json=body, headers=headers)
        resp.raise_for_status()
        return {"status": "sent", "expo_response": resp.json()}
    except httpx.HTTPStatusError as exc:
        logger.error(f"Expo push failed: {exc.response.text}")
        raise HTTPException(status_code=502, detail="Push notification delivery failed")
