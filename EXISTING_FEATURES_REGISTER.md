# EXISTING FEATURES REGISTER
**Audit Stage:** Phase Zero / Stage 1 Baseline (Before Any Feature Development)  
**Audit Date:** 8 December 2026  
**Baseline Git Tag:** `baseline-wave1-untouched`  

Status definitions used strictly throughout this register:
- **Verified working** — Inspected in code and verified via automated unit tests, PDF/PNG/XLSX inspection, and/or live Headless Chromium execution.
- **Present but not tested** — Files/configuration exist in the repository, but live external cloud reachability or unused legacy assets were not executed live during offline sandbox baseline testing.
- **Partially working** — Core functionality works in browser/files, but has confirmed functional gaps, edge-case bugs, or responsive defects discovered during Phase Zero testing.
- **Broken** — Currently fails automated test or release-packager execution and blocks clean build/test sign-off.
- **Missing** — Required by the Master Development Prompt target specification (Modules 1–8 / Shared Services) and not yet present in the current codebase.

---

## 1. Summary Table of Existing & Target Features

| ID | Feature / Asset | Status | Primary Files |
|---|---|---|---|
| **EF-01** | Start Here Master Portal (HTML + A4 & 9:16 PDFs) | **Verified working** | `build_final_portal.py`, `00_START_HERE_Master_Portal.html`, `dist/CUSTOMER_CHECKOUT_FILE/START_HERE_*.pdf` |
| **EF-02** | Root Interactive Styling Hub (`/`) | **Verified working** | `tools/build_web_studios.py`, `release/ship/web/index.html` |
| **EF-03** | Digital Draping Studio — Selfie Upload, Zoom/Pan & Golden Selfie Rule | **Verified working** | `tools/build_web_studios.py`, `release/ship/web/draping-studio/index.html` |
| **EF-04** | Draping Tab 1: Undertone & Metals Drapes (4 multi-band tests) | **Verified working** | `tools/build_web_studios.py` (`UNDERTONE_TESTS`) |
| **EF-05** | Draping Tab 2: Inclusive Calibration (Olive & Rich/Deep Skin Drapes) | **Verified working** | `tools/build_web_studios.py` (`INCLUSIVE_TESTS`) |
| **EF-06** | Draping Tab 3: All 16 Seasons Explorer (Radial Wheel + 40 Swatches + Guides) | **Verified working** | `tools/build_web_studios.py`, `master_16_seasons.json`, `data/season_guides.json` |
| **EF-07** | Draping Tab 4: 10 Sister-Season Side-by-Side Tie-Breakers | **Verified working** | `tools/build_web_studios.py` (`TIE_BREAKERS_10`) |
| **EF-08** | Draping Tab 5 (`F2`): Settle-It Split-Face Mode (27 vote combinations) | **Verified working** | `tools/build_web_studios.py`, `dist/deploy_web/js/color_science.js` (`scoreSettleIt`) |
| **EF-09** | Photo Tool (`F4`): Linear-RGB Colour-Cast Fix & 3-Slot Lighting Stability | **Verified working** | `dist/deploy_web/js/studio_v2_tools.js`, `tools/build_web_studios.py` |
| **EF-10** | Photo Tool (`F5`): 4-Point Hex Sampler, 5x Loupe & 1-Tap Prompt #1 Builder | **Verified working** | `dist/deploy_web/js/studio_v2_tools.js`, `tools/build_web_studios.py`, `prompts/prompts_v2.json` |
| **EF-11** | Colour Science Engine (Python + Browser JS CIEDE2000 / CIE76 / Lab / k-means) | **Verified working** | `tools/color_science.py`, `dist/deploy_web/js/color_science.js` |
| **EF-12** | 16 Seasonal Palettes & 640 Harmonised Colour References | **Verified working** *(288 pending human colourist sign-off)* | `master_16_seasons.json`, `tools/color_names.py`, `tools/build_deep_palettes.py`, `internal/palette_review.xlsx` |
| **EF-13** | 32 Phone Pocket Swatch Cards (16 Quick 22-Shade + 16 Full 40-Shade PNGs) | **Verified working** | `apply_360_hardening.py`, `tools/build_documents.py`, `release/ship/web/assets/cards/*.png` |
| **EF-14** | 16 Two-Page A4 Season Style & Beauty Lookbook PDFs | **Verified working** | `tools/build_documents.py`, `release/ship/web/assets/lookbooks/*_Cheat_Sheet.pdf` |
| **EF-15** | 16-Season Hair, Makeup, Gemstones & 4-Board Guides Dataset (`F6`) | **Verified working** *(16 pending human review)* | `data/season_guides.json`, `tools/build_season_guides.py`, `schemas/season_guides.schema.json` |
| **EF-16** | 7-Page Method Guide PDF & 1-Page Printable Calibration Card PDF | **Verified working** | `tools/build_documents.py`, `01_5Min_Color_Diagnostic_Guide.pdf`, `06_Printable_Calibration_Card.pdf` |
| **EF-17** | Draping Tab 6 (`F3`): Garment Colour Match (Hex, Picker & Local Photo Patch) | **Verified working** | `dist/deploy_web/js/color_science.js`, `dist/deploy_web/js/studio_v2_tools.js`, `tools/build_web_studios.py` |
| **EF-18** | Draping Tab 7 (`F7`): Saved Results (`My Palette`), JSON Backup & PNG/Print PDF | **Verified working** | `dist/deploy_web/js/studio_v2_tools.js`, `schemas/saved_results.schema.json`, `tools/build_web_studios.py` |
| **EF-19** | Draping Tab 8 (`F8`): Multi-Photo Closet Audit (Web Worker Lab k-means + Gaps) | **Verified working** | `dist/deploy_web/js/closet_worker.js`, `dist/deploy_web/js/studio_v2_tools.js`, `tools/build_web_studios.py` |
| **EF-20** | 12-Prompt AI Stylist Vault (Web `/app/` Copy, A4 PDF & Notion `.md`) | **Verified working** | `prompts/prompts_v2.json`, `tools/build_pwa.py`, `tools/build_documents.py`, `02_AI_Personal_Stylist_Prompt_Vault.pdf` |
| **EF-21** | Free 60-Second 5-Question Colour Taster (`/free-taster/`) & Share PNG | **Verified working** | `tools/build_web_studios.py`, `release/ship/web/free-taster/index.html` |
| **EF-22** | Help, Privacy, Terms, Licence, What's New & Consent-Gated Proof Pages | **Verified working** | `tools/build_web_pages.py`, `tools/build_web_studios.py`, `policy.md` |
| **EF-23** | Sales Landing Page (`/sales/`) & `sales_page_mode` (`landing` / `off`) | **Partially working** *(off-mode test hits BUG-02)* | `tools/build_web_pages.py`, `links.config.json` |
| **EF-24** | One-Link Installable Offline PWA Hub (`/app/` + `sw.js`) | **Partially working** *(7px horizontal overflow at 360px)* | `tools/build_pwa.py`, `release/ship/web/app/index.html`, `release/ship/web/sw.js` |
| **EF-25** | Gift Voucher Studio (`/gift-studio/`) & Gift Guide PDF | **Partially working** *(0 nav links; gift checkout URL unset)* | `tools/build_web_studios.py`, `release/ship/web/gift-studio/index.html`, `05_Gift_Messages_And_Guide.pdf` |
| **EF-26** | Standalone 6-Worksheet Excel Wardrobe Tracker (`.xlsx`) | **Partially working** *(BUG-06, BUG-07, BUG-08)* | `tools/build_tracker_xlsx.py`, `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` |
| **EF-27** | Google Apps Script 6-Tab Wardrobe Tracker Builder (`.gs`) | **Present but not tested** *(live Google Sheets not run in sandbox)* | `dist/INTERNAL_CREATOR_ONLY/build_2027_wardrobe_tracker.gs`, `TRACKER_SETUP_AND_QA.md` |
| **EF-28** | External Cloud Links (Cloudflare Worker, Google Drive, Notion, Sheets `/copy`) | **Present but not tested** *(requires live network/incognito check)* | `links.config.json`, `tools/verify_live_links.py`, `internal/live_check_checklist.md` |
| **EF-29** | Legacy Collar SVG Overlays (`m01/overlays/01.svg`..`38.svg`) | **Present but not tested** *(unused by v2 studio)* | `m01/overlays/*.svg` |
| **EF-30** | Italian Draft Translation File (`i18n/it.json`) | **Present but not tested** *(explicitly marked DO NOT PUBLISH)* | `i18n/it.json` |
| **EF-31** | Disabled Future Feature Flags (`human_review`, `drape_duel`, `palette_twins`) | **Present but not tested** *(intentionally `false`; keep `false`)* | `config/features.json`, `docs/design_notes/*.md`, `internal/human_review_pack.md` |
| **EF-32** | Release Packager Gate 5B (`verify_gumroad_checkout_and_mode_gates`) | **Broken** *(BUG-01 false match on `${giftHref}` in `<script>`)* | `package_release.py`, `tools/build_web_studios.py` |
| **EF-33** | `build_pages()` Isolated Temp-Directory Execution (`test_v3_g0_g4`) | **Broken** *(BUG-02 missing `mkdir` for `internal_qa/`)* | `tools/build_web_pages.py`, `tests/test_release_suite.py` |
| **EF-34** | Local `.venv` Python Virtual Environment | **Broken** *(BUG-03 missing `Pillow` & `pypdf`; system Python 3.12 works)* | `.venv/pyvenv.cfg` |
| **MF-01** | Unified Personal Style Profile & Cross-Module Shared Data Service | **Missing** *(to build in Stages 2 & 7)* | Planned: `dist/deploy_web/js/shared_profile_store.js` + schema |
| **MF-02** | Central Progress Dashboard (Completion Status, Resume, Module Summary) | **Missing** *(to upgrade `/app/` in Stage 7)* | Planned: `tools/build_pwa.py` (`/app/`) |
| **MF-03** | Explicit Value/Depth, Chroma & Contrast Guided Assessment in Discovery Studio | **Missing** *(to add in Stage 3)* | Planned: `tools/build_web_studios.py` |
| **MF-04** | Personal Colour & Beauty Blueprint Web Module ($\ge 10$ Outfit Combos/Season + Practical Fabric/Lighting Guide) | **Missing** *(currently 4 boards/season; to expand in Stage 3)* | Planned: `tools/build_season_guides.py`, `tools/build_web_studios.py`, `tools/build_pwa.py` |
| **MF-05** | Shopping Shortlist, Saved Item Comparison, Category Selector & Buy-or-Skip Assistant | **Missing** *(to build in Stage 4)* | Planned: `dist/deploy_web/js/studio_v2_tools.js`, `tools/build_web_studios.py` |
| **MF-06** | Guided Interactive Web Capsule Wardrobe Builder | **Missing** *(to build in Stage 5)* | Planned: `tools/build_web_studios.py` / dedicated module view |
| **MF-07** | Interactive Web Closet Inventory, Cost-Per-Wear & 24h/48h Impulse Shield | **Missing** *(currently spreadsheet-only; to build in Stage 5)* | Planned: `tools/build_web_studios.py` + `tools/build_tracker_xlsx.py` fixes |
| **MF-08** | Enriched 10-Field Prompt Cards + Reusable AI Personal Style Profile Copier | **Missing** *(currently 4 fields/prompt; to enrich in Stage 6)* | Planned: `prompts/prompts_v2.json` (additive keys), `tools/build_pwa.py` |
| **MF-09** | Module 7 — Personal Style & Occasion Planner (13 Occasions) | **Missing** *(to build in Stage 6)* | Planned: `tools/build_web_studios.py` / `/app/` |
| **MF-10** | Unified Multi-Module Personal Report Generator (Completed Sections Only) | **Missing** *(currently single-palette sheet only; to build in Stage 7)* | Planned: `dist/deploy_web/js/studio_v2_tools.js` / report view |

