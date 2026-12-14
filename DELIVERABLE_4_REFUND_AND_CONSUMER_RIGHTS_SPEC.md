# DELIVERABLE 4 — REFUND & CONSUMER-RIGHTS SPECIFICATION
**Modules:** `src/refunds/refund_engine.py`, `src/refunds/refund_analytics.py`, `src/compliance/withdrawal_rules.py`, `src/compliance/consumer_rights.py`, `/refunds/index.html`, `/admin/index.html`  
**Core Rule:** Mandatory statutory withdrawal, cancellation, and digital-content conformity rights in the customer's applicable jurisdiction **always** override voluntary seller refund terms.

---

## 1. The 11 Refund & Remedy Categories (Section 7A)

| # | Category Key | Customer-Facing Label | Legal / Commercial Basis |
|---|---|---|---|
| 1 | `statutory_withdrawal` | Statutory Distance-Contract Withdrawal / Cooling-Off | UK CCR 2013 Reg. 29–37; EU Directive 2011/83/EU Arts. 9–16(m) & Directive (EU) 2023/2673 Art. 11a (`DE, FR, IT`); Norway *Angrerettloven* §§ 20 & 22(c); Georgia Consumer Law Arts. 10–14 |
| 2 | `statutory_refund` | Statutory Consumer Guarantees / Distance-Disclosure Refund | Australian Consumer Law ss. 54–59 & 259–266; Canadian Provincial Consumer Protection Acts (`ON, QC, BC, AB`); UK CRA 2015 |
| 3 | `digital_content_non_conformity` | Digital-Content Non-Conformity / Misleading Functionality | EU Directive (EU) 2019/770 (`DE` BGB §§ 327–327u, `FR` Code conso. L224-25-12+, `IT` Cod. Cons. 135-octies+); UK CRA 2015 ss. 34–45; Norway *Digitalytelsesloven*; ACL; US FTC Act Sec. 5 / State UDAP; Swiss OR/CO; Georgia Art. 17+; India CPA 2019 |
| 4 | `digital_service_failure` | Digital-Service / Web Studio Operational Failure | Same mandatory conformity & deficiency-in-service statutes (incl. India CPA 2019 s. 2(11)) |
| 5 | `defective_download` | Defective or Corrupted Download File | Digital conformity cure + escalation to full statutory refund if replacement fails |
| 6 | `broken_access` | Broken Access or Missing Delivery Link | Delivery obligation under distance-selling & digital-supply laws + immediate replacement link |
| 7 | `duplicate_payment` | Duplicate Payment Charge | Restitution of duplicate capture (verified against `webhook_events` / gateway ledger) |
| 8 | `billing_error` | Billing or Tax Calculation Error | Mandatory rectification & refund of overcharged/erroneous billing |
| 9 | `fraudulent_transaction` | Unauthorised / Fraudulent Transaction Report | Payment-instrument unauthorised transaction reversal + immediate token revocation |
| 10 | `voluntary_change_of_mind` | Voluntary Change-of-Mind Request | Governed by published voluntary policy **only after** verifying no active unwaived statutory withdrawal right exists |
| 11 | `seven_day_fix_or_refund` | 7-Day Fix-or-Refund Commercial Promise | Additive commercial commitment (`policy.md`): technical fix/replacement first within 7 days, full refund if unresolved; never shortens or replaces statutory rights |

---

## 2. The 8-Step Decision Sequence (`evaluate_refund_request`)

Every request submitted via `/api/v1/refunds/request` or `/api/v1/withdrawal/confirm` executes the deterministic 8-step pipeline and stores its `decision_trace_json` in `refund_requests`:

