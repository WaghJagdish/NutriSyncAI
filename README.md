# NutriSync AI 🥗

NutriSync AI is a modular, multi-agent health engine designed to provide context-aware nutritional guidance. It integrates real-time metabolic data (HRV, Sleep, Glucose) with food intake logs and visual food recognition to provide personalized "nudges."

## 🏗 System Architecture

The project is structured into three main layers:

1.  **Frontend (React Native / Expo)**: Mobile application built for speed and accessibility.
2.  **Backend (FastAPI)**: High-performance API serving as the orchestration layer for specialized agents.
3.  **Agents (Multi-Agent System)**: Four specialized reasoning modules:
    *   **Vision Agent**: Processes scans and OCR for food identification.
    *   **Bio-Context Agent**: Analyzes metabolic trends from wearable data.
    *   **Nutri-DB Agent**: Manages food searches and local IFCT 2017 data.
    *   **Nudge Agent**: Correlates bio-context with food logs to generate actionable habits.

## 🚀 Getting Started

We provide a **Makefile** to simplify common development tasks.

### Installation
```bash
make install
```

### Running the Services
Start the backend first:
```bash
make run-backend
```
Then start the frontend:
```bash
make run-frontend
```

## 🛠 Code Quality & Standards

We maintain high standards for code quality and accessibility:

### Backend Quality
- **Linting**: Uses `ruff` for fast and strict linting.
- **Typing**: Pydantic models ensure data integrity across the system.
- **Logging**: Structured logging via `loguru` with Request ID tracking for easy debugging.
- **Testing**: Pytest for unit and integration tests.

Run quality checks:
```bash
make lint
make test
```

### Accessibility (A11y)
- **Frontend**: Standardized `AccessibleButton` components used throughout.
- **Semantic HTML**: Proper ARIA roles and labels in the mobile app for screen reader compatibility.
- **API**: Comprehensive OpenAPI (Swagger) documentation available at `/docs` when running in development mode.

## 📂 Project Structure

```text
.
├── backend/            # FastAPI source code
│   ├── agents/         # AI Reasoning modules
│   ├── models/         # Pydantic data schemas
│   ├── routers/        # API Endpoints
│   └── utils/          # Logging & Exception helpers
├── frontend/           # React Native source code
│   ├── src/components/ # Shared UI components
│   └── src/screens/    # App screens
├── agents/             # Modular documentation (agent.md files)
└── Makefile            # Task automation
```

---
*Developed with focus on Performance, Precision, and Personality.*