---

## 2. Detailed Feature-by-Feature Register

### EF-01 · Start Here Master Portal & Post-Purchase PDFs
- **Status:** Verified working
- **Relevant files:** `build_final_portal.py`, `00_START_HERE_Master_Portal.html`, `dist/CUSTOMER_CHECKOUT_FILE/START_HERE_2027_Glow_Up_Kit.pdf`, `dist/CUSTOMER_CHECKOUT_FILE/START_HERE_Mobile_9x16.pdf`, `dist/OPTIONAL_OFFLINE_BACKUP.zip`
- **Current behaviour:** Generates a 2-page onboarding portal (HTML + A4 PDF + Mobile 9:16 PDF) containing a 4-step quick-start checklist, Instagram/TikTok in-app browser callout, and 7 direct access links (`/app/`, `/draping-studio/`, Drive bundle, Notion Vault, Sheets `/copy`, `/gift-studio/`, `mailto:` support).
- **Whether it works:** Yes — verified via `test_v1_regression.py`, `test_release_suite.py`, and `tools/link_check.py` (exact 7/7 URI match and byte-identical backup ZIP PDF).
- **Known limitations:** `support_email` currently points to `dhinetrya@gmail.com` (owner must supply branded domain email before strict launch).
- **Dependencies:** `links.config.json`, `policy.md`, `config/features.json`, Headless Edge/Chrome, `pypdf`.
- **Needs improvement / integration:** Update onboarding journey overview to reflect the upgraded 8-module system while strictly preserving the 7-link parity contract (`expected_portal_links`) or documenting any gated link additions.

