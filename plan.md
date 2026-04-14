# NutriSync AI – Modular Context-Aware Health Engine Blueprint

## 1. Multi-Agent Architecture Strategy

The system utilizes a multi-agent orchestrated architecture, dividing domain-specific reasoning into disparate agent nodes.

### 1.1 Project Lead Agent (`agent.md`)
*   **Role:** The High-Level Orchestrator.
*   **Purpose:** Maintains global state, enforces project-wide coding standards, handles routing of tasks to specialized sub-agents, and synthesizes the outputs of sub-agents into a cohesive response for the frontend.
*   **File Hierarchy:** Root of the project repository (`/agent.md`).

### 1.2 Vision Agent (`/agents/vision/agent.md`)
*   **Role:** Visual Data Processor.
*   **Purpose:** Specialized in OCR (Optical Character Recognition) for parsing physical menus via AR, barcode interpretation, and mapping images to nutritional entities. Interfaces directly with edge-device camera feeds.

### 1.3 Bio-Context Agent (`/agents/bio_context/agent.md`)
*   **Role:** Metabolic State Inference Engine.
*   **Purpose:** Integrates with Health APIs (Apple HealthKit, Google Fit via intermediate sync services) to pull sleep, HRV, steps, and blood glucose. Determines the real-time metabolic baseline of the user.

### 1.4 Nutri-Database Agent (`/agents/nutri_db/agent.md`)
*   **Role:** Nutritional Informatics Query Engine.
*   **Purpose:** Specialized in querying complex nutritional databases. It specifically interfaces with IFCT 2017 (Indian Food Composition Tables) for local Indian food mapping, Open Food Facts, and proprietary food ontologies.

### 1.5 Nudge/Habit Agent (`/agents/nudge/agent.md`)
*   **Role:** Behavioral Trigger & Notification Logic.
*   **Purpose:** Responsible for proactive notification logic. Uses contextual data (time, location/geofencing, metabolic state from Bio-Context Agent) to deliver empathetic coaching and actionable nudges within the 5-Second Rule constraint.

## 2. Tech Stack & Data Flow

### 2.1 Proposed Stack
*   **Backend & Agents:** FastAPI (Python) for asynchronous, high-performance API endpoints and seamless AI Agent integrations (LangChain/LlamaIndex).
*   **Frontend:** React Native (with Expo). Given the need for AR menu scanning and fast interaction, React Native is recommended to handle cross-platform AR and responsive UI bindings.
*   **Database:** PostgreSQL hosted on Supabase (handles Auth, Row-Level Security, and relational data).

### 2.2 Communication / Data Flow
*   **State Management Layer & Message Bus:** Agents communicate via an asynchronous Message Bus (e.g., Redis Pub/Sub or RabbitMQ). 
    *   *Frontend Request* -> *FastAPI Lead Agent* -> *Message Bus* -> *Sub-Agents (Vision/Bio)* 
    *   The Lead Agent subscribes to the results and aggregates the "Top Pick" and "Healthy Swap" before returning the HTTP response or pushing via WebSockets.

## 3. Data Strategy

### 3.1 Localized Indian Nutritional Data (IFCT 2017)
*   The IFCT 2017 PDF (`IFCT2017.pdf`) must be systematically parsed into a vectorized and relational format via the Nutri-Database Agent.
*   We will structure a `food_items` table with macros, micronutrients, and regional aliases to handle natural language queries effectively.

### 3.2 "Ambient Syncing"
*   **Frictionless Sync:** Mobile clients will perform background syncing of HealthKit/Google Fit data utilizing background refresh APIs.
*   When a user opens the app, the Bio-Context Agent already holds the updated state; zero manual pulling required from the user, satisfying the minimal density requirement.

## 4. Phased Roadmap

*   **Step 0: Initialization:** Set up Git repo, empty FastAPI & React Native projects. Create `agent.md` files (Project & Modules) to lock in context.
*   **Step 1: Core API & Bio-Sync:** Build the FastAPI skeleton, setup Supabase, and implement the Bio-Context Agent mapping health metrics.
*   **Step 2: Computer Vision & Database Mapping:** Develop the Vision Agent (OCR) and the Nutri-Database Agent (ingest IFCT 2017). Establish barcode lookup.
*   **Step 3: UX/UI "Stitch" Integration & Habits Loop:** Frontend integration of the AR Scanner, Bio-Feedback Dashboard, and Context-Adaptive Home Screen. Deploy the Nudge Agent for proactive recommendations.

## 5. Schema & Success Constraints

### 5.1 Initial Database Schema (PostgreSQL/Supabase)
*   `Users`: id, profile, baseline_goals, timezone.
*   `MetabolicStateLogs`: id, user_id, timestamp, hrv, sleep_score, glucose.
*   `FoodItems` (IFCT & OFF): id, name, calories, protein, carbs, fats, regional_names.
*   `MealLogs`: id, user_id, food_id, context (location, time), predicted_impact, actual_impact (vibe check), timestamp.

### 5.2 Success Constraints
*   **Code-Level Enforcement of the "5-Second Interaction Rule":**
    *   *Frontend:* Hard timeouts on API requests (max 2000ms response time). 
    *   *UI:* Maximum of 3 taps from opening the app to logging a recommended meal.
    *   *Backend:* Redis caching for frequently queried food items and pre-computed metabolic baselines.
