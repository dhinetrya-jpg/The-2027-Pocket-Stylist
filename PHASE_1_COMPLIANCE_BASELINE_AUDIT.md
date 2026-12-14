# PHASE 1 — REPOSITORY AUDIT, LEGAL/COMPLIANCE BASELINE & PRESERVATION REPORT
**Application:** 2027 Glow-Up Kit – Capsule Glow Studio (`Personal Color & Capsule Styling Kit · 2027 edition`)  
**Seller Jurisdiction:** India  
**Target Commercial Markets (11 Countries):** United States (`US`), United Kingdom (`UK`), Germany (`DE`), Italy (`IT`), Switzerland (`CH`), France (`FR`), Norway (`NO`), Canada (`CA`), Australia (`AU`), Georgia (`GE`), India (`IN`)  
**Commercial Mandate:** Direct-selling model with a configurable payment gateway (**Gumroad excluded**; zero reliance on Merchant-of-Record tax/refund handling).  
**Audit Date:** 14 December 2026  
**Rollback Checkpoints:**
- `git checkout pre-intl-compliance-baseline` (`1307e31` — full 8-module upgraded application prior to compliance/direct-checkout changes)
- `git checkout baseline-wave1-untouched` (`2361ee6` — untouched original repository snapshot)

> **Phase 1 Non-Modification Confirmation:** Zero existing application, build, asset, or test files were modified during this Phase 1 audit.

---

## 1. Repository & Technology Stack Architecture

### 1.1 Current Stack & Runtime Model
- **Frontend Stack:** Static HTML5, CSS3 custom properties, and first-party Vanilla ES6+ JavaScript (`dist/deploy_web/js/color_science.js`, `studio_v2_tools.js`, `closet_worker.js`, `shared_store.js`, and generated `sw.js`). Zero npm runtime dependencies, zero bundler, zero React/Vue/Next framework. Total client JS bundle: **`68.6 KB` gzipped** (budget `<= 250 KB`).
- **Design Language & Tokens (Preserved):**
  - Palette: `--bg:#FAF7F2`, `--ink:#1E1E1E`, `--espresso:#4A423B`, `--gold:#C8A97E`, `--sand:#EAE2D6`, `--white:#FFFFFF`.
  - Typography: Self-hosted SIL OFL variable `.woff2` fonts (`DMSans-Variable.woff2`, `PlayfairDisplay-Variable.woff2`, `PlayfairDisplay-Italic-Variable.woff2`) served from `/fonts/` with minimum `12px` text size, `>= 44x44px` touch targets, `3px` `:focus-visible` outlines, and `prefers-reduced-motion` support.
- **Backend & Database Architecture (Current Baseline):**
  - **None exists today.** The current repository is a **100% static Python-generated build output** (`dist/` -> `release/ship/web/` + `release/ship/customer_bundle/`). There is currently no HTTP API server, no relational database, no server-side order/payment verification, no webhook receiver, no server-side delivery entitlement token, no server-stored consent audit log, no ticket/refund database, and no administrative backend.
- **Build & Packaging System:**
  - Python `3.12.10` single-command deterministic pipeline (`python build_all.py`) orchestrating generators in `tools/build_*.py`, `apply_360_hardening.py` (Headless Edge/Chromium HTML-to-vector-PDF + `Pillow` PNG rendering + `pypdf` metadata), `build_final_portal.py`, and `package_release.py` (11 static QA gates + `release/ship/` packager + SHA-256 `manifest.json`).
  - Test runners: Python `unittest` + `playwright` (Headless Chromium) + Node.js `v24.17.0` (`node:test`) — currently `58/58` automated tests passing (`28` Python test methods + `31` Node unit tests).
- **Configured Hosting Target (`links.config.json`):**
  - Static target URL: `https://glowup-studio-2027.dhinetrya.workers.dev` (Cloudflare Workers / Pages static origin).

---

## 2. Complete Route, Component & Downloadable Asset Map

