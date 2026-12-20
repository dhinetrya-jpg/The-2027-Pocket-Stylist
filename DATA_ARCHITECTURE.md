# DATA ARCHITECTURE

This document describes the **actual implemented data architecture** of the upgraded product on branch `main` (`release/ship/`).

---

## 1. Architectural Model
- **100% On-Device Static Architecture:** There is zero backend server, zero cloud database, zero user account login, zero analytics/ad pixel script, and zero automatic transmission to external AI services.
- **Zero Image Persistence:** Selfies and garment photographs are read locally via `FileReader` into in-memory HTML5 `<canvas>` buffers for draping, colour-cast correction, 7x7 patch sampling, and Web Worker clustering, and are discarded when the tab closes. Every persistent storage validator in `studio_v2_tools.js` and `shared_store.js` enforces `FORBIDDEN_IMG_RE = /data:image\/|blob:|base64,|JFIF|iVBORw0KGgo/i` so image bytes can never be written into `localStorage` or imported via JSON.

---

## 2. Browser `localStorage` Keys & Ownership

To keep records modular, bounded, and corruption-isolated (per owner direction to keep the profile small via a separate wardrobe key), persistent customer state is partitioned across eight keys:

| `localStorage` Key | Schema Version | Owner Module | Readers / Writers | Max Capacity | Purpose |
|---|---|---|---|---|---|
| `glowup.v2.results` | `schemaVersion: 2` (auto-migrates v1) | `js/studio_v2_tools.js` | **Written only** by Draping Studio (`/draping-studio/`). **Read-only** in `shared_store.js`, `/app/`, `/blueprint/`, `/planner/`. | 20 records | Preserved existing Draping Studio colour shortlist results, Settle-It votes, lighting labels, and optional 4-point sampled HEX strings. |
| `glowup.v3.profile` | `schemaVersion: 1` | `js/shared_store.js` | `/app/` (Profile Editor), `/draping-studio/` (4-Dimension Guide & My Palette sync), `/blueprint/`, `/planner/` | 1 object (`< 4 KB`) | Canonical Personal Style Profile (colour direction + 4 dimensions, style/lifestyle/climate, currency/budget, fit & wardrobe notes). |
| `glowup.v3.wardrobe` | `schemaVersion: 1` | `js/shared_store.js` | `/planner/?tab=closet` & `?tab=capsule`, `/draping-studio/?tool=match` & `?tool=closet`, `/app/` | 500 items | Clothing inventory, Cost-Per-Wear inputs, audit decisions (`keep`/`restyle`/`repair`/`donate`/`sell`), and non-owned shopping-priority items. |
| `glowup.v3.shopping` | `schemaVersion: 1` | `js/shared_store.js` | `/draping-studio/?tool=match` (`matchItems`), `/planner/?tab=impulse` (`impulseItems`), `/app/` | 100 match items + 100 impulse items | Saved Garment Colour Match checks, shopping shortlist flags, Buy-or-Skip verdicts + customer overrides, and 24h/48h Impulse Shield reflections. |
| `glowup.v3.capsule` | `schemaVersion: 1` | `js/shared_store.js` | `/planner/?tab=capsule`, `/app/` | 120 capsule slots + 40 outfit formulas | Saved Capsule Wardrobe Builder settings, customised item quantities, owned/priority flags, and outfit formulas. |
| `glowup.v3.occasions` | `schemaVersion: 1` | `js/shared_store.js` | `/planner/?tab=occasions`, `/app/` | 60 saved plans | Saved Personal Style & Occasion Planner outfit formulas across 13 occasion types. |
| `glowup.v3.consistency` | `schemaVersion: 1` | `js/shared_store.js` & `js/viral_tools.js` | `/draping-studio/?tool=consistency`, `/app/` (Snapshot & Unified Report) | 1 object (`2–3` non-image slot summaries, `< 2 KB`) | Multi-lighting Consistency Check Trust Score (`0..100`), label (`Stable` / `Mostly stable` / `Unstable — retake in daylight`), Lab spread, agreement ratio, and per-slot top/runner-up seasons & sampled cheek HEX (zero image bytes; enforced by `FORBIDDEN_IMG_RE`). |
| `glowup.v3.progress` | `schemaVersion: 1` | `js/shared_store.js` | Recorded by `/draping-studio/`, `/blueprint/`, `/planner/`; displayed by `/app/` | 1 object (`< 512 B`) | Last-visited module ID, label, relative URL, and ISO timestamp powering "Continue Where You Left Off". |
| `<key>.corrupt-backup` | Raw string | `js/shared_store.js` | Created once automatically if a stored JSON key is corrupt or fails schema validation | `<= 200 KB` | Preserves unreadable raw customer data once before any subsequent explicit save replaces the active key. |

---

## 3. Static Product Datasets (Read-Only Bundled Assets)

