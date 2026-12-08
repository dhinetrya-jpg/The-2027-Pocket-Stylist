# Changelog: v1 to v2 (`docs/CHANGELOG.md`)

## v2.0.0 — Feature-First On-Device Upgrade (December 2026)

### Added
- **Shared Colour Science Engine (`tools/color_science.py` & `js/color_science.js`):** Exact sRGB <-> linear RGB <-> CIE XYZ (D65) <-> CIE Lab/LCh, CIE76, and Sharma, Wu & Dalal (2005) CIEDE2000 verified against all 34 published reference pairs and 500-pair Python/JS parity.
- **F1 Deep 40-Colour Palettes (`tools/build_deep_palettes.py`):** Expanded each of the 16 seasons from 22 to 40 swatches (`12` core, `8` extended core, `8` accents, `8` power neutrals, `4` style with caution = `640` total), enforcing intra-season `CIEDE2000 >= 4.0`, WCAG `>= 4.5:1`, and non-sister core separation. Generated `internal/palette_review.xlsx` and 16 new `1080x1920` Full Cards (`*_Full_Card.png`, min label `24 px`) alongside the 16 preserved Quick Cards (`= 32` total PNGs).
- **F2 Settle-It Mode:** Split-face vertical drape comparison across 3 core drape pairs with `Swap Sides`, `Mirror`, 3 neutral questions, live `Clear / Leaning / Close call` scoring, and 1-tap save to My Palette.
- **F3 Garment Colour Match:** `7x7` linear-RGB photo patch sampler, colour picker, and hex input classifying items into `In your palette (<= 6.0)`, `Close (<= 12.0)`, `Outside`, or `Style with caution (<= 8.0)` plus top-3 matching seasons.
- **F4 Colour-Cast Fix & Lighting Compare:** `9x9` linear-RGB neutral patch gain correction (`[0.75, 1.33]`), Before/After blend slider, Undo, and 3-slot cheek CIEDE2000 stability check (`Stable <= 4.0` vs. `Unstable`).
- **F5 Hex Sampler & Shared Prompt #1 Builder:** `5x` magnifier loupe + keyboard nudge controls for Cheek, Hair, Iris, and Lip, substituting directly into shared `prompts/prompts_v2.json`.
- **F6 Hair, Makeup, Gems & Outfit Boards (`data/season_guides.json`):** 8 hair shades, 3 chemical-free salon notes, 3 caution notes, 4/3/3 brand-free makeup shade families, 6 gems, 3 metals, 3 frame/scarf ideas, and 4 5-colour outfit boards per season—rendered in Studio, `/app/`, and **Page 2 of all 16 Lookbook PDFs**.
- **F7 Saved Results & Personal Palette PDF:** Versioned metadata-only `localStorage` (`glowup.v2.results`, max 20), JSON export/import with anti-image schema validation, private-mode fallback, and 2-page A4/Letter print + PNG export.
- **F8 Multi-Photo Closet Audit (`js/closet_worker.js`):** Web-Worker-backed `256px` centre-crop seeded CIE Lab k-means (`k = 3`, `seed = 20270512`) for 10–30 garments with progress/cancel, colour override, photo-free Closet Score Card PNG, and Wardrobe Gap shopping list.
- **F9 Human Review Spec (`internal/human_review_pack.md`):** Intake, consent, 30-day auto-deletion, and rubric specification (`human_review: false`).
- **F10 One-Link Offline PWA (`/app/` & `sw.js`):** Installable hub with `manifest.webmanifest`, `192/512px` icons, versioned `< 1 MB` core-shell precache, lazy-cached cards/lookbooks, and update toast.

### Fixed (Carry-Over C1–C10)
- **C1:** All 120 season pairs `>= 12.0` CIE76 ΔE (`>= 15.0` on 5 problem pairs, `>= 25.0` on 4 primary sisters).
- **C2 & C3:** Self-hosted SIL OFL WOFF2 fonts (`0` third-party requests), ARIA `tablist`/`tab`/`tabpanel`/`dialog`, full keyboard operability, `>= 12 px` text, `>= 44 px` tap targets, and `prefers-reduced-motion`.
- **C4–C10:** Removed `"private"` from all gift assets; rebuilt 7-page A4 Guide + 1-page Calibration Card; standardized A4 + `9:16` PDFs; dynamic cross-asset counts (`32` cards, `2-page` lookbooks, `40` colours); C8 Portal (`6` v1 links + `/app/`); clean `release/` tree; `validate_links(--strict)`.
