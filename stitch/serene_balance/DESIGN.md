# Design System: The Empathetic Path

## 1. Overview & Creative North Star: "The Digital Sanctuary"
The design system for this product moves away from the clinical, high-pressure world of calorie counting and enters the realm of "The Digital Sanctuary." Our North Star is **Supportive Vitality**. Unlike standard fitness apps that rely on rigid grids and aggressive red/green "success or failure" metrics, this system uses intentional asymmetry and tonal layering to create an environment that feels like a calm, high-end lifestyle journal.

We break the "app template" look by utilizing significant whitespace, overlapping "glass" containers, and an editorial typography scale. The interface doesn't just display data; it holds space for the user’s journey.

---

## 2. Colors: The Fuel Gauge System
We intentionally avoid the "Stop/Go" psychology of Red and Green. Instead, we use a sophisticated "Fuel Gauge" logic based on energy levels and warmth.

*   **Primary (Deep Teal - `#003434`):** Represents grounding and focus. Used for core actions and primary navigation.
*   **Secondary (Warm Amber - `#845400`):** Represents energy and "fuel." This is our progress color, used for active states and qualitative growth indicators.
*   **Tertiary (Deep Navy - `#00324c`):** Used for deep focus areas or contrasting editorial moments.
*   **Neutral (Soft Creams - `#fafaf5`):** The "Paper" of our sanctuary.

### The "No-Line" Rule
**Explicit Instruction:** Prohibit the use of 1px solid borders for sectioning. Boundaries must be defined solely through background color shifts.
*   A `surface-container-low` (`#f4f4ef`) section should sit on a `surface` (`#fafaf5`) background. 
*   Separation is achieved via tonal transition, not structural lines.

### Surface Hierarchy & Nesting
Treat the UI as stacked sheets of fine paper. 
*   **Base:** `surface` (`#fafaf5`)
*   **In-Page Sections:** `surface-container-low` (`#f4f4ef`)
*   **Elevated Cards:** `surface-container-lowest` (`#ffffff`) for a "pop" against the cream background.

### The "Glass & Gradient" Rule
To add soul, use subtle gradients on primary CTAs: Transitioning from `primary` (`#003434`) to `primary_container` (`#004d4d`) at a 135-degree angle. For floating overlays, use a `surface_container_lowest` with 80% opacity and a `20px` backdrop-blur.

---

## 3. Typography: Approachable Editorial
We pair **Plus Jakarta Sans** (Display/Headlines) with **Manrope** (Body/Labels) to balance character with readability.

*   **Display (Plus Jakarta Sans):** Used for big "Vibe" headers. `display-lg` (3.5rem) should be used for daily summaries to feel like a magazine cover.
*   **Headline (Plus Jakarta Sans):** Bold but welcoming. Use `headline-md` (1.75rem) for section titles.
*   **Body (Manrope):** High legibility. `body-lg` (1rem) is our standard for all coach-to-user communication to maintain an empathetic tone.
*   **Labels (Manrope):** `label-md` (0.75rem) in `on_surface_variant` (`#3f4848`) for metadata, ensuring it never competes with the primary message.

---

## 4. Elevation & Depth: Tonal Layering
Depth is organic, not artificial. 

*   **The Layering Principle:** Instead of shadows, use the `surface-container` tiers. A `surface-container-highest` card on a `surface-container-low` background creates a natural, soft lift.
*   **Ambient Shadows:** For floating action buttons or high-priority modals, use a shadow: `0px 12px 32px rgba(26, 28, 25, 0.06)`. This mimics soft, natural light.
*   **The "Ghost Border":** If a boundary is required for accessibility, use the `outline_variant` token at 15% opacity. Never use 100% opaque borders.
*   **Glassmorphism:** Use for the bottom navigation bar and top app bar to allow the "Fuel" colors of the content to bleed through, maintaining a sense of continuity.

---

## 5. Components

### Buttons (The "Touchstone")
*   **Primary:** Large, `xl` (1.5rem) rounded corners. Background: `primary` to `primary_container` gradient. Text: `on_primary`. 
*   **Secondary:** No background. `ghost_border` (15% opacity). Text: `primary`.
*   **Feeling-Based CTAs:** Large, pill-shaped buttons that use `secondary_container` (`#feb246`) to highlight "Energy Boost" actions.

### Qualitative Progress Indicators (The "Vibe Gauge")
*   Replace bar charts with organic "blobs" or soft-edged rings. Use `secondary_fixed` (`#ffddb6`) as the base and `secondary` (`#845400`) as the fill. 
*   Avoid numbers; use labels like "Nourished," "Replenished," or "Steady."

### Cards
*   **Rule:** No dividers. Separate content using `1.5rem` (xl) vertical spacing or a shift from `surface_container_lowest` to `surface_container_low`.
*   Corners: Always `lg` (1rem) or `xl` (1.5rem).

### Input Fields
*   Minimalist design. No bottom line or box. Use a subtle `surface_container_high` background with `md` (0.75rem) rounded corners. Label stays above the field in `label-md`.

---

## 6. Do's and Don'ts

### Do:
*   **Do** use asymmetrical layouts (e.g., a large headline on the left with a small "vibe" icon offset to the right).
*   **Do** use `secondary` (Amber) for all "positive" or "active" data to keep the feel warm.
*   **Do** allow for "Breathing Room"—if you think there’s enough padding, add 8px more.

### Don't:
*   **Don't** use Red for errors. Use a muted `tertiary` (Navy) or a soft `error_container` with a helpful icon.
*   **Don't** use hard 90-degree corners. Everything must feel soft to the touch.
*   **Don't** use "Success/Failure" language. Use "Evolving" or "Learning" to maintain the empathetic tone.
*   **Don't** use standard 1px dividers. Use a `24px` gap or a subtle background color change instead.