# The 2027 Pocket Stylist — Capsule Glow Studio (`v3.1.0`)
**2027 Personal Colour & Capsule Wardrobe Glow-Up System**  
*Self-Guided 16-Season Digital Draping, Personal Colour Blueprint, Capsule & Occasion Planner, On-Device Garment Matcher, and 11-Country Direct E-Commerce Compliance Platform*

---

## 1. Product Overview

**Capsule Glow Studio (`2027 edition`)** is a privacy-first, offline-capable progressive web application (PWA) and downloadable digital styling kit built for a **one-time purchase (`US$19`, non-recurring, zero subscription)** and engineered for **direct international B2C digital sales from India** across **11 target countries** (**Gumroad excluded**):

> **Target Markets (11):** United States (`US`), United Kingdom (`UK`), Germany (`DE`), Italy (`IT`), Switzerland (`CH`), France (`FR`), Norway (`NO`), Canada (`CA`), Australia (`AU`), Georgia (`GE`), and India (`IN`).

### Core Product Scope & Privacy Guarantees
- **100% On-Device Photo Processing:** Customer selfies and garment photographs are processed exclusively in browser memory (`HTML5 Canvas` + `Web Worker`). Zero photographs are ever uploaded, transmitted off-origin, or written to `localStorage`.
- **Honest Self-Service Positioning:** Guided personal colour exploration and wardrobe decision-support system — explicitly **not** a guaranteed professional human colour analysis, seasonal diagnosis, or integrated cloud AI stylist.
- **Zero Frontend Framework Bloat:** Pure HTML5, CSS3 editorial design tokens (`--bg:#FAF7F2`, `--ink:#1E1E1E`, `--espresso:#4A423B`, `--gold:#C8A97E`, `--sand:#EAE2D6`), self-hosted SIL OFL variable `.woff2` fonts (`DM Sans`, `Playfair Display`), and `68.6 KB` gzipped client JavaScript (`<= 250 KB` budget).

---

## 2. Complete Feature Architecture

### Part A — Eight Integrated Customer Styling Modules (`release/ship/web/`)

| Module | Route | Capabilities |
|---|---|---|
| **Module 1 — Personal Colour Discovery Studio** | `/draping-studio/` | Guided daylight photo prep, grey-card Colour-Cast Fix, 4-Dimension Guide (Undertone, Value/Depth, Chroma, Contrast), 16-Season interactive draping (`640` harmonised swatches), 10 Tie-Breakers, Settle-It 3-pair voter, **Multi-Lighting Consistency Check ("Trust Score" `0–100`)**, **9:16 On-Device Drape Reveal Video Exporter** (`MediaRecorder` MP4/WebM + automatic 5-PNG fallback), **Shareable Colour Passport (`1080x1350` & `1080x1920`)**, confidence indicator, and non-forced uncertain-result guidance. |
| **Module 2 — Personal Colour & Beauty Blueprint** | `/blueprint/` | Connected to saved season direction: 12 signature shades, 8 core neutrals (`C* <= 20`), 8 accents, 4 caution shades, jewellery/metal/gemstone guidance, makeup & hair families, **12 outfit combinations per season (`192` total)**, One-Page / Detailed views, A4 print layout, and `1080x1620` Digital Swatch Card PNG export. |
| **Module 3 — Garment Colour Match & Buy-or-Skip** | `/draping-studio/?tool=match` | On-device `7x7` garment pixel sampler across 8 clothing categories, lighting/pattern quality warnings, CIEDE2000 palette compatibility, **7-factor Buy-or-Skip Assistant** (`Good potential purchase` / `Consider before purchasing` / `Probably unnecessary right now` + customer override), and saved shopping shortlist + side-by-side comparison. |
| **Module 4 — AI Personal Stylist & Prompt Vault** | `/planner/?tab=prompts` | **12 structured prompts** across **9 styling categories** (each with 10 fields: Title, Purpose, Instructions, Inputs, Example Input/Output, Copy button, Usage, Limitations, Privacy reminder) + editable **External AI Personal Style Profile Copier** (explicitly independent of external AI subscriptions). |
| **Module 5 — Capsule Wardrobe Builder** | `/planner/?tab=capsule` | Interactive capsule generator adapting to lifestyle, work setting, climate, target size, budget, saved colour palette, and owned closet items — with editable item rows, owned/priority toggles, and Markdown/print plan export. |
| **Module 6 — Closet Audit, Cost-Per-Wear & Impulse Shield** | `/planner/?tab=closet` & `?tab=impulse` + `/draping-studio/?tool=closet` | Batch closet photo clustering (`Web Worker`), full multi-currency inventory (`CPW = price / wears` with zero/blank wear safety), Keep/Restyle/Repair/Donate/Sell tags, confirmed duplicate detection, category gap & spend summary, **6-worksheet Excel `.xlsx` & Google Sheets `.gs` trackers**, and **7-question Impulse Shield** with 24h / 48h reflection timers. |
| **Module 7 — Personal Style & Occasion Planner** | `/planner/?tab=occasions` | Multi-option outfit generator across **13 occasions** (Everyday, Casual, Work, Meetings, Parties, Dinners, Christmas, New Year, Weddings, Celebrations, Travel, Holidays, Seasonal Transitions) with culturally flexible options, palette harmonies, metals/makeup notes, owned-item matching, and optional gaps. |
| **Module 8 — Central Dashboard, Unified Report, PWA & Gift Studio** | `/app/` & `/gift-studio/` | Guided Onboarding (incl. optional Consistency Check step), module completion tracker, Continue-Where-I-Left-Off, **Editable Personal Style Profile (`glowup.v3.profile`)**, **Consistency Trust Score Snapshot & Colour Passport Generator**, **Unified Dynamic Personal Report** (renders completed sections only), JSON Backup Export/Import, Two-Step Safe Reset, Offline Service Worker (`sw.js`), and **Gift Voucher Studio** (3 themes, `4:5` PNG + `5x7"` print PDF). |

