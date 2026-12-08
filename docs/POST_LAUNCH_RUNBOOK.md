# Post-Launch Operations Runbook (`docs/POST_LAUNCH_RUNBOOK.md`)

Task **E1** — Standard operating procedures for daily health checks, weekly deployment verification, KPI stop-loss thresholds, rollback, and paid-traffic circuit breakers.

---

## 1. Daily Checks (10 Minutes · Every Business Morning)

1. **Support Inbox (`support_email` in `links.config.json`):**
   - Respond to every new customer or gift-recipient email within the **1-business-day SLA** (`policy.md` `SUPPORT_SLA_LINE`).
   - For broken-link, file-access, or iPhone/in-app-browser download questions, send the direct fix + `OPTIONAL_OFFLINE_BACKUP.zip` or issue an immediate full refund under the **7-Day Fix-or-Refund Promise** (never argue or delay a valid 7-day request, as delayed refunds convert into card chargebacks).
2. **Refund & Chargeback Counts (Checkout Provider Dashboard):**
   - Log daily gross sales, refund count, and dispute/chargeback count into `internal/kpi_sheet.xlsx` (`KPI & Economics` tab).
   - Compute rolling 30-day **Refund Rate** (`Refunds / Sales`) and **Chargeback Rate** (`Chargebacks / Sales`).
3. **Checkout & Receipt Delivery Spot-Check:**
   - Confirm zero failed webhook/email-delivery alerts in the payment platform dashboard.

---

## 2. Weekly Automated & Manual Checks (Every Monday)

Run from the repository root against the live production URL:

```powershell
python tools/verify_live_links.py
python tools/deploy_parity.py
```

1. **`tools/verify_live_links.py` (`release/internal/live_link_report.md`):**
   - Confirm `0` `FAIL` rows across all own-site pages (`HTTP 200`, expected `<h1>` present, zero `"DRAFT"`, `"Internal Status"`, or `"undefined"`).
2. **`tools/deploy_parity.py`:**
   - Confirm `RESULT: PASS` (`0` missing, `0` different, `0` extra files vs. `release/ship/web/manifest.json`).
3. **3-Minute External Link Spot-Check (`internal/live_check_checklist.md` Steps L1–L3):**
   - Because Google Drive, Notion, and Google Sheets `/copy` are client-rendered JS apps (`WARN: manual check required`), open all three in a fresh **Incognito/Private** window once per week to confirm public view/duplicate/copy permissions have not drifted.

---

## 3. KPI Sheet Guardrails & Hard Thresholds (`internal/kpi_sheet.xlsx`)

| Metric | Healthy Operating Zone | Hard Threshold (Action Required) | Source in `kpi_sheet.xlsx` |
|---|---|---|---|
| **Rolling Refund Rate** | `< 3.5%` | **`>= 5.0%`** (`0.05`) | `Decision Gates` Row 2 |
| **Rolling Chargeback / Dispute Rate** | `0.0% – 0.25%` | **`>= 0.5%`** (`0.005`) | `Decision Gates` Row 3 |
| **Paid Cost Per Purchase (CPP)** | `<= $14.50` | **`> $16.00`** (exceeds `$16.60` net on `$19`) | `KPI & Economics` Cell `B7` |
| **Max Daily Paid Ad Spend** | `<= Cleared Cash / 7` | **Never exceed `1/7th` of cleared bank balance** | `KPI & Economics` Cell `B9` |
| **Support SLA Compliance** | `< 24h` business reply | **Any ticket unanswered `> 1` business day** | `policy.md` `SUPPORT_SLA_LINE` |

---

## 4. When to Pause Paid Ads Immediately (Circuit Breakers)

Pause **all** active paid ad sets (Meta, TikTok, Pinterest, Search) immediately if **any** of the following occur:

1. **Chargeback rate reaches `>= 0.5%`** (or 2+ card disputes occur within any 100-order window — protects payment processor standing).
2. **Refund rate reaches `>= 5.0%`** over a rolling 50+ order window (investigate onboarding friction, mobile browser issues, or ad-to-landing expectation mismatch before resuming).
3. **Paid channel CPP exceeds `$16.00`** over `$100+` in ad spend on an ad set.
4. **`verify_live_links.py` or `deploy_parity.py` exits `1`**, or Google Drive / Notion / Checkout suffers an outage.
5. **Support inbox backlog exceeds `1 business day`** (clear every open customer ticket before resuming spend).
6. **Checkout fallback triggered:** `checkout_url_global` / `checkout_url_gift` cleared (rendering `"Opening soon"`) or `sales_page_mode` switched to `"off"` during Gumroad maintenance.

---

## 5. Rollback Procedure (Redeploy Previous Known-Good `release/ship/`)

Before every production deploy, archive the outgoing `release/ship/` folder (or git tag `v3.x.y`) as `backups/ship_<YYYYMMDD_HHMM>/`.

If a newly deployed build exhibits a regression in production:

1. **Pause Paid Traffic:** Pause active ad campaigns if checkout or `/app/` usability is affected.
2. **Redeploy Previous `release/ship/web/`:**
   - Upload/deploy `backups/ship_<PREVIOUS_KNOWN_GOOD>/web/` directly to Cloudflare Workers / Pages Static Assets.
3. **Verify Live Parity Against the Rollback Manifest:**
   ```powershell
   python tools/deploy_parity.py --manifest backups/ship_<PREVIOUS_KNOWN_GOOD>/web/manifest.json
   python tools/verify_live_links.py --web-dir backups/ship_<PREVIOUS_KNOWN_GOOD>/web
   ```
4. **Restore Customer Bundle (If PDFs or Cards Changed):**
   - Re-upload `backups/ship_<PREVIOUS_KNOWN_GOOD>/customer_bundle/START_HERE_2027_Glow_Up_Kit.pdf`, `START_HERE_Mobile_9x16.pdf`, and `OPTIONAL_OFFLINE_BACKUP.zip` to the checkout product SKU, and restore the Google Drive folder contents if modified.
5. **Root-Cause & Gate Addition:** Fix the defect at the generator source, add a permanent regression test in `tests/`, and run `python build_all.py` cleanly before attempting a forward deploy.
