"""
NutriSync AI — DDL Helper
Runs the initial schema creation against the connected PostgreSQL database.
This is idempotent (CREATE TABLE IF NOT EXISTS).
"""

CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       TEXT UNIQUE NOT NULL,
    name        TEXT,
    timezone    TEXT DEFAULT 'Asia/Kolkata',
    baseline_goals JSONB DEFAULT '{}',
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
"""

CREATE_METABOLIC_STATE_LOGS = """
CREATE TABLE IF NOT EXISTS metabolic_state_logs (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    hrv         FLOAT,
    sleep_score FLOAT,
    steps       INTEGER,
    glucose     FLOAT,
    baseline_tag TEXT CHECK (baseline_tag IN ('optimal','recovery','fatigued','fasted')),
    synced_at   TIMESTAMPTZ DEFAULT NOW()
);
"""

CREATE_FOOD_ITEMS = """
CREATE TABLE IF NOT EXISTS food_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            TEXT NOT NULL,
    regional_names  TEXT[],
    source          TEXT DEFAULT 'IFCT2017',  -- IFCT2017 | OpenFoodFacts | custom
    calories        FLOAT,
    protein_g       FLOAT,
    carbs_g         FLOAT,
    fats_g          FLOAT,
    fiber_g         FLOAT,
    sugar_g         FLOAT,
    sodium_mg       FLOAT,
    iron_mg         FLOAT,
    calcium_mg      FLOAT,
    embedding       vector(384),              -- pgvector — sentence-transformers dim
    barcode         TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
"""

CREATE_MEAL_LOGS = """
CREATE TABLE IF NOT EXISTS meal_logs (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID REFERENCES users(id) ON DELETE CASCADE,
    food_id          UUID REFERENCES food_items(id),
    quantity_g       FLOAT DEFAULT 100,
    context_location TEXT,
    context_time     TIMESTAMPTZ DEFAULT NOW(),
    predicted_impact JSONB DEFAULT '{}',
    actual_impact    TEXT,   -- vibe check: "felt_great" | "felt_okay" | "felt_bad"
    logged_at        TIMESTAMPTZ DEFAULT NOW()
);
"""

ENABLE_PGVECTOR = "CREATE EXTENSION IF NOT EXISTS vector;"

ALL_STATEMENTS = [
    ENABLE_PGVECTOR,
    CREATE_USERS,
    CREATE_METABOLIC_STATE_LOGS,
    CREATE_FOOD_ITEMS,
    CREATE_MEAL_LOGS,
]


async def run_migrations(pool) -> None:
    """Execute all DDL statements to initialise/update the schema."""
    from loguru import logger
    async with pool.acquire() as conn:
        for stmt in ALL_STATEMENTS:
            await conn.execute(stmt)
    logger.info("✅ Database schema migrations complete")