### Part B — Included Downloadable Digital Bundle (`release/ship/customer_bundle/`)
- **Start Here Portals:** `START_HERE_2027_Glow_Up_Kit.pdf` (A4), `START_HERE_Mobile_9x16.pdf` (Mobile `9:16`), and `00_START_HERE_Master_Portal.html` (`7/7` verified kit links).
- **32 Phone Swatch Cards (`1080x1920` PNG):** 16 Quick Cards (`22` shades) + 16 Full Cards (`40` shades, `>= 24px` labels, WCAG AA contrast `>= 4.58:1`).
- **23 Vector PDFs:** 16 Two-Page A4 Seasonal Style Lookbooks, `01_5Min_Color_Diagnostic_Guide.pdf` (7p), `02_AI_Personal_Stylist_Prompt_Vault.pdf` (6p), `05_Gift_Messages_And_Guide.pdf`, `06_Printable_Calibration_Card.pdf`, Start Here A4 & Mobile PDFs, plus 3-page Shade Family Directory order bump.
- **6-Tab Wardrobe Spreadsheet:** `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` (OpenXML formulas, dropdowns, frozen headers, protected 640-row `PALETTE REFERENCE` sheet) + Google Apps Script generator (`build_2027_wardrobe_tracker.gs`).
- **Complete Offline Backup:** `OPTIONAL_OFFLINE_BACKUP.zip`.

---

### Part C — International Legal Compliance, Direct Checkout, Refund & Tax Engine (`/src/` + 6 Web Portals)