### 2.1 Existing Public Web Routes (`release/ship/web/`)
| Route | Generator | Current Purpose | Offline Precache (`sw.js`) |
|---|---|---|---|
| `/` | `tools/build_web_studios.py` | Root Interactive Styling Hub switcher | Yes |
| `/app/` | `tools/build_pwa.py` | Central Styling Dashboard, Editable Personal Style Profile, Unified Report, JSON Backup/Reset, Cards/Lookbooks browser, 12-Prompt quick-copy & PWA installer | Yes |
| `/draping-studio/` | `tools/build_web_studios.py` | Module 1 (Tabs 1–5 & 7: Undertone, Inclusive Drapes, 16 Seasons, 10 Tie-Breakers, Settle-It, My Palette, Cast Fix, Hex Sampler, 4-Dimension Guide) + Module 3 (`?tool=match` Colour Match & Buy-or-Skip) + Module 6 (`?tool=closet` batch photo scanner) | Yes |
| `/blueprint/` | `tools/build_blueprint_page.py` | Module 2 Personal Colour & Beauty Blueprint (12 signature, 8 neutrals, 8 accents, 4 caution, metals/gems, beauty/hair families, 12 outfit combinations/season, One-Page/Detailed, A4 print, `1080x1620` Swatch PNG) | Yes |
| `/planner/` | `tools/build_planner_page.py` | 5-tab Studio: Module 5 (`?tab=capsule`), Module 6 (`?tab=closet` & `?tab=impulse`), Module 7 (`?tab=occasions` across 13 occasions), Module 4 (`?tab=prompts` 12 enriched prompts + AI Profile Copier) | Yes |
| `/gift-studio/` | `tools/build_web_studios.py` | Module 8 Personalised Gift Voucher Maker (3 themes, 4:5 PNG + 5x7" print PDF, 4 message templates, gift guide) | Yes |
| `/free-taster/` | `tools/build_web_studios.py` | Free 5-question offline colour family quiz + `1080x1350` Share Card PNG | Yes |
| `/whats-new/` | `tools/build_web_studios.py` | Buyer-facing v2 feature overview | Yes |
| `/help/` | `tools/build_web_pages.py` | Self-service Help Centre (8 FAQs; static HTML, no ticket submission form yet) | Yes |
| `/sales/` | `tools/build_web_pages.py` | Sales landing page (`sales_page_mode: "landing" \| "off"`), currently wired exclusively for external Gumroad buttons (`Opening soon` when blank) | Not precached (marketing surface) |
| `/privacy/` | `tools/build_web_pages.py` | Static global Privacy Notice (unversioned, English only, references Gumroad) | On-demand |
| `/terms/` | `tools/build_web_pages.py` | Static global Terms of Supply & Refund Policy (unversioned, English only, UK/EU & AU notices only) | On-demand |
| `/licence/` | `tools/build_web_pages.py` | Static single-buyer / single-gift-recipient Personal-Use Licence | On-demand |
| `/proof/` | `tools/build_web_pages.py` | Consent-gated Real-Person Drape Examples gallery (`window.PROOF_ITEMS = []`, renders empty callout until `consent === true` + ISO `consent_date`) | On-demand |

### 2.2 Downloadable Assets (`release/ship/customer_bundle/` & `/assets/`)
1. **Start Here Portals:** `START_HERE_2027_Glow_Up_Kit.pdf` (2p A4), `START_HERE_Mobile_9x16.pdf` (2p 9:16), and root `00_START_HERE_Master_Portal.html` (each containing 7 canonical kit links).
2. **32 Swatch Cards (`1080x1920` PNG):** 16 Quick Cards (`22` shades) + 16 Full Cards (`40` shades, `>=24px` labels, min WCAG contrast `4.58:1`) in `03_Pocket_Swatch_Cards_Save_To_Phone/` and mirrored in `release/ship/web/assets/cards/`.
3. **16 Two-Page A4 Style Lookbooks (PDF):** `01_True_Spring_Cheat_Sheet.pdf` .. `16_Deep_Winter_Cheat_Sheet.pdf` in `04_1Page_Season_Style_Lookbooks/` and mirrored in `release/ship/web/assets/lookbooks/`.
4. **Guides & Printables (PDF):** `01_5Min_Color_Diagnostic_Guide.pdf` (7p A4), `02_AI_Personal_Stylist_Prompt_Vault.pdf` (6p A4), `05_Gift_Messages_And_Guide.pdf` (A4), `06_Printable_Calibration_Card.pdf` (1p A4), plus order-bump `release/order_bump/Makeup_And_Lipstick_Shade_Family_Directory.pdf` (3p A4).
5. **Spreadsheets:** `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` (6-tab pure-Python OpenXML workbook with `IFERROR`/`ISNUMBER` formulas, dropdowns, frozen headers, and protected 640-row `PALETTE REFERENCE` sheet) + Google Apps Script generator `dist/INTERNAL_CREATOR_ONLY/build_2027_wardrobe_tracker.gs`.
6. **Offline Archive:** `OPTIONAL_OFFLINE_BACKUP.zip` (deterministic ZIP bundling all customer files + `START_HERE_2027_Glow_Up_Kit.pdf`).

---

## 3. Verified Existing Product Feature Matrix (Section 4 Requirement)

Every feature below was verified directly against source files and live automated execution (`docs/V3_EVIDENCE.md`):

| Feature | Existing status | Issues | Required changes | Test result |
|---|---|---|---|---|
| **Personal Color & Digital Draping Studio (`/draping-studio/`)** | Operational (8 tabs + Cast Fix + Hex Sampler + 4-Dimension Guide) | Gift CTA inside studio currently expects external Gumroad `checkout_url_gift` (disabled `Opening soon`). | Preserve 100% of draping, colour-cast, sampler, and local canvas behaviour; point optional Gift CTA to the new direct `/checkout/?sku=gift` route when target country is launch-enabled. | **PASS** (`test_v1_regression`, `test_release_suite`, `test_v3_upgrade_e2e`) |
| **Seasonal colour-analysis tools (`color_science.js` / `studio_v2_tools.js`)** | Operational (CIEDE2000, Settle-It 3-pair tie-breaker, 4-Dimension Guide) | None in colour math; 288 v2-added extended swatches carry `review_status: "pending"` awaiting human colourist sign-off. | Preserve all algorithms untouched; surface colourist review gate in Admin Compliance Readiness dashboard. | **PASS** (34-pair Sharma dataset `<= 1e-4`, 27 Settle-It permutations, Node parity) |
| **16 seasonal colour palettes & 640 colour swatches (`master_16_seasons.json`)** | Operational (`16 x 40 = 640` swatches) | `288` extended swatches + `16` season guides marked `pending` specialist review (`D1`). | Preserve `master_16_seasons.json` untouched; expose review status in admin readiness check. | **PASS** (`0/640` hue-name mismatches, `32/32` new neutrals `C* <= 20`, min CIE76 `14.86`) |
| **32 PNG downloadable swatch cards** | Operational (`16` Quick + `16` Full `1080x1920` PNGs) | Publicly reachable under `/assets/cards/` without server-side purchase check if static URL is shared. | Preserve `/assets/cards/` for offline PWA precache/lazy-cache compatibility AND add authenticated token-verified `/api/v1/delivery/download` bundle delivery + download integrity health checks. | **PASS** (Gate 2: `32/32` PNGs valid, `>=24px` labels, min contrast `4.58:1`) |
| **16 PDF lookbooks & 7 core/bump PDFs (`23` PDFs total)** | Operational (`23` vector PDFs with bookmarks/metadata) | PDFs embed static `policy.md` summary tokens and lack formal PDF/UA tag trees (rendered via Headless Chromium print). | Preserve all 23 PDFs and 7 canonical Start Here links; document PDF accessibility status & HTML accessible equivalents in Accessibility Statement; add automated download validator. | **PASS** (Gate 3 & Gate 6: `23/23` selectable-text vector PDFs, `7/7` Start Here link parity) |
| **Colour & Beauty Blueprint (`/blueprint/`)** | Operational (12 outfit combos/season = `192` total, One-Page/Detailed, Swatch PNG) | English-only UI; relies on local profile storage. | Preserve intact; ensure pre-purchase compatibility & language disclosures accurately describe English studio UI vs localised legal/checkout disclosures. | **PASS** (`test_01` 192-combo hex integrity + `test_04` 14-step E2E + `360px` overflow check) |
| **Garment Colour Match & Buy-or-Skip (`?tool=match`)** | Operational (8 categories, patch quality warnings, shortlist, override) | None. | Preserve intact. | **PASS** (`test_f3` 640-swatch match + Node unit tests + `test_04` E2E) |
| **AI Stylist Prompt Vault (`/planner/?tab=prompts`, PDF & Notion)** | Operational (12 prompts x 10 fields / 9 categories + AI Profile Copier) | Current reminder notes free AI tiers work, whereas Section 11C & 13A require also disclosing that external providers may require an account or paid subscription (not included in kit) and apply their own privacy terms. | Preserve all 12 prompts & copier; strengthen external AI independence, subscription exclusion, and privacy notice on `/sales/`, `/planner/?tab=prompts`, `/help/`, and `/privacy/`. | **PASS** (`test_f5_f6` + `test_02` + `test_04` E2E) |
| **Google Sheets & Excel (`.xlsx`) Wardrobe Trackers** | Operational (`07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` 6 tabs + `.gs`) | Live Google Sheets `/copy` link requires manual owner incognito check (`verify_live_links.py` warns). | Preserve `.xlsx` and `.gs` untouched; disclose Google account requirement for Sheets vs no-account `.xlsx` alternative on `/sales/` and `/checkout/`; include in automated asset inventory check. | **PASS** (`test_03` OpenXML formulas, `<dataValidations>`, frozen panes, sheet protection) |
| **Wardrobe, Capsule, Closet Audit, Impulse Shield & Occasion Planner (`/planner/`)** | Operational (Modules 5, 6 & 7 integrated via `shared_store.js`) | None. | Preserve intact. | **PASS** (`31/31` Node unit tests + `test_04` E2E) |
| **PWA & Offline Functionality (`/app/`, `manifest.webmanifest`, `sw.js`)** | Operational (`1.19 MB` core precache + lazy card/lookbook cache) | Offline limitations (external Drive/Sheets/Notion/checkout/refund APIs require connectivity) need explicit pre-purchase disclosure on `/sales/` and `/checkout/`. | Preserve `sw.js` same-origin precache for all offline studio routes; exclude `/api/*`, `/checkout/*`, and `/admin/*` from Service Worker caching so payment/consent/admin calls are never served stale. | **PASS** (`test_release_suite` B7 + `test_v3_upgrade_e2e` offline navigation) |
| **Gift Voucher Studio (`/gift-studio/`)** | Operational (3 themes, 4:5 PNG, 5x7" print, redemption guide) | Top CTA is hardcoded to Gumroad `checkout_url_gift` (`Opening soon`). | Preserve voucher maker intact; connect top Gift Copy CTA to direct country-aware `/checkout/?sku=gift` flow without Gumroad dependency. | **PASS** (Gate 5 zero-`"private"` + `test_v1_regression` + `360px` & `>=44px` E2E) |
| **Sales, Help & Legal Pages (`/sales/`, `/help/`, `/privacy/`, `/terms/`, `/licence/`, `/proof/`)** | Partially aligned — built for 7-country Gumroad MoR model | 1) Hardcodes Gumroad as MoR (`/sales/`, `/privacy/`). 2) Covers only 7 markets (missing `DE`, `FR`, `NO`, `IN`; `internal_qa/india_not_in_scope.md` explicitly excluded India!). 3) Missing 7 of 10 global legal docs, all 9 country supplements, document versioning, country selector, self-service refund/withdrawal/complaint forms, and compatibility matrix. | Upgrade `/sales/`, `/help/`, and legal system to direct-gateway 11-country architecture with versioned global + country-supplement legal pack, expanded Help Centre, and self-service Support & Refund portal while preserving all existing URLs (`/privacy/`, `/terms/`, `/licence/`, `/help/`, `/sales/`). | **PASS (Current Baseline Gates)** — requires Phase 3–5 upgrade for 11-country direct-sale compliance |

