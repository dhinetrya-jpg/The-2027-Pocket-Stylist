# LAUNCH READINESS CHECKLIST

**Product:** 2027 Personal Colour & Capsule Wardrobe Glow-Up System (`Capsule Glow Studio · Personal Color & Capsule Styling Kit · 2027 edition`)  
**Target Price:** USD \$19 (One payment, no subscription · display equivalents: `€18 · £15 · CHF 17 · CA$25 · A$29`)  
**Target Markets:** United States, United Kingdom, Canada, Australia, Georgia, Italy, Switzerland

---

## 1. Complete Customer-Facing Product Contents List (What Buyers Receive for USD \$19)

Every USD \$19 single-buyer (or single-gift-recipient) purchase includes instant digital access to:

1. **Start Here Master Portal (`START_HERE_2027_Glow_Up_Kit.pdf` A4 + `START_HERE_Mobile_9x16.pdf` Mobile 9:16 + `00_START_HERE_Master_Portal.html`):**
   - Guided step-by-step onboarding with all 7 canonical kit links.
2. **Central Styling Dashboard & Installable Offline App (`/app/`):**
   - Progressive 10-step journey tracker, "Continue Where You Left Off" resume card, Editable Personal Style Profile, Unified Personal Colour & Wardrobe Report (Print-to-PDF & `.txt` download), Full JSON Backup Export/Import, and Two-Step Safe Reset.
3. **Module 1 — Personal Colour Discovery Studio (`/draping-studio/`):**
   - Daylight photo preparation & camera limitation guide, Linear-RGB Lighting Cast Fix + 3-slot Lighting Stability check, 4-Point Hex Sampler with 5x magnifier loupe, Guided 4-Dimension Assessment (Undertone, Depth, Chroma, Contrast with honest uncertainty handling), Undertone & Metal Drapes, Olive & Rich-Skin Inclusive Calibration Drapes, all **16 Seasonal Palettes** (**640** harmonised shades total), **10 Sister-Season Tie-Breakers**, and **Settle-It** split-face comparison mode.
4. **Module 2 — Personal Colour & Beauty Blueprint (`/blueprint/`):**
   - Personalised to your saved colour direction: 12 signature shades, 8 power neutrals, 8 accents, 4 test-carefully shades, click-to-copy HEX values, jewellery metals & gemstones, lip/blush/eye/hair shade families, in-person daylight & fabric-texture guidance, **12 ready-to-wear outfit colour combinations per season** (`192` total across Everyday, Work, Casual, Occasion, Festive, and Neutral + Accent), One-Page Reference & Detailed Guide views, A4 printing, and a `1080x1620` Digital Swatch Sheet PNG download.
5. **Module 3 — Personal Shopping, Colour Match & Buy-or-Skip Assistant (`/draping-studio/?tool=match`):**
   - Upload any garment photo or enter a HEX code across 8 clothing/jewellery categories, automatic 7x7 patch image-quality warnings (shadows, glare, patterns), CIEDE2000 palette harmony & Top-3 season match, category-specific styling advice, multi-factor **Buy-or-Skip Assistant** (`Good potential purchase` / `Consider before purchasing` / `Probably unnecessary right now` + customer override), saved item comparisons, and a persistent shopping shortlist.
6. **Module 4 — AI Personal Stylist & 12-Prompt Vault (`/planner/?tab=prompts`, `02_AI_Personal_Stylist_Prompt_Vault.pdf`, and Notion Template):**
   - 12 structured styling prompts organised across 9 categories (Colour analysis, Outfit creation, Shopping, Capsule wardrobe, Closet organisation, Beauty, Occasion styling, Budget-conscious styling, Travel styling), each with purpose, instructions, required inputs, example input/output, limitations, and privacy reminders, plus an editable **Reusable Personal Style Profile Copier** for free external AI assistants (no face upload or paid AI subscription required).
7. **Module 5 — Guided Interactive Capsule Wardrobe Builder (`/planner/?tab=capsule`):**
   - Optional lifestyle, work, climate, style, target size, category, and budget inputs connected to your saved palette and owned closet items; generates editable item quantities, core neutrals, accents, 8 outfit formulas, owned closet matches, shopping priorities, and downloadable/printable capsule plans.
