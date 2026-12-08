# T12 Content-Protection & Leaked-Link Rotation Runbook

## 1. Honest Protection Model (No Fake DRM)
Static HTML/PDF digital bundles cannot enforce cryptographic DRM without harming honest buyers on mobile browsers. Instead, this kit uses four low-friction safeguards:
1. **Unguessable Web Slug:** Deploy `release/web/` under an unguessable path slug on Cloudflare Pages (e.g., `https://your-domain.com/kit-9f4c2a8b/` rather than `/`) and set that full URL as `web_base_url` in `links.config.json`.
2. **Search-Engine Exclusion:** Every customer page (`index.html`, `draping-studio/`, `gift-studio/`, `portal`, legal pages) carries `<meta name="robots" content="noindex, nofollow">`.
3. **Visible Personal-Use Licence:** Every web studio, Gift Voucher, Lookbook, Guide, Vault, and Start Here PDF displays the single-recipient personal-use licence.
4. **Zero Single-Point-of-Failure Redundancy:** Every core asset (Guide, Vault, 16 Pocket PNGs, 16 Lookbooks, Calibration Card, Gift Guide, Excel `.xlsx` Tracker, and Start Here PDF) is included inside `OPTIONAL_OFFLINE_BACKUP.zip` in `release/customer_bundle/` so a buyer never loses access if Google Drive or Notion has an outage.

## 2. 15-Minute Leaked-Link Rotation Procedure
If `tools/link_check.py` or referral logs show public scraping/sharing of a customer link:
1. **Cloudflare Web Path:** Rename the subfolder slug in your deployment (e.g., `/kit-9f4c2a8b/` → `/kit-3d7e51c0/`).
2. **Google Drive Folder:** Duplicate the Drive bundle folder, set *Anyone with the link → Viewer*, and revoke link sharing on the leaked folder after 7 days (giving recent legitimate buyers time to download).
3. **Notion Vault:** Duplicate the Notion template page, enable *Allow duplicate as template*, and unpublish the old public link.
4. **Rebuild & Re-upload Checkout File:** Update `links.config.json` with the new URLs, run `python build_all.py`, and upload the refreshed `START_HERE_2027_Glow_Up_Kit.pdf` and `OPTIONAL_OFFLINE_BACKUP.zip` to your checkout platform.
