# Pre-Launch QA Evidence Checklist (360° Hardened Architecture)

| # | Check | Required Evidence | Status |
|---|---|---|---|
| 1 | 16-Season Palette Separation | Mean nearest-color CIE76 Delta-E >= 15.0 across all 4 retuned pairs (`verify_palette_delta_e.py`). | Pass · automated |
| 2 | WCAG AA Swatch Contrast | Minimum label contrast >= 4.5:1 across all 16 Pocket Cards (`m03/output/qa.json`) and zero "Avoid" labels. | Pass · automated |
| 3 | Draping Studio Mobile & Calibration | Screen calibration check, 16-to-12 crosswalk badge, all 10 tie-breakers, and iOS/Android PNG save modal verified. | Pass · code + static |
| 4 | Gift Voucher Studio Export | Character-by-character URL wrapping, zero overlap at max lengths, print modal hidden, and WhatsApp copy fallback verified. | Pass · code + static |
| 5 | Diagnostic Guide & Prompt Vault | 13-page vector Diagnostic Guide + selectable-text Prompt Vault (clean Notion `.md`) verified via `pypdf`. | Pass · automated |
| 6 | Storefront Copy & 7-Day Fix-or-Refund | Zero internal draft notes, zero Canva/savings overclaims, and clear 7-Day Fix-or-Refund policy present. | Pass · source review |
| 7 | Google Sheets `/copy` Template | Run `build_2027_wardrobe_tracker.gs` in a fresh Google Sheet, test `C6` currency toggle, and verify `/copy` link in incognito. | Pending · live cloud |
| 8 | Notion Prompt Vault Template | Import `04_AI_Prompt_Vault_Notion_Import.md` to Notion, enable "Allow duplicate as template", and verify link. | Pending · live cloud |
| 9 | Hosted Web Apps & Drive Bundle | Deploy `dist/deploy_web/` (Netlify/Cloudflare) and upload `dist/google_drive_bundle/` ("Anyone with link: Viewer"). | Pending · live cloud |
| 10 | Master Portal & UK/EU Consent Checkout | Run `build_final_portal.py` + `package_release.py --check-live`; verify UK/EU immediate-supply checkbox and live test order. | Pending · live checkout |