1. **STEP 1 — Resolve Jurisdiction & Applicable Law:** Evaluates `billing_country`, `habitual_residence_country`, and `billing_subdivision`. Where `billing_country != habitual_residence_country`, `resolve_applicable_jurisdiction()` selects the **more protective** statutory consumer-rights country so mandatory rights are never diluted.
2. **STEP 2 — Classify Transaction & Delivery State:** Reads `sku`, `gross_amount_cents`, `currency`, `created_at` (computing `elapsed_days`), `durable_confirmation_sent`, and `delivery_accessed_at` (server-verified digital supply timestamp).
3. **STEP 3 — Determine Statutory Withdrawal / Remedy Existence:** Checks whether the jurisdiction grants a 14-day statutory cooling-off period (`UK, DE, FR, IT, NO, GE`) or provincial distance-disclosure cancellation right (`CA`), explicitly distinguishing jurisdictions without a general digital distance cooling-off period (`US, CH, AU, IN`).
4. **STEP 4 — Test Validity of Any Digital-Supply Waiver (`evaluate_statutory_withdrawal_status`):**
   - For `UK, DE, FR, IT, NO, GE`, the 14-day withdrawal right is lost **only if all four cumulative conditions hold**:
     1. Customer gave separate affirmative prior consent to immediate digital supply (`immediate_delivery_consent == True`);
     2. Customer gave explicit acknowledgement of losing the withdrawal right (`withdrawal_loss_acknowledged == True`);
     3. Trader issued durable contract confirmation recording that consent/acknowledgement (`durable_confirmation_sent == True`); **and**
     4. Digital supply actually began (`delivery_accessed_at` is set).
   - If **any** of those four conditions is missing (for example, customer accessed files when dual consent was omitted, or customer has not yet accessed the files), `eligible = True` and withdrawal **must be approved in full** within the statutory window (extended up to 12 months + 14 days where required by EU/UK/NO law if mandatory pre-contract withdrawal disclosures were omitted).
5. **STEP 5 — Evaluate Billing Errors, Fraud & Digital-Content Conformity:**
   - **Duplicate payment / billing error / verified fraud:** Immediately returns `approved_full_refund`.
   - **Digital non-conformity, misleading functionality, or deficiency in service:** **Never** blocked by prior file download or app access. Under ACL (`AU` major failure), India CPA 2019 (`IN` deficiency), US/CA misrepresentation, or failed repair under EU/UK/NO/CH/GE conformity law, returns `approved_full_refund`.
   - **First-time minor delivery glitch (`broken_access` or `defective_download` where repair not yet attempted):** Issues immediate verified replacement bundle (`repair_replacement_issued_with_refund_escalation`), escalating to `approved_full_refund` if the replacement still fails.
6. **STEP 6 — Evaluate Additive 7-Day Fix-or-Refund Commercial Promise:** If `elapsed_days <= 7.0` and a technical problem cannot be fixed immediately, approves `approved_full_refund` even where statutory rules would allow a longer repair period. Never restricts statutory rights beyond 7 days.
7. **STEP 7 — Determine Legally Permissible Outcome (With Misclassification Safeguard):**
   - **Critical Safeguard:** Even if a customer in `UK, DE, FR, IT, NO, GE` selects `voluntary_change_of_mind` on the form, Step 7 re-checks `wd_eval["eligible"]`. If their statutory withdrawal right is still active and unwaived, the engine overrides the label and grants `approved_full_refund`!
   - Only when no statutory withdrawal right is open **and** no conformity/technical/billing defect exists does the engine return `declined_legally_permitted` (e.g., Swiss customer after access with zero defect, or French customer after valid dual consent + durable confirmation + digital access with zero defect).
8. **STEP 8 — Record Decision, Execute Gateway Refund & Notify Customer:**
   - Persists `refund_id`, `applicable_legal_rule`, `decision`, `decision_reason`, `decision_trace_json`, and `gateway_refund_ref`.
   - On `approved_full_refund`, calls `PaymentGatewayAdapter.initiate_refund()`, updates `orders.payment_status = 'refunded'`, revokes `delivery_token_hash = NULL`, logs a SHA-256 hash-chained audit entry, and returns a durable customer acknowledgement (`ACK-RFD-...`).

