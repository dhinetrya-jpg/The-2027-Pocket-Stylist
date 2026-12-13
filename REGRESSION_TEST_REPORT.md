# REGRESSION TEST REPORT

**Product:** 2027 Personal Colour & Capsule Wardrobe Glow-Up System  
**Baseline Tag Compared Against:** `baseline-wave1-untouched`  
**Verification Suites:** `tests/regression/test_v1_regression.py`, `tests/test_palette_names.py`, `tests/test_release_suite.py`, `tests/test_shared_store.py`, `tests/test_v3_upgrade_e2e.py`, and `package_release.py` Gates 1–10.

---

## 1. Non-Negotiable Preservation Verification

| Preservation Requirement (Master Prompt Section 2 & 17A) | Verification Method | Result | Evidence |
|---|---|---|---|
| **Draping Studio still works (all 8 tabs + pan/zoom)** | `test_v1_regression.py` + `test_release_suite.py` Playwright (`360x780` & `390x844`) | **PASS** | Header `<= 72px` at `360px`; `#mainStage y < 700px` across `undertone`, `seasons`, `settle`, `match`, `closet`; all 8 tabs interactive with `0` console errors. |
| **Colour science still works (CIEDE2000, CIE76, Lab, Settle-It)** | `test_colour_library_sharma_dataset_and_js_parity` + `test_f2_settle_it_all_27_voting_combinations` | **PASS** | Exact Sharma-Wu-Dalal (2005) 34-pair match within `1e-4`; Python/Node JS parity verified; all 27 Settle-It voting permutations verified. |
| **All 16 palettes & 640 colour references still load** | `test_palette_names.py` + Gate 2 & Gate 2B | **PASS** | `16` seasons x `40` colours = `640` swatches; `0/640` hue-name mismatches; min inter-season CIE76 = `14.86`; min intra-season $\Delta E_{00} = 4.12 \ge 4.0$. |
| **All 32 pocket & full swatch cards still display** | Gate 2 + `test_palette_names.py` | **PASS** | `16` Quick Cards + `16` Full Cards (`1080x1920` PNG), min label font `24px`, min WCAG contrast `4.58:1`, copied to `/assets/cards/` for `/app/` & `/blueprint/`. |
| **All 16 lookbooks still open & match palette hexes** | Gate 3 + `test_palette_names.py` | **PASS** | All `16` 2-page A4 vector PDFs verified selectable text and exact 640-swatch + 8-hair-shade parity, copied to `/assets/lookbooks/`. |
| **Colour Match still works** | `test_f3_colour_match_640_swatches_and_distant_seasons` + `test_04` E2E | **PASS** | `640/640` exact palette swatches classify `In your palette` ($\Delta E_{00} = 0$); local PNG upload + 7x7 patch sampling + Top-3 seasons verified. |
| **Saved Results (`glowup.v2.results`) still work & remain untouched** | `test_f7_saved_results_schema_migration_and_tamper_rejection` + `shared_store.test.js` | **PASS** | v1->v2 migration, 20-item cap, tamper/image rejection, and byte-for-byte immutability of `glowup.v2.results` across all `shared_store.js` operations verified. |
| **Local image processing still works (Cast Fix, Sampler, Closet Worker)** | `test_f4_colour_cast_fix_recovery_and_guards` + `test_f8_closet_audit_30_garments_determinism_and_budget` + Playwright B6 | **PASS** | Linear-RGB cast recovery verified; `<10` photo warning banner and `10`-photo Web Worker clustering verified in Headless Chromium; `0` off-origin requests; `0` `data:image` strings in `localStorage`. |
| **PWA functionality & offline behaviour remain intact** | `test_release_suite.py` (B7) + `test_v3_upgrade_e2e.py` | **PASS** | `manifest.webmanifest`, `192`/`512` icons, and `sw.js` (`1.19 MB` precache `<= 12 MB`) claim client on `/app/` and serve `/free-taster/`, `/help/`, `/blueprint/`, and `/planner/` while `ctx.set_offline(True)`. |
| **Existing PDFs, Master Portal & offline backup ZIP still work** | Gate 3 + Gate 6 + `test_v1_regression.py` | **PASS** | All `23` vector PDFs verified; `START_HERE_2027_Glow_Up_Kit.pdf`, `START_HERE_Mobile_9x16.pdf`, `00_START_HERE_Master_Portal.html`, and `OPTIONAL_OFFLINE_BACKUP.zip` retain exact `7/7` canonical link parity. |
| **Prompt Vault still works (Prompt #1 parity + 12 templates)** | `test_f5_f6_shared_prompt_and_season_guides` + `test_02_enriched_prompts` | **PASS** | All 12 original `id`, `title`, and `template` strings preserved byte-for-byte; additive 10-field metadata & 9 categories verified. |
| **Closet Audit & 6-sheet Spreadsheet resources remain intact** | `test_c8_c10` + `test_03_hardened_6_sheet_wardrobe_xlsx` | **PASS** | All 6 worksheets (`START & SETUP`, `CLOSET AUDIT`, `CAPSULE PLANNER`, `IMPULSE SHIELD`, `SPEND LOG`, `PALETTE REFERENCE` with 640 rows) preserved and hardened against `#DIV/0!` and `#VALUE!`; `.gs` Apps Script synced. |
| **Gift Studio & voucher resources still work** | `test_v1_regression.py` + Gate 5 + Gate 5B + `test_04` E2E | **PASS** | 3 themes, 4:5 PNG + 5x7" PDF print, 4 copy-ready messages, new redemption/onboarding guide, `0` `"private"` tokens, `0` overflow at `360px`, `>=44px` tap targets. |
| **Help, Privacy, Terms, Licence, Free Taster, What's New, Sales & Proof pages still open** | `test_release_suite.py` (`G0–G4`, `B2`, `E3`) | **PASS** | Both `sales_page_mode: "landing"` and isolated `sales_page_mode: "off"` pass with `0` draft leaks, `0` prohibited claims, and consent-gated empty Proof gallery. |
| **Disabled feature flags remain disabled** | `config/features.json` audit | **PASS** | `human_review: false`, `drape_duel: false`, and `palette_twins: false` remain untouched and unexposed. |

---

## 2. Regression Summary
- **Unintentionally removed existing features:** `0`
- **Broken existing routes, URLs, filenames, or storage keys:** `0`
- **Baseline bugs resolved without breaking existing behaviour:** `7` (`BUG-01`, `BUG-02`, `BUG-04`, `BUG-05`, `BUG-06`, `BUG-07`, `BUG-08`)
