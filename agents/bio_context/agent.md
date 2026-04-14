# Bio-Context Agent

## Role
Metabolic State Inference Engine

## Purpose
Provides real-time metabolic baseline for each user by integrating health platform data:
- **Apple HealthKit** (via iOS background sync)
- **Google Fit** (via OAuth2 REST API)
- Metrics: sleep score, HRV, step count, blood glucose (CGM optional)

## Interfaces
- **Input:** User ID + optional forced-refresh flag.
- **Output:** `MetabolicState` object `{ hrv, sleep_score, steps, glucose, baseline_tag }`.
  - `baseline_tag` ∈ `["optimal", "recovery", "fatigued", "fasted"]`

## API Endpoint
`GET /api/v1/bio/sync`
`GET /api/v1/bio/state/{user_id}`

## Ambient Syncing
Background tasks (FastAPI `BackgroundTasks` + APScheduler) pull health metrics every 15 minutes.
When the user opens the app the state is pre-loaded — zero perceived latency.

## Key Libraries
- `httpx` — async Google Fit REST calls
- `apscheduler` — background polling
- `asyncpg` — persist to MetabolicStateLogs table

## Credentials Required (`.env`)
- `GOOGLE_FIT_CLIENT_ID`
- `GOOGLE_FIT_CLIENT_SECRET`
- `GOOGLE_FIT_REDIRECT_URI`
