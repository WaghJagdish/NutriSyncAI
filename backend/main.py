"""
NutriSync AI — FastAPI Application Entrypoint
"""

import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger

from config import get_settings
from db.client import init_db, close_db
from cache.client import init_cache, close_cache
from routers import health, food, meals, bio, vision, nudge

settings = get_settings()


# ── Lifespan (startup / shutdown) ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 Starting {settings.app_name} [{settings.app_env}]")
    await init_db()
    await init_cache()
    yield
    logger.info("🛑 Shutting down — closing connections")
    await close_db()
    await close_cache()


# ── App factory ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Modular Context-Aware AI Health Engine",
    debug=settings.debug,
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(health.router,  prefix=API_PREFIX, tags=["Health Check"])
app.include_router(food.router,    prefix=API_PREFIX, tags=["Food / Nutrition"])
app.include_router(meals.router,   prefix=API_PREFIX, tags=["Meal Logs"])
app.include_router(bio.router,     prefix=API_PREFIX, tags=["Bio-Context"])
app.include_router(vision.router,  prefix=API_PREFIX, tags=["Vision / Scan"])
app.include_router(nudge.router,   prefix=API_PREFIX, tags=["Nudge / Habits"])


# ── Root ─────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "service": settings.app_name,
        "version": "0.1.0",
        "status": "running",
        "env": settings.app_env,
    }
