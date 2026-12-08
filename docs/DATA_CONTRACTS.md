# Data Contracts & Storage Schemas (`docs/DATA_CONTRACTS.md`)

All JSON contracts are validated in CI and during `python build_all.py` by `tools/schema_validator.py` and the JSON Schema files in `schemas/`.

## 1. `master_16_seasons.json` (`schema_version: 2`)
Additive upgrade over v1 (all v1 keys and existing swatch orders/names preserved):
- `schema_version`: `2`
- `season_id`: slug (`"true-spring"` .. `"deep-winter"`)
- `season_name`: canonical 16-season display name
- `family`: `"Spring" | "Summer" | "Autumn" | "Winter"`
- `crosswalk_12`: standard 12-season mapping string
- `core_colors`: `12` `{name, hex}` objects
- `extended_core_colors`: `8` `{name, hex, review_status}` objects
- `accent_colors`: `8` `{name, hex, review_status}` objects
- `power_neutrals`: `8` `{name, hex, ...}` objects (`6` existing v1 neutrals first in original order, followed by `2` new v2 neutrals with `review_status: "pending"`)
- `avoid_colors`: `4` `{name, hex}` objects (displayed everywhere in UI/PDFs as **Style with caution**; mapped to `caution_colors` in embedded browser payloads)
- **Total per season:** `12 + 8 + 8 + 8 + 4 = 40` colours (`640` total across 16 seasons).

## 2. `data/season_guides.json` (`schemas/season_guides.schema.json`)
Keyed by `season_name` for all 16 seasons (`review_status: "pending"`):
- `hair`: `{ shades: [8 {name, hex, note, review_status}], ask_your_colourist: [3 strings], test_with_caution: [3 strings] }` — zero chemical, bleach, or product formulas.
- `makeup`: `{ lip: [4], blush: [3], eye: [3] }` — each `{name, hex_example, note, review_status}`; shade families only, zero brand/SKU names.
- `gems_accessories`: `{ gems: [6], metal_finishes: [3], frames_scarves: [3] }`.
- `outfit_boards`: `4` `{name, colour_names: [5 exact palette shade names from that season]}`.

## 3. `config/thresholds.json` & `config/features.json`
- **`config/thresholds.json`:** Centralises all numerical thresholds (`match_in_de2000: 6.0`, `match_close_de2000: 12.0`, `caution_de2000: 8.0`, `cast_patch_px: 9`, `cast_gain_min: 0.75`, `cast_gain_max: 1.33`, `cast_skip_below_chroma: 3.0`, `reference_max_chroma: 25.0`, `kmeans_k: 3`, `kmeans_seed: 20270512`, `closet_max_items: 30`, `closet_downscale_px: 256`, `closet_center_fraction: 0.4`, `saved_results_max: 20`).
- **`config/features.json`:** Boolean feature flags (`deep_palette`, `settle_it`, `cast_fix`, `sampler`, `colour_match`, `saved_results`, `guides`, `closet_audit`, `pwa`, plus default-`false` `human_review`, `drape_duel`, `palette_twins`). Setting all new flags to `false` restores v1 output counts and UI tabs.

## 4. Browser `localStorage` Contract (`glowup.v2.results`)
- Validated by `schemas/saved_results.schema.json`, `tools/schema_validator.py::validate_saved_results_payload`, and `js/studio_v2_tools.js::validateAndMigrateResults`.
- Array of at most `20` metadata-only objects (`schemaVersion: 2`, `id`, `createdAt`, `appVersion`, `season`, `runnerUp`, `confidence`, `method`, `candidates`, `votes`, `lighting`, `castFixApplied`, `sampledHex`, `note`).
- **Strict Privacy Invariant:** Any string matching `data:image/`, `blob:`, `base64,`, or raw image headers is immediately rejected on both save and JSON import.
