# PHASE 2 — INTERNATIONAL COMPLIANCE, CHECKOUT, REFUND, TAX & DATABASE ARCHITECTURE
**Application:** 2027 Glow-Up Kit – Capsule Glow Studio  
**Seller Jurisdiction:** India  
**Target Markets (11):** `US`, `UK`, `DE`, `IT`, `CH`, `FR`, `NO`, `CA`, `AU`, `GE`, `IN`  
**Commercial Model:** Direct sales via configurable payment-gateway abstraction (**Gumroad excluded**).

---

## 1. Architectural Principles & Non-Disruptive Integration

1. **100% Preservation of Existing Static/Offline Product:**
   - All existing static studios (`/`, `/app/`, `/draping-studio/`, `/blueprint/`, `/planner/`, `/gift-studio/`, `/free-taster/`, `/whats-new/`) and all downloadable assets (`32` PNG cards, `23` PDFs, `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx`, `.gs`, `OPTIONAL_OFFLINE_BACKUP.zip`), client-side colour science, local canvas image processing, `glowup.v2.results`, and `glowup.v3.*` `localStorage` schemas remain **100% intact**.
   - `python build_all.py` continues to generate `dist/` and `release/ship/` deterministically.
2. **First-Party Python 3.12 Modular Backend (`/src/`) + SQLite WAL Transactional Store:**
   - Zero bloated third-party web frameworks introduced: implemented in pure Python 3.12 (`wsgiref` / `http.server.ThreadingHTTPServer`, `sqlite3`, `hmac`, `hashlib`, `secrets`, `json`, `urllib`) so it runs out of the box in the existing repository environment and can be deployed behind any WSGI/reverse-proxy host (or mirrored onto Cloudflare Workers + D1 via the identical JSON contracts).
   - When `python -m src.server.app` runs, it serves **both** the static `release/ship/web/` tree **and** all dynamic `/api/v1/*` endpoints (`orders`, `checkout`, `webhooks`, `delivery`, `refunds`, `withdrawal`, `support`, `privacy`, `legal`, `admin`).
   - On static-only previews (where `/api/v1/*` is offline), `/checkout/`, `/refunds/`, `/support/`, and `/admin/` use embedded compiled `compliance_bundle.js` country registries so legal disclosures, statutory rights notices, and country launch-gate blocks render truthfully and fail-safe (never faking payment completion without server confirmation!).

---

## 2. Package Layout (`/src/`)

