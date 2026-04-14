"""
NutriSync AI — IFCT 2017 Ingest Pipeline
Parses IFCT2017.pdf → embeds food entries → stores in PostgreSQL (pgvector + relational).

Usage:
    python -m agents.nutri_db.ingest --pdf ../../IFCT2017.pdf
"""

import argparse
import asyncio
import re
from pathlib import Path

import pdfplumber
from loguru import logger
from sentence_transformers import SentenceTransformer

from db.client import init_db, get_pool


# ── Config ────────────────────────────────────────────────────────────────────

EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # 384-dim — matches schema vector(384)
BATCH_SIZE = 50


# ── PDF Parsing ───────────────────────────────────────────────────────────────

def _parse_pdf(pdf_path: Path) -> list[dict]:
    """
    Extract food entries from IFCT 2017 PDF.
    The PDF uses tabular data; pdfplumber extracts rows per page.
    Returns list of raw dicts with food name + nutrient columns.
    """
    entries = []
    logger.info(f"📖 Parsing {pdf_path} ...")

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            table = page.extract_table()
            if not table:
                continue

            for row in table[1:]:  # skip header row
                if not row or not row[0]:
                    continue
                try:
                    entry = {
                        "name":        (row[0] or "").strip(),
                        "calories":    _safe_float(row[3] if len(row) > 3 else None),
                        "protein_g":   _safe_float(row[4] if len(row) > 4 else None),
                        "fats_g":      _safe_float(row[5] if len(row) > 5 else None),
                        "carbs_g":     _safe_float(row[6] if len(row) > 6 else None),
                        "fiber_g":     _safe_float(row[7] if len(row) > 7 else None),
                        "calcium_mg":  _safe_float(row[8] if len(row) > 8 else None),
                        "iron_mg":     _safe_float(row[9] if len(row) > 9 else None),
                        "source":      "IFCT2017",
                    }
                    if entry["name"]:
                        entries.append(entry)
                except Exception as exc:
                    logger.debug(f"Skipped row on page {page_num}: {exc}")

    logger.info(f"✅ Extracted {len(entries)} food entries from PDF")
    return entries


def _safe_float(val) -> float | None:
    try:
        return float(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


# ── Embedding ─────────────────────────────────────────────────────────────────

def _embed_entries(entries: list[dict], model: SentenceTransformer) -> list[dict]:
    texts = [e["name"] for e in entries]
    logger.info(f"🔢 Embedding {len(texts)} food names ...")
    embeddings = model.encode(texts, batch_size=32, show_progress_bar=True)
    for entry, emb in zip(entries, embeddings):
        entry["embedding"] = emb.tolist()
    return entries


# ── DB Upsert ─────────────────────────────────────────────────────────────────

async def _upsert_batch(pool, batch: list[dict]) -> int:
    async with pool.acquire() as conn:
        inserted = 0
        for entry in batch:
            await conn.execute(
                """
                INSERT INTO food_items
                    (name, source, calories, protein_g, fats_g, carbs_g,
                     fiber_g, calcium_mg, iron_mg, embedding)
                VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10::vector)
                ON CONFLICT (name, source) DO NOTHING
                """,
                entry["name"],
                entry["source"],
                entry["calories"],
                entry["protein_g"],
                entry["fats_g"],
                entry["carbs_g"],
                entry["fiber_g"],
                entry["calcium_mg"],
                entry["iron_mg"],
                str(entry["embedding"]),
            )
            inserted += 1
    return inserted


# ── Main ──────────────────────────────────────────────────────────────────────

async def run_ingest(pdf_path: Path):
    await init_db()
    pool = get_pool()

    entries = _parse_pdf(pdf_path)
    if not entries:
        logger.warning("No entries parsed — check PDF format")
        return

    model = SentenceTransformer(EMBEDDING_MODEL)
    entries = _embed_entries(entries, model)

    total = 0
    for i in range(0, len(entries), BATCH_SIZE):
        batch = entries[i: i + BATCH_SIZE]
        inserted = await _upsert_batch(pool, batch)
        total += inserted
        logger.info(f"   Batch {i // BATCH_SIZE + 1}: {inserted} rows upserted")

    logger.info(f"🎉 Ingest complete — {total} food items in database")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest IFCT 2017 PDF into NutriSync DB")
    parser.add_argument("--pdf", type=Path, default=Path("../../IFCT2017.pdf"))
    args = parser.parse_args()
    asyncio.run(run_ingest(args.pdf))
