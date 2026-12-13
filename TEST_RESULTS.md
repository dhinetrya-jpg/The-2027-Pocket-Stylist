# TEST RESULTS

**Execution Timestamp:** 13 December 2026 (`docs/V3_EVIDENCE.md` captured from real `python build_all.py` execution)  
**Environment:** Windows · Python `3.12.10` (`Pillow`, `pypdf`, `playwright` Headless Chromium) · Node.js `v24.17.0` · Headless Microsoft Edge/Chromium PDF Renderer  
**Overall Automated Build & Test Verdict:** **PASS (`0` failures, `0` errors across all 11 static release gates, 28 Python `unittest` methods, and 31 Node.js unit tests)**

---

## 1. Static Release Quality Gates (`package_release.py`)

| Gate | Description | Result | Measured Evidence |
|---|---|---|---|
| **Gate 1** | Release & Ship Hygiene (`B9` & JSON Schemas) | **PASS** | `release/ship/` clean (`132` files, `33,579,238` bytes / `32.02 MB`, `web/` + `customer_bundle/` only; zero internal/draft files) |
| **Gate 2** | Palettes (`16x40`) & 32 Swatch Cards (`>=24px`) | **PASS** | `16` Quick + `16` Full `1080x1920` PNGs, min font `24px`, min CIE76 `14.86`, min WCAG AA contrast `4.58:1` |
| **Gate 2B** | Hue-Name Validator, Neutral $C^* \le 20$ & F3 Parity | **PASS** | `0/640` hue-name mismatches; `32/32` new neutrals $C^* \le 20$ (mean `13.41`); `640/640` F3 exact matches |
| **Gate 3** | Vector PDFs (A4 / 9:16, 2-Page Lookbooks & Hexes) | **PASS** | `23` selectable-text vector PDFs verified |
| **Gate 4** | Privacy, Fonts (`>=12px`), Offline Precache & JS Budget | **PASS** | `0` external assets; `/free-taster/`, `/help/`, `/blueprint/`, `/planner/` precached (`1.19 MB <= 12 MB`); Studio + Shared JS **`68.6 KB` gzipped** (`<= 250 KB`) |
| **Gate 5** | Zero `'private'` & Zero Draft Leaks (`B2` / `C4`) | **PASS** | `0` `'private'` on Gift Studio/PDF; `0` `'DRAFT'` / `'Internal Status'` / `'lawyer review'` in customer web, bundle & ship |
| **Gate 5B** | Gumroad Checkout & Mode Gate (`G0–G4`) | **PASS** | `mode=landing`, `global=Opening soon`, `gift=Opening soon` (`0` same-host checkout links or `#checkout` anchors) |
| **Gate 6** | Delivery Parity: Start Here PDFs & Backup ZIP (`C8`/`G6`) | **PASS** | A4 PDF, Mobile 9:16 PDF, Master Portal HTML, and `OPTIONAL_OFFLINE_BACKUP.zip` match all `7/7` canonical config links |
| **Gate 7** | Cross-Asset Counts & Policy Sync (`C7`) | **PASS** | `32` cards, `2`-page lookbooks, `40` colours/season, `12` prompts, and `policy.md` tokens synced across web & PDFs |
| **Gate 8** | Claim & Brand Linter (`B5` & Gate 8) | **PASS** | `0` prohibited accuracy/guarantee/diagnostic/avoid/star-rating claims or third-party cosmetic brand names |
| **Gate 9** | Support Mailbox Domain Check (`B4` / `C10`) | **WARN** | `dhinetrya@gmail.com` warns by default and intentionally fails `--strict` until owner supplies branded mailbox (`CONFIG-02`) |
| **Gate 10** | Live URL Reachability (`C1`) | **PASS (Static)** | `STATIC GATES PASSED - NOT LIVE-TESTED` (`python tools/verify_live_links.py` ready for post-deploy execution) |

---

## 2. Automated Test Suite Results