| Subsystem | Code & Routes | Key Statutory & Security Safeguards |
|---|---|---|
| **11-Country Legal Configuration Engine** | `src/compliance/*`, `/legal/` | Dedicated country rules for `US, UK, DE, IT, CH, FR, NO, CA, AU, GE, IN`, **10 Global Legal Documents + 9 Jurisdiction Supplements** (SHA-256 versioned), connecting-factor mismatch resolver (`billing != residence` applies most protective consumer rights), and 7-state Country Launch Gates (`purchasable_live = False` until approved). |
| **Country-Aware Direct Checkout** | `src/compliance/checkout_disclosure.py`, `/checkout/` | Displays all 16 pre-contract disclosures, billing & habitual residence selectors, state/province/region picker (`US, CA, CH, IN`), 6 disclosure languages (`EN, DE, FR, IT, NO, KA`, incl. German `Zahlungspflichtig bestellen`), and **unbundled never-pre-ticked affirmative consent checkboxes** bound per order via SHA-256. |
| **Direct Payment Abstraction & Verified Delivery** | `src/payments/gateway_abstraction.py`, `/order/` | **Gumroad strictly excluded.** Pluggable `PaymentGatewayAdapter` (`razorpay_direct`, `stripe_direct`, `cashfree_pacb`, `payu_india`, `sandbox_simulator`); PCI-DSS `SAQ-A` (zero PAN/CVV touched); HMAC-SHA256 + `300s` replay-checked webhooks; idempotent event deduplication; product unlocks strictly via server-verified hashed `dlv_...` token. |
| **11-Category, 8-Step Refund & Online Withdrawal System** | `src/refunds/*`, `/refunds/` | Mandatory statutory rights always override voluntary policy. Implements **Directive (EU) 2023/2673 Art. 11a two-step online withdrawal function** (`"Withdraw from contract here"` -> `"Confirm withdrawal"` with durable acknowledgement), UK/EU/NO/GE dual-consent waiver validation, Australian Consumer Law major-failure refund election (never blocked by prior download), additive **7-Day Fix-or-Refund Promise**, and 11-KPI Refund Analytics. |
| **International Indirect Tax & India Export/LUT Engine** | `src/tax/*` | Never invents GSTIN/VAT IDs or charges unverified rates. Evaluates all **5 cumulative IGST Act s. 2(6) export-of-services conditions**, `s. 16(3)` `Form GST RFD-11` LUT status, FEMA/RBI PA-CB `e-FIRA` tracking, zero-threshold VAT blockers (`UK, DE, FR, IT, GE`), and rolling threshold monitors (`US, CH, NO, CA, AU, IN`). |
| **Customer Support, Grievance Officer & Privacy DSRs** | `src/support/`, `src/privacy/`, `/support/` | 10 support categories with country statutory SLAs (incl. **India E-Commerce Rules 2020 Grievance Officer 48h acknowledgement / 1-month resolution** and **Georgia PDPL 10-working-day DSR SLA**), separate EU GDPR Art. 27 vs Swiss revFADP Art. 14 assessments, automated DSR `access / correction / deletion`, and immediate 1-click marketing unsubscribe. |
| **13-Section Admin & Launch-Gate Dashboard** | `src/server/*`, `/admin/` | SQLite WAL database (`13` tables), constant-time token login (`HttpOnly; SameSite=Strict` cookie), `X-CSRF-Token` enforcement, RBAC (`compliance_admin` vs `support_agent`), per-IP rate limiting, CSP headers, and **SHA-256 hash-chained tamper-evident `security_audit_log`**. |

---

## 3. Repository Structure

```text
├── build_all.py                      # Single-command deterministic build, static gates & 6-suite test runner
├── build_final_portal.py             # Master Start Here HTML & A4/Mobile PDF builder + links.config validator
├── package_release.py                # Assembles release/ship/ + SHA-256 manifest.json + 12 static quality gates
├── apply_360_hardening.py            # Swatch card PNG renderer + Headless Chromium vector PDF hardening
├── links.config.json                 # Canonical URLs, brand metadata, direct_gateway hosts & route markers
├── policy.md                         # Canonical commercial policy tokens (one-time payment, 7-day fix-or-refund, etc.)
├── master_16_seasons.json            # 16 seasonal palettes × 40 shades = 640 validated colour references
├── config/
│   ├── features.json                 # Feature flags (human_review, drape_duel, palette_twins kept false)
│   └── thresholds.json               # CIEDE2000 & colour-cast thresholds
├── data/
│   ├── season_guides.json            # 16-season beauty, hair, metals, gemstones & styling guides
│   ├── blueprint_16_seasons.json     # 192 structured outfit colour combinations (12 per season)
│   └── passport_archetypes.json      # 16 seasonal archetype titles & subtitles for Colour Passport
├── prompts/prompts_v2.json           # 12 AI stylist prompts enriched across 10 fields & 9 categories
├── src/                              # Backend compliance, payment, refund, tax, privacy, support & HTTP/SQLite server
│   ├── compliance/                   # 11-country registry, consumer/withdrawal/privacy rules, 10+9 legal docs, gates, audit
│   ├── payments/                     # Gumroad-excluded direct gateway abstraction & HMAC-SHA256 webhook verifier
│   ├── refunds/                      # 11-category, 8-step statutory + voluntary refund decision engine & analytics
│   ├── tax/                          # 11-country indirect tax registry, calculator & India IGST s. 2(6) / LUT engine
│   ├── privacy/                      # 6-category data inventory, EU Art. 27 vs Swiss Art. 14 assessments & DSR processor
│   ├── support/                      # 10-category ticket register & country statutory SLA tracker
│   └── server/                       # SQLite WAL schema/migrations, RBAC/CSRF/CSP security & HTTP API server
├── tools/                            # Deterministic static asset, studio, PWA, spreadsheet & compliance HTML builders
├── tests/                            # 7 automated test suites (Python unittest + Playwright Chromium + Node.js)
├── dist/deploy_web/                  # Generated web studios, compliance portals, self-hosted WOFF2 fonts & Vanilla JS
└── release/ship/                     # Clean production-ready ship output (`web/` + `customer_bundle/`)
```

