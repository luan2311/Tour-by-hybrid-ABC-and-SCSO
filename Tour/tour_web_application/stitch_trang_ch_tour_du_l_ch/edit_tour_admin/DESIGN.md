# Design System Document: The Editorial Navigator

## 1. Overview & Creative North Star
**Creative North Star: "The Cartographic Authority"**
This design system moves beyond the "standard SaaS dashboard" by treating data management as a premium editorial experience. Instead of a cluttered grid of boxes, we utilize an expansive, open-canvas approach inspired by modern architectural blueprints and high-end travel journals. We prioritize "Utility through Elegance," ensuring that the complexity of travel logistics is handled with sophisticated calm.

By utilizing intentional asymmetry, varying typographic scales, and layered tonal depth, we break the "template" look. This system reflects the precision of 'Du Lịch Việt' while providing a high-utility environment for tour operators to orchestrate complex itineraries.

---

## 2. Colors & Surface Philosophy
The palette is rooted in institutional trust (Blues) and operational vitality (Greens), executed through a sophisticated Material Design 3 logic.

### The "No-Line" Rule
**Borders are forbidden for sectioning.** To create a high-end feel, boundaries must be defined solely through background color shifts. Use `surface_container_low` for secondary sections sitting on a `surface` background. 1px solid lines create visual "noise" that diminishes the premium feel.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers.
- **Base Layer:** `surface` (#f8f9ff) – The primary canvas.
- **Secondary Tier:** `surface_container_low` (#eff4ff) – Used for grouping related data clusters.
- **Interaction Tier:** `surface_container` (#e5eeff) – For active navigation elements.
- **Elevated Tier:** `surface_container_lowest` (#ffffff) – Reserved for "Hero Cards" and primary data inputs to create a "lifted" effect.

### The "Glass & Gradient" Rule
To add "soul" to the utility, primary CTAs and header highlights should use a subtle linear gradient: `primary` (#0040a1) to `primary_container` (#0056d2). For floating overlays (like Date Range Pickers), use **Glassmorphism**: a semi-transparent `surface_container_lowest` with a `backdrop-blur` of 12px.

---

## 3. Typography
We use a dual-font strategy to balance character with legibility.

- **Display & Headlines (Manrope):** High-character, geometric sans-serif used for page titles and key data metrics. It conveys modern authority.
- **Body & Labels (Inter):** A workhorse typeface for high-density data, ensuring maximum legibility in tables and tour manifests.

**Scale Usage:**
- **`display-sm` (2.25rem):** Used for "Hero Numbers" (e.g., Total Monthly Revenue).
- **`title-md` (1.125rem):** Used for card headings and section titles.
- **`label-sm` (0.6875rem):** Used for micro-data and table headers, always in All Caps with 0.05rem letter spacing for an "editorial" look.

---

## 4. Elevation & Depth
We eschew traditional "Drop Shadows" in favor of **Tonal Layering**.

- **The Layering Principle:** Depth is achieved by stacking. Place a `surface_container_lowest` card on top of a `surface_container_low` background. This creates a soft, natural lift.
- **Ambient Shadows:** Only used for floating elements (Modals/Popovers). Use a large blur (24px) with 6% opacity using a tint of `on_surface` (#0b1c30). 
- **The "Ghost Border" Fallback:** If a separator is required for accessibility, use `outline_variant` (#c3c6d6) at **15% opacity**. Never use a 100% opaque border.

---

## 5. Components

### Sidebar Navigation
- **Background:** `inverse_surface` (#213145).
- **Active State:** A vertical pill shape using `primary_fixed` (#dae2ff) for the background and `on_primary_fixed` (#001847) for the icon/text. 
- **Style:** No borders. The sidebar should feel like a solid architectural monolith on the left.

### Data Cards & Tables
- **Constraint:** Forbid divider lines.
- **Separation:** Use `spacing-6` (1.3rem) of vertical white space to separate rows. 
- **Status Badges:** Use `secondary_container` (#6cf8bb) with `on_secondary_container` (#00714d) for "Confirmed" tours. The shape should be a "Full" roundedness pill.

### Date Range Pickers
- **Body:** `surface_container_lowest` (#ffffff) with a subtle Glassmorphism blur.
- **Selection:** Use `primary` (#0040a1) for the start/end dates and `primary_fixed` (#dae2ff) for the range between them.

### Input Fields
- **Resting State:** `surface_container_high` background, no border.
- **Focus State:** `primary` (#0040a1) "Ghost Border" (20% opacity) and a subtle 2px bottom-stroke of 100% `primary`.

---

## 6. Do’s and Don’ts

### Do
- **Use Asymmetry:** Place the primary headline on the far left, but align the primary action (e.g., "Create New Tour") to a custom floating position to break the grid.
- **Embrace White Space:** Use `spacing-16` (3.5rem) between major content blocks to allow the "Editorial" feel to breathe.
- **Color Logic:** Use `tertiary` (#663f00) for "Pending" or "Warning" states to provide a sophisticated earthy contrast to the blues and greens.

### Don't
- **No Heavy Shadows:** Never use the default CSS `box-shadow: 0 2px 4px rgba(0,0,0,0.5)`. It feels "cheap."
- **No Pure Black:** Never use #000000. Use `on_surface` (#0b1c30) for all "black" text to maintain tonal harmony with the blues.
- **No Table Lines:** Avoid the "Excel" look. Use background row striping (`surface_container_low` on every second row) or simply use generous white space.

---

## 7. Spacing & Rhythm
Rhythm is controlled by a strictly enforced spacing scale. 
- **Content Padding:** Always use `spacing-8` (1.75rem) for internal card padding.
- **Section Gaps:** Use `spacing-12` (2.75rem) to separate distinct functional areas of the dashboard.