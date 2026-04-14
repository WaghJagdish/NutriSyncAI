# NutriSync AI 🥗

> **Modular Context-Aware Health Engine** — Multi-agent architecture powered by FastAPI, IFCT 2017, and React Native.

---

## Project Structure

```
AMD/
├── agent.md                        # Project Lead Agent context
├── plan.md                         # Architecture blueprint
├── IFCT2017.pdf                    # Indian Food Composition Tables (source data)
│
├── agents/                         # Agent context files (Markdown specs)
│   ├── vision/agent.md
│   ├── bio_context/agent.md
│   ├── nutri_db/agent.md
│   └── nudge/agent.md
│
├── backend/                        # FastAPI Python backend
│   ├── .env                        # ⚠️ Local secrets — DO NOT commit
│   ├── .env.example                # ✅ Template — safe to commit
│   ├── .gitignore
│   ├── main.py                     # App entrypoint
│   ├── config.py                   # Pydantic-settings (reads .env)
│   ├── requirements.txt
│   ├── migrate.py                  # One-time DB schema runner
│   ├── pytest.ini
│   │
│   ├── db/
│   │   ├── client.py               # AsyncPG pool
│   │   └── schema.py               # DDL — Users, FoodItems, MealLogs, MetabolicStateLogs
│   │
│   ├── cache/
│   │   └── client.py               # Redis async client + TTL constants
│   │
│   ├── models/
│   │   └── schemas.py              # Pydantic request/response models
│   │
│   ├── routers/
│   │   ├── health.py               # GET /health (liveness + readiness)
│   │   ├── food.py                 # GET /food/search, /food/{id}
│   │   ├── meals.py                # POST/GET /meals, PATCH /meals/{id}/vibe
│   │   ├── bio.py                  # GET/POST /bio/state, /bio/sync, /bio/callback
│   │   ├── vision.py               # POST /vision/scan (OCR + barcode)
│   │   └── nudge.py                # POST /nudge/evaluate, /nudge/push/{user_id}
│   │
│   ├── agents/
│   │   ├── bio_context/
│   │   │   └── scheduler.py        # APScheduler ambient 15-min sync
│   │   ├── nutri_db/
│   │   │   └── ingest.py           # IFCT 2017 PDF → pgvector pipeline
│   │   ├── vision/
│   │   └── nudge/
│   │
│   └── tests/
│       └── test_api.py             # Pytest async test suite
│
└── frontend/                       # React Native / Expo app (Step 3)
    ├── app.json
    ├── App.tsx
    ├── .env                        # Mobile env (Expo public vars)
    ├── .env.example
    └── src/
        ├── screens/
        │   ├── HomeScreen.tsx
        │   ├── ScanScreen.tsx
        │   ├── BioDashboardScreen.tsx
        │   └── MealLogScreen.tsx
        ├── components/
        ├── api/
        │   └── client.ts           # Typed API client (axios/fetch)
        └── navigation/
            └── AppNavigator.tsx
```

---

## Quick Start

### 1 — Clone & configure credentials

```bash
cd backend
cp .env.example .env
# Open .env and fill in all REPLACE_ME values
```

### 2 — Create Python virtual environment & install deps

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3 — Run database migrations

```bash
python migrate.py
```

### 4 — Ingest IFCT 2017 nutritional data

```bash
python -m agents.nutri_db.ingest --pdf ../IFCT2017.pdf
```

### 5 — Start the API server

```bash
uvicorn main:app --reload --port 8000
```

API docs available at: **http://localhost:8000/docs**

### 6 — Run tests

```bash
pytest tests/ -v
```

---

## Environment Variables Reference

See [`backend/.env.example`](backend/.env.example) for the full annotated list.

| Variable | Required | Description |
|---|---|---|
| `APP_SECRET_KEY` | ✅ | JWT signing key |
| `SUPABASE_URL` | ✅ | Supabase project URL |
| `SUPABASE_SERVICE_KEY` | ✅ | Service role key (never expose to client) |
| `DATABASE_URL` | ✅ | AsyncPG DSN for direct PostgreSQL |
| `REDIS_URL` | ✅ | Redis connection string |
| `GOOGLE_FIT_CLIENT_ID` | ✅ | OAuth2 client for Bio-Context Agent |
| `GOOGLE_FIT_CLIENT_SECRET` | ✅ | OAuth2 secret |
| `GOOGLE_GEMINI_API_KEY` | ✅ | LLM orchestration |
| `EXPO_PUSH_ACCESS_TOKEN` | ✅ | Expo push notifications |
| `OPENAI_API_KEY` | ⬜ | Optional — query expansion |
| `GOOGLE_APPLICATION_CREDENTIALS` | ⬜ | Optional — Cloud Vision upgrade |

---

## API Endpoints

| Method | Path | Agent | Description |
|--------|------|-------|-------------|
| GET | `/api/v1/health` | — | Liveness probe |
| GET | `/api/v1/health/ready` | — | Readiness probe (DB + Redis) |
| GET | `/api/v1/food/search?q=` | Nutri-DB | Semantic food search |
| GET | `/api/v1/food/{id}` | Nutri-DB | Food item detail |
| POST | `/api/v1/meals/` | Lead | Log a meal |
| GET | `/api/v1/meals/{user_id}` | Lead | Meal history |
| PATCH | `/api/v1/meals/{id}/vibe` | Lead | Vibe-check update |
| GET | `/api/v1/bio/state/{user_id}` | Bio-Context | Metabolic state |
| POST | `/api/v1/bio/sync/{user_id}` | Bio-Context | Trigger health sync |
| GET | `/api/v1/bio/callback` | Bio-Context | Google Fit OAuth2 callback |
| POST | `/api/v1/vision/scan` | Vision | OCR / barcode scan |
| POST | `/api/v1/nudge/evaluate` | Nudge | Rule-based nudge evaluation |
| POST | `/api/v1/nudge/push/{user_id}` | Nudge | Send Expo push notification |

---

## Phased Roadmap Status

| Phase | Status | Description |
|-------|--------|-------------|
| Step 0 | ✅ **Done** | Scaffold — agent.mds, FastAPI skeleton, .env, DB schema, Redis, all routers |
| Step 1 | 🔄 **In Progress** | Bio-Sync — OAuth2 token rotation, live Google Fit aggregate API calls |
| Step 2 | ⬜ Pending | Vision — Cloud Vision upgrade, pgvector semantic search, IFCT ingest |
| Step 3 | ⬜ Pending | Frontend — Expo screens, AR scanner, bio-dashboard, nudge notifications |

---

## Architecture

```
Mobile App (React Native / Expo)
    │
    ▼  HTTP / WebSocket
FastAPI Lead Agent  ──── Redis Pub/Sub ────►  Vision Agent
    │                                    ────►  Bio-Context Agent
    │                                    ────►  Nutri-DB Agent
    │                                    ────►  Nudge Agent
    │
    ▼
PostgreSQL (Supabase)
  ├── users
  ├── metabolic_state_logs
  ├── food_items  (+ pgvector embeddings)
  └── meal_logs
```