---

## 4. Quick Start — Build, Run & Test

### Prerequisites
- **Python `3.11+`** (verified on Python `3.12`) with `Pillow`, `pypdf`, and `playwright` (`playwright install chromium`)
- **Node.js `18+`** (verified on Node `v24`, used strictly for `node:test` unit testing of `shared_store.js` — zero `npm install` needed)

### 1. Run Full Deterministic Build, 12 Quality Gates & All 6 Test Suites
```powershell
python build_all.py
```
For a fast code/HTML/compliance verification pass without re-rendering all 32 PNGs and 23 vector PDFs:
```powershell
python build_all.py --verify-only
```

### 2. Run Individual Test Suites
```powershell
# 11-Country Compliance, Checkout, Webhooks, 15 Consumer-Rights Scenarios, Security & Playwright UI
python -m unittest discover -s tests -p test_international_compliance.py -v

# Full 14-Step Customer Styling Journey E2E, Blueprint (192 combos), Prompts & 6-Tab XLSX
python -m unittest discover -s tests -p test_v3_upgrade_e2e.py -v

# Master Release Gates, CIEDE2000 Sharma Parity, Settle-It, Closet Audit & Mobile 360px/390px UX
python -m unittest discover -s tests -p test_release_suite.py -v

# Viral USP Pack v1 (Trust Score, 9:16 Drape Reveal Video + Fallback, Colour Passport, Flags-Off)
python -m unittest discover -s tests -p test_viral_tools.py -v
python -m unittest discover -s tests -p test_viral_usps.py -v

# Shared Profile & Wardrobe Data Service + Viral Pure Logic (Node.js Unit Tests)
node --test tests/js/shared_store.test.js tests/js/viral_tools.test.js
```

### 3. Start the Local Application & Compliance API Server
```powershell
$env:GLOWUP_ADMIN_TOKEN = "replace-with-strong-random-admin-secret"
$env:GLOWUP_SUPPORT_TOKEN = "replace-with-strong-random-support-secret"
$env:GLOWUP_WEBHOOK_SECRET = "replace-with-gateway-hmac-webhook-secret"
python -m src.server.app
```
Then open `http://127.0.0.1:8080/app/` (Central Styling Hub), `http://127.0.0.1:8080/draping-studio/`, `http://127.0.0.1:8080/checkout/`, `http://127.0.0.1:8080/refunds/`, `http://127.0.0.1:8080/legal/`, or `http://127.0.0.1:8080/admin/`.

---

## 5. Verification & Launch Readiness Status

> **Important Separation Rule:** Technical completion does **not** equal legal, tax, or commercial launch approval.

| Dimension | Current Status |
|---|---|
| **Technically Ready** | **YES** — `12/12` static packager gates + `33/33` Python `unittest` methods + `31/31` Node unit tests pass (`0` failures; see [docs/V3_EVIDENCE.md](docs/V3_EVIDENCE.md)). |
| **Legally Researched** | **YES** — Primary legislation, regulator guidance, and commencement rules mapped across all 11 countries ([DELIVERABLE_3_INTERNATIONAL_LEGAL_COMPLIANCE_REPORT.md](DELIVERABLE_3_INTERNATIONAL_LEGAL_COMPLIANCE_REPORT.md)). |
| **Professional Legal & Translation Approval** | **PENDING** — All 10 Global Docs, 9 Country Supplements, and `DE/FR/IT/NO/KA` disclosures await qualified local counsel sign-off (`ACT-11`, `ACT-12`, `ACT-13`). |
| **Tax Approval** | **PENDING** — Requires Indian CA filing of `GSTIN` + annual `Form GST RFD-11` LUT (`ACT-03`, `ACT-04`) and zero-threshold VAT registrations before opening `UK` (HMRC), `DE/FR/IT` (EU Non-Union OSS), or `GE` (`nr.rs.ge`) (`ACT-07..09`). |
| **Payment Gateway Approval** | **PENDING** — Direct gateway adapter ready; requires live RBI PA-CB merchant KYC and AD Category-I bank export purpose-code / `e-FIRA` setup (`ACT-05`). |
| **Commercial Country Activation** | **SAFELY GATED** — All 11 countries default to `awaiting_professional_review` (`purchasable_live = False`) until unlocked by `compliance_admin` after completing [DELIVERABLE_9_REMAINING_ACTION_REGISTER.md](DELIVERABLE_9_REMAINING_ACTION_REGISTER.md). |