8. **Module 6 — Closet Audit, Cost-Per-Wear & Impulse Shield (`/planner/?tab=closet`, `?tab=impulse`, `/draping-studio/?tool=closet`, Excel `.xlsx` & Google Sheets):**
   - Interactive web clothing inventory with multi-currency Cost-Per-Wear (`price / wears` with safe zero-wear handling), keep/restyle/repair/donate/sell decisions, customer-confirmed duplicate check, category gap summary, 10–30 photo Web Worker rail scanner, **Impulse Shield** 7-question reflection & 24h/48h pause workflow, **plus** the 6-worksheet standalone Microsoft Excel workbook (`07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx`) and 1-click Google Sheets `/copy` template.
9. **Module 7 — Personal Style & Occasion Planner (`/planner/?tab=occasions`):**
   - Supports 13 occasions (Everyday, Casual, Work, Meetings, Parties, Dinners, Christmas, New Year, Weddings, Celebrations, Travel, Holidays, Seasonal transitions) across formality, climate, comfort, and style preferences—generating 3 culturally flexible outfit, colour, accessory, jewellery, and makeup options per occasion.
10. **Downloadable Swatch Cards, Lookbooks, Method Guide & Gift Voucher Studio:**
    - **32 High-Contrast Phone Swatch Cards** (`1080x1920` PNG: 16 Quick 22-shade Cards + 16 Full 40-shade Cards).
    - **16 Two-Page A4 Season Style Lookbooks** (`01_True_Spring_Cheat_Sheet.pdf` .. `16_Deep_Winter_Cheat_Sheet.pdf`).
    - **7-Page Daylight Method Guide** (`01_5Min_Color_Diagnostic_Guide.pdf`) & **Printable Calibration Card** (`06_Printable_Calibration_Card.pdf`).
    - **Gift Voucher Studio** (`/gift-studio/` + `05_Gift_Messages_And_Guide.pdf`) for creating personalised 4:5 greeting images or 5x7" printable cards when gifting a separate copy.
    - **Complete Offline Backup Archive** (`OPTIONAL_OFFLINE_BACKUP.zip`).

---

## 2. Strict Acceptance & Release Safeguard Checklist (Sections 18, 19 & 22)

### A. Existing Product Preservation
- [x] Zero existing working features removed or replaced with mockups.
- [x] All 12 baseline routes + 2 new routes (`/blueprint/`, `/planner/`) return `HTTP 200` with `0` console/page errors.
- [x] All v1 and v2/v3 regression suites pass (`test_v1_regression.py` `4/4`, `test_palette_names.py` `5/5`, `test_release_suite.py` `14/14`).
- [x] Existing `glowup.v2.results` data preserved byte-for-byte across all v3 operations.
- [x] Unfinished/disabled feature flags (`human_review`, `drape_duel`, `palette_twins`) remain `false` and unexposed.

### B. New & Upgraded Product Capabilities
- [x] All 8 modules + Central Dashboard + Shared Data Service + Unified Report Service implemented and tested.
- [x] Modules share Personal Style Profile (`glowup.v3.profile`) and Wardrobe (`glowup.v3.wardrobe`) without repeated data entry or forced linear locking.
- [x] Full 14-step end-to-end customer journey passes automated Headless Chromium verification (`test_v3_upgrade_e2e.py`).
- [x] Responsive layout verified at `360px`, `390px`, `768px`, and `1280px` (`0` horizontal overflow, `>= 44x44px` tap targets, `#mainStage y < 700px`).
- [x] Gate 8 Claim & Brand Linter passes with `0` prohibited accuracy/guarantee/diagnostic/brand claims across all HTML and JSON assets.

