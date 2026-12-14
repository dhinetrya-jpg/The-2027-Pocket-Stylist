# DELIVERABLE 5 — INTERNATIONAL TAX & INDIA EXPORT-OF-SERVICES SOP
**Seller Base:** India · **Modules:** `src/tax/tax_registry.py`, `src/tax/india_export_lut.py`, `src/tax/tax_calculator.py`, `src/server/db.py`  
**Strict Honesty Rules Enforced in Code (Section 10):**
1. Never fabricates GSTIN, LUT ARN, VAT, OSS, VOEC, QST, or ABN numbers (`seller_profile_config` and `country_tax_registrations` default to `unverified` / `unregistered` with `NULL` numbers).
2. Never assumes a direct payment gateway (Razorpay, Stripe, Cashfree, PayU) collects or remits taxes—none of them is a Merchant of Record.
3. Never charges tax from a generic unverified percentage (`calculate_order_pricing_and_tax` collects destination tax **only** when `registration_status == "active_verified"` and a real registration number + verified rate are stored).
4. Never claims zero-rated export-of-services treatment unless all 5 statutory conditions of **Section 2(6) of the IGST Act, 2017** are satisfied.

---

## 1. India GST Classification & Domestic vs. Export Position

### 1.1 HSN / SAC Classification Questions for Indian Chartered Accountant (CA)
The 2027 Glow-Up Kit supplies an interactive browser/PWA styling studio alongside downloadable vector PDFs, PNG swatch cards, and an `.xlsx` spreadsheet for a single one-time fee (`US$19` / `INR 1,599`):
- **Candidate SAC Codes to Confirm with CA:**
  - **`SAC 998439` / `998431`** (*On-line text/information & digital content downloads*) — standard IGST/CGST+SGST rate **`18%`**.
  - **`SAC 998314` / `998313`** (*Information technology design/application software access*) — standard rate **`18%`**.
- **Composite Supply Analysis (CGST Act s. 8):** Confirm single principal supply classification (`18%` slab under both candidates) so domestic Indian invoices (`IN`) carry the exact verified SAC on tax invoices once GST-registered.
- **Compulsory vs. Threshold GST Registration Analysis (CGST Act ss. 22 & 24):**
  - While CGST s. 22 provides a `₹20 lakh` (`₹10 lakh` in special category states) aggregate turnover threshold for intra-state service suppliers, **inter-state supplies across Indian states** and **zero-rated exports under LUT (`IGST s. 16(3)`)** interact with CGST s. 24 / Notification No. 10/2017-Integrated Tax (`₹20 lakh` inter-state exemption for services) and export refund/LUT rules.
  - **SOP Rule:** Obtain written Indian CA sign-off on whether to obtain **voluntary/regular GSTIN immediately prior to launch** so an annual Letter of Undertaking (`Form GST RFD-11`) can be filed on Day 1.

---

## 2. Export-of-Services & LUT Workflow (`src/tax/india_export_lut.py`)

### 2.1 Five Cumulative Statutory Conditions (`IGST Act, 2017 — Section 2(6)`)
Every cross-border order (`billing_country != 'IN'`) is evaluated automatically by `evaluate_india_export_of_services()`:

| Condition | Statutory Test (IGST s. 2(6)) | Automated Verification in Application |
|---|---|---|
| **(i)** | Supplier of service is located in India | `seller_profile.seller_country == "IN"` |
| **(ii)** | Recipient of service is located outside India | `billing_country != "IN"` **and** `habitual_residence_country != "IN"` |
| **(iii)** | Place of supply (under IGST s. 13) is outside India | Verified via non-Indian billing + habitual residence address/country record |
| **(iv)** | Payment is received in convertible foreign exchange (or RBI-permitted INR Vostro) | `order.currency != "INR"` (e.g., `USD, GBP, EUR, CHF, NOK, CAD, AUD`) settled via RBI-authorised PA-CB / AD Category-I bank |
| **(v)** | Supplier & recipient are not merely establishments of a distinct person (Explanation 1 to s. 8) | Independent B2C retail consumer transaction (`distinct_person_same_entity == False`) |

