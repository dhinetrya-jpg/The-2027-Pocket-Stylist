# IMPLEMENTATION CHANGELOG

**Product (Working Upgrade Title):** 2027 Personal Colour & Capsule Wardrobe Glow-Up System  
**Configured Brand & Product (`links.config.json`):** Capsule Glow Studio · Personal Color & Capsule Styling Kit (2027 edition)  
**Active Branch:** `main`  
**Rollback Tag (Untouched Original Delivery):** `baseline-wave1-untouched` (`git checkout baseline-wave1-untouched`)

---

## Stage 1 — Full Project Audit & Baseline Protection (Complete)
- Initialised local Git repository (`.venv/` and `__pycache__/` excluded in `.git/info/exclude`), committed 100% untouched original delivery as tag `baseline-wave1-untouched` on `main`, and created branch `feat/glowup-2027-upgrade`.
- Executed full repository inventory, existing test suites, PDF/spreadsheet audits, and Headless Chromium runtime audit across all 12 baseline routes.
- Delivered `PROJECT_BASELINE_AUDIT.md` and `EXISTING_FEATURES_REGISTER.md` (recording `BUG-01` through `BUG-08` and `REVIEW-01`).

---

## Stage 2 — Shared Architecture, Data Protection & Baseline Bug Fixes (Complete)
- **Fixed `BUG-01` (`package_release.py`, `tools/build_web_studios.py`):** Pre-rendered the Draping Studio gift CTA in Python (`studio_gift_cta_tpl`) and stripped `<script>` blocks before DOM tag scanning in `verify_gumroad_checkout_and_mode_gates` so Gate 5B no longer false-fails on `${giftHref}` while preserving disabled `Opening soon` buttons when `checkout_url_gift` is empty.
- **Fixed `BUG-02` (`tools/build_web_pages.py`):** Created `internal_qa/` directory before writing `india_not_in_scope.md`, fixing isolated temp-directory builds in `test_v3_g0_g4_gumroad_checkout_modes_allowed_hosts_and_off_mode`.
- **Fixed `BUG-04` (`tools/build_pwa.py`):** Fixed `367px > 360px` horizontal overflow on `/app/` with responsive `minmax(min(100%, ...), 1fr)` grids and `overflow-wrap: anywhere` on `<pre>`.
- **Fixed `BUG-05` (`tools/build_web_studios.py`):** Added accessible `>= 44x44px` header and footer navigation links to `/gift-studio/`.
- **Created `dist/deploy_web/js/shared_store.js` (`window.GlowShared`):** Versioned client-side data service with separate `localStorage` keys (`glowup.v3.profile` and `glowup.v3.wardrobe`), read-only linking to `glowup.v2.results` (never modifying or deleting existing customer colour results by default), image-payload rejection (`FORBIDDEN_IMG_RE`), corrupt/newer-version backup protection (`.corrupt-backup`), memory fallback when storage is unavailable, safe Cost-Per-Wear calculation, atomic JSON export/import, confirmed reset, and completed-sections-only Unified Report builder.
- **Added Unit Test Harness:** `tests/js/shared_store.test.js` + `tests/test_shared_store.py` wired into `build_all.py`.

---

## Stage 3 — Core Colour Experience: Module 1 & Module 2 (Complete)
- **Module 1 Upgrade (`tools/build_web_studios.py`, `dist/deploy_web/js/studio_v2_tools.js`):**
  - Preserved all 8 Draping Studio tabs, Linear-RGB Cast Fix, 3-slot Lighting Stability check, 4-point Hex Sampler + 5x loupe, 16 palettes (640 swatches), 10 Sister Tie-Breakers, Settle-It split mode, PNG card export, and My Palette (`glowup.v2.results`).
  - Expanded `Photo Prep & Limits` guidance (indirect window daylight, plain neutral wall background, no beauty filters/heavy makeup, exposure lock, camera auto-white-balance & uncalibrated display limits, scope disclaimer).
  - Added `assessFourDimensions()` in `studio_v2_tools.js` and the **4-Dimension Guide** accordion (`#guidedAssessmentDetails`) covering **Undertone** (including independent Olive overtone handling), **Depth/Value** (never defaulting deep skin exclusively to Deep seasons), **Chroma**, and **Contrast**, returning honest uncertainty (`Close call`, `primarySeason: null`) when fewer than two cues are clear, plus 1-click Settle-It loading and sync into `glowup.v3.profile`.
  - Kept the two top accordions in a 2-column `.photo-tools-grid` so `#mainStage` stays well above `y < 700px` on `390x844` mobile screens.