### EF-02 · Root Interactive Styling Hub (`/`)
- **Status:** Verified working
- **Relevant files:** `tools/build_web_studios.py` (lines 138–190), `release/ship/web/index.html`
- **Current behaviour:** Clean entry card linking to `/app/`, `/draping-studio/`, `/gift-studio/`, `/whats-new/`, `/help/`, and legal pages (`/privacy/`, `/terms/`, `/licence/`).
- **Whether it works:** Yes — verified `HTTP 200`, `0` console errors, `0` horizontal overflow across `360px–1440px`.
- **Known limitations:** Static launcher card only (no saved progress indicator).
- **Dependencies:** `fonts/fonts.css`, `config/features.json`, `policy.md`.
- **Needs improvement / integration:** Connect cleanly to the upgraded `/app/` Central Dashboard and new modules while preserving existing links.

### EF-03 through EF-10 · Digital Draping Studio & On-Device Photo Tools (`/draping-studio/`)
- **Status:** Verified working
- **Relevant files:** `tools/build_web_studios.py`, `dist/deploy_web/js/color_science.js`, `dist/deploy_web/js/studio_v2_tools.js`, `config/features.json`, `config/thresholds.json`
- **Current behaviour:**
  - **Selfie Upload & Canvas Stage:** Local `FileReader` load (blocks `.heic`/`.heif` with friendly alert), drag/pointer pan, keyboard arrow nudge, zoom slider (`0.6x–2.8x`), and `Golden Selfie Rule` daylight instructions.
  - **Linear-RGB Cast Fix (`F4`):** Samples `9×9` linear-RGB neutral patch, rejects chromatic patches ($C^* > 25$ or $L^* \notin [35, 97]$), skips low cast ($C^* < 3$), clamps channel gains to $[0.75, 1.33]$, provides Before/After blend slider, Undo, and 3-slot Lighting Stability Compare ($\Delta E_{00} \le 4.0$).
  - **4-Point Hex Sampler (`F5`):** Samples `7×7` linear-RGB patches for `skin`, `hair`, `eye`, and `lip` with a `5x` magnifier loupe and 1-click **Copy Prompt #1** (zero image data).
  - **Tabs 1–5:** (1) Undertone & Metals (4 tests), (2) Inclusive Calibration (Olive & Rich/Deep skin drapes), (3) All 16 Seasons (8-wedge radial collar wheel + 40 swatches + Hair/Makeup/Gems/4 Outfit Boards accordion + 1080×1350 PNG card export), (4) 10 Sister Tie-Breakers, (5) Settle-It Split-Face Mode (vertical split across 3 drape pairs, Swap Sides, Mirror Photo, 3 neutral visual questions $\rightarrow$ `Clear` / `Leaning` / `Close call` confidence + Save to My Palette).
