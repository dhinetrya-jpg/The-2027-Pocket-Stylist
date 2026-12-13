# PRIVACY AND SECURITY REVIEW

**Product:** 2027 Personal Colour & Capsule Wardrobe Glow-Up System (`Capsule Glow Studio · 2027 edition`)  
**Review Scope:** Section 15 (Personal data handling, photo privacy, local storage, third-party services, XSS/upload safety, secrets scan, dependency audit, and legal review flags across US, UK, Canada, Australia, Georgia, Italy, and Switzerland).

---

## 1. Data Collection, Processing & Persistence Inventory

| Data Category | Collected? | Where Processed | Stored Persistently? | Leaves User's Device? |
|---|---|---|---|---|
| **Selfie & Clothing Photographs** | User-selected file only | Local browser memory (`FileReader` + HTML5 `<canvas>` + same-origin `closet_worker.js`) | **Never.** Explicitly blocked from `localStorage` and JSON import by `FORBIDDEN_IMG_RE`. *(Optional 128px selfie thumbnail in Draping Studio export is off by default and written only to a user-downloaded local file when ticked once.)* | **No — never uploaded.** |
| **Colour Shortlists & Sampled HEX Codes** | Optional user action | Local browser JS (`studio_v2_tools.js`) | `localStorage['glowup.v2.results']` (max 20 records, `#RRGGBB` text strings only) | **No** (unless user manually exports JSON or copies a HEX prompt into an external AI chat). |
| **Personal Style Profile** | All fields optional (zero name/email/address/DOB fields) | Local browser JS (`shared_store.js`) | `localStorage['glowup.v3.profile']` (`< 4 KB`) | **No** (unless user manually copies the AI Profile block into an external AI tool). |
| **Closet Inventory, Capsule, Shopping & Occasion Plans** | Optional user entries | Local browser JS (`shared_store.js`) | `localStorage['glowup.v3.wardrobe' \| 'shopping' \| 'capsule' \| 'occasions' \| 'progress']` | **No.** |
| **Gift Voucher Names & Personal Note** | Optional input in `/gift-studio/` | Rendered locally onto HTML5 `<canvas>` / browser print sheet | **Not stored in `localStorage`** (ephemeral in form inputs only) | **No** (shared only when buyer sends the downloaded PNG/PDF to their recipient). |
| **Billing Email, Payment & Tax Info** | At purchase only | External Merchant of Record (**Gumroad**, once owner enables checkout URLs) | Managed by Gumroad under Gumroad's checkout privacy terms | Handled directly on Gumroad's external domain (never collected on studio pages). |

---

## 2. Technical Security Controls Verified

1. **Zero Third-Party Runtime Requests (Gate 4 & Playwright Network Audit):**
   - All variable fonts (`DM Sans`, `Playfair Display`) are self-hosted SIL OFL `.woff2` files under `/fonts/`.
   - Zero external scripts, Google Fonts, CDN assets, analytics trackers, or ad pixels exist on any page in `release/ship/web/`. Verified via static Gate 4 and live Playwright `page.on("request")` interception across every route (`ext_reqs == []`).
2. **XSS & Unsafe HTML Prevention:**
   - User-entered strings rendered into HTML templates across `/app/`, `/draping-studio/`, `/blueprint/`, `/planner/`, `/gift-studio/`, and `/proof/` pass through explicit HTML entity escaping (`&`, `<`, `>`, `"`).
   - Verified by automated unit test (`report HTML escapes user text` in `tests/js/shared_store.test.js` testing `<script>alert(1)</script>` -> `&lt;script&gt;alert(1)&lt;/script&gt;`).
   - Gift Studio URL input (`isValidHttpsUrl`) strictly enforces `https:` protocol, rejects credentials (`username`/`password`) and whitespace, and disables export/print on invalid URLs (preventing `javascript:` or `data:` URI injection).
3. **File Upload & Import Validation:**
   - Image inputs (`accept="image/*"`) are decoded solely via browser image decoders onto fixed-dimension `<canvas>` elements (`220x220`, `240x180`, or worker pixel sampling) and never echoed as raw HTML/SVG documents into the DOM.
   - Backup JSON import (`importAll` in `/app/` and `My Palette` import in `/draping-studio/`) enforces file-size caps (`<= 4 MB` UI / `<= 5 MB` store), strict `JSON.parse`, schema & enum whitelists, unknown-key rejection, atomic all-or-nothing writes, and `FORBIDDEN_IMG_RE` rejection.