---

## 6. Key Documentation Index

### International Legal Compliance & Commercial Launch Pack
- [PHASE_1_COMPLIANCE_BASELINE_AUDIT.md](PHASE_1_COMPLIANCE_BASELINE_AUDIT.md) — Baseline preservation & gap audit
- [docs/COMPLIANCE_SYSTEM_ARCHITECTURE.md](docs/COMPLIANCE_SYSTEM_ARCHITECTURE.md) — Backend, DB, checkout, tax & refund architecture
- [DELIVERABLE_2_TECHNICAL_AUDIT_REPORT.md](DELIVERABLE_2_TECHNICAL_AUDIT_REPORT.md) — Complete technical implementation & API report
- [DELIVERABLE_3_INTERNATIONAL_LEGAL_COMPLIANCE_REPORT.md](DELIVERABLE_3_INTERNATIONAL_LEGAL_COMPLIANCE_REPORT.md) — Country-by-country legal & statutory analysis (`11` countries)
- [DELIVERABLE_4_REFUND_AND_CONSUMER_RIGHTS_SPEC.md](DELIVERABLE_4_REFUND_AND_CONSUMER_RIGHTS_SPEC.md) — 11-category, 8-step refund engine & EU Art. 11a withdrawal spec
- [DELIVERABLE_5_TAX_AND_INDIA_EXPORT_SOP.md](DELIVERABLE_5_TAX_AND_INDIA_EXPORT_SOP.md) — India IGST s. 2(6), LUT Form RFD-11, FEMA/e-FIRA & 11-country VAT/GST SOP
- [DELIVERABLE_6_LEGAL_DOCUMENTATION_PACK.md](DELIVERABLE_6_LEGAL_DOCUMENTATION_PACK.md) — 10 Global Legal Documents + 9 Country Supplements index
- [DELIVERABLE_7_QA_AND_SECURITY_REPORT.md](DELIVERABLE_7_QA_AND_SECURITY_REPORT.md) — Automated test results, security audit & breach response SOP
- [DELIVERABLE_8_COUNTRY_LAUNCH_MATRIX.md](DELIVERABLE_8_COUNTRY_LAUNCH_MATRIX.md) — 11-country launch matrix & phased Wave-1/Wave-2 rollout strategy
- [DELIVERABLE_9_REMAINING_ACTION_REGISTER.md](DELIVERABLE_9_REMAINING_ACTION_REGISTER.md) — Non-code business, CA, counsel, bank & VAT action register (`ACT-01..15`)

### Product Engineering & Customer Upgrade Docs
- [PROJECT_BASELINE_AUDIT.md](PROJECT_BASELINE_AUDIT.md) · [EXISTING_FEATURES_REGISTER.md](EXISTING_FEATURES_REGISTER.md) · [NEW_FEATURES_REGISTER.md](NEW_FEATURES_REGISTER.md) · [IMPLEMENTATION_CHANGELOG.md](IMPLEMENTATION_CHANGELOG.md)
- [DATA_ARCHITECTURE.md](DATA_ARCHITECTURE.md) · [PERSONAL_STYLE_PROFILE_SCHEMA.md](PERSONAL_STYLE_PROFILE_SCHEMA.md) · [PRIVACY_AND_SECURITY_REVIEW.md](PRIVACY_AND_SECURITY_REVIEW.md)
- [TEST_PLAN.md](TEST_PLAN.md) · [TEST_RESULTS.md](TEST_RESULTS.md) · [REGRESSION_TEST_REPORT.md](REGRESSION_TEST_REPORT.md) · [KNOWN_ISSUES.md](KNOWN_ISSUES.md)
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) · [LAUNCH_READINESS_CHECKLIST.md](LAUNCH_READINESS_CHECKLIST.md) · [OWNER_CONFIGURATION_REQUIRED.md](OWNER_CONFIGURATION_REQUIRED.md) · [CUSTOMER_USER_GUIDE.md](CUSTOMER_USER_GUIDE.md)

---

## 7. Rollback Checkpoints

- `git checkout pre-intl-compliance-baseline` (`1307e31`) — Completed 8-module product upgrade prior to international compliance & direct checkout layer
- `git checkout baseline-wave1-untouched` (`2361ee6`) — Original untouched Wave-1 baseline snapshot
