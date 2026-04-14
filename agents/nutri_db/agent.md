# Nutri-Database Agent

## Role
Nutritional Informatics Query Engine

## Purpose
Answers all food-nutrition queries by combining:
1. **IFCT 2017** (Indian Food Composition Tables) — parsed and stored as vectors + relational rows.
2. **Open Food Facts** — real-time fallback for packaged/international foods.
3. Proprietary food ontology extending regional aliases (e.g., "Poha" → "Flattened Rice").

## Interfaces
- **Input:** Food name (string) OR `FoodItem.id` OR free-form query.
- **Output:** Full `FoodItem` object with macros, micros, and regional names.

## API Endpoint
`GET /api/v1/food/search?q=<query>`
`GET /api/v1/food/{food_id}`

## IFCT 2017 Ingest Pipeline
1. Parse `IFCT2017.pdf` with `pdfplumber`.
2. Chunk by food entry → embed with `sentence-transformers`.
3. Store embeddings in `pgvector` extension on Supabase.
4. Store raw data in `food_items` relational table.

## Key Libraries
- `pdfplumber` — PDF parsing
- `sentence-transformers` — embedding model
- `pgvector` — vector similarity search
- `httpx` — Open Food Facts API

## Credentials Required (`.env`)
- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY`
- `OPENAI_API_KEY` (optional – for GPT-based query expansion)