- **If ANY condition fails** (for example, an Indian resident paying in INR or a connecting-factor mismatch involving India): `qualifies_igst_sec_2_6_export = False` -> classified as `domestic_or_non_qualifying_supply` (`18%` Indian GST assessable).
- **If ALL 5 conditions pass:**
  - **With verified GSTIN + active `Form GST RFD-11` LUT ARN:** Classified as `zero_rated_export_under_lut_sec16_3_a` (`0%` Indian IGST under LUT; invoice prints `"SUPPLY MEANT FOR EXPORT UNDER LETTER OF UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX"` + verified GSTIN + LUT ARN).
  - **With GSTIN but WITHOUT active LUT:** Flags `export_requires_lut_or_igst_payment_sec16_3_b` warning in Admin Dashboard (requires filing RFD-11 on `gst.gov.in` before zero-rating).

### 2.2 Annual LUT Filing & GSTR Reporting Calendar (Once GST-Registered)
1. **Before First Export Invoice & Before 31 March Annually:** File `Form GST RFD-11` online at `https://www.gst.gov.in` (`Services -> User Services -> Furnish Letter of Undertaking (LUT)`), obtain the **ARN**, and enter it in `/admin/` (`india_lut_arn`, `india_lut_status = "filed_verified"`).
2. **Monthly / Quarterly Returns:**
   - Report zero-rated export invoices in **GSTR-1 Table 6A (Exports)** with invoice number, date, value, and `Without Payment of Tax` flag.
   - Report domestic Indian B2C supplies by state (`place of supply`) in **GSTR-1 Table 7 (B2CS)**.
   - Reconcile total outward zero-rated and domestic taxable supplies in **GSTR-3B Table 3.1(b) & 3.1(a)**.

---

## 3. FEMA, RBI PA-CB, Bank Documentation & Income-Tax Reconciliation SOP

### 3.1 Permitted Collection Channels (FEMA 1999 & RBI PA-CB Master Directions)
- Collect cross-border B2C card/wallet payments **only** through an RBI-authorised Payment Aggregator – Cross Border (`PA-CB`) or Authorised Dealer (`AD Category-I`) bank settlement arrangement (e.g., Razorpay International / PA-CB, Cashfree PA-CB, or Stripe India Cross-Border).
- Confirm the exact **RBI Export Purpose Code** with your AD Category-I bank during onboarding (commonly **`P0802`** *Software implementation/consultancy & packaged software downloads* or **`P0807`** *Off-site software exports / digital information services* — obtain written bank confirmation).

### 3.2 Mandatory Per-Order & Monthly Foreign-Exchange Records (`Income-tax Act s. 44AA`)
For every paid order, `orders` + `webhook_events` + gateway payout statements must be reconciled monthly in a 7-column ledger retained for **at least 8 assessment years** (72 months under CGST s. 36; 8–10 years under Income-tax Act reassessment rules):
1. `order_id` & UTC invoice date (`orders.created_at`).
2. Buyer billing & residence country (`orders.billing_country`, `habitual_residence_country`).
3. Gross foreign-currency charge (`orders.currency`, `gross_amount_cents`) & any foreign destination VAT/GST collected (`tax_amount_cents`).
4. Gateway processing fee & GST on gateway fee (supported by gateway monthly tax invoice for Input Tax Credit under CGST s. 16).
5. Net INR settled into Indian current account, settlement date, and applied FX conversion rate.
6. **Digital e-FIRA / FIRC / FIRS reference number** (`orders.efira_firc_ref`, downloaded monthly from gateway/AD bank portal).
7. Linked refund / credit-note reference (`refund_requests.refund_id`, `gateway_refund_ref`) for any reversed export proceeds within statutory realisation windows.

