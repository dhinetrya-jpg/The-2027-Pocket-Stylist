# TEST PLAN

**Product:** 2027 Personal Colour & Capsule Wardrobe Glow-Up System (`Capsule Glow Studio · 2027 edition`)  
**Scope:** Full test strategy covering Regression (17A), Module Testing (17B), End-to-End Integration Journey (17C), Cross-Browser (17D), Cross-Device/Viewport (17E), Spreadsheet Compatibility (17F), Performance & Budgets (17G), and Release Safeguard Gates (18).

---

## 1. Automated Test Architecture

All automated suites are executed by `python build_all.py` and logged verbatim into `docs/V3_EVIDENCE.md`:

| Suite | File(s) | Runner | Coverage Focus |
|---|---|---|---|
| **Static Release Quality Gates (1–10)** | `package_release.py` | Python 3.12 | Ship folder hygiene (`B9`), JSON Schemas, 640-swatch CIE76/CIEDE2000 & WCAG contrast, 23 vector PDFs, `>=12px` fonts & `<=250 KB` gzipped JS budget, zero `"private"` / `DRAFT` leaks, Gumroad checkout/mode rules (`G0–G4`), 7/7 Start Here PDF & ZIP link parity, Gate 8 Claim & Brand Linter, free-mail support domain check (`B4`), static vs live URL marker check |
| **Suite A — v1 Core Regression** | `tests/regression/test_v1_regression.py` (4 tests) | `unittest` | Draping Studio core tabs, Gift Studio, 16 Quick Cards, 16 Lookbooks, 12 Prompts, 7-page Guide, Master Portal & Start Here PDFs |
| **Suite B — Palette & Cross-Asset Parity** | `tests/test_palette_names.py` (5 tests) | `unittest` | 16 calibration fixtures, `0/640` hue-name mismatches, `32/32` new neutrals $C^* \le 20$ and $\Delta E_{00} \ge 6.0$, 100% hex/name parity across `master_16_seasons.json`, Draping Studio, and 16 PDF Lookbooks |
| **Suite C — v2/v3 Colour Science, Gates & Playwright UX** | `tests/test_release_suite.py` (14 tests) | `unittest` + Node + Playwright Chromium | Sharma (2005) 34-pair CIEDE2000 dataset + Python/JS parity, all 27 Settle-It vote combinations, 640-swatch Colour Match, Linear-RGB Cast Fix recovery, `glowup.v2.results` v1->v2 migration & tamper rejection, 30-garment Closet Audit determinism `<20s`, `sales_page_mode='off'` isolated build, `360px` header `<=72px`, `390x844` `#mainStage y < 700px`, `<10` photo Closet Audit confirmation, `>=44x44px` tap targets, offline Service Worker |
| **Suite D — Shared Data & Decision Tools Unit Suite** | `tests/js/shared_store.test.js` (31 tests) via `tests/test_shared_store.py` | `node --test` | `glowup.v3.profile`, `glowup.v3.wardrobe` (500-item cap, duplicate ID rejection), `glowup.v3.shopping` (shortlist, customer override, impulse items), `glowup.v3.capsule`, `glowup.v3.occasions`, `glowup.v3.progress`, safe Cost-Per-Wear (`normal`, `0`, `null`, `invalid`, `missing price`), `buildReport` (empty vs completed sections, XSS escaping), atomic `exportAll`/`importAll`, `reset` (`glowup.v2.results` immutability), `assessFourDimensions` (insufficient cues, olive, deep skin), `analyzeImagePatchQuality`, `getCategoryStylingAdvice`, `evaluateBuyOrSkip` |
| **Suite E — Upgrade Data, `.xlsx` & 14-Step E2E Journey** | `tests/test_v3_upgrade_e2e.py` (4 tests) | `unittest` + Playwright Chromium | `blueprint_16_seasons.json` (16 seasons x 12 combos, 100% hex validity, 0 claims), `prompts_v2.json` (12 prompts x 10 fields across 9 categories), hardened 6-tab `.xlsx` (`styles.xml`, frozen headers, `<dataValidations>`, `IFERROR`/`ISNUMBER` rows 2..200, `PALETTE REFERENCE` `<sheetProtection>`), full 14-step customer journey, `360/390/768/1280` overflow check, `>=44x44px` tap targets on `/app/`, `/blueprint/`, `/planner/`, `/gift-studio/`, offline SW navigation to `/blueprint/` and `/planner/` |

---

## 2. Detailed Test Cases by Requirement Category

### A. Regression Testing Plan (Section 17A)
Verify zero regressions across all pre-existing capabilities after every stage:
1. Draping Studio loads all 8 tabs, pan/zoom/keyboard controls, Linear-RGB Cast Fix, 3-slot Lighting Spread, and 4-point Hex Sampler.
2. Colour science (`color_science.py` & `color_science.js`) matches Sharma-Wu-Dalal (2005) within `1e-4`.
3. All 16 palettes (640 swatches), 32 PNG cards (`1080x1920`), and 16 2-page A4 PDF lookbooks load/open cleanly.
4. Garment Colour Match, `My Palette` (`glowup.v2.results`), and 10–30 photo Web Worker Closet Audit continue working identically.
5. PWA manifest, icons, versioned `sw.js`, and offline navigation to `/free-taster/` and `/help/` remain intact.
6. All 23 vector PDFs, Notion prompt markdown, 6-sheet `.xlsx` & `.gs` wardrobe trackers, Gift Studio, Free Taster, What's New, Help, Privacy, Terms, Licence, and Proof pages load with `0` console errors and `0` off-origin requests.