4. **Zero Secrets, Private Data in URLs, or Console Leaks:**
   - Zero API keys, tokens, or payment secrets exist anywhere in frontend or build code.
   - Query-string handling uses only non-personal navigation parameters (`?tool=...`, `?tab=...`, `?season=...`, `?ref=...`, and UTM passthrough on Gumroad links); personal profile or photo data is never placed in URLs or logged to `console`.
5. **Service Worker Origin Isolation (`sw.js`):**
   - `if (url.origin !== self.location.origin) return;` guarantees the Service Worker never intercepts or caches cross-origin traffic.
6. **User Deletion & Data Control Mechanism:**
   - `/app/` provides a clear device-storage disclosure, **Export Full Backup (.json)**, and a **Two-Step Confirmed Safe Reset** that deletes all `glowup.v3.*` records (and optionally `glowup.v2.results`). Both `/privacy/` and `/help/` explain these controls in plain English.
7. **Frontend Dependency Surface:**
   - **Zero third-party npm runtime dependencies.** Client code is 100% auditable first-party vanilla JavaScript (`68.6 KB` total gzipped).

---

## 3. Matters Requiring Qualified Legal & Specialist Review Before Launch

> **IMPORTANT DISCLAIMER:** Implementing transparent privacy controls and a `/privacy/` notice does **not** constitute legal certification. Qualified legal and tax counsel must review the items below for the target jurisdictions (**United States, United Kingdom, Canada, Australia, Georgia, Italy, and Switzerland**) using `release/internal/legal_review_pack.md` and `release/internal/accountant_pack.md`.

1. **Trader Identity & Imprint Disclosures (`UK`, `EU/Italy`, `Switzerland`, `Georgia`):**
   - EU/Italian Consumer Code & e-Commerce Directive, UK Electronic Commerce Regulations, and Swiss UWG generally require a commercial seller's legal name, geographic business address, contact email, and (where applicable) VAT/company registration number on storefront/terms pages. Currently only `support_email` (`dhinetrya@gmail.com`) is configured in `links.config.json`.
2. **Digital Content Right-of-Withdrawal Waiver & 7-Day Refund Interaction (`UK` & `EU/Italy`):**
   - Under UK Consumer Contracts Regulations and EU Consumer Rights Directive (Italy Codice del Consumo), instant digital downloads require express prior consent and acknowledgement of losing the 14-day statutory withdrawal right at checkout (plus confirmation on the durable receipt), while still honouring the kit's voluntary **7-Day Fix-or-Refund Promise** and statutory conformity remedies. Verify that Gumroad's UK/EU checkout flow satisfies the unticked consent requirement or configure required provider disclosures.
3. **Language Requirements (`Canada/Quebec`, `Italy`, `Switzerland`, `Georgia`):**
   - Selling or marketing digital products to consumers in Quebec (Charter of the French Language / Bill 96), Italy (Italian Consumer Code), multi-lingual Switzerland, or Georgia may trigger local-language storefront, pre-contractual disclosure, or user-guide obligations (`i18n/it.json` exists in repo as `DRAFT — DO NOT PUBLISH UNTIL APPROVED`).
4. **Statutory Consumer Guarantees (`Australia`, `UK`, `Canada`, `US`):**
   - Australian Consumer Law (`ACL`) mandatory statutory guarantee wording is included in `policy.md` (`AUSTRALIA_NOTICE`); counsel should confirm final placement alongside Gumroad's Merchant-of-Record terms.
5. **Privacy Notices & Data Controller Identity (`GDPR` EU/Italy, `UK GDPR`, `Swiss FADP`, `PIPEDA`/Quebec Law 25, `CCPA/CPRA`, `Australian Privacy Act`, `Georgian Law on Personal Data Protection`):**
   - Even though the web app itself runs 100% locally without analytics cookies, Gumroad (checkout), Google Drive / Google Sheets / Notion (optional hosted asset links), and email support process buyer contact/order data. Counsel must verify the named Data Controller, lawful bases, retention periods, and data-subject rights contact in `/privacy/`.
6. **Digital Tax / VAT / GST Remittance:**
   - Confirm Gumroad's Merchant-of-Record VAT/GST/Sales-Tax collection coverage across all seven target countries (specifically verifying Georgia and Switzerland treatment with an accountant per `release/internal/accountant_pack.md`).
