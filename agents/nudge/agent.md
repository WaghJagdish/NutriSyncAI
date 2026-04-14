# Nudge/Habit Agent

## Role
Behavioral Trigger & Notification Logic

## Purpose
Delivers proactive, empathetic micro-coaching within the **5-Second Interaction Rule**:
- Context signals: current time, geofence (near a restaurant), metabolic state from Bio-Context Agent.
- Rule engine: "If user is fasted + near food zone + sleep_score < 70 → suggest high-protein breakfast."
- Push notifications via Expo Push Notification Service.

## Interfaces
- **Input:** `{ user_id, metabolic_state, location_context, time_of_day }`
- **Output:** `Nudge` object `{ message, recommended_food_ids, urgency_level }`

## API Endpoint
`POST /api/v1/nudge/evaluate`
`POST /api/v1/nudge/push/{user_id}`

## Nudge Rule Categories
| Trigger | Condition | Action |
|---------|-----------|--------|
| Morning fast | time 07–09, glucose low | Suggest balanced breakfast |
| Post-workout | HRV spike + steps > 8000 | High-protein snack nudge |
| Recovery mode | sleep_score < 60 | Anti-inflammatory meal suggestion |
| Social eating | geofence: restaurant | Pre-log + healthy swap card |

## Key Libraries
- `exponent-server-sdk` — Expo push notifications
- `apscheduler` — scheduled nudge evaluation

## Credentials Required (`.env`)
- `EXPO_PUSH_ACCESS_TOKEN`
