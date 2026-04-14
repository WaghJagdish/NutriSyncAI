# Vision Agent

## Role
Visual Data Processor

## Purpose
Responsible for all image-based food identification:
- **AR Menu Scanning** — OCR on physical menus via device camera (Tesseract / Google Cloud Vision API).
- **Barcode Interpretation** — UPC/EAN lookup via Open Food Facts API.
- **Image-to-Nutrition Mapping** — Map detected text/barcodes to FoodItems entities in the database.

## Interfaces
- **Input:** Base64-encoded image frame OR barcode string from the frontend.
- **Output:** List of candidate `FoodItem` IDs + confidence scores.

## API Endpoint
`POST /api/v1/vision/scan`

## Key Libraries
- `pytesseract` — OCR engine wrapper
- `Pillow` — image preprocessing
- `httpx` — async barcode API calls (Open Food Facts)
- `google-cloud-vision` — optional cloud OCR upgrade

## Constraints
- Max image size: 5 MB
- OCR response target: < 1500 ms
- Barcode lookup target: < 500 ms
