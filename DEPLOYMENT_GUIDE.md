# DEPLOYMENT GUIDE

**Product:** 2027 Personal Colour & Capsule Wardrobe Glow-Up System (`release/ship/`)  
**Architecture:** Pure static web bundle (`release/ship/web/`) + digital checkout deliverables (`release/ship/customer_bundle/`). Zero backend servers, databases, or runtime environment secrets required.

---

## 1. Prerequisites (Build Machine)

- **Python 3.12+** (use system `python` if the workspace `.venv` is not recreated; required packages: `Pillow`, `pypdf`, `playwright` with Chromium installed via `python -m playwright install chromium`).
- **Microsoft Edge or Google Chrome** installed locally (used by `apply_360_hardening.py` to render vector A4 and 9:16 PDFs).
- **Node.js 20+** (used by `tests/test_shared_store.py` and `tests/test_release_suite.py` for JavaScript unit and colour-science parity tests).

---

## 2. Step-by-Step Build & Verification

1. **Update Owner Configuration (`links.config.json`):**
   - Set your final `web_base_url`, `app_url`, `help_url`, `free_taster_url`, `sales_page_url`, branded `support_email`, verified public `google_drive_bundle_url`, `google_sheet_copy_url`, `notion_prompt_vault_url`, and live Gumroad `checkout_url_global` & `checkout_url_gift` (see `OWNER_CONFIGURATION_REQUIRED.md`).
2. **Run the Full Deterministic Build & QA Pipeline:**
   ```powershell
   python build_all.py
   ```
   *(Once your branded `support_email` is configured, run `python build_all.py --strict`. Once human colourist review in `release/internal/palette_review.xlsx` is imported, run `python build_all.py --strict --require-review`.)*
3. **Confirm Build Outputs:**
   - Verify `build_all.py` exits with code `0` and `docs/V3_EVIDENCE.md` shows `ALL COMMANDS & TEST SUITES PASSED`.
   - Deploy **only** from `release/ship/` (never deploy `dist/` or `release/internal/`):
     - **`release/ship/web/`** -> Static web hosting root (`/`).
     - **`release/ship/customer_bundle/`** -> Gumroad & Google Drive downloadable files.

---

## 3. Deploying `release/ship/web/` (Cloudflare Pages / Cloudflare Workers Static Assets)

The configured `web_base_url` in `links.config.json` targets Cloudflare Workers/Pages (`https://glowup-studio-2027.dhinetrya.workers.dev` or your custom domain):

1. **Static Asset Root:** Publish the exact contents of `release/ship/web/` as the root directory.
2. **Verify Route Map After Publish:**
   - `/` -> `index.html` (Interactive Styling Hub)
   - `/app/` -> `app/index.html` (Central Dashboard, Profile, Report & Offline PWA Hub)
   - `/draping-studio/` -> `draping-studio/index.html` (Module 1 & Module 3 Studio)
   - `/blueprint/` -> `blueprint/index.html` (Module 2 Colour & Beauty Blueprint)
   - `/planner/` -> `planner/index.html` (Modules 4, 5, 6 & 7 Capsule, Closet, Impulse, Occasion & Prompt Studio)
   - `/gift-studio/` -> `gift-studio/index.html` (Module 8 Gift Voucher Maker)
   - `/free-taster/` -> `free-taster/index.html` (Free 5-Question Taster)
   - `/whats-new/` -> `whats-new/index.html`
   - `/help/`, `/privacy/`, `/terms/`, `/licence/`, `/proof/`
   - `/Sales/` -> `sales/index.html` *(present when `sales_page_mode` is `"landing"`; omitted automatically when `"off"`)*
   - `/sw.js` & `/manifest.json`
3. **Recommended HTTP Response Headers:**
   - `Content-Security-Policy`: `default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; worker-src 'self'; connect-src 'self'; frame-ancestors 'none';`
   - `Cache-Control` for `/sw.js` and `*.html`: `no-cache` (so browsers detect new Service Worker versions promptly).
   - `Cache-Control` for `/fonts/*.woff2` and `/assets/**`: `public, max-age=604800`.
   - `X-Content-Type-Options: nosniff` and `Referrer-Policy: strict-origin-when-cross-origin`.

---

## 4. Uploading Customer Bundle & Configuring Gumroad Delivery

1. **Google Drive Bundle (`google_drive_bundle_url`):**
   - Upload the contents of `release/ship/customer_bundle/google_drive_bundle/` (32 PNG cards, 16 2-page PDF lookbooks, `01_5Min_Color_Diagnostic_Guide.pdf`, `02_AI_Personal_Stylist_Prompt_Vault.pdf`, `05_Gift_Messages_And_Guide.pdf`, `06_Printable_Calibration_Card.pdf`, `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx`) to the configured Google Drive folder and set sharing to **Anyone with the link -> Viewer**.
2. **Google Sheets Template (`google_sheet_copy_url`):**
   - If updating the master Google Sheet, run `release/internal/build_2027_wardrobe_tracker.gs` in Extensions -> Apps Script, set sharing to **Anyone with the link -> Viewer**, and verify the `/copy` URL prompts a clean copy in an incognito browser.
3. **Notion Prompt Vault (`notion_prompt_vault_url`):**
   - Confirm public page sharing + **Allow duplicate as template** is enabled on the Notion page matching `release/internal/Notion_Prompt_Vault_Import.md`.
4. **Gumroad Product & Gift Listings (`US$19`):**
   - Upload to Gumroad product files from `release/ship/customer_bundle/`:
     - `START_HERE_2027_Glow_Up_Kit.pdf` (A4 Master Start Here Portal)
     - `START_HERE_Mobile_9x16.pdf` (Phone-first 9:16 Start Here Portal)
     - `OPTIONAL_OFFLINE_BACKUP.zip` (Complete standalone offline archive)
   - Paste listing copy and cover images from `release/internal/gumroad_listing.md` and `release/internal/gumroad_assets/`.
   - Copy the live Gumroad URLs into `links.config.json` (`checkout_url_global` and `checkout_url_gift`), re-run `python build_all.py --strict`, and re-upload the updated `release/ship/` files so all buy/gift buttons activate and all PDF links stay 100% synced.

---

## 5. Post-Deploy Live Verification & Rollback

1. **Automated Live Link & Marker Verification:**
   ```powershell
   python tools/verify_live_links.py
   python package_release.py --check-live --strict
   ```
2. **Manual Device Smoke Check:** Follow `release/internal/live_check_checklist.md` and `release/internal/device_test_checklist.md` on an actual iPhone (Safari) and Android phone (Chrome).
3. **Instant Rollback Procedure:**
   - **Code Rollback:** `git checkout baseline-wave1-untouched` restores the 100% original pre-upgrade repository state; individual commits on `feat/glowup-2027-upgrade` allow stage-level rollback.
   - **Hosting Rollback:** Re-publish the previous Cloudflare Pages/Workers deployment snapshot; `sw.js` cache-version hashing (`glowup-v3-<hash>`) automatically evicts stale precaches and shows the update toast on active clients.