| Suite | Command | Tests Run | Passed | Failed | Duration | Key Verified Behaviours |
|---|---|---|---|---|---|---|
| **Negative Safeguard Checks** | `build_final_portal.py --strict` & `tools/apply_review.py --require-review` | 2 gate checks | 2 (expected non-zero block) | 0 | `0.8s` | Proves `--strict` blocks free-mail `gmail.com` and `--require-review` blocks while `288` swatches + `16` guides remain `pending` |
| **Suite A — v1 Regression** | `python -m unittest discover -s tests/regression -v` | 4 | **4** | 0 | `0.4s` | Draping Studio, Gift Studio, 16 Quick Cards, 16 Lookbooks, 12 Prompts, 7p Guide, Start Here Portal links |
| **Suite B — Palette & Cross-Asset** | `python -m unittest discover -s tests -p test_palette_names.py -v` | 5 | **5** | 0 | `3.6s` | 16 fixtures, `0/640` hue mismatches, neutral chroma & $\Delta E_{00} \ge 6.0$, JSON/Studio/Lookbook 640-pair equality |
| **Suite C — Master Release + Playwright** | `python -m unittest discover -s tests -p test_release_suite.py -v` | 14 | **14** | 0 | `76.8s` | Sharma CIEDE2000 + Node parity, 27 Settle-It combinations, 640-swatch Colour Match, Cast Fix, `glowup.v2.results` migration, 30-item Closet Audit `<20s`, `sales_page_mode='off'` isolated build, `360px` header `<=72px`, `390x844` `#mainStage y < 700px`, `<10` photo Closet Audit guard, `>=44x44px` tap targets, Proof consent gate, offline Service Worker |
| **Suite D — Shared Store & Studio Decision Unit Tests** | `node --test tests/js/shared_store.test.js` (via `test_shared_store.py`) | 31 | **31** | 0 | `0.22s` (`1.35s` wrapper) | Profile & separate 500-item wardrobe validation, image rejection, corrupt backup, memory fallback, `glowup.v2.results` immutability, Cost-Per-Wear (`normal`/`0`/`blank`/`invalid`/`no-price`), shopping matches/shortlist/override, impulse items, capsule, occasions, progress, expanded `buildReport` + XSS escaping, atomic `exportAll`/`importAll`, `reset`, `assessFourDimensions` (insufficient cues, olive, deep skin), `analyzeImagePatchQuality`, `getCategoryStylingAdvice`, `evaluateBuyOrSkip` |
| **Suite E — Upgrade Data, `.xlsx` & 14-Step E2E Journey** | `python -m unittest discover -s tests -p test_v3_upgrade_e2e.py -v` | 4 | **4** | 0 | `6.6s` | `blueprint_16_seasons.json` (16x12 = 192 combos, 100% hex integrity, 0 claims), `prompts_v2.json` (12 prompts x 10 fields / 9 categories), hardened 6-sheet `.xlsx` (`styles.xml`, `<dataValidations>`, frozen panes, `IFERROR`/`ISNUMBER` rows 2..200, `PALETTE REFERENCE` `<sheetProtection>`), full 14-step customer journey in Headless Chromium, `0` horizontal overflow at `360/390/768/1280`, `>=44x44px` tap targets on `/app/`, `/blueprint/`, `/planner/`, `/gift-studio/`, offline SW navigation to `/blueprint/` and `/planner/`, `0` console/page/network errors |

---

## 3. Defects Caught & Fixed During Stage 8 Verification

1. **`tools/build_tracker_xlsx.py` `_sheet_xml()` positional argument compatibility:** Full `python build_all.py` caught that `tools/build_deep_palettes.py` and `tools/build_kpi_xlsx.py` call `_sheet_xml(rows)` without `col_widths`. Made `col_widths=None, freeze_row=0` optional defaults; verified full 11-step build passes.
2. **Gate 4 minimum CSS font size (`11.5px -> 12px`):** Static Gate 4 caught four `font-size: 11.5px` status badge rules in `tools/build_pwa.py` and `tools/build_planner_page.py`. Raised all four to `12px`; Gate 4 passed.
3. **Mobile `#mainStage` above-the-fold budget (`y == 700px -> y == 648px < 700px`):** `test_optional_playwright_ux_privacy_and_viewports` caught `#mainStage` at `y = 700px` on `390x844` when two `<details>` accordions stacked vertically on `/draping-studio/`. Placed `Photo Prep & Limits` and `4-Dimension Guide` side-by-side in `.photo-tools-grid`; `#mainStage` moved well above `y < 700px` across all tabs.
4. **Mobile `360px` flex-child overflow on `/blueprint/` (`394px -> 360px`):** `test_04_full_14_step_customer_journey` caught a `34px` horizontal overflow caused by `#bpSeasonSelect` inside an unconstrained flex `<label>` at `360x780`. Added `min-width: 0; max-width: 100%; width: 100%;`; verified `0px` overflow across all 4 viewports.

---

## 4. Browser, Device & Real-World Checks Not Simulated (Honest Scope Boundary)

- **Verified Automatically:** Headless Chromium (Blink/V8 — Chrome/Edge engine) across `360x780`, `390x844`, `768x1024`, `1280x800`, and `1280x860` viewports; Headless Microsoft Edge vector PDF generation; OpenXML `.xlsx` structural/formula/validation XML verification; Node.js `v24.17.0` unit tests.
- **Not Executed in This Windows Sandbox (Requires Owner Post-Deploy Action):**
  - Physical Apple iPhone / iPad Safari (WebKit) testing (`Save to Photos` long-press modal, `Add to Home Screen` PWA, iOS print sheet).
  - Desktop Firefox (Gecko) and macOS Safari visual spot-check.
  - Opening `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` interactively inside desktop Microsoft Excel and live Google Sheets web UI (`internal/device_test_checklist.md`).
  - Live external HTTP checks against deployed Cloudflare Workers/Pages + live Gumroad checkout (`internal/live_check_checklist.md` / `python tools/verify_live_links.py`).