```text
src/
├── __init__.py
├── compliance/
│   ├── __init__.py
│   ├── country_registry.py       # 11 countries + US states (CA,NY,TX,FL,WA,CO,VA,CT) + CA provinces (ON,QC,BC,AB) + CH regions
│   ├── consumer_rights.py        # Statutory conformity, guarantees, cooling-off & mandatory overrides
│   ├── withdrawal_rules.py       # 14-day distance rules, immediate-supply exception conditions, EU Art. 11a button
│   ├── refund_rules.py           # Country statutory vs 7-Day Fix-or-Refund vs voluntary change-of-mind matrix
│   ├── digital_content_rules.py  # Functionality, compatibility, interoperability, updates & defect remedies
│   ├── privacy_rules.py          # GDPR/UK-GDPR/revFADP/PIPEDA-Law25/CCPA-state/ACL-OAIC/PDPL-GE/DPDP-IN rules
│   ├── tax_configuration.py      # Bridges country legal profile to src/tax registry
│   ├── checkout_disclosure.py    # Pre-contract checklist & unbundled consent definitions per country/subdivision
│   ├── legal_documents.py        # 10 Global docs + 9 Country supplements + EN/DE/FR/IT/NO/KA localisations
│   ├── compliance_versioning.py  # Semantic version hashes, effective dates, approval statuses & immutable snapshots
│   ├── compliance_audit.py       # Append-only compliance & legal-decision audit logger
│   └── country_launch_gates.py   # Per-country state machine (Not assessed -> ... -> Approved for launch)
├── tax/
│   ├── __init__.py
│   ├── tax_registry.py           # Verified thresholds, rates, schemes (UK VAT, EU Non-Union OSS, VOEC, CH, AU, CA/QST, GE, US states, IN GST)
│   ├── india_export_lut.py       # IGST Sec 2(6) 5-condition Export-of-Services checker, Sec 16(3) LUT RFD-11, FEMA/RBI e-FIRA ledger
│   ├── threshold_monitor.py      # Rolling 12-month & calendar-year turnover/transaction tracker + admin alerts
│   └── tax_calculator.py         # Safe calculation: charges tax ONLY when registration is verified/active; never invents VAT/GST IDs
├── payments/
│   ├── __init__.py
│   ├── gateway_base.py           # Abstract PaymentGatewayAdapter (create_intent, verify_webhook, initiate_refund, reconcile)
│   ├── adapters.py               # Configurable StripeDirectAdapter, RazorpayDirectAdapter, SandboxTestAdapter (zero Gumroad)
│   └── webhook_service.py        # HMAC-SHA256 verification, replay window guard & idempotent event deduplication
├── refunds/
│   ├── __init__.py
│   ├── models.py                 # 11 Refund Categories & structured decision record
│   ├── statutory_rights.py       # Statutory withdrawal & conformity rules (never overridden by seller policy)
│   ├── voluntary_refunds.py      # 7-Day Fix-or-Refund Promise & change-of-mind evaluation
│   ├── refund_engine.py          # 8-Step deterministic Refund Decision Sequence (Section 7B)
│   └── refund_analytics.py       # Approval rate, country rate, defect/download failure rate, resolution SLA, chargebacks
├── privacy/
│   ├── __init__.py
│   ├── data_inventory.py         # Complete personal-data processing register + processor register + retention policies
│   ├── representative_check.py   # Separate EU GDPR Art. 27 & Swiss FADP Art. 14 applicability evaluators
│   └── dsr_service.py            # Access, correction, deletion & marketing-unsubscribe workflow
├── support/
│   ├── __init__.py
│   └── support_service.py        # 10 ticket categories, country statutory deadlines (e.g., IN 48h ack / 30d resolve), escalation
└── server/
    ├── __init__.py
    ├── db.py                     # SQLite WAL schema & idempotent numbered migrations (001_initial_compliance.sql)
    ├── security.py               # Admin PBKDF2/token auth, RBAC, CSRF tokens, sliding-window rate limiter, security headers
    └── app.py                    # WSGI & HTTP server + REST JSON API (/api/v1/*)
```

---

## 3. Country Configuration & Connecting-Factor Resolution Schema

Never relies solely on IP geolocation:
1. **Inputs Collected at Checkout:**
   - `billing_country` (ISO-3166-1 alpha-2, mandatory)
   - `billing_subdivision` (mandatory for `US` state, `CA` province, `CH` language region)
   - `habitual_residence_country` (customer-confirmed; defaults to `billing_country` with explicit switch)
   - `payment_instrument_country` (optional connecting factor returned by payment gateway)
   - `preferred_language` (`en`, `de`, `fr`, `it`, `no`, `ka`)
2. **Conflict / Mismatch Rule (Protective Principle):**
   - If `billing_country != habitual_residence_country`:
     - **Consumer & Privacy Protection:** Applies the **more protective** statutory consumer-rights regime (e.g., if either country grants a 14-day statutory withdrawal right or mandatory language disclosure, those protections are surfaced and preserved) and flags `connecting_factor_mismatch = true` for audit/tax review.
     - **Indirect Tax Place-of-Supply Evidence:** Records two non-contradictory pieces of evidence (`billing_country`, `habitual_residence_country`, `payment_instrument_country` / self-declaration) and blocks automatic zero-rated export classification if any connecting factor is `IN` (`India`) until verified under IGST Section 2(6).

---

## 4. Eight-Step Refund Decision Engine Architecture (Section 7B)

