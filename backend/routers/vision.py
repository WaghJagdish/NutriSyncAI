"""
Router: Vision / Scan (Step 2)
POST /api/v1/vision/scan — OCR (base64 image) or barcode lookup
"""

import asyncio
import base64
from io import BytesIO
from typing import Optional

import httpx
from fastapi import APIRouter, HTTPException
from loguru import logger
from PIL import Image

from models.schemas import ScanRequest, ScanResult, FoodItemOut
from routers.food import _db_search

router = APIRouter(prefix="/vision")

OPEN_FOOD_FACTS_BARCODE_URL = "https://world.openfoodfacts.org/api/v0/product/{barcode}.json"


# ── Barcode lookup ────────────────────────────────────────────────────────────

async def _lookup_barcode(barcode: str) -> Optional[FoodItemOut]:
    url = OPEN_FOOD_FACTS_BARCODE_URL.format(barcode=barcode)
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(url)
            data = resp.json()
    except Exception as exc:
        logger.warning(f"Barcode lookup failed for {barcode}: {exc}")
        return None

    if data.get("status") != 1:
        return None

    p = data.get("product", {})
    n = p.get("nutriments", {})
    return FoodItemOut(
        id="00000000-0000-0000-0000-000000000000",
        name=p.get("product_name", barcode),
        regional_names=[],
        source="OpenFoodFacts",
        calories=n.get("energy-kcal_100g"),
        protein_g=n.get("proteins_100g"),
        carbs_g=n.get("carbohydrates_100g"),
        fats_g=n.get("fat_100g"),
        fiber_g=n.get("fiber_100g"),
        sugar_g=n.get("sugars_100g"),
        sodium_mg=n.get("sodium_100g"),
        iron_mg=None,
        calcium_mg=None,
        barcode=barcode,
    )


# ── OCR ───────────────────────────────────────────────────────────────────────

def _ocr_image(image_base64: str) -> str:
    """
    Decode base64 image and run Tesseract OCR.
    Returns extracted text. Falls back gracefully if pytesseract not installed.
    """
    try:
        import pytesseract  # type: ignore
        img_bytes = base64.b64decode(image_base64)
        img = Image.open(BytesIO(img_bytes)).convert("RGB")
        return pytesseract.image_to_string(img)
    except ImportError:
        logger.warning("pytesseract not installed; OCR unavailable")
        return ""
    except Exception as exc:
        logger.error(f"OCR failed: {exc}")
        return ""


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.post("/scan", response_model=ScanResult, summary="Scan menu image or barcode")
async def scan(payload: ScanRequest):
    if not payload.image_base64 and not payload.barcode:
        raise HTTPException(
            status_code=422,
            detail="Provide either image_base64 (menu/label) or barcode"
        )

    candidates: list[FoodItemOut] = []
    method = "unknown"

    # ── Barcode path (fastest) ────────────────────────────────────────────────
    if payload.barcode:
        result = await asyncio.wait_for(_lookup_barcode(payload.barcode), timeout=2.0)
        if result:
            candidates = [result]
            method = "barcode"

    # ── OCR path ──────────────────────────────────────────────────────────────
    if not candidates and payload.image_base64:
        ocr_text = await asyncio.get_event_loop().run_in_executor(
            None, _ocr_image, payload.image_base64
        )
        # Extract candidate food names (naive: first 3 noun phrases)
        words = [w.strip(".,;:") for w in ocr_text.split() if len(w) > 3][:5]
        for word in words:
            db_hits = await _db_search(word, limit=2)
            candidates.extend(db_hits)
        method = "ocr"

    if not candidates:
        raise HTTPException(status_code=404, detail="No food items identified from scan")

    # Deduplicate by id
    seen = set()
    unique = []
    for c in candidates:
        if c.id not in seen:
            seen.add(c.id)
            unique.append(c)

    return ScanResult(
        candidates=unique[:5],
        confidence=0.85 if method == "barcode" else 0.6,
        method=method,
    )
