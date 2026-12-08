# Testing, Quality Gates & Verification Guide (`docs/TESTING.md`)

## 1. One-Command Build & Full Test Execution
Run from `2027_Glow_Up_Kit_Wave1_Ready/`:
```bat
python build_all.py
```
Or using `make`:
```bat
make release
make test
```

## 2. Test Suites
1. **v1 Regression Suite (`tests/regression/test_v1_regression.py`):**
   ```bat
   python -m unittest discover -s tests/regression -v
   ```
   Verifies v1 Studio DOM & data (`#selfieInput`, 4 tabs, 16 season chips, `crosswalk_12`, 10 3-item tie-breakers, 1080px PNG export), Gift Studio (3 themes, 2 sizes, `#waGrid`), 16 Quick Cards (`1080x1920`), 16 Lookbooks, 12-prompt Vault, Guide text extraction, and Portal config-link equality.
2. **v2 Feature & Gate Suite (`tests/test_release_suite.py`):**
   ```bat
   python -m unittest discover -s tests -p "test_*.py" -v
   ```
   Covers:
   - **Colour Science:** All 34 published Sharma, Wu & Dalal (2005) CIEDE2000 reference pairs (`delta <= 0.0005`) + 500-pair Python/JS parity (`<= 0.01`).
   - **F1 & C1:** 120-pair CIE76 `>= 12.0`, 5 problem pairs `>= 15.0`, 4 primary sister pairs `>= 25.0`, intra-season CIEDE2000 `>= 4.0` across all `12,480` pairs, non-sister core rule, `32` PNG cards (`>= 24 px` Full Card labels), `internal/palette_review.xlsx`.
   - **F2 Settle-It:** All `27` (`3^3`) answer combinations (`Clear`, `Leaning`, `Close call`).
   - **F3 Colour Match:** All `576` non-caution swatches -> `In your palette`; all `64` caution swatches -> `Style with caution`; `>= 80%` of most-distant season swatches -> `Close` or `Outside`.
   - **F4 Colour-Cast Fix:** Synthetic room-bulb cast recovery within `CIEDE2000 <= 3.0`, `[0.75, 1.33]` gain clamp, high-chroma rejection.
   - **F5 & F6:** Shared Prompt #1 substitution (`prompts/prompts_v2.json`), zero image data, `data/season_guides.json` schema validation, 2-page A4 lookbook non-overflow check.
   - **F7:** `glowup.v2.results` schema validation, v1 migration, 20-item quota, tampered/image-data rejection.
   - **F8:** 30-garment seeded CIE Lab k-means determinism across 3 runs, near-white background skip, `< 20 s` budget, F3 parity.
   - **F10 & Section 7 Gates:** `/app/` offline PWA files, `sw.js` precache `<= 12 MB`, Studio JS `<= 250 KB` gzipped, Claim & Brand Linter positive/negative checks, 6-tab `.xlsx` tracker formulas.

## 3. Headless Browser & Live Network Checks
- Install Playwright in Python (`pip install playwright && playwright install chromium webkit firefox`) to enable the automated viewport (`360px` header, `390x844` `y < 700px` canvas fold), network-interception privacy, and `localStorage` checks inside `test_optional_playwright_ux_privacy_and_viewports`.
- After deploying `release/web/` and cloud links, run live HTTPS verification:
  ```bat
  python package_release.py --check-live
  python tools/link_check.py --live
  ```