---

## 4. Existing Legal Document & Policy Inventory vs. 11-Market Target

### 4.1 Currently Present in Repository
1. **`policy.md` (10 canonical tokens):** Defines `7-Day Fix-or-Refund Promise (in addition to your legal rights)`, `One payment, no subscription, no auto-renew`, `1 business day` support SLA, `UK_EU_CONSENT_CHECKBOX`, `UK_EU_NOTICE`, `AUSTRALIA_NOTICE`, `LICENCE_LINE`, and `PRIVACY_LINE`.
2. **Customer HTML Legal Pages (`release/ship/web/{privacy,terms,licence}/index.html`):** Short single-page summaries (~15–25 lines each). Unversioned, no effective date, no review status metadata, English-only, and `/privacy/` + `/sales/` explicitly state that **Gumroad** handles order processing and tax collection as Merchant of Record.
3. **Internal Drafts (`internal/legal_review_pack.md`, `internal/accountant_pack.md`, `internal_qa/india_not_in_scope.md`, `i18n/it.json`):**
   - Cover only `US`, `UK`, `IT/EU`, `CA`, `AU`, `CH`, `GE`.
   - **Missing Markets:** **Germany (`DE`)**, **France (`FR`)**, **Norway (`NO`)**, and **India (`IN` — home jurisdiction of the seller!)** are absent (`india_not_in_scope.md` archived India out of scope, and `i18n/it.json` note `ka_GE` stated not to provide Georgian disclosures).
   - **Missing Seller Identity:** Zero Indian seller legal entity name, registered Indian business address, Grievance Officer contact (mandatory under Indian Consumer Protection (E-Commerce) Rules 2020 / IT Rules), GSTIN/LUT status fields, or EU/UK/Swiss representative assessment fields exist in config.