- **Whether it works:** Yes — verified by `test_v1_regression.py`, `test_release_suite.py` (27 Settle-It combinations, synthetic cast recovery $\le 3.0\ \Delta E_{00}$, Playwright `390×844` above-the-fold check), and live interactive Chromium smoke test (`0` console errors).
- **Known limitations:**
  1. Depth/value, chroma, and contrast are displayed as season attributes and explored visually, but there is no structured guided step-by-step Undertone + Depth/Value + Chroma + Contrast diagnostic helper for users who do not know which two seasons to compare in Settle-It.
  2. Inline JS template literal for `data-buy-slot="studio-gift"` triggers BUG-01 in `package_release.py`.
- **Dependencies:** `GlowColor`, `GlowStudioV2`, `master_16_seasons.json`, `data/season_guides.json`, `prompts/prompts_v2.json`.
- **Needs improvement / integration:** Retain all 8 existing tabs and controls intact; fix BUG-01; add optional guided Undertone/Value/Chroma/Contrast assessment assistant with honest uncertainty handling and direct sync to the Shared Personal Style Profile (Module 1).

### EF-11 & EF-12 · Colour Science Engine, 16 Seasonal Palettes & 640 Swatches
- **Status:** Verified working *(with 288 v2 swatches flagged `review_status: "pending"` for human colourist sign-off)*
- **Relevant files:** `tools/color_science.py`, `dist/deploy_web/js/color_science.js`, `master_16_seasons.json`, `tools/color_names.py`, `tools/sync_and_verify_palettes.py`, `tools/build_deep_palettes.py`, `schemas/master_16_seasons.schema.json`
- **Current behaviour:** Exact IEC 61966-2-1 sRGB/XYZ/Lab and Sharma-Wu-Dalal (2005) CIEDE2000 math ($\le 0.0005$ error on all 34 published reference pairs; $\le 0.01$ JS/Python parity across 500 random pairs). All 16 seasons contain $12\text{ Core} + 8\text{ Extended Core} + 8\text{ Accent} + 8\text{ Power Neutrals} + 4\text{ Style with Caution} = 40$ colours (`640` total), with `0/640` hue-name mismatches, inter-season CIE76 $\ge 14.86$, intra-season $\Delta E_{00} \ge 4.0$, and new neutral chroma $C^* \le 20.0$.
- **Whether it works:** Yes — verified across `test_palette_names.py` and `test_release_suite.py`.
- **Known limitations:** `288` v2-added swatches have `review_status: "pending"` until human colourist review (`internal/palette_review.xlsx`).
- **Dependencies:** None (pure Python / pure JS).
- **Needs improvement / integration:** Preserve all 640 existing hexes, names, and order strictly; reuse across Modules 1–8.