### B. Module Edge-Case Testing Plan (Section 17B)
Test every new and upgraded module against:
- **Valid data:** Complete profile, valid `#RRGGBB` hexes, multi-currency amounts (`USD`, `GBP`, `EUR`, `CAD`, `AUD`, `CHF`, `GEL`), real `YYYY-MM-DD` dates.
- **Empty data:** Fresh browser (`localStorage` empty) -> Unified Report shows empty guidance without fake sections; dashboard pills show `Not started yet` / `0 items`; Blueprint defaults cleanly to season 1 while noting no personal result is saved yet.
- **Invalid / malicious data:** Unknown JSON keys, negative prices, non-integer wears (`1.5`, `"many"`), invalid dates (`2026-02-30`), base64/blob image strings (`data:image/png;base64,...`), `<script>` payloads in style notes, corrupt `localStorage` JSON (`{not json`), and future `schemaVersion: 99` records.
- **Incomplete / ambiguous profiles:** 4-Dimension Guide with only 1 cue selected -> returns `uncertain: true`, `primarySeason: null`; Olive undertone -> returns `Close call` two-season shortlist with daylight verification advice.
- **Persistence & navigation:** Repeated saves, browser refresh, back/forward tab & query-parameter navigation (`?tool=match`, `?tab=capsule`, `?tab=occasions`), JSON export/import round-trip, two-step Safe Reset.

### C. 14-Step End-to-End Integration Journey (Section 17C)
1. Create & save Personal Style Profile in `/app/`.
2. Run Guided 4-Dimension Colour Discovery in `/draping-studio/` (testing both insufficient-cue uncertainty and 4-cue shortlist).
3. Save colour direction (`True Autumn`) to `glowup.v2.results` and sync to `glowup.v3.profile`.
4. Open `/blueprint/` and verify auto-selected `True Autumn`, 12 outfit combinations, One-Page vs Detailed toggle, and swatch tools.
5. Upload a garment PNG in `/draping-studio/?tool=match`, select category (`top`), and sample a 7x7 patch.
6. Save the matched garment item and mark it on the shopping shortlist.
7. Run Buy-or-Skip evaluation and apply a customer override (`Good potential purchase`).
8. Generate and customise a Capsule Wardrobe in `/planner/?tab=capsule` (toggle owned & priority items).
9. Add Closet Audit items in `/planner/?tab=closet` (including a `0`-wear item for safe CPW) and log a 24-hour reflection item in `?tab=impulse`.
10. Open `/planner/?tab=prompts`, verify pre-filled Reusable AI Style Profile text, and filter/copy prompts.
11. Generate 3 culturally flexible options for `Weddings` in `/planner/?tab=occasions` and save a plan.
12. Open `/app/` and verify live module completion cards + Unified Personal Colour & Wardrobe Report across all completed sections.
13. Refresh `/app/` in the browser.
14. Confirm all saved profile, colour, shopping, capsule, closet, impulse, and occasion data remains intact with `0` image strings in `localStorage`.

### D. Cross-Browser & Cross-Device Testing Plan (Sections 17D & 17E)
- **Automated Engine Executed:** Headless Chromium (Playwright) across `360x780` (compact Android), `390x844` (iPhone 14 portrait), `768x1024` (iPad/tablet), and `1280x800` / `1280x860` (laptop/desktop), plus Headless Microsoft Edge/Chromium for vector PDF rendering.
- **Manual Pre-Marketing Physical Device & Browser Checklist (`internal/device_test_checklist.md`):** Real Safari on iOS/iPhone (specifically testing iOS `Save to Photos` long-press modal, `Add to Home Screen` PWA, and `window.print()`), Chrome on Android, Firefox desktop, and Safari macOS. *(Recorded honestly in `TEST_RESULTS.md` as manual owner QA gates rather than simulated claims.)*

### E. Spreadsheet Compatibility Plan (Section 17F)
- **Automated OpenXML Verification:** Validate ZIP structure, `xl/workbook.xml`, `xl/styles.xml`, all 6 worksheets, `<pane state="frozen"/>`, `<dataValidations>` ranges/lists, `<sheetProtection>` on `PALETTE REFERENCE` (641 rows), `IFERROR` division-by-zero protection when sample rows are deleted, and `ISNUMBER` protection when text is typed into `Purchase Price` or `Times Worn` across rows `2..200`.
- **Google Sheets Parity:** `tools/build_deep_palettes.py` keeps `dist/INTERNAL_CREATOR_ONLY/build_2027_wardrobe_tracker.gs` synced with all 640 swatches; manual `/copy` check documented in `internal/live_check_checklist.md`.

### F. Performance & Resource Budgets (Section 17G)
- Studio + Shared JS bundle `<= 250 KB` gzipped (Gate 4).
- Offline Service Worker core precache `<= 12 MB` (`build_pwa.py` assertion).
- 30-garment Closet Audit clustering `< 20.0s` deterministic runtime (`test_f8`).
- Backup JSON import guard `<= 4 MB` UI / `<= 5 MB` store limit; `localStorage` item caps (`20` colour results, `500` closet items, `100` match items, `100` impulse items, `120` capsule slots, `60` occasion plans).