### 4.2 Missing Global & Country-Supplement Documents (Section 16)
- **Global Documents Needed (10):** (1) Terms of Sale and Use, (2) Privacy Notice, (3) Refund and Cancellation Policy, (4) Digital Content Licence, (5) Personal-Use Licence *(extend existing `/licence/`)*, (6) Digital Content Conformity Information, (7) Customer Support Policy, (8) Complaint Handling Policy, (9) Cookie & Local Storage Notice, (10) Accessibility Statement (WCAG 2.2 AA & EAA).
- **Country Supplements Needed (9):** `US` (incl. priority states `CA, NY, TX, FL, WA, CO, VA, CT`), `UK`, `EU` (`DE`, `FR`, `IT` + June 2026 Directive (EU) 2023/2673 online withdrawal button framework), `Switzerland` (CO / UWG / Price Indication Ordinance / revFADP — **no** automatic EU 14-day withdrawal), `Norway` (*Angrerettloven* / Marketing Control Act / VOEC), `Canada` (`ON, QC, BC, AB` + PIPEDA/Law 25/CASL/Bill 96), `Australia` (ACL mandatory consumer guarantees — never excluded), `Georgia` (Law on Protection of Consumer Rights / PDPL), and `India` (CPA 2019, E-Commerce Rules 2020 Grievance Officer, DPDP Act 2023 / Rules 2025 phased status, IT Act, GST/LUT/FEMA/RBI export SOP).
- **Localised Legal Disclosures Needed:** `DE` (German), `FR` (French — France, Switzerland, Canada/Quebec), `IT` (Italian — Italy, Switzerland), `NO` (Norwegian), `GE` (Georgian mandatory statutory summary), all clearly flagged `AWAITING_PROFESSIONAL_TRANSLATION_APPROVAL` until human counsel signs off (never misrepresented as lawyer-approved).