### EF-13, EF-14, EF-15 & EF-16 · 32 Pocket Swatch Cards, 16 2-Page Lookbooks, Season Guides & Method PDFs
- **Status:** Verified working
- **Relevant files:** `apply_360_hardening.py`, `tools/build_documents.py`, `tools/build_season_guides.py`, `data/season_guides.json`, `release/ship/web/assets/cards/*.png`, `release/ship/web/assets/lookbooks/*.pdf`, `release/ship/customer_bundle/google_drive_bundle/*.pdf`
- **Current behaviour:**
  - `16` Quick Cards (`22` shades, `1080×1920`) + `16` Full Cards (`40` shades, `1080×1920`, $\ge 24\text{ px}$ labels, $\ge 4.58:1$ WCAG contrast).
  - `16` 2-page A4 Lookbook PDFs (Page 1 classic v1 layout; Page 2 extended 18 swatches + 8 hair shades + lip/blush/eye families + gems/metals/frames + 4 outfit boards).
  - `01_5Min_Color_Diagnostic_Guide.pdf` (7 pages A4) and `06_Printable_Calibration_Card.pdf` (1 page A4).
- **Whether it works:** Yes — all 32 PNGs and 23 PDFs inspected for dimensions, page counts, selectable text, and exact 640-pair hex parity.
- **Known limitations:** `data/season_guides.json` currently has **4** `outfit_boards` per season, whereas Module 2 of the target upgrade requires **at least 10 usable outfit colour combinations per season** across Everyday, Work, Casual, Occasion, Festive, and Neutral+Accent categories, plus practical shopping/fabric-texture/lighting/HEX guidance and interactive Personal Blueprint views.
- **Dependencies:** `Pillow`, Headless Edge/Chrome, `pypdf`, self-hosted WOFF2 fonts.
- **Needs improvement / integration:** Keep all 32 PNGs and 16 2-page PDFs working; add interactive Module 2 Personal Colour & Beauty Blueprint with $\ge 10$ outfit combinations per season, shade-testing guidance, and printable 1-page + detailed personal reports.

### EF-17 · Garment Colour Match (`F3` — Tab 6)
- **Status:** Verified working
- **Relevant files:** `dist/deploy_web/js/color_science.js` (`classifyColourMatch`), `dist/deploy_web/js/studio_v2_tools.js` (`rankSeasonsForColour`), `tools/build_web_studios.py` (`renderColourMatch`)
- **Current behaviour:** Compares any colour (colour picker, `#HEX` input, or local garment photo `7×7` patch with arrow-key nudge buttons) against the selected season's 40 swatches using CIEDE2000 (`In your palette` $\le 6.0$, `Close` $\le 12.0$, `Style with caution` $\le 8.0$ to caution swatch, or `Outside`), explains face-proximity placement advice, and lists the Top-3 closest seasons.
- **Whether it works:** Yes — `640/640` self-match and caution-match unit tests + live browser test passed.
- **Known limitations:** Missing item category selection (Tops, Bottoms, Dresses, Outerwear, Shoes, Bags, Accessories, Jewellery), image-quality/shadow/filter/pattern detection & warnings, saving matched items to a persistent shortlist, side-by-side saved item comparison, removal of saved items, and the **Buy-or-Skip Assistant**.
- **Dependencies:** `GlowColor`, `GlowStudioV2`, `config/thresholds.json`.
- **Needs improvement / integration:** Upgrade into full **Module 3 — Personal Shopping & Colour Match + Buy-or-Skip Assistant** connected to the Shared Style Profile and Wardrobe data while preserving all existing CIEDE2000 Colour Match behaviour.

