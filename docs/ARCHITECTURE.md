# Architecture & Generator Map (`docs/ARCHITECTURE.md`)

## 1. System Overview
The **2027 Personal Color & Capsule Glow-Up Kit (v2)** is a static, zero-backend, privacy-first web application and A4/PNG/XLSX digital bundle built deterministically from JSON/Markdown sources in Python. Every interactive browser feature (`draping-studio`, `gift-studio`, `/app/` offline PWA) executes 100% client-side on the buyer's device with zero cloud AI, zero accounts, zero analytics, and zero third-party font/script hosts.

## 2. Source-to-Output Generator Matrix

| Stage | Script & Entry Function | Inputs | Outputs |
|---|---|---|---|
| **Fonts (C2)** | `tools/fetch_self_hosted_fonts.py::fetch_fonts` | SIL OFL WOFF2 specs | `dist/deploy_web/fonts/*.woff2`, `fonts.css`, `LICENSE.txt` |
| **Colour Science** | `tools/color_science.py` & `dist/deploy_web/js/color_science.js` | sRGB / CIE XYZ (D65) / Lab | Exact IEC 61966-2-1 linear RGB, CIE76, and Sharma-Wu-Dalal (2005) CIEDE2000 |
| **Core Palette Separation (C1)** | `tools/sync_and_verify_palettes.py::apply_and_verify` | `master_16_seasons.json` | Retuned 12-swatch `core_colors` (`>=12.0` CIE76 all 120 pairs, intra-season `>=4.1` DE00) + `internal/palette_changelog.md` |
| **Deep 40-Colour Palettes (F1)** | `tools/build_deep_palettes.py::build_deep_palettes` | `master_16_seasons.json`, `config/features.json` | Additive v2 `master_16_seasons.json` (`16 x 40 = 640` swatches) + `internal/palette_review.xlsx` |
| **Season Guides (F6)** | `tools/build_season_guides.py::build_season_guides` | `master_16_seasons.json` | `data/season_guides.json` (8 hair shades, salon/caution notes, 4/3/3 makeup families, 6/3/3 gems/metals/frames, 4 outfit boards) |
| **Interactive Studios (F2–F8, C3, C4)** | `tools/build_web_studios.py::build_studios` + `js/studio_v2_tools.js` + `js/closet_worker.js` | `master_16_seasons.json`, `data/season_guides.json`, `prompts/prompts_v2.json`, `config/{features,thresholds}.json`, `policy.md` | `dist/deploy_web/{index.html, draping-studio/index.html, gift-studio/index.html, free-taster/index.html, whats-new/index.html}` |
| **Support & Legal Pages** | `tools/build_web_pages.py::build_pages` | `links.config.json`, `policy.md` | `dist/deploy_web/{help,privacy,terms,licence,proof,sales}/index.html` |
| **Cards, Lookbooks & PDFs (C5, C6, F1, F5, F6)** | `tools/build_documents.py` + `apply_360_hardening.py::{step4_rebuild_module3, render_html_to_pdf}` | `master_16_seasons.json`, `data/season_guides.json`, `prompts/prompts_v2.json` | 16 Quick Cards (`*_Pocket_Card.png`), 16 Full Cards (`*_Full_Card.png`), 16 2-page A4 Lookbooks (`*_Cheat_Sheet.pdf`), 7p A4 Guide, 1p Calibration Card, A4 Vault PDF & Notion `.md` |
| **Excel Tracker (F1, R2.2)** | `tools/build_tracker_xlsx.py::build_tracker_xlsx` | `master_16_seasons.json` | `dist/google_drive_bundle/07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` (5 core formula sheets + `PALETTE REFERENCE` sheet) |
| **Offline App Hub (F10)** | `tools/build_pwa.py::build_pwa` | Built studios, cards, lookbooks, `prompts/prompts_v2.json` | `dist/deploy_web/app/{index.html, manifest.webmanifest, icons/*.png}`, `dist/deploy_web/sw.js` |
| **Master Portal (C7, C8, C10)** | `build_final_portal.py::{validate_links, _build_portal_html}` | `links.config.json`, `policy.md`, `config/features.json` | `00_START_HERE_Master_Portal.html`, `START_HERE_2027_Glow_Up_Kit.pdf` (A4), `START_HERE_Mobile_9x16.pdf` (9:16) |
| **Packager & Quality Gates** | `package_release.py::{assemble_release_tree, run_qa_gates, run_claim_linter}` | `dist/`, `config/`, `policy.md` | Clean `release/{web, customer_bundle, internal, order_bump}/` + `OPTIONAL_OFFLINE_BACKUP.zip` + `release/internal/launch_readiness.md` |

## 3. Rendering Engines
- **PNG Pocket Cards (`1080 x 1920`):** Drawn directly via `PIL.ImageDraw` (`apply_360_hardening.py::step4_rebuild_module3` for the 16 22-colour Quick Cards; `tools/build_documents.py::_render_full_40_card_png` for the 16 40-colour Full Cards with `>= 24 px` labels).
- **Vector PDFs (A4 & Mobile 9:16):** Rendered via Headless Microsoft Edge / Chromium (`apply_360_hardening.py::render_html_to_pdf`, with WeasyPrint fallback where installed), then post-processed by `pypdf` (`tools/build_documents.py::add_pdf_metadata_and_bookmarks`) to embed `/Title`, `/Lang (en)`, deterministic PDF metadata timestamps, and outline bookmarks.