- **Module 2 New Build (`tools/build_blueprint_data.py`, `data/blueprint_16_seasons.json`, `tools/build_blueprint_page.py`, `dist/deploy_web/blueprint/index.html`):**
  - Generated `12` validated outfit colour combinations per season (`192` combinations total across Everyday, Work, Casual, Occasion, Festive, and Neutral + Accent), all cross-checked against `master_16_seasons.json`.
  - Built dedicated `/blueprint/` web module connected to `glowup.v3.profile` and `glowup.v2.results`: 12 signature colours, 8 power neutrals, 8 accents, 4 test-carefully colours, click-to-copy HEX swatches, jewellery metals/gemstones, lip/blush/eye/hair shade families (zero brand/commercial product shade claims), in-person daylight testing tips, fabric texture/lighting/HEX limitation notes, **One-Page Reference** vs **Detailed Guide** toggle, A4 print stylesheet, `1080x1620` Digital Swatch Sheet PNG generator, and same-origin Quick/Full Card + 2-Page Lookbook downloads.

---

## Stage 4 — Shopping Experience: Module 3 & Buy-or-Skip Assistant (Complete)
- **Module 3 Upgrade (`tools/build_web_studios.py`, `dist/deploy_web/js/studio_v2_tools.js`, `dist/deploy_web/js/shared_store.js`):**
  - Preserved CIEDE2000 garment colour matching, hex/picker input, 7x7 patch sampling, and Top-3 matching seasons in Tab 6 (`?tool=match`).
  - Added 8-category selector (`top`, `bottom`, `dress`, `outerwear`, `shoes`, `bag`, `accessory`, `jewellery`).
  - Added `analyzeImagePatchQuality()` detecting dark shadows (`L* < 13`), studio glare/white background bleed (`L* > 95`), high-variance prints/stripes (`spread ΔE00 > 14`), and tiny low-resolution images, plus collapsible guidance on store lighting, shadows, filters, patterns, and screen variation.
  - Added `getCategoryStylingAdvice()` tailored to near-face vs away-from-face categories.
  - Added `evaluateBuyOrSkip()` multi-factor decision assistant scoring colour compatibility, live `glowup.v3.wardrobe` category/colour overlap (`ΔE00 <= 10`) and open category gaps, outfit versatility (`3+`, `1-2`, `0`), lifestyle frequency, and profile budget fit — returning `Good potential purchase`, `Consider before purchasing`, or `Probably unnecessary right now` with transparent factor explanations and a **customer override selector**.
  - Added persistent `glowup.v3.shopping` storage (`matchItems`) supporting saving items, toggling shopping shortlist filter, comparing saved items side by side, and removing items.

---

## Stage 5 — Wardrobe Experience: Module 5 & Module 6 + `.xlsx` Hardening (Complete)
- **Fixed `BUG-06`, `BUG-07`, `BUG-08` (`tools/build_tracker_xlsx.py`):**
  - Expanded `START & SETUP` `Average Cost-Per-Wear` range from `G2:G6` to `IFERROR(AVERAGE('CLOSET AUDIT'!G2:G500),0)` and wrapped `In-Season Harmony Ratio` in `IFERROR(...,0)`.
  - Replaced text-fragile CPW formula with `IF(OR(A{r}="",E{r}="",NOT(ISNUMBER(E{r}))),"",IF(AND(ISNUMBER(F{r}),F{r}>0),E{r}/F{r},E{r}))` pre-populated across rows `2..200` (and Impulse Shield across rows `3..200`).
  - Added OpenXML `xl/styles.xml`, `<dataValidations>` dropdowns across tabs 1–5, frozen header panes, custom column widths, read-only `<sheetProtection>` on `PALETTE REFERENCE` (640 rows), and backward-compatible default arguments on `_sheet_xml()` for `build_deep_palettes.py` and `build_kpi_xlsx.py`.
- **Module 5 Guided Capsule Wardrobe Builder (`tools/build_planner_page.py` -> `/planner/?tab=capsule`):**
  - Built adaptable workflow taking optional lifestyle, work setting, climate, style preference, target size (`Compact`, `Balanced`, `Extended` — never forcing a rigid count), clothing categories, budget, saved season palette, and owned `glowup.v3.wardrobe` items.
  - Generates editable capsule slots (add/remove items, edit names/shades/quantities, toggle `Already Owned` and `Shopping Priority`, sync priorities into `glowup.v3.wardrobe`), 8 outfit formulas, persistent save in `glowup.v3.capsule`, A4 print/PDF, and `.txt` export.