### EF-18 · Saved Results (`F7` — `My Palette` Tab 7)
- **Status:** Verified working
- **Relevant files:** `dist/deploy_web/js/studio_v2_tools.js` (`validateAndMigrateResults`, `createResultsStore`), `schemas/saved_results.schema.json`, `tools/build_web_studios.py` (`renderMyPalette`)
- **Current behaviour:** Stores up to 20 colour shortlist entries in `localStorage['glowup.v2.results']` (`schemaVersion: 2`), supports v1 migration, note editing, item deletion, Clear All, JSON file export/import (rejecting any image/base64 strings), `window.print()` A4 Personal Palette PDF, and `1080×1520` PNG export (with optional one-time 128px selfie thumbnail in RAM export only).
- **Whether it works:** Yes — verified in unit tests and Playwright runtime (`saved_results_count_after_settle: 1`).
- **Known limitations:** Only saves colour shortlist results; Clear All has no confirmation guard; does not yet coordinate with Profile, Shopping Shortlist, Capsule Plan, Closet Inventory, or Occasion Plans.
- **Dependencies:** `window.localStorage` (with in-memory session fallback).
- **Needs improvement / integration:** Preserve `glowup.v2.results` schema and backward compatibility 100%; integrate with the new Shared Data Service, safe confirmation reset, and Unified Report Service (Modules 5, 8).

### EF-19 · Multi-Photo Closet Audit (`F8` — Tab 8)
- **Status:** Verified working
- **Relevant files:** `dist/deploy_web/js/closet_worker.js`, `dist/deploy_web/js/color_science.js` (`extractDominantGarmentLab`), `dist/deploy_web/js/studio_v2_tools.js` (`computeClosetGaps`), `tools/build_web_studios.py` (`renderClosetAudit`, `runClosetBatch`)
- **Current behaviour:** Processes up to 30 local clothing photos (`256px` downscale, `40%` centre crop, near-white background skip $L^* > 95$, deterministic seeded Lab $k$-means in Web Worker with main-thread fallback), prompts for confirmation when $<10$ photos are selected, allows manual swatch colour override, computes Closet Harmony Score %, identifies missing core palette shades ($\Delta E_{00} > 12$), and exports a `1080×1080` photo-free Closet Score Card PNG.
- **Whether it works:** Yes — verified in 30-garment determinism tests and Playwright `<10` / `10` photo browser tests.
- **Known limitations:** Audited items live only in volatile `state.closetItems` (lost on refresh); lacks item category, purchase price, currency, wear count, condition, last-worn date, keep/restyle/repair/donate/sell decision, duplicate detection, cost-per-wear calculation, spending overview, and web Impulse Shield.
- **Dependencies:** `closet_worker.js`, `GlowColor`, `GlowStudioV2`.
- **Needs improvement / integration:** Retain batch photo scanner intact and allow importing scanned garments directly into the persistent **Module 6 — Closet Audit, Cost-Per-Wear & Impulse Shield** inventory, sharing data with Capsule Builder, Buy-or-Skip, and Occasion Planner.

### EF-20 · 12-Prompt AI Stylist Vault
- **Status:** Verified working
- **Relevant files:** `prompts/prompts_v2.json`, `tools/build_pwa.py`, `tools/build_documents.py`, `02_AI_Personal_Stylist_Prompt_Vault.pdf`, `dist/INTERNAL_CREATOR_ONLY/04_AI_Prompt_Vault_Notion_Import.md`
- **Current behaviour:** Provides 12 copy-ready prompts (Shortlist Check, Buy/Skip Cart Checker, 24-Piece Capsule, Caution/Cultural Buffer, 7-Day Travel Matrix, Makeup Tester, Salon Brief, Wedding/Festive Builder, Closet Audit Action Plan, Print/Pattern Check, Eyewear/Jewellery, Quarterly Budget/CPW) with 1-click Copy in `/app/`, 6-page A4 PDF, and Notion markdown with all 16 40-colour season blocks.
- **Whether it works:** Yes — verified in `test_v1_regression.py`, `test_release_suite.py`, and Playwright runtime.
- **Known limitations:** Each prompt currently has `title`, `when_to_use`, `inputs`, and `template`, but lacks `purpose`, step-by-step `instructions`, `example_input`, `example_output`, `how_to_use`, `limitations`, explicit per-card `privacy_reminder`, category filtering across the 9 required categories, and an auto-filled editable **Personal Style Profile** block to copy into external AI tools.
- **Dependencies:** `prompts/prompts_v2.json`, `master_16_seasons.json`.
- **Needs improvement / integration:** Upgrade in Stage 6 (Module 4) by additively enriching `prompts/prompts_v2.json` (preserving existing `id`, `number`, `title`, `when_to_use`, `inputs`, `template` keys for backward test compatibility!) and adding the editable AI Personal Style Profile copier.