---

## 3. EU Directive (EU) 2023/2673 Art. 11a Two-Step Online Withdrawal Interface

Implemented directly on `/refunds/#withdraw` and linked persistently in the global footer across compliance pages:
- **Step 1 Button:** Plainly labelled **`Withdraw from contract here`** (`#step1WithdrawBtn`), accessible without logging into an account or navigating support barriers.
- **Step 2 Confirmation:** Reveals Order ID, Email, optional note, and **`Confirm withdrawal`** (`#confirmWithdrawBtn`), posting to `POST /api/v1/withdrawal/confirm` and immediately displaying durable acknowledgement metadata (`acknowledgement_id`, ISO timestamp, submitted content summary, legal rule, and refund status).

---

## 4. Administrative Controls & 11-Metric Refund Analytics (`src/refunds/refund_analytics.py`)

The `/admin/` dashboard (Section 5 & Section 5C) displays the full 18-column Refund Register (`Order ID, Email, Country, Purchase Date, Product Version, Payment Status, Delivery Status, Consent Evidence, Request Date, Category, Legal Rule, Requested Amount, Approved Amount, Decision, Decision Reason, Resolution Date, Gateway Refund Ref`) plus all 11 Section 7F KPIs:
1. `total_orders`
2. `refund_requests`
3. `refund_approval_rate_pct`
4. `refund_rate_by_country`
5. `refund_by_reason`
6. `product_defect_rate_pct`
7. `download_failure_rate_pct`
8. `avg_support_resolution_hours`
9. `duplicate_payment_rate_pct`
10. `chargeback_rate_pct`
11. `customer_satisfaction_proxy_pct`

---

## 5. Automated Verification Matrix (15 Mandatory Section 18C Scenarios)

All 15 statutory and technical scenarios are automated in `tests/test_international_compliance.py` (`test_03_all_15_mandatory_consumer_rights_and_refund_scenarios` + `test_05_playwright_compliance_ui_accessibility_and_viewports`):

| # | Market | Scenario | Engine Decision |
|---|---|---|---|
| 1 | `UK` | Withdrawal within 14 days before digital supply | `approved_full_refund` + token revoked |
| 2 | `DE` (EU) | Withdrawal within 14 days before immediate digital supply | `approved_full_refund` |
| 3 | `FR` (EU) | Withdrawal after valid dual consent + durable receipt + digital access (no defect) | `declined_legally_permitted` |
| 4 | `IT` (EU) | Withdrawal after digital access when required dual consent was **missing** | `approved_full_refund` |
| 5 | `NO` | Exercise of unwaived *Angrerettloven* 14-day withdrawal | `approved_full_refund` |
| 6 | `AU` | Defective digital content reported **after** downloading (ACL major failure) | `approved_full_refund` |
| 7 | `CA` (`QC`) | Provincial statutory conformity / distance-contract remedy request | `approved_full_refund` |
| 8 | `US` (`CA`) | Misleading digital product functionality claim | `approved_full_refund` |
| 9 | `CH` | Pure voluntary change-of-mind after digital access (no defect, no EU 14-day rule) | `declined_legally_permitted` |
| 10 | `GE` | Unwaived 14-day Georgian distance-contract cancellation | `approved_full_refund` |
| 11 | `IN` | Deficiency in digital service under CPA 2019 (+ 48h/30d Grievance SLA verified) | `approved_full_refund` |
| 12 | `US` (`NY`) | Verified duplicate payment capture | `approved_full_refund` |
| 13 | `UK` | Broken download access (first report) | `repair_replacement_issued_with_refund_escalation` |
| 14 | `DE` | Corrupted download archive where replacement failed | `approved_full_refund` |
| 15 | `IN` | Privacy deletion DSR (`POST /api/v1/privacy/dsr`) | `completed_automated_erasure_and_retention_lock` |
