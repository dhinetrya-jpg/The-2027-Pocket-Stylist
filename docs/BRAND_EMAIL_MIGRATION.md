# Brand Email Migration Guide (`docs/BRAND_EMAIL_MIGRATION.md`)

Task **B4 (H3)** — How to replace the temporary free-mail address (`dhinetrya@gmail.com`) with a branded customer support mailbox before scaling paid traffic.

---

## 1. Prerequisites (Human Step)

1. Provision a mailbox on your custom brand domain (for example, `support@capsuleglowstudio.com`) via Google Workspace, Microsoft 365, Fastmail, Proton Business, or Cloudflare Email Routing + SMTP.
2. Configure `SPF`, `DKIM`, and `DMARC` DNS records on the domain and send a test email from an external account to confirm inbox delivery and reply-from headers.

---

## 2. The One-Line Configuration Change

Open [links.config.json](file:///c:/Users/Ajay%20Kumar/Documents/bidea/aicompanion/ver2/2027_Glow_Up_Kit_Wave1_Ready/links.config.json) and update **only** `"support_email"`:

```json
"support_email": "support@yourdomain.com",
```

*(Note: Never use `"yourdomain.com"` or `"example.com"` literally — use your live domain. Free-mail domains `gmail.com`, `googlemail.com`, `outlook.com`, `yahoo.com`, `hotmail.com`, `icloud.com`, `proton.me`, `protonmail.com`, and `aol.com` emit a build warning by default and **fail** the build when `--strict` is passed.)*

---

## 3. Rebuild & Strict Verification Command

Run the single-command pipeline and strict mailbox gate:

```powershell
python build_all.py
python build_final_portal.py --strict
python package_release.py --strict
```

---

## 4. Every Surface Automatically Updated From `support_email`

Re-running `python build_all.py` propagates the new `support_email` across **all** customer and internal surfaces with zero manual edits:

1. **Master Portal HTML:** `00_START_HERE_Master_Portal.html` (Button #6 `mailto:` URI + visible subtitle)
2. **Checkout Start Here PDF (A4):** `release/ship/customer_bundle/START_HERE_2027_Glow_Up_Kit.pdf`
3. **Checkout Start Here PDF (Mobile 9:16):** `release/ship/customer_bundle/START_HERE_Mobile_9x16.pdf`
4. **Offline Backup Archive:** `release/ship/customer_bundle/OPTIONAL_OFFLINE_BACKUP.zip` (`START_HERE_2027_Glow_Up_Kit.pdf` inside ZIP)
5. **Sales Page:** `release/ship/web/sales/index.html` (Refund Promise & Regional Checkout Terms `mailto:` link)
6. **Help Centre:** `release/ship/web/help/index.html` (Header `Email Support` button + FAQ #1 `mailto:` link)
7. **Privacy Notice:** `release/ship/web/privacy/index.html` (Section 5 Contact `mailto:` link)
8. **Terms of Supply:** `release/ship/web/terms/index.html` (Section 4 Support `mailto:` link)
9. **Customer Lifecycle Emails (9-part sequence & support macros):** `release/internal/email_sequence_v2.md` (via `tools/build_email_templates.py`)
10. **Storefront Listing Copy:** `release/internal/storefront-copy.md`