---

## 5. External Integrations & Hardcoded Gumroad Gate Conflicts

### 5.1 Current External Integrations
1. **Checkout (`links.config.json`):** Hardcoded `"checkout_provider": "gumroad"`, `"checkout_allowed_hosts": ["gumroad.com", "*.gumroad.com"]`, `checkout_url_global: ""`, `checkout_url_gift: ""`.
2. **External Hosted Kit Mirrors (`links.config.json`):**
   - Google Drive folder (`https://drive.google.com/drive/folders/1P4RG4SZ_0eh9qgqTKuR5tL6oohq1PGVB?usp=sharing`)
   - Google Sheets `/copy` (`https://docs.google.com/spreadsheets/d/15DGBlThTOFcGycoeucHzZcqxl1ALqRHPmHT4aFXgTek/copy`)
   - Notion Prompt Vault (`https://jeweled-office-550.notion.site/AI-Personal-Stylist-Prompt-Vault-42c10187850780ad9c69d034ed39ba94`)
3. **Email (`tools/build_email_templates.py`):** 9 plain-text templates generated to `release/internal/email/` (`support_email: "dhinetrya@gmail.com"`). Zero transactional email dispatch service or unsubscribe endpoint wired yet.
4. **Analytics / Cookies / External AI:** Zero analytics pixels, zero non-essential cookies, zero automatic AI API calls.

