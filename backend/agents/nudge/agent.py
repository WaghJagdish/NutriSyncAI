"""
Nudge Agent logic — Rule-based habit engine.
"""

import json
from typing import Optional
from loguru import logger
from models.schemas import NudgeRequest, NudgeOut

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

class NudgeAgent:
    """Agent responsible for evaluating user context and providing habit 'nudges'."""
    
    @staticmethod
    def evaluate(request: NudgeRequest) -> NudgeOut:
        """
        Evaluate all defined nudge rules against the user's current metabolic and location context.
        Returns the first matching rule or a default nudge.
        """
        for rule in NUDGE_RULES:
            try:
                if rule["condition"](request):
                    logger.debug(f"Nudge triggered: {rule['trigger']}")
                    return NudgeOut(
                        message=rule["message"],
                        recommended_food_ids=[],
                        urgency_level=rule["urgency"],
                        trigger=rule["trigger"],
                    )
            except Exception as exc:
                logger.warning(f"Rule {rule['trigger']} evaluation error: {exc}")
        
        # Fallback default nudge
        return NudgeOut(
            message="You're on track! Keep logging your meals for personalised insights. ✨",
            recommended_food_ids=[],
            urgency_level="low",
            trigger="default",
        )