Every refund/withdrawal submission runs through a deterministic, auditable 8-step pipeline:
- **Categories (11):** `statutory_withdrawal`, `statutory_refund`, `digital_content_non_conformity`, `digital_service_failure`, `defective_download`, `broken_access`, `duplicate_payment`, `billing_error`, `fraudulent_transaction`, `seven_day_fix_or_refund`, `voluntary_change_of_mind`.
- **8-Step Sequence:**
  1. **Identify Country & Applicable Law:** Load immutable legal profile from `orders.country_code` + `habitual_residence_country` + `subdivision`.
  2. **Identify Transaction Type:** One-time personal kit (`USD 19`), gift copy (`USD 19`), or order bump (`USD 9`), plus payment/delivery timestamps.
  3. **Identify Statutory Withdrawal or Conformity Right:**
     - Statutory 14-day distance withdrawal countries: `UK` (CCR 2013 Reg. 30/37), `DE` (BGB §§ 355, 356(5), 356a), `FR` (Code conso. Art. L221-18, L221-28 13°), `IT` (Codice del Consumo Art. 52, 59(1)(o)), `NO` (*Angrerettloven* §§ 20, 22(c)), `GE` (Consumer Rights Law 2022 Art. 14).
     - Statutory digital-content conformity / consumer guarantee rights (apply **even after** download and **even after** valid withdrawal waiver!): `UK` (CRA 2015 ss. 34–45), `DE/FR/IT` (Directive (EU) 2019/770), `NO` (*Digitalytelsesloven*), `AU` (ACL Consumer Guarantees ss. 54–59 / major vs minor failure), `CA` (Provincial CPA distance-contract disclosure cancellation & implied warranties), `CH` (CO defect rules), `GE` (conformity articles), `IN` (CPA 2019 deficiency/defect), `US` (FTC Act Sec. 5 / state UDAP & express warranty).
  4. **Check Valid Waiver / Exception Conditions (Strictly for `statutory_withdrawal` only):**
     - A 14-day withdrawal right for non-tangible digital content is waived **ONLY IF ALL FOUR** conditions hold simultaneously in the database:
       a) Customer gave **separate, affirmative, unticked prior express consent** to immediate supply before expiry of the withdrawal period (`consent_immediate_delivery == 1`);
       b) Customer gave **explicit acknowledgement** of losing the withdrawal right (`consent_withdrawal_loss_ack == 1`);
       c) Seller issued **durable contract confirmation** including confirmation of that consent & acknowledgement (`durable_confirmation_sent == 1`); AND
       d) Digital performance/supply **actually began** (`delivery_accessed_at IS NOT NULL`).
     - **CRITICAL SAFEGUARD:** If *any* of (a)–(d) is missing (e.g., Scenario #2 withdrawal before supply, or Scenario #4 EU customer accessed content without valid consent/confirmation recorded), **statutory withdrawal remains 100% VALID and MUST BE APPROVED!**
  5. **Check Product Conformity, Technical Delivery & Billing Integrity:**
     - `duplicate_payment`, `billing_error`, `fraudulent_transaction` -> Mandatory full refund/reversal upon payment-ledger check.
     - `digital_content_non_conformity`, `digital_service_failure`, `defective_download`, `broken_access` -> Statutory conformity remedy (immediate technical repair/replacement download link OR statutory price reduction / full refund where major failure exists, e.g., AU ACL major failure, or repair not completed within reasonable time / customer elects statutory right). Never rejected merely because files were downloaded!
  6. **Check 7-Day Fix-or-Refund Commercial Promise:**
     - Within 7 calendar days of purchase, if a link fails or a file does not work as described, customer is entitled to prompt fix or full refund as an **additional** commercial promise that never shortens statutory periods.
  7. **Determine Legally Permissible Outcome:**
     - `voluntary_change_of_mind` (where no defect exists and either no statutory cooling-off applies — e.g., `CH`, `US`, `AU`, `IN` — or statutory cooling-off was validly waived under Step 4 or expired >14 days): Eligible for polite rejection under published policy (with optional admin goodwill override).
  8. **Record Decision, Audit Trail & Customer Notification:**
     - Persist decision, statutory rule citation, approved amount, gateway refund invocation status, and durable customer notification payload.

---

## 5. SQLite Database Migration Plan (`src/server/migrations/001_initial.sql`)

All tables use `STRICT`/typed columns, foreign keys, ISO-8601 UTC timestamps, and 100% parameterised queries:
1. `seller_profile_config` — Indian legal entity name, registered address, CIN/LLPIN/UDYAM status, GSTIN (`UNREGISTERED` / `PENDING` / verified ID — never invented), LUT ARN & validity year, Grievance Officer name/designation/email/phone, authorised bank AD Category-I / FIRC workflow status.
2. `country_compliance_gates` — 11 rows (`US..IN`) storing separated statuses: `research_status`, `tax_status`, `privacy_status`, `consumer_law_status`, `checkout_status`, `refund_status`, `accessibility_status`, `language_status`, `legal_approval_status`, `payment_approval_status`, `launch_decision` (default: `awaiting_professional_review`, blocking live real-money capture until an authorised admin sets `approved_for_launch` after prerequisites pass).
3. `legal_document_versions` — Versioned registry (`doc_id`, `version`, `country_scope`, `language`, `effective_date`, `approval_status`, `last_review_date`, `sha256_hash`, `change_summary`).
4. `orders` — `order_id`, `sku` (`kit_2027` | `gift_2027` | `bump_directory`), `customer_email`, `billing_country`, `billing_subdivision`, `habitual_residence_country`, `connecting_factor_mismatch`, `preferred_language`, `currency`, `net_amount_cents`, `tax_amount_cents`, `gross_amount_cents`, `tax_rule_id`, `india_export_classification`, `payment_provider`, `payment_status`, `gateway_order_ref`, `durable_confirmation_sent`, `delivery_token_hash`, `delivery_accessed_at`, `created_at`, `updated_at`.
5. `order_consents` — Immutable consent evidence per order (`terms_version`, `privacy_version`, `disclosure_version`, `consent_wording_hash`, `terms_accepted`, `immediate_delivery_consent`, `withdrawal_loss_acknowledged`, `marketing_opt_in`, `cookie_optional_opt_in`, `user_agent_summary`, `recorded_at`).
6. `payment_events` & `webhook_dedup` — `event_id` UNIQUE idempotency lock, `order_id`, `provider`, `event_type`, `signature_verified`, `amount_cents`, `currency`, `firc_efira_ref`, `created_at`.
7. `refund_requests` — All 17 Section 7C admin fields (`refund_id`, `order_id`, `customer_email`, `country_code`, `refund_category`, `reason_detail`, `applicable_legal_rule`, `requested_amount_cents`, `approved_amount_cents`, `decision`, `decision_reason`, `gateway_refund_ref`, `requested_at`, `resolved_at`).
8. `support_tickets` — 10 categories, `country_code`, `ack_due_at`, `resolution_due_at`, `acknowledged_at`, `resolved_at`, `status`, `escalation_level`, `messages_json`.
9. `privacy_dsr_requests` & `marketing_suppressions` — Access, correction, deletion, and CAN-SPAM / CASL / PECR / GDPR one-click unsubscribe ledger.
10. `security_audit_log` — Append-only tamper-evident SHA-256 hash-chained log of admin logins, launch-gate edits, tax rule edits, webhook failures, and refund approvals.

---

## 6. Rollback Plan
- **Full Application Rollback:** `git checkout pre-intl-compliance-baseline` restores the exact 8-module static product prior to any compliance/direct-checkout code.
- **Database Rollback:** SQLite database file lives in configurable runtime data path (`var/compliance.sqlite3`, excluded from `release/ship/web/` public static root); schema migrations are versioned in `schema_migrations`.
- **Country Kill-Switch:** Any individual country in `country_compliance_gates` can be switched to `suspended_pending_legal_update` in `/admin/` in 1 click, immediately halting new checkouts for that country while keeping `/refunds/`, `/support/`, and existing buyers' `/app/` access 100% operational.