### 5.2 Critical Gate Migration Required (`Amendment 1 Gumroad Lock` -> `Direct Gateway Architecture`)
Three existing build/test files currently **hard-fail** if Gumroad is removed unless migrated cleanly with backward-compatible config awareness:
- `build_final_portal.py:118`: `if cfg["checkout_provider"].strip().lower() != "gumroad": raise ValueError(...)`
- `package_release.py:320-351` (`Gate 5B` / `verify_gumroad_checkout_and_mode_gates`): Rejects same-host checkout URLs (`/checkout/`) and rejects on-site checkout wording (`ONSITE_PAYMENT_BANNED_RE`).
- `tests/test_release_suite.py:525-621`: Tests `checkout_provider == "gumroad"` and `verify_gumroad_checkout_and_mode_gates`.

**Compatibility Migration Plan:**
- Upgrade `links.config.json` to `checkout_provider: "direct_gateway"` (supporting pluggable gateway adapters such as `razorpay`, `stripe`, `payu`, `cashfree`, or `sandbox_test`, while keeping `gateway_live_enabled: false` by default until payment-provider & country launch gates are approved!).
- Upgrade `validate_links()` and `package_release.py` Gate 5B into a **Direct-Checkout & Country-Gate Verifier** that:
  1. Verifies zero Gumroad MoR claims exist anywhere in customer HTML, legal pages, emails, or storefront copy.
  2. Verifies every `[data-buy-slot]` button routes exclusively to the first-party country-gated `/checkout/` flow (or renders a safe non-purchasable gate state when no country/gateway is approved for live sales).
  3. Retains unit-test coverage for `sales_page_mode: "off"` and prohibited-claim linting (`Gate 8`) without losing any existing safeguard.

---

## 6. Baseline Security & Privacy Findings

| Area | Current State | Gap / Finding for Direct International E-Commerce |
|---|---|---|
| **Local Photo Processing & `localStorage`** | **Strong.** `FileReader` + HTML5 `<canvas>` + same-origin `closet_worker.js`; `FORBIDDEN_IMG_RE` blocks image data in `localStorage`; `0` off-origin requests; HTML entity escaping verified. | Must preserve 100% unchanged when adding `/checkout/`, `/refunds/`, `/support/`, and `/admin/`. |
| **Payment & Entitlement Security** | **Missing (Static Only).** No server exists yet; downloadable assets under `/assets/cards/` and `/assets/lookbooks/` are static files needed by `/app/` PWA. | Must implement server-side order creation, cryptographic HMAC webhook signature verification, idempotent duplicate-event lock, and server-verified signed delivery tokens for post-purchase bundle/order access (never granting order completion from client URL params alone). |
| **Authentication, Admin Access & CSRF** | **Missing.** No admin interface or server authentication exists yet. | Admin Dashboard (`/admin/`) and admin APIs (`/api/v1/admin/*`) must enforce strong token/session authentication (`HttpOnly`, `SameSite=Strict`), RBAC role check for country launch approval, CSRF tokens on state-changing requests, rate limiting, and immutable security/compliance audit logging. |
| **SQL Injection & Input Validation** | **N/A today (no DB).** | New SQLite/DB layer must use 100% parameterised prepared statements, strict JSON schema validation, email/country/amount validation, and output encoding. |
| **Support Mailbox (`dhinetrya@gmail.com`)** | Triggers Gate 9 free-mail warning. | Flagged in Seller Identity & Remaining Action Register as mandatory owner replacement before live country activation. |