### EF-21 & EF-22 · Free 5-Question Taster & Support/Legal/Proof Pages
- **Status:** Verified working
- **Relevant files:** `tools/build_web_studios.py` (`/free-taster/`, `/whats-new/`), `tools/build_web_pages.py` (`/help/`, `/privacy/`, `/terms/`, `/licence/`, `/proof/`), `policy.md`
- **Current behaviour:** Offline-capable 5-question starting-family quiz + PNG share card; troubleshooting FAQ (`/help/`); draft-free legal pages (`/privacy/`, `/terms/`, `/licence/`); consent-gated `/proof/` gallery; claim-linter-verified copy (`0` prohibited claims or brand names).
- **Whether it works:** Yes — all routes `HTTP 200`, `0` console errors, offline SW navigation to `/free-taster/` and `/help/` verified in Playwright.
- **Known limitations:** `/privacy/` and `/terms/` will need updated factual descriptions of any new `localStorage` keys added for the Style Profile, Wardrobe, Capsule, and Occasion modules (plus clear deletion/reset link and target-market legal review notes).
- **Dependencies:** `links.config.json`, `policy.md`.
- **Needs improvement / integration:** Update `/help/` and `/privacy/` in Stage 9 to document all new modules, storage keys, export/reset controls, and honest scope disclaimers while keeping Claim Linter 100% green.

### EF-23 · Sales Landing Page (`/sales/`) & Mode Toggle
- **Status:** Partially working
- **Relevant files:** `tools/build_web_pages.py`, `links.config.json`
- **Current behaviour:** Renders factual product landing page in `sales_page_mode: "landing"`, rendering disabled `Opening soon` buttons while `checkout_url_global` and `checkout_url_gift` are blank, and passing incoming UTM query strings through when valid Gumroad URLs are configured.
- **Whether it works:** HTML output works (`HTTP 200`, `0` console errors), **but** `build_pages()` crashes in clean temp directories during `sales_page_mode: "off"` testing due to BUG-02 (`FileNotFoundError` on `internal_qa/india_not_in_scope.md`).
- **Known limitations:** Checkout URLs are empty awaiting owner Gumroad product URLs.
- **Dependencies:** `links.config.json`, `policy.md`.
- **Needs improvement / integration:** Fix BUG-02 in Stage 2; update product contents table accurately in Stage 9 once Modules 1–8 are integrated.

### EF-24 · One-Link Installable Offline PWA Hub (`/app/` + `sw.js`)
- **Status:** Partially working
- **Relevant files:** `tools/build_pwa.py`, `release/ship/web/app/index.html`, `release/ship/web/app/manifest.webmanifest`, `release/ship/web/sw.js`
- **Current behaviour:** Serves installable PWA shell, registers `sw.js` (`glowup-v3-*`), precaches core studio/help/taster pages and WOFF2 fonts ($\le 12\text{ MB}$), lazy-caches 32 PNG cards and 16 PDF lookbooks, displays season card/lookbook downloader + quick guide summary, and lists all 12 prompts with Copy buttons.
- **Whether it works:** Service Worker claim and offline navigation work in Chromium (`test_optional_playwright_ux_privacy_and_viewports` passed), **but** Playwright viewport audit detected a `7px` horizontal overflow at `360×780` (`scrollWidth: 367px > 360px`, BUG-04).
- **Known limitations:** Currently a static hub without module completion status, "Continue where I left off", Personal Style Profile summary, shopping shortlist, capsule summary, closet audit summary, occasion plans, or unified data reset/export controls.
- **Dependencies:** `sw.js`, `manifest.webmanifest`, `master_16_seasons.json`, `data/season_guides.json`, `prompts/prompts_v2.json`.
- **Needs improvement / integration:** Fix `360px` horizontal overflow and upgrade `/app/` into the **Central Progress Dashboard (Section 5A & Module 8)** while preserving all existing card/lookbook downloads, prompt copy buttons, and `<= 12 MB` PWA precache budget.

