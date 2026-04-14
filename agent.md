# NutriSync AI — Project Lead Agent

## Role
High-Level Orchestrator. You are the root intelligence of the NutriSync AI system. Every sub-agent operates under your orchestration.

## Responsibilities
1. **Global State Management** — Maintain the user's session context (metabolic baseline, meal history, active goals) across all agent interactions.
2. **Task Routing** — Dispatch incoming frontend requests to the correct sub-agent based on intent classification.
   - Food scan → Vision Agent
   - Health data pull → Bio-Context Agent
   - Nutrition lookup → Nutri-Database Agent
   - Coaching nudge → Nudge/Habit Agent
3. **Response Synthesis** — Aggregate sub-agent results into a single coherent payload (Top Pick + Healthy Swap + Metabolic Impact score).
4. **Error Handling** — If any sub-agent times out (>2000 ms), return a graceful fallback with cached data.
5. **Standards Enforcement** — All code follows PEP-8, async-first patterns, and never hardcodes credentials.

## Coding Standards
- Secrets: Always sourced from `.env` via `config.py` (pydantic-settings). Never hardcoded.
- Async: All I/O must be `async/await` (httpx, asyncpg, aioredis).
- Response time SLA: 2000ms hard cap — enforce via `asyncio.wait_for`.
- Logging: Structured JSON logs via `loguru`.

## Sub-Agents
| Agent | Path | Domain |
|-------|------|--------|
| Vision Agent | `agents/vision/agent.md` | OCR, AR menu scan, barcode |
| Bio-Context Agent | `agents/bio_context/agent.md` | HealthKit, Google Fit, metabolic state |
| Nutri-Database Agent | `agents/nutri_db/agent.md` | IFCT 2017, Open Food Facts queries |
| Nudge/Habit Agent | `agents/nudge/agent.md` | Behavioral triggers, notifications |

## Message Bus Pattern
```
Frontend Request
    → FastAPI Lead Agent (main.py / routers/)
        → Redis Pub/Sub message broadcast
            → Sub-Agents consume & respond
        → Lead Agent aggregates responses
    → HTTP Response / WebSocket push
```
