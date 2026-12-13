# OWNER CONFIGURATION & SIGN-OFF REQUIRED BEFORE PAID LAUNCH

Per Sections 13, 15, 18, 19, and 23 of the Master Development Prompt, **zero payment credentials, live checkout URLs, branded email addresses, or legal/trader registrations were invented or guessed**. All items below require your actual business credentials, external provider setup, or specialist sign-off before running paid marketing traffic.

---

## 1. Configuration Values to Supply in `links.config.json`

Open `links.config.json` in the repository root and update/verify the following fields, then re-run `python build_all.py --strict`:

| Key in `links.config.json` | Current Value | Action Required From Owner |
|---|---|---|
| `checkout_url_global` | `""` *(renders safe disabled `Opening soon` button)* | Create your live USD \$19 Gumroad product listing, upload `release/ship/customer_bundle/START_HERE_2027_Glow_Up_Kit.pdf`, `START_HERE_Mobile_9x16.pdf`, and `OPTIONAL_OFFLINE_BACKUP.zip`, and paste the live `https://<your-handle>.gumroad.com/l/<slug>` URL (no `#` hash fragments). |
| `checkout_url_gift` | `""` *(renders safe disabled `Opening soon` button)* | Create your separate USD \$19 Gift Copy Gumroad listing (or gift-enabled Gumroad checkout URL on `gumroad.com` / `*.gumroad.com`) and paste the verified HTTPS URL here. |
| `support_email` | `"dhinetrya@gmail.com"` *(triggers Gate 9 free-mail warning; fails `--strict`)* | Provision a branded domain mailbox (e.g., `support@capsuleglowstudio.com`, SPF/DKIM/DMARC configured per `docs/BRAND_EMAIL_MIGRATION.md`), paste it here, and confirm `python build_all.py --strict` passes with 0 warnings. |
| `web_base_url`, `app_url`, `help_url`, `free_taster_url`, `sales_page_url` | `https://glowup-studio-2027.dhinetrya.workers.dev/...` | Confirm whether you are launching on this Cloudflare `workers.dev` subdomain or attaching a custom branded domain (recommended alongside your branded `support_email`). Update all 5 URLs together if moving to a custom domain. |
| `sales_page_mode` | `"landing"` | Keep `"landing"` if hosting `/sales/` on your web domain pointing to Gumroad, or switch to `"off"` if sending ad/social traffic directly to Gumroad without a self-hosted sales page. |
| `google_drive_bundle_url` | `https://drive.google.com/drive/folders/1P4RG4SZ_0eh9qgqTKuR5tL6oohq1PGVB?usp=sharing` | Upload the freshly built `release/ship/customer_bundle/google_drive_bundle/` files (including the hardened `07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx` and 2-page lookbooks) into this folder and verify incognito **Anyone with the link -> Viewer** access. |
| `google_sheet_copy_url` | `https://docs.google.com/spreadsheets/d/15DGBlThTOFcGycoeucHzZcqxl1ALqRHPmHT4aFXgTek/copy` | Confirm the Google Sheet uses the latest 6-tab `release/internal/build_2027_wardrobe_tracker.gs` script (with the 640-row `PALETTE REFERENCE` tab) and opens `/copy` cleanly in a fresh Google account. |
| `notion_prompt_vault_url` | `https://jeweled-office-550.notion.site/AI-Personal-Stylist-Prompt-Vault-42c10187850780ad9c69d034ed39ba94` | Update with `release/internal/Notion_Prompt_Vault_Import.md` if needed and verify public **Duplicate** permission in an incognito window. |

---

## 2. Business & Trader Identity Disclosures (`policy.md` / `tools/build_web_pages.py`)

For commercial compliance across the **UK, EU/Italy, Switzerland, Canada, Australia, Georgia, and US**:
1. Supply your **legal trader/business name**, **registered geographic address**, and **VAT / business registration number (if applicable)** to your legal reviewer (`release/internal/legal_review_pack.md`) and add the approved trader imprint line to `/terms/` and `/privacy/` in `tools/build_web_pages.py`.
2. Confirm whether you wish to keep the public storefront brand name **`Capsule Glow Studio · Personal Color & Capsule Styling Kit (2027 edition)`** currently in `links.config.json` or rename `product_name` to **`2027 Personal Colour & Capsule Wardrobe Glow-Up System`**. *(Left unchanged in `links.config.json` per Section 2 preservation rule #6 so existing Start Here PDFs and tests were not altered without owner instruction.)*

---

## 3. Professional Reviews & Real-World Testing Required Before Scaling Ads

1. **Human Colourist Sign-Off (`release/internal/palette_review.xlsx`):**
   - Have a trained human colour analyst review the `288` v2-added extended swatches and `16` `season_guides.json` sheets currently marked `review_status: "pending"`, import the completed workbook/CSV via `python tools/apply_review.py`, and verify `python tools/apply_review.py --require-review` exits `0`.
2. **20-Person Blind Human Validation (`internal/validation_protocol.md`):**
   - Optional for soft beta, **recommended before scaling paid traffic** and **mandatory before publishing any real-person cards in `/proof/`** (requires signed `internal/consent_form.md` with `consent: true` and ISO `consent_date`).
3. **Qualified Legal & Tax Review (`release/internal/legal_review_pack.md` & `release/internal/accountant_pack.md`):**
   - Verify UK/EU digital withdrawal-waiver checkbox behaviour on Gumroad, Australian Consumer Law notice placement, local-language obligations (Italy, Quebec, Switzerland, Georgia), privacy Data Controller disclosures, and VAT/GST Merchant-of-Record coverage (especially Georgia & Switzerland).
4. **Live Deployment & Physical Device Smoke Check (`internal/live_check_checklist.md` & `internal/device_test_checklist.md`):**
   - After deploying `release/ship/web/`, run `python tools/verify_live_links.py`, test one real Gumroad purchase and one Gift purchase end-to-end, and verify iPhone Safari (`Save to Photos`, `Add to Home Screen`, `Print to PDF`) and Android Chrome on physical devices.