---

## 7. Compatibility Assessment: How New Modules Fit Without Rebuilding the App

To honour **Section 3** (*"Do not introduce a new framework simply for convenience... Do not delete working features"*) while delivering genuine server-verified checkout, webhooks, refunds, tax rules, privacy DSRs, support deadlines, and the 13-section Admin Dashboard:

1. **Zero-Dependency Python 3.12 Backend + SQLite Engine + Modular Domain Packages (`/src/`):**
   - Implement clean, well-typed Python domain packages mirroring Sections 5, 7, 8, 9, 10, 11, 12, and 15:
     - `src/compliance/` (`country_registry.py`, `consumer_rights.py`, `withdrawal_rules.py`, `refund_rules.py`, `digital_content_rules.py`, `privacy_rules.py`, `tax_configuration.py`, `checkout_disclosure.py`, `legal_documents.py`, `compliance_versioning.py`, `compliance_audit.py`, `country_launch_gates.py`)
     - `src/refunds/` (`refund_request.py`, `refund_eligibility.py`, `statutory_rights.py`, `voluntary_refunds.py`, `digital_conformity.py`, `technical_failure.py`, `duplicate_payment.py`, `refund_approval.py`, `refund_history.py`, `refund_analytics.py`, `refund_notifications.py`)
     - `src/tax/` (`tax_registry.py`, `india_export_lut.py`, `threshold_monitor.py`, `tax_calculator.py`, `tax_evidence.py`)
     - `src/payments/` (`gateway_base.py`, `adapters.py` [configurable `StripeDirectAdapter`, `RazorpayDirectAdapter`, `ManualSandboxAdapter` — zero hardcoded provider, zero card/CVV storage], `webhook_verifier.py`, `reconciliation.py`)
     - `src/privacy/` (`data_inventory.py`, `dsr_manager.py`, `consent_ledger.py`, `representative_assessment.py`, `breach_log.py`)
     - `src/support/` (`ticket_service.py`, `sla_deadlines.py`, `complaint_register.py`)
     - `src/server/` (`db.py` SQLite WAL + migrations, `security.py` auth/CSRF/rate-limit/headers, `app.py` WSGI + `ThreadingHTTPServer` serving both `release/ship/web/` static studios and `/api/v1/*` JSON endpoints!)
2. **Seamless Static + Dynamic Coexistence:**
   - All existing static pages (`/`, `/app/`, `/draping-studio/`, `/blueprint/`, `/planner/`, `/gift-studio/`, `/free-taster/`, `/whats-new/`) continue to be generated by `python build_all.py` using the exact same luxury editorial CSS tokens and self-hosted WOFF2 fonts, and continue to work 100% offline in the browser!
   - New customer and admin web views generated with matching editorial design tokens:
     - `/checkout/` — Country-confirmed (billing + habitual residence + mismatch review), dynamic disclosures, unbundled unticked consents (Terms, Immediate Digital Delivery, Statutory Withdrawal-Loss Acknowledgement where applicable, Optional Marketing), tax display, and server-verified payment session initiation.
     - `/order/` — Server-verified durable contract confirmation receipt, consent record summary, and verified bundle download portal.
     - `/refunds/` — Direct customer Refund, Technical Failure, Duplicate Payment & **1-Click Statutory Withdrawal** interface (implementing the EU June 2026 two-step `"Withdraw from contract"` / `"Confirm withdrawal"` button under Directive (EU) 2023/2673 without forcing support hurdles!).
     - `/support/` — 10-category Customer Support, Broken-Link, Complaint, Grievance Officer (India), and Privacy DSR submission & status lookup interface with country-specific statutory response deadlines.
     - `/legal/` (plus upgraded `/terms/`, `/privacy/`, `/licence/`) — Versioned 10 global legal documents + 9 country supplements + language switcher (`EN`, `DE`, `FR`, `IT`, `NO`, `KA` draft-labelled supplements).
     - `/admin/` — Authenticated 13-section Administrative & Country Launch-Gate Dashboard (defaulting every country to `Awaiting professional review` / `Implementation pending` so no unapproved country can ever be activated accidentally).
   - `sw.js` will strictly bypass `/api/*`, `/checkout/*`, `/order/*`, `/refunds/*`, `/support/*`, and `/admin/*` so transactional, legal-version, and admin requests always hit the verified server.