---

## 4. 11-Country Destination Indirect-Tax Registration Assessment Matrix

| Country | Indirect Tax | Statutory Non-Resident Digital B2C Threshold | Standard Rate | Launch Tax Position for Direct Indian Seller |
|---|---|---|---|---|
| **United Kingdom (`UK`)** | UK VAT (HMRC) | **GBP 0 (Zero threshold)** | `20%` | **Registration mandatory BEFORE first direct B2C UK sale.** Keep `UK` launch gate closed until HMRC VAT ID is active. |
| **Germany (`DE`)** | EU VAT (Non-Union OSS) | **EUR 0 (Zero threshold for non-EU seller)** | `19%` | **Single EU Non-Union OSS registration covers `DE, FR, IT` before first direct EU sale.** Keep `DE` gated until OSS ID is active. |
| **France (`FR`)** | EU VAT (Non-Union OSS) | **EUR 0 (Zero threshold for non-EU seller)** | `20%` | Covered by the same **EU Non-Union OSS** registration (`20%` French VAT). Keep `FR` gated until OSS ID is active. |
| **Italy (`IT`)** | EU VAT / IVA (Non-Union OSS) | **EUR 0 (Zero threshold for non-EU seller)** | `22%` | Covered by the same **EU Non-Union OSS** registration (`22%` Italian IVA). Keep `IT` gated until OSS ID is active. |
| **Georgia (`GE`)** | Georgian Non-Resident Digital VAT (`nr.rs.ge`) | **GEL 0 (Zero threshold)** | `18%` | **Simplified portal registration at `nr.rs.ge` required BEFORE first direct B2C Georgian sale** (quarterly filing by 20th). Keep `GE` gated until registered. |
| **United States (`US`)** | State Sales Tax (Economic Nexus) | **`$100,000`–`$500,000` per state** (`CA/TX/NY $500k`; `WA/FL/CO/VA/CT $100k`) | Varies by state/ZIP (`0%` until nexus) | **No Day-1 state registration required at zero initial US volume.** Monitor state rolling totals in `/admin/` (`compute_threshold_alerts()`). |
| **Switzerland (`CH`)** | Swiss VAT (`ESTV`) | **`CHF 100,000` WORLDWIDE annual taxable turnover** | `8.1%` | **Not required while worldwide annual turnover `< CHF 100,000`.** Note: triggers on *global* revenue, not Swiss-only revenue; requires Swiss fiscal rep once crossed. |
| **Norway (`NO`)** | Norwegian MVA (`Skatteetaten VOEC`) | **`NOK 50,000` in any 12-month period (Norway B2C)** | `25%` | **No Day-1 registration required below `NOK 50,000` (~US\$4,500).** Register for simplified VOEC before crossing `NOK 50,000`. |
| **Canada (`CA`)** | Federal GST/HST + `QC` QST + `BC` PST | **Federal GST/HST: `CAD 30,000`/12m · `QC` QST: `CAD 30,000`/12m · `BC` PST: `CAD 10,000`/12m** | `5%–15%` (`+9.975% QC`, `+7% BC`) | **No Day-1 registration required below thresholds.** Watch **`BC` `CAD 10,000`** threshold first in `/admin/`. |
| **Australia (`AU`)** | Australian GST (`ATO` Simplified GST) | **`AUD 75,000` in any 12-month period (Australia B2C)** | `10%` | **No Day-1 registration required below `AUD 75,000`.** Register via ATO Simplified GST for non-residents before crossing `AUD 75,000`. |
| **India (`IN`)** | Indian CGST/SGST or IGST | **`₹20,00,000` aggregate turnover** (subject to CGST s. 24 inter-state/LUT CA advice) | `18%` | Confirm Day-1 voluntary GSTIN + `Form GST RFD-11` LUT with Indian CA so domestic B2C (`18%`) and exports (`0%` under LUT) run on one clean ledger. |
