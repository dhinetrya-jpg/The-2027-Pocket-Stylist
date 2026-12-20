# AGENT IMPLEMENTATION PROMPT — Viral USP Pack v1
## Drape Reveal Video · Consistency Check (Trust Score) · Colour Passport

> Paste this whole file as the task brief. Repository: `c:\Users\Ajay Kumar\Documents\bidea\aicompanion\ver3\2027_Glow_Up_Kit_Wave1_Ready` (Windows, PowerShell 5.1, branch **`main` only**, remote `origin` = https://github.com/dhinetrya-jpg/The-2027-Pocket-Stylist.git).

---

### 0. ROLE & GOLDEN RULES (read first, obey always)
You are a senior front-end engineer + QA engineer extending an **existing, fully tested** static PWA. You add **3 features only**. Nothing else.

1. **Preserve everything.** Do not delete, rename, or restructure any existing route, file, function, storage key, feature flag, test, data file, or design token. All existing tests must still pass.
2. **No hallucinated APIs.** Every function, selector, variable, or file named below was observed in the repo, **but verify each one by opening the file before using it**. If a name differs, search (`Select-String`) and use the real one; **never create a duplicate** of something that exists. Record any discrepancy in your final report.
3. **Photos never leave the device.** No network calls, no `fetch` of image data, no third-party libraries/CDNs, no storage of image data (`localStorage`, `sessionStorage`, IndexedDB, Cache API). The existing `FORBIDDEN_IMG_RE = /data:image\/|blob:|base64,|JFIF|iVBORw0KGgo/i` must never match anything you persist.
4. **Zero new dependencies.** Vanilla ES2019+ JS, HTML, CSS. Python standard library + already-installed `Pillow`, `pypdf`, `playwright` for tests.
5. **Generated files are build outputs.** Edit **generators** (`tools/*.py`, `build_*.py`) and **source JS** in `dist/deploy_web/js/`; then rebuild. Never hand-edit `release/**`.
6. **Honest claims only.** Never say "accurate", "accuracy", "guaranteed", "diagnosis/diagnostic", "avoid", "washed out", "sallow", "must avoid", "★", "free AI tools", or brand/celebrity names in any customer-facing HTML/canvas text. The only allowed phrasing about accuracy is the exact string **`it does not guarantee accuracy`**. (Gate 8 claim linter in `package_release.py` → `run_claim_linter`/`CLAIM_LINTER_RULES` enforces this on every `.html` in `release/ship/web/`.)
7. **UI hard limits** (enforced by existing tests/gates): every CSS `font-size >= 12px`; every visible `a[href]`, `button:not([disabled])`, `summary`, `select`, `input:not([type=hidden])` (incl. checkboxes/file inputs) `>= 44×44px`; `0px` horizontal overflow at 360/390/768/1280 px; on `/draping-studio/` at 390×844 `#mainStage` bounding-box `y < 700` on every tab; studio JS gzip total `<= 250 KB` (currently ~68.6 KB); `0` off-origin requests; draft words (`DRAFT`, `Internal Status`, `lawyer review`) never in shipped files; no filenames containing `agent, readme, qa, storefront, launch, master_16, build_, render_, apply_360, verify_` inside `dist/deploy_web/` or ship folders.
8. **Environment:** `python` and `git add/commit/tag/push` require running **outside the sandbox** (permission errors otherwise); `node` and read-only `git status` work inside.
9. **Ask before** anything destructive, any new external service, or any change to checkout/legal/compliance code. Those are **out of scope**.

---

### 1. STAGE 0 — Baseline & checkpoint (mandatory, before any edit)
1. `git status` must be clean on `main`. Create tag: `git tag pre-viral-usps-v1`.
2. Run `python build_all.py --verify-only` → must exit `0`. Save the summary (gates + 6 suites) for comparison.
3. Read these files fully before coding (they are the integration surface):
   - `tools/build_web_studios.py` — generates `/draping-studio/` (inline JS: `let state = {...}` near line ~641; tab buttons via `extra_tabs_html` near ~268–274 and static tabs ~547–550 using `data-tab="undertone|inclusive|seasons|tiebreakers|settle|match|mypalette|closet"`; save flow storing `confidence` (`'Leaning'`, `'Close call'`, etc.) + `runnerUp` near ~1082–1115; 4-dimension assessment producing `ev.primarySeason` / `ev.confidence` near ~2261–2297; Free-Taster share card + Gift Studio sizes `1080x1350` near ~2419–2524). Locate the **drape rendering function** (how a coloured drape band is painted under the face on the stage canvas) and the **season evaluator** used by the assessment — you will reuse both.
   - `dist/deploy_web/js/studio_v2_tools.js` (UMD; exports incl. `computePatchLinearMean`, `evaluateReferencePatch`, `applyLinearGainsToRgba`, `evaluateLightingSpread`, `rankSeasonsForColour`, `validateAndMigrateResults`; owns key `glowup.v2.results` — **do not change its schema**).
   - `dist/deploy_web/js/color_science.js` (`GC.*`: `hexToLab`, `ciede2000Lab`, `xyzToLab`, `linearRgbToXyz`, `labToLch`, …).
   - `dist/deploy_web/js/shared_store.js` (keys `glowup.v3.profile|wardrobe|shopping|capsule|occasions|progress`; backup export/import, Safe Reset, `FORBIDDEN_IMG_RE`).
   - `tools/build_pwa.py` (`/app/` dashboard, Unified Report, onboarding, `sw.js` precache list ~line 960–990, SW bypass regex).
   - `tools/build_blueprint_page.py`, `tools/build_blueprint_data.py`, `data/season_guides.json`, `master_16_seasons.json` (signature colours, neutrals, metals).
   - `config/features.json`, `package_release.py` (gates incl. `measure_studio_js_gzip_bytes`, Gate 4/5B/8), `build_all.py`, `tests/test_release_suite.py`, `tests/test_v3_upgrade_e2e.py`, `tests/test_shared_store.py` (+ the Node test file it runs).

---

### 2. SHARED ARCHITECTURE FOR ALL 3 FEATURES
- **New pure-logic module:** `dist/deploy_web/js/viral_tools.js`, UMD pattern identical to `studio_v2_tools.js` (works in browser as `window.GlowViral` and in Node via `module.exports`; may `require('./color_science.js')`). Put **all testable logic** here (score maths, mime selection, timeline scheduling, archetype lookup, contrast picking, schema validation). DOM/canvas code may stay in the generated page script but must call these functions.
- Include `viral_tools.js` via `<script src="../js/viral_tools.js">` on `/draping-studio/` and `/app/`; add it to the `sw.js` precache list in `tools/build_pwa.py`; confirm `measure_studio_js_gzip_bytes` counts it (if it globs `js/*.js` it will; if it uses an explicit list, add it). Budget for all 3 features: **≤ 25 KB gzip added**.
- **Feature flags** — add to `config/features.json` (keep all existing flags and values untouched, especially `human_review`, `drape_duel`, `palette_twins` = `false`): `"drape_reveal": true`, `"consistency_check": true`, `"colour_passport": true`. Generators must emit **no UI and no script include** for a feature whose flag is `false` (test this).
- **New storage key** (only one): `glowup.v3.consistency` (schema in §3.5). Register it in `shared_store.js` so it is (a) included in JSON backup export/import with validation, (b) cleared by Safe Reset, (c) backed up to `<key>.corrupt-backup` and ignored if corrupt — mirror exactly how existing v3 keys are handled. Bump nothing else.
- **Season data source** for all features: the same in-page season objects the studio already uses (from `master_16_seasons.json`: `season_name`, `core_colors[]`, neutrals, etc.) and `data/season_guides.json` for metals. The **active season** = latest saved record (same logic `My Palette` uses: `activeRec.season`, `activeRec.runnerUp`, `activeRec.confidence`). If none saved → features show a friendly empty state: *"Save a season first (Tab 3 or Settle-It), then come back."* with a button to that tab.
- **Copy tone:** warm, positive, never negative about any colour or face. Use **"Your colour"** vs **"Compare colour"**, **"more harmonious" / "less harmonious"**.
- **Accessibility:** every new control has a visible label; status messages go through the page's existing `announce()` (aria-live); keyboard operable; `:focus-visible` already global; colour is never the only signal (every swatch shows name + HEX text).
- **Memory hygiene:** after use set temp canvases `width = height = 0`, `URL.revokeObjectURL()` within 60 s, drop `ImageBitmap`s (`bitmap.close()`).

---

### 3. FEATURE B — CONSISTENCY CHECK ("Trust Score")  ← build FIRST (smallest, de-risks the rest)
**Goal:** Prove the result is stable across lighting. Directly answers the category's #1 complaint.

**3.1 Placement:** New studio tab button `data-tab="consistency"`, label **"✓ Consistency Check"**, appended via the same `extra_tabs_html` mechanism, placed **after** `settle`. Must keep `#mainStage y < 700` at 390×844 (keep the intro collapsed in `<details>` like "Photo Prep & Limits").

**3.2 Flow (3 slots, min 2):**
- Slot labels: `1. Window daylight` · `2. Different room or time of day` · `3. Outdoor shade (or any third light)`.
- Each slot: file input (`accept="image/*"`, `capture="user"` allowed) → draw to an offscreen canvas scaled to max 1280 px long edge → user taps **cheek skin** (required) and optionally **white paper/reference** (optional, enables cast fix). Reuse `computePatchLinearMean(rgba, w, h, cx, cy, 9)`; if reference tapped, run `evaluateReferencePatch(...)` and apply its gains to the skin linear mean exactly as the existing Cast Fix does (reuse code path; do not reimplement).
- Per slot compute skin Lab (via `GC.linearRgbToXyz` → `GC.xyzToLab`), then **evaluate season using existing repo logic**: inspect both the 4-dimension assessment evaluator in `tools/build_web_studios.py` (~line 2261, producing `ev.primarySeason`) and `rankSeasonsForColour(sampleLab, allSeasons)` in `dist/deploy_web/js/studio_v2_tools.js` (line 141). Reuse the existing studio season-scoring function (with neutral/default non-photo answers if required, or `rankSeasonsForColour` where pure Lab ranking is used — document the exact function chosen); **do not invent a new colour-season classifier**. Season family = trailing season word (`Spring|Summer|Autumn|Winter`).
- "Calculate Trust Score" enabled when ≥ 2 slots complete.

**3.3 Score maths (implement in `viral_tools.js` as `computeTrustScore(slots, thresholds)`):**
- `n` = completed slots (2–3). `familyAgreement` = (count of most common family)/n. `seasonAgreement` = (count of most common season)/n.
- `spread` = result of existing `evaluateLightingSpread(slotLabs, thresholds)` (max pairwise ΔE2000; read its real return shape).
- `penalty` = 0 if spread ≤ `thresholds.cast_stable_spread_de2000` (default 4.0); 10 if ≤ 8.0; else 25. Extra −10 if `n === 2`.
- `trustScore = clamp(round(60*familyAgreement + 40*seasonAgreement − penalty), 0, 100)`.
- Label: `>= 80` **"Stable"** · `55–79` **"Mostly stable"** · `< 55` **"Unstable — retake in daylight"**.
- `stableSeason` = most common season (ties → the one matching the saved active season, else highest-ranked).
- Pure, deterministic, no DOM. Unit-test edge cases: n=2/3, full agreement, 3 different families, spread boundaries 4.0/8.0 exactly, ties.

**3.4 Result UI:** big score + label, per-slot table (slot · season · family · cast level), plain-language explanation, and the exact disclaimer: *"Consistency means your photos agree with each other; it does not guarantee accuracy."* If `stableSeason` ≠ saved active season → offer **"Use {stableSeason} as my season"** (calls the existing save function — same path as Settle-It so the Personal Style Profile sync still happens) and **"Keep my current season"**. Buttons: "Retake slot", "Clear check".

**3.5 Persistence `glowup.v3.consistency`:**
```json
{"schemaVersion":1,"createdAt":"ISO","slots":[{"label":"1. Window daylight","season":"Soft Autumn","family":"Autumn","lab":[62.1,12.4,18.9],"castLevel":"low","castFixApplied":true}],"n":3,"familyAgreement":1,"seasonAgreement":0.667,"spreadDe2000":3.2,"trustScore":87,"label":"Stable","stableSeason":"Soft Autumn"}
```
Lab rounded to 1 dp. Validate (`validateConsistency(raw)` in `viral_tools.js`): unknown keys rejected, numeric ranges checked, seasons ∈ the 16 names, string max lengths, and `FORBIDDEN_IMG_RE` must not match `JSON.stringify(obj)` before writing. Keep only the latest check.

**3.6 Integration:** `/app/` dashboard shows "Trust Score: 87 · Stable" (or "Not checked yet" + link); Unified Report adds a "Consistency Check" section **only if** a record exists; Colour Passport reads it (§5).

---

### 4. FEATURE A — DRAPE REVEAL VIDEO (9:16)
**Goal:** One tap creates the viral "which colour is mine?" reveal from the user's own in-memory photo.

**4.1 Placement:** Button **"🎬 Create Reveal Video"** in the `seasons` tab and `mypalette` tab (where the stage photo + drapes exist). Disabled with tooltip text when no photo loaded or no active season.

**4.2 Inputs:** current stage photo (already in memory), `yourSeason` = active season, `compareSeason` = selectable (`<select>`, default = the season with the **largest ΔE2000 between core palettes' mean Lab** vs `yourSeason`, computed by `pickCompareSeason(seasons, yourSeasonName)` in `viral_tools.js`). Drape colours: `yourSeason.core_colors[0..3]`, `compareSeason.core_colors[0..3]`. **Reuse the existing drape-painting function** for geometry.

**4.3 Options (checkboxes, unticked by default except first):** ☑ "Show season name" · ☐ "Privacy crop (lower face & neck only)" — crops top 45% of face region · ☐ "Add my 6 signature colours at the end".

**4.4 Timeline** (`buildRevealTimeline({durationMs:8000, fps:30})` returns scene list; render loop uses it):
| ms | Scene |
|---|---|
| 0–1200 | Title card on `--bg #FAF7F2`: "Which colour is mine?" (Playfair, ≥ 72 px canvas units) |
| 1200–4200 | Photo with drapes alternating every 600 ms: compare → yours → compare → yours… (label chip "Compare colour" / "Your colour") |
| 4200–5800 | Split-screen: left "Compare colour", right "Your colour" (same photo, two drapes) |
| 5800–7200 | Full "Your colour" drape + season name card + (optional) 6 signature swatches each with name + HEX text |
| 7200–8000 | Outro: brand name, "Made on-device · photo never uploaded", `#CapsuleGlow #{SeasonNoSpaces}` |
Canvas 1080×1920; text min 28 px canvas units; `await document.fonts.ready` before drawing; all text passes WCAG 4.5:1 on its background (use `pickTextColour(bgHex)` from `viral_tools.js`).

**4.5 Encoding:** `canvas.captureStream(30)` + `MediaRecorder`. `pickRecorderMime(isTypeSupported)` (pure, testable) tries in order: `video/mp4;codecs=avc1.42E01E`, `video/mp4`, `video/webm;codecs=vp9`, `video/webm;codecs=vp8`, `video/webm`; returns `null` if none. `videoBitsPerSecond: 4_000_000`. Drive frames with `requestAnimationFrame`, stop recorder at 8000 ms. Show progress bar (aria-valuenow) + **Cancel** button (stops recorder, frees memory).
**Fallback** (no `MediaRecorder`/no mime, e.g. some older iOS): generate a **1080×1920 PNG split-screen** + **4 PNG frames** (title, compare, yours, outro); show message "Video isn't supported on this browser — here are share-ready images instead." Detect at runtime; never assume by user-agent.

**4.6 Output:** Blob → preview `<video controls playsinline muted>` (or `<img>` fallback) → **Share** via `navigator.share({files:[file]})` only if `navigator.canShare?.({files:[file]})`; else **Download** link, filename `capsule-glow-reveal-{season-slug}.{mp4|webm|png}`. Consent note above buttons: *"This video contains your photo. Nothing is uploaded — you choose where to share it."* Never persist the blob. Revoke URL after 60 s or on close.

**4.7 Performance:** pre-scale photo once to an `ImageBitmap` ≤ 1080 px wide; reuse one 1080×1920 canvas; target generation < 12 s on mid-range Android; abort with friendly error if > 30 s. `prefers-reduced-motion`: still allow export, but preview does not autoplay.

---

### 5. FEATURE C — COLOUR PASSPORT (share card)
**Goal:** Spotify-Wrapped-style identity card, **no photo by default**.

**5.1 Placement:** Button **"🪪 Create Colour Passport"** in `/draping-studio/` `mypalette` tab and on `/app/` dashboard result card. Reuse/extend the existing Free-Taster/Gift card canvas utilities if present (find them; don't duplicate).

**5.2 Sizes:** pills `1080×1350 (Feed 4:5)` default and `1080×1920 (Story 9:16)` — same pill pattern as Gift Studio.

**5.3 Content (top→bottom):** brand + edition · "COLOUR PASSPORT" · Passport No. `CGS-` + 6 random base36 chars (generated each time, **not stored, not PII**) · issue date (local `YYYY-MM-DD`) · **Season name** (large) · "Runner-up: X · {confidence}" · **Trust Score** chip (from `glowup.v3.consistency`, else "Consistency: not checked yet") · **Signature 6** swatches (first 6 of the same signature list the Blueprint uses — locate source; else `core_colors[0..5]`), each with name + HEX · **4 neutrals** · **Best metal** (from `data/season_guides.json`) · **Power colour** = signature[0] · **Archetype title** (below) · footer "Made on-device · capsule glow" + `#CapsuleGlow #{SeasonNoSpaces}`.
**5.4 Archetypes:** create `data/passport_archetypes.json` — exactly 16 entries keyed by the 16 canonical season names, each `{ "title": "...", "line": "..." }` (title ≤ 24 chars, line ≤ 70 chars), positive, no banned words, no celebrity/brand names (e.g. "Soft Autumn": `{"title":"The Golden Hour Muse","line":"Warm, softly blended, quietly magnetic."}`). Inline it into the generated pages (no fetch). Unit test: 16 keys exactly matching season names, lengths, claim-linter clean.
**5.5 Design:** background = light tint of signature[0] mixed 85% with `#FAF7F2`; text colour via `pickTextColour` (≥ 4.5:1); gold rule `#C8A97E`; fonts DM Sans / Playfair (await `document.fonts.ready`).
**5.6 Output:** PNG via `canvas.toBlob` → Share (`navigator.canShare` files) or Download `capsule-glow-passport-{season-slug}-{4x5|9x16}.png`. Optional checkbox ☐ "Include my photo" (unticked; if ticked, small circular crop from in-memory stage photo, only in the exported PNG).

---

### 6. HELP, COPY & DOCS UPDATES
- `/help/` (generator `tools/build_web_pages.py`): add 3 FAQ entries ("How does the Consistency Check work?", "Why didn't my Reveal Video download on my iPhone?", "Is my photo uploaded when I share?") — claim-linter clean.
- `/app/` onboarding checklist: add optional step "Run a Consistency Check" (do not change existing step order/keys; append).
- Update docs at repo root: `IMPLEMENTATION_CHANGELOG.md`, `NEW_FEATURES_REGISTER.md`, `CUSTOMER_USER_GUIDE.md`, `KNOWN_ISSUES.md` (browser support matrix for MediaRecorder + fallback), `DATA_ARCHITECTURE.md` (new key), `README.md` feature table. Keep facts = what you actually built and tested.

---

### 7. TESTS (all must pass; never weaken an existing assertion)
**7.1 Node unit tests** — create a test file following the **exact pattern** of the existing Node test run by `tests/test_shared_store.py` (same folder, runner, assertion style), and add a Python wrapper `tests/test_viral_tools.py` mirroring `test_shared_store.py`. Cover: `computeTrustScore` (≥ 10 cases incl. boundaries/ties), `validateConsistency` (valid, unknown key, bad season, image string rejected), `pickRecorderMime` (each support combination → expected mime / null), `buildRevealTimeline` (scene boundaries exact, total 8000 ms, frame count 240 at 30 fps), `pickCompareSeason` (never returns your own season; deterministic), `pickTextColour` (contrast ≥ 4.5 for all 640 swatch-derived backgrounds), archetype data integrity. Also extend shared-store tests: backup export/import round-trip includes `glowup.v3.consistency`; Safe Reset removes it; corrupt value is backed up and ignored.

**7.2 Playwright E2E** — new `tests/test_viral_usps.py` using the same local-server pattern as `tests/test_release_suite.py::test_optional_playwright_ux_privacy_and_viewports` (serve `release/ship/web/`):
1. Seed an active season via the real UI save path (or the same localStorage format the studio writes — read it from code).
2. **Consistency:** generate 3 in-memory PNGs with Pillow (skin-like fill `#C99A7A`/`#C79878`/`#CB9C7C` + white square), upload to the 3 slots, click cheek + white points by coordinates, calculate → score text visible, label ∈ 3 allowed, `localStorage['glowup.v3.consistency']` parses, passes schema, and contains no `data:image`/`blob:`/`base64,`.
3. **Reveal (Chromium):** load photo, click Create → wait for preview; assert recorder mime is webm/mp4, blob size > 50 KB; trigger download and assert filename pattern; assert no network request other than same-origin.
4. **Passport:** create both sizes, capture download, open with Pillow → sizes exactly 1080×1350 and 1080×1920.
5. **Fallback:** in a new page, `page.add_init_script("delete window.MediaRecorder")` → Create shows fallback message and PNG download 1080×1920.
6. **Flags off:** build into a temp dir with all 3 flags `false` (pattern: existing `sales_page_mode='off'` isolated build test) → none of the new buttons/tabs/script tags exist.
7. **Regression UX:** 360/390/768/1280 px no horizontal overflow on `/draping-studio/` and `/app/`; all tap targets ≥ 43.5 px; `#mainStage y < 700` on **every** tab incl. `consistency` at 390×844; 0 console errors; 0 off-origin requests.

**7.3 Wire-up:** add `[Tests G] Viral USP suite` to `build_all.py` after `[Tests F]` (both `tests/test_viral_tools.py` and `tests/test_viral_usps.py`).

---

### 8. EXECUTION STAGES & CHECKPOINTS
| Stage | Work | Gate before next stage |
|---|---|---|
| 0 | Baseline + tag | `build_all.py --verify-only` exit 0 |
| 1 | `viral_tools.js` + Node tests + flags + storage key | Node tests green; shared-store tests green |
| 2 | Consistency Check UI + integration | full `--verify-only` green |
| 3 | Colour Passport | full `--verify-only` green |
| 4 | Drape Reveal + fallback | full `--verify-only` green |
| 5 | Help/docs + Playwright suite + `[Tests G]` | **`python build_all.py` (full, not verify-only) exit 0**; all 12 gates PASS (Gate 9 WARN allowed); JS gzip ≤ 250 KB |
| 6 | Commit to `main`: `feat(viral): consistency check, drape reveal video, colour passport` → `git push origin main` | `git status` clean; still only branch `main` |

At the end of each stage report: files changed · tests run + results · issues · confirmation existing features intact. **Do not proceed past a red stage.** If blocked by a missing/different API, stop and report the exact discrepancy instead of guessing.

### 9. DEFINITION OF DONE
- 3 features work on Chromium; Reveal falls back gracefully where `MediaRecorder` is absent; nothing persisted contains image data; flags can disable each feature; all old + new tests pass; docs updated; single commit (or small series) on `main` pushed.
- Final report lists: what was built, exact files, test counts, gzip size delta, known limitations (e.g. real-iPhone Safari manual check still required), and any spec discrepancies found.
