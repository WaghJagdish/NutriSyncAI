"""
NutriSync AI — Test Suite
Run with: pytest tests/ -v
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

# Patch DB and cache before importing app
import sys
from unittest.mock import AsyncMock, patch, MagicMock


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture
async def client():
    """
    Creates a test HTTP client pointing at the FastAPI app
    with DB and cache mocked out so tests run without real infrastructure.
    """
    # Mock pool and redis before app import
    mock_pool = AsyncMock()
    mock_conn = AsyncMock()
    mock_conn.fetchval = AsyncMock(return_value=1)
    mock_conn.fetchrow = AsyncMock(return_value=None)
    mock_conn.fetch = AsyncMock(return_value=[])
    mock_pool.acquire = MagicMock(return_value=AsyncMock(
        __aenter__=AsyncMock(return_value=mock_conn),
        __aexit__=AsyncMock(return_value=False),
    ))

    mock_redis = AsyncMock()
    mock_redis.ping = AsyncMock(return_value=True)
    mock_redis.get = AsyncMock(return_value=None)
    mock_redis.set = AsyncMock(return_value=True)
    mock_redis.delete = AsyncMock(return_value=1)

    with patch("db.client._pool", mock_pool), \
         patch("cache.client._redis", mock_redis):

        from main import app
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            yield ac


# ── Health ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_liveness(client):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "alive"


@pytest.mark.asyncio
async def test_root(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["service"] == "NutriSync AI"
    assert "version" in body


# ── Food ─────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_food_search_requires_query(client):
    resp = await client.get("/api/v1/food/search")
    assert resp.status_code == 422  # missing required param `q`


@pytest.mark.asyncio
async def test_food_search_returns_result(client):
    resp = await client.get("/api/v1/food/search?q=poha")
    # DB is mocked to return empty list, fallback may or may not respond
    assert resp.status_code in (200, 404)


# ── Meals ─────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_vibe_check_invalid_value(client):
    import uuid
    resp = await client.patch(
        f"/api/v1/meals/{uuid.uuid4()}/vibe?actual_impact=felt_amazing"
    )
    assert resp.status_code == 422


# ── Nudge ─────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_nudge_evaluate_morning_fast(client):
    import uuid
    payload = {
        "user_id": str(uuid.uuid4()),
        "metabolic_state": {
            "user_id": str(uuid.uuid4()),
            "baseline_tag": "fasted",
            "glucose": 70,
        },
        "time_of_day": "morning",
    }
    resp = await client.post("/api/v1/nudge/evaluate", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert "message" in body
    assert body["trigger"] == "morning_fast"


@pytest.mark.asyncio
async def test_nudge_evaluate_default(client):
    import uuid
    payload = {"user_id": str(uuid.uuid4())}
    resp = await client.post("/api/v1/nudge/evaluate", json=payload)
    assert resp.status_code == 200
    assert resp.json()["trigger"] == "default"


# ── Vision ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_vision_scan_missing_input(client):
    resp = await client.post("/api/v1/vision/scan", json={})
    assert resp.status_code == 422