- **Module 6 Closet Audit, Cost-Per-Wear & Impulse Shield (`tools/build_planner_page.py` -> `/planner/?tab=closet` & `?tab=impulse`, plus `tools/build_web_studios.py`):**
  - Built persistent clothing inventory in `glowup.v3.wardrobe` with category, colour name/HEX, price, selectable 3-letter currency, wear count (`+1 Wear` quick button and safe zero/blank handling), condition, last-worn date, `keep`/`restyle`/`repair`/`donate`/`sell` decisions, potential near-duplicate detection (`ΔE00 <= 8` in same category, requiring customer confirmation), category gap summary, and spend/CPW totals.
  - Added `#sendClosetToInventoryBtn` in Draping Studio Tab 8 (`?tool=closet`) so batch-scanned garment colours can be sent directly into `glowup.v3.wardrobe`.
  - Built interactive **Impulse Shield** (`?tab=impulse`) with all 7 reflection questions, optional `24-hour` or `48-hour` reflection pause timestamps, and `Skipped` / `Planned Buy` / `Remove` resolution controls stored in `glowup.v3.shopping.impulseItems`.

---

## Stage 6 — AI Stylist Vault & Personal Style Occasion Planner: Module 4 & Module 7 (Complete)
- **Module 4 Enriched AI Prompt Vault (`tools/build_prompts_metadata.py`, `prompts/prompts_v2.json`, `/planner/?tab=prompts`):**
  - Preserved all 12 prompts and byte-identical `template` strings (maintaining Studio Prompt #1 parity).
  - Enriched every prompt with `category` (covering all 9 required categories: `Colour analysis`, `Outfit creation`, `Shopping`, `Capsule wardrobe`, `Closet organisation`, `Beauty`, `Occasion styling`, `Budget-conscious styling`, `Travel styling`), `purpose`, `instructions`, `required_inputs`, `example_input`, `example_output`, `how_to_use`, `limitations`, and `privacy_reminder`.
  - Built editable **Reusable AI Personal Style Profile** box (auto-filled from `glowup.v3.profile` and owned closet items, zero automatic external network transmission, works with free external AI tools) plus `Copy Prompt` and `Copy Profile + Prompt` buttons.
- **Module 7 Personal Style & Occasion Planner (`/planner/?tab=occasions`):**
  - Built guided planner supporting all 13 required occasions (`Everyday`, `Casual`, `Work`, `Meetings`, `Parties`, `Dinners`, `Christmas`, `New Year`, `Weddings`, `Celebrations`, `Travel`, `Holidays`, `Seasonal transitions`) plus formality, climate, colour direction, budget approach, comfort preferences, and style preference.
  - Generates **3 distinct, culturally flexible outfit options** per occasion (relaxed/modern separates, tailored/structured, or flowing/draped dress/tunic/kaftan/kurtas-friendly silhouettes), each with 4 palette swatches, accessories, jewellery metals, makeup direction, matching owned closet items, and an optional low-pressure shopping gap, with save/remove in `glowup.v3.occasions`.

---

## Stage 7 — Central Dashboard, Unified Report, Gift Guide & PWA Integration (Complete)
- **Upgraded `/app/` Central Styling Hub (`tools/build_pwa.py`):**
  - Added progressive 10-step journey bar, **Continue Where You Left Off** resume card (`glowup.v3.progress`), live snapshot strip, and **8 Module Status Cards** reflecting real saved data (zero fake progress indicators).
  - Added **Editable Personal Style Profile** form synced across all modules.
  - Added **Unified Personal Colour & Wardrobe Report** (`#unifiedReportPrintArea`) rendering only completed sections via `GlowShared.buildReport()` with A4 Print/PDF and `.txt` download.
  - Added **Full Backup JSON Export**, **Validated JSON Import** (with confirmation), **Two-Step Confirmed Safe Reset** (with optional checkbox for `glowup.v2.results`), and transparent device-storage/no-cloud-sync notices while preserving the 16-season Cards/Lookbooks browser, 12-prompt quick-copy list, and PWA update toast.
  - Added `./blueprint/` and `./planner/` to `sw.js` offline precache (`1.19 MB` total, well within the `12 MB` budget) and wired `build_blueprint_page` + `build_planner_page` into `build_studios`.
- **Upgraded `/`, `/gift-studio/`, `/help/`, and `/privacy/` (`tools/build_web_studios.py`, `tools/build_web_pages.py`):**
  - Linked `/blueprint/` and `/planner/` from Root Switcher (`/`) and footers.
  - Added complete **Gift Purchase, Recipient Redemption, Onboarding & Terms** guide on `/gift-studio/` (zero `"private"` tokens, disabled `Opening soon` CTA preserved until owner supplies `checkout_url_gift`).
  - Updated `/privacy/` and `/help/` to document all `glowup.v2.results` and `glowup.v3.*` `localStorage` keys, manual-only AI prompt copy-paste, JSON backup export, and Safe Reset.

---

## Stages 8 & 9 — Automated QA, Full Build Verification & Release Documentation (Complete)
- Expanded `tests/js/shared_store.test.js` to `31` Node unit tests covering `shared_store.js` and new `studio_v2_tools.js` functions (`assessFourDimensions`, `analyzeImagePatchQuality`, `getCategoryStylingAdvice`, `evaluateBuyOrSkip`).
- Added `tests/test_v3_upgrade_e2e.py` (4 integration tests including the full 14-step customer journey in Headless Chromium, multi-viewport `360/390/768/1280` overflow checks, `>= 44x44px` tap-target checks, and offline Service Worker navigation for `/blueprint/` and `/planner/`) and wired it into `build_all.py`.
- Fixed 3 defects caught during full build & E2E testing: backward-compatible optional `col_widths` in `build_tracker_xlsx._sheet_xml`, four `11.5px -> 12px` CSS badge font sizes, and a `34px` flex-child overflow on `#bpSeasonSelect` at `360px` width on `/blueprint/`.
- Rebuilt all PNGs, PDFs, `.xlsx` workbooks, `release/ship/` (`132` files, `32.02 MB`), verified all 11 static release gates PASS, verified all 5 automated test suites PASS, and delivered all 15 required documentation files at the repository root.

---

## Stage 10 — Viral USP Pack v1: Consistency Check, 9:16 Drape Reveal Video & Colour Passport (Complete)
- **Feature Flags & Archetype Dataset (`config/features.json`, `data/passport_archetypes.json`):**
  - Added `"drape_reveal": true`, `"consistency_check": true`, and `"colour_passport": true` in `config/features.json` (when `false`, generators omit UI and `<script src="../js/viral_tools.js">` cleanly).
  - Created `data/passport_archetypes.json` with 16 claim-linter-verified seasonal archetype titles (`<= 24` chars) and subtitles (`<= 70` chars).
- **Pure On-Device Viral Module (`dist/deploy_web/js/viral_tools.js`):**
  - Implemented UMD `window.GlowViral` module: `computeTrustScore`, `validateConsistency` (with `FORBIDDEN_IMG_RE` image-payload guard), `pickCompareSeason`, `pickRecorderMime`, `buildRevealTimeline` (`8000ms @ 30fps`), `pickTextColour` (WCAG `>= 4.5:1` across all 640 swatches and `85%`-tinted backgrounds), `renderColourPassportCanvas` (`1080x1350` & `1080x1920`), and `renderRevealFrame` (`1080x1920` 5-scene animated reveal with optional privacy crop and 6 signature swatches).
- **Feature B — Multi-Lighting Consistency Check ("Trust Score") (`tools/build_web_studios.py`, `dist/deploy_web/js/shared_store.js`, `tools/build_pwa.py`):**
  - Added `✓ Consistency Check` tab (`data-tab="consistency"`, `?tool=consistency`) in `/draping-studio/` comparing 2–3 lighting slots with cheek skin sampling (`GlowStudioV2.rankSeasonsForColour`) and optional white-reference linear-RGB cast correction.
  - Registered single new `localStorage` key `glowup.v3.consistency` in `shared_store.js` (backup export/import, Safe Reset, `.corrupt-backup` protection, and Unified Report section when present) plus `/app/` snapshot card and optional onboarding step 11.
- **Feature C — Shareable Colour Passport (`tools/build_web_studios.py`, `tools/build_pwa.py`):**
  - Added `"🪪 Create Colour Passport"` modal in `/draping-studio/` (`mypalette` tab) and `/app/` (Colour Direction card) supporting `1080x1350 (Feed 4:5)` and `1080x1920 (Story 9:16)`, optional unticked circular photo crop, deterministic `CGS-...` passport code, Web Share (`navigator.canShare`) or PNG download.
- **Feature A — 9:16 Drape Reveal Video Exporter (`tools/build_web_studios.py`):**
  - Added `"🎬 Create Reveal Video"` modal in `/draping-studio/` (`seasons` and `mypalette` tabs) with compare-season picker (`pickCompareSeason`), `Show season name` / `Privacy crop` / `Add my 6 signature colours` toggles, `canvas.captureStream(30)` + `MediaRecorder` (`4 Mbps` MP4/WebM), and automatic `1080x1920` split PNG + 4-frame PNG fallback when `MediaRecorder` is unsupported.
- **Help, Docs & Automated Tests (`tools/build_web_pages.py`, `tests/js/viral_tools.test.js`, `tests/test_viral_tools.py`, `tests/test_viral_usps.py`, `build_all.py`):**
  - Added FAQs `#13–#15` on `/help/`, updated `/privacy/` storage disclosure, added Node unit tests (`tests/js/viral_tools.test.js`) and Playwright Chromium E2E + fallback + flags-off suite (`tests/test_viral_usps.py`), and wired `[Tests G]` into `build_all.py`.