| File | Schema / Validator | Contents | Consumers |
|---|---|---|---|
| `master_16_seasons.json` | `schemas/master_16_seasons.schema.json` + `test_palette_names.py` | 16 seasons x 40 swatches = **640 colours** (`12` core, `8` extended core, `8` accents, `8` power neutrals, `4` style-with-caution), undertone, value, chroma, sister seasons, 12-season crosswalk, metals, hair notes | Embedded at build time into `/draping-studio/`, `/blueprint/`, `/planner/`, `/app/`, `/free-taster/`, 32 PNG cards, 16 PDF lookbooks, `.xlsx` & `.gs` Sheet 6 |
| `data/season_guides.json` | `schemas/season_guides.schema.json` | 16 seasons x 8 hair shades, lip/blush/eye families, 6 gemstones, 3 metal finishes, 3 eyewear/scarf notes, 4 core outfit boards | `/draping-studio/`, `/blueprint/`, `/planner/`, `/app/`, Page 2 of all 16 A4 Lookbooks |
| `data/blueprint_16_seasons.json` | `tools/build_blueprint_data.py` + `test_v3_upgrade_e2e.py` | 16 seasons x 4-dimension traits + **12 outfit combinations per season** (`192` combinations across Everyday, Work, Casual, Occasion, Festive, Neutral + Accent) + practical shopping/texture/lighting/HEX guidance | `/blueprint/` (`dist/deploy_web/blueprint/index.html`) |
| `data/passport_archetypes.json` | `js/viral_tools.js` (`validateArchetypes`) + `tests/js/viral_tools.test.js` | 16 canonical season archetype titles (`<= 24` chars) & editorial subtitles (`<= 70` chars, claim-linter clean) | Embedded at build time into `/draping-studio/` & `/app/` Colour Passport (`1080x1350` & `1080x1920`) |
| `prompts/prompts_v2.json` | `tools/build_prompts_metadata.py` + `test_v3_upgrade_e2e.py` | 12 AI styling prompts across 9 categories with full 10-part metadata (`title`, `purpose`, `instructions`, `required_inputs`, `example_input`, `example_output`, `template`, `how_to_use`, `limitations`, `privacy_reminder`) | `/planner/?tab=prompts`, `/app/`, `/draping-studio/` (Prompt #1), `02_AI_Personal_Stylist_Prompt_Vault.pdf`, Notion `.md` |
| `config/features.json` | `package_release.py` | 16 boolean feature flags (`deep_palette`..`pwa`, `drape_reveal`, `consistency_check`, `colour_passport` = `true`; `human_review`, `drape_duel`, `palette_twins` = `false`) | Build generators & Studio/PWA runtime |
| `config/thresholds.json` | `test_release_suite.py` | CIEDE2000 thresholds (`in_palette: 6.0`, `close: 12.0`, `caution: 7.0`), Settle-It margin, Cast-Fix Lab bounds, Closet Audit photo limits | `/draping-studio/`, `/planner/`, unit & parity tests |

---

## 4. Resilience, Backup, Migration & Safe Reset Guarantees

1. **Backward Compatibility with `glowup.v2.results`:** `shared_store.js` never mutates `glowup.v2.results`. Linking a colour result copies `id`, `season`, `runnerUp`, and `confidence` into `glowup.v3.profile.colour`. Verified byte-identical by unit test.
2. **Unavailable Storage Fallback:** When `window.localStorage` throws (e.g., strict private-browsing or sandboxed webview), `createStorage()` switches transparently to an in-memory `Map` and exposes `isPersistent() === false` so UIs never crash.
3. **Corrupt & Newer-Version Protection:** Unparseable or schema-invalid JSON is backed up once to `<key>.corrupt-backup` and never overwritten on read. Any record with `schemaVersion > 1` returns `status: 'newer_version'` and refuses writes so newer data is never lost.
4. **Atomic Full Backup Export & Import:** `store.exportAll()` serialises `profile`, `wardrobe`, `shopping`, `capsule`, `occasions`, `consistency`, and reference `colourResults` into a versioned JSON file (`exportVersion: 1`). `store.importAll(jsonText, { replace: true })` validates every section before writing a single key; if any item is invalid or contains image data, zero keys are modified.
5. **Two-Step Confirmed Safe Reset:** In `/app/`, clicking `Reset Local Data...` opens an explicit confirmation box that deletes all `glowup.v3.*` keys and `.corrupt-backup` keys, keeping `glowup.v2.results` intact unless the customer explicitly ticks `Also clear saved Draping Studio shortlist history (glowup.v2.results)`.

---

## 5. Offline PWA Caching Architecture (`sw.js`)
- **Core Shell Precache (`CACHE_VERSION = glowup-v3-<sha256_10>`):** Precaches `30` same-origin URLs (`~1.22 MB` total, budget `<= 12 MB`), including `/`, `/app/`, `/draping-studio/`, `/blueprint/`, `/planner/`, `/gift-studio/`, `/free-taster/`, `/whats-new/`, `/help/`, all 3 self-hosted WOFF2 fonts, and all 5 JS files (`color_science.js`, `studio_v2_tools.js`, `closet_worker.js`, `shared_store.js`, `viral_tools.js`).
- **Lazy Asset Cache (`LAZY_CACHE`):** Caches `/assets/cards/*.png` (32 swatch cards) and `/assets/lookbooks/*.pdf` (16 2-page lookbooks) on first open for offline reuse.
- **Strict Origin Guard:** `if (url.origin !== self.location.origin) return;` — never intercepts or proxies cross-origin requests.
