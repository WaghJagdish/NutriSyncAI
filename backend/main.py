"""
NutriSync AI — FastAPI Application Entrypoint
"""

import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from config import get_settings
from db.client import init_db, close_db
from cache.client import init_cache, close_cache
from routers import health, food, meals, bio, vision, nudge
from utils.logging import setup_logging
from utils.exceptions import setup_exception_handlers

settings = get_settings()

# ── Lifespan (startup / shutdown) ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup enhanced logging
    setup_logging(settings.log_level)
    
    logger.info(f"🚀 Starting {settings.app_name} [{settings.app_env}]")
    
    # Initialize connections
    try:
        await init_db()
        await init_cache()
    except Exception as e:
        logger.critical(f"Failed to initialize services: {e}")
        raise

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
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)

# ── Middleware ────────────────────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_and_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    start_time = time.perf_counter()
    
    # Add request ID to loguru context
    with logger.contextualize(request_id=request_id):
        response = await call_next(request)
        
        process_time = time.perf_counter() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-Request-ID"] = request_id
        
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.4f}s"
        )
        return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Exception Handlers ────────────────────────────────────────────────────────
setup_exception_handlers(app)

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
    """Service health and metadata root."""
    return {
        "service": settings.app_name,
        "version": "0.1.0",
        "status": "running",
        "env": settings.app_env,
        "timestamp": time.time(),
    }