---

## 8. Prioritised Execution Plan (Phases 2–6)

1. **Phase 2 — Official Primary Legal Research & Architecture Schemas:**
   - Verify primary government/regulator sources across all 11 countries (`US`, `UK`, `DE`, `FR`, `IT`, `CH`, `NO`, `CA`, `AU`, `GE`, `IN`), explicitly checking commencement dates (including UK DMCC Act 2024 consumer enforcement/subscription phases, EU Directive (EU) 2023/2673 June 2026 withdrawal button commencement, Swiss revFADP & Price Indication Ordinance, Norwegian *Angrerettloven* & VOEC, Quebec Bill 96, Australian ACL, Georgian Consumer Rights Law 2022, and Indian CPA 2019 / E-Commerce Rules 2020 / DPDP Act 2023 & DPDP Rules 2025 phased commencement / IGST Export-of-Services Section 2(6) & LUT under Section 16 + FEMA/RBI e-FIRA).
   - Lock SQLite database migration schema (`orders`, `order_consents`, `payment_events`, `webhook_dedup`, `deliveries`, `refund_requests`, `support_tickets`, `privacy_dsr`, `legal_document_versions`, `country_gate_approvals`, `tax_threshold_ledger`, `security_audit_log`).
2. **Phase 3 — Core Backend, Compliance Engine, Direct Checkout, Gateway Abstraction, Tax, Refunds, Support & Admin Dashboard (`/src/`):**
   - Implement all `/src/compliance/`, `/src/tax/`, `/src/payments/`, `/src/refunds/`, `/src/privacy/`, `/src/support/`, and `/src/server/` modules + `/checkout/`, `/order/`, `/refunds/`, `/support/`, `/admin/`, and Gumroad removal migration.
3. **Phase 4 — Product & Operational Refund-Prevention Upgrades:**
   - Upgrade `/sales/` pre-purchase clarity (inclusions, exclusions, file formats, browser/device compatibility, offline boundaries, external AI account/paid-plan disclaimer, zero Gumroad references), guided 9-step onboarding & expanded 12-topic `/help/` centre, automated downloadable asset validator, WCAG 2.2 AA & EAA accessibility enhancements, and 10 Global + 9 Country-Supplement legal documents with localisation (`DE`, `FR`, `IT`, `NO`, `KA`) clearly marked with approval status.
4. **Phase 5 — Automated Testing & Remediation:**
   - Run all 58 existing regression/unit/E2E tests PLUS new automated test suites covering checkout flows (approved, declined, duplicate webhook, abandoned, country mismatch, consent capture), all **15 mandatory 11-country consumer-rights & refund scenarios** (Section 18C #1–#15), privacy/DSR/zero-upload checks, security (auth, RBAC, CSRF, SQLi, XSS, rate-limiting, forged webhook signature rejection), and accessibility/responsive Playwright tests.
5. **Phase 6 — Launch Acceptance & All 9 Final Deliverables:**
   - Deliver all 9 required artefacts (Updated Application, Technical Audit Report, 11-Country International Legal Compliance Report with official primary citations, Refund & Consumer-Rights Specification, Tax & India Export SOP, Versioned Legal Documentation Pack, QA & Security Report, 11-Country Launch Matrix, and Remaining Action Register) with separated technical, legal-research, legal-approval, tax, payment, and commercial-launch statuses.