### C. Technical & Packaging Gates (`release/ship/`)
- [x] Deterministic single-command build (`python build_all.py`) succeeds and logs real command outputs to `docs/V3_EVIDENCE.md`.
- [x] `release/ship/` contains strictly `web/` + `customer_bundle/` (`132` files, `32.02 MB`, `manifest.json` SHA-256 hashes, `0` internal/draft leaks).
- [x] Studio + Shared JS bundle size `68.6 KB` gzipped (`<= 250 KB` budget); PWA precache `1.19 MB` (`<= 12 MB` budget).
- [x] Zero third-party network requests, zero stored image data in `localStorage`, XSS escaping verified.

### D. Owner Commercial & Professional Review Gates (Must Complete Before Paid Marketing)
- [ ] **Owner Action (`CONFIG-01`):** Create live Gumroad product listings (`US$19` main kit + `US$19` gift copy), upload `START_HERE_2027_Glow_Up_Kit.pdf` + `OPTIONAL_OFFLINE_BACKUP.zip`, and paste verified `https://*.gumroad.com/...` URLs into `checkout_url_global` and `checkout_url_gift` in `links.config.json`.
- [ ] **Owner Action (`CONFIG-02`):** Replace `dhinetrya@gmail.com` with a branded domain support mailbox in `links.config.json` and verify `python build_all.py --strict` passes.
- [ ] **Owner Action (`DEPLOY-01`):** Deploy `release/ship/web/` to `web_base_url` (`https://glowup-studio-2027.dhinetrya.workers.dev` or custom domain), verify Google Drive / Google Sheets `/copy` / Notion public sharing permissions in an incognito window, and run `python tools/verify_live_links.py`.
- [ ] **Owner Action (`QA-01`):** Complete physical iPhone/iOS Safari, Android Chrome, and desktop Firefox/Safari checks in `internal/device_test_checklist.md` and perform one real end-to-end test purchase + gift purchase on Gumroad.
- [ ] **Professional Review (`REVIEW-01` & `REVIEW-02`):** Complete human colourist sign-off on the 288 extended v2 swatches and 16 `season_guides.json` guides (`release/internal/palette_review.xlsx` -> `python tools/apply_review.py --require-review`), and run the 20-person blind validation protocol (`internal/validation_protocol.md`) before publishing any real-person gallery entries in `/proof/`.
- [ ] **Professional Review (`REVIEW-03`):** Complete qualified legal and tax review for US, UK, Canada (incl. Quebec), Australia, Georgia, Italy/EU, and Switzerland (`release/internal/legal_review_pack.md`, `release/internal/accountant_pack.md`), including required seller/trader identity disclosures.

---

## 3. Five Pre-Marketing Gates Assessment (Master Prompt Part 4)

| Gate | Requirement | Current Status | Notes |
|---|---|---|---|
| **1. Colour trust** | Real users understand results; uncertain cases handled honestly | **Software Ready · Human Validation Pending** | Honest uncertainty (`Close call`), olive & deep-skin inclusive drapes, and daylight disclaimers are built and tested; 288 extended swatches + 20-person human validation await specialist sign-off (`REVIEW-01`, `REVIEW-02`). |
| **2. Product usefulness** | Turn results into practical clothing, shopping & wardrobe decisions | **READY** | Blueprint (192 outfit combos), Category Colour Match + Buy-or-Skip, Capsule Builder, Closet Audit + hardened `.xlsx`, Impulse Shield, 13-Occasion Planner, and 12-Prompt Vault all integrated and verified. |
| **3. Technical reliability** | Core features, saved results, reports, downloads & mobile work | **READY (Chromium Verified) · iOS/Device Spot-Check Required** | All 11 static gates and 58 automated tests pass; owner physical iOS Safari / Android check required post-deploy (`QA-01`). |
| **4. Customer experience** | New buyer can start without personal assistance & understand purchase | **READY** | Start Here PDFs, progressive `/app/` dashboard, per-module instructions, empty states, next-step prompts, and `CUSTOMER_USER_GUIDE.md` complete. |
| **5. Commercial readiness** | Checkout, delivery, support, privacy, terms & legal disclosures verified | **REQUIRES OWNER ACTION & LEGAL REVIEW** | Gumroad URLs blank (`Opening soon`), Gmail support address active, live deploy & legal/tax review required (`OWNER_CONFIGURATION_REQUIRED.md`). |