### EF-25 · Gift Voucher Studio (`/gift-studio/`) & Gift PDF
- **Status:** Partially working
- **Relevant files:** `tools/build_web_studios.py` (lines 1952–2330), `release/ship/web/gift-studio/index.html`, `05_Gift_Messages_And_Guide.pdf`
- **Current behaviour:** Generates personalised greeting cards across 3 themes (`Emerald Festive`, `Editorial Cream`, `Espresso New Year`) and 2 formats (`1080×1350` 4:5 PNG at 2x scale + `5×7"` print PDF), validates optional recipient `https://` URL (appending `?ref=gift_voucher`), provides 4 1-click Copy gift messages (`#waGrid`), and contains zero `"private"` link claims.
- **Whether it works:** Interactive voucher preview, URL validator, PNG canvas generator, and 4 copy buttons work (`0` console errors).
- **Known limitations:**
  1. `0` navigation links on `/gift-studio/` (no link back to `/app/`, `/`, `/help/`, `/privacy/`, `/terms/`, `/licence/` — BUG-05).
  2. Live `checkout_url_gift` is empty (`Opening soon` disabled button) until owner creates separate Gumroad gift product.
  3. Recipient redemption/onboarding & expiry/refund guidance can be made clearer on-page alongside the voucher maker.
- **Dependencies:** Self-hosted WOFF2 fonts, `links.config.json`, `policy.md`.
- **Needs improvement / integration:** Add consistent header/footer navigation (`>= 44×44 px` targets), recipient redemption/onboarding instructions, and clear non-expiry / 7-Day Fix-or-Refund gift terms without inventing checkout URLs (Module 8).

### EF-26 & EF-27 · Wardrobe & Cost-Per-Wear Spreadsheet (`.xlsx` & Google Apps Script `.gs`)
- **Status:** `.xlsx` is **Partially working**; `.gs` is **Present but not tested** (live Google Sheets environment not connected)
- **Relevant files:** `tools/build_tracker_xlsx.py`, `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx`, `dist/INTERNAL_CREATOR_ONLY/build_2027_wardrobe_tracker.gs`, `dist/INTERNAL_CREATOR_ONLY/TRACKER_SETUP_AND_QA.md`
- **Current behaviour:** 6 worksheets (`START & SETUP`, `CLOSET AUDIT`, `CAPSULE PLANNER`, `IMPULSE SHIELD`, `SPEND LOG`, `PALETTE REFERENCE` with all 640 swatches). Sample arithmetic evaluates cleanly (`5` items, `60%` harmony, `$289` spend, `$911` remaining, `$14.65` avg CPW, `$129` Impulse Shield saved).
- **Whether it works:** Opens as valid OpenXML `.xlsx` and passes current basic cell assertions in `test_release_suite.py:475`, **but** Phase Zero inspection uncovered 3 defects in `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx`:
  1. **BUG-06:** `START & SETUP!B13` uses `AVERAGE('CLOSET AUDIT'!G2:G6)`, ignoring rows `7..500`.
  2. **BUG-07:** `START & SETUP!B10` lacks `IFERROR` (`#DIV/0!` when cleared), and `CLOSET AUDIT!G2:G6` (`IF(E2="","",IF(F2>0,E2/F2,E2))`) produces `#VALUE!` if text is entered in `F2` (`Times Worn`) because strings compare `> 0` in Excel.
  3. **BUG-08:** `.xlsx` has `0` OpenXML dropdown data validations, `0` sheet protections, no `styles.xml` number formatting, and formulas only on sample rows `2..6` / `3..7` (rows `7..200` lack pre-populated formulas).
- **Dependencies:** `master_16_seasons.json`, standard-library `zipfile` OpenXML writer.
- **Needs improvement / integration:** Harden `tools/build_tracker_xlsx.py` in Stage 5 (extend formula rows, add `IFERROR` + `ISNUMBER` guards for zero/blank/invalid wear counts, add OpenXML `styles.xml`, dropdown `<dataValidations>`, and optional warning-friendly formula cell protection while preserving all 6 sheets, existing sample data, and deterministic ZIP timestamps).

### EF-32, EF-33 & EF-34 · Broken Build/QA/Env Items Discovered in Phase Zero
1. **EF-32 (`package_release.py` Gate 5B — Broken):** Fails on `${giftHref}` inside `<script>` of `draping-studio/index.html` (`G4a:draping-studio/index.html:buy_link_same_host:${giftHref}`). Fix in Stage 2 so `python build_all.py` and `python package_release.py` exit `0`.
2. **EF-33 (`tools/build_web_pages.py:505` — Broken in isolated temp test):** Missing `(root / "internal_qa").mkdir(parents=True, exist_ok=True)` before writing `india_not_in_scope.md`, causing `test_v3_g0_g4` to fail. Fix in Stage 2 so `23/23` existing unit + Playwright tests pass (`100%` green baseline).
3. **EF-34 (`.venv` — Broken):** Local `.venv` lacks `Pillow`/`pypdf`; build/test commands must run with system `python` (Python `3.12.10`), which has `Pillow`, `pypdf`, and `playwright` installed.
