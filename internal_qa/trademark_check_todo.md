# T24 Trademark, Brand-Name & Advertising Clearance Checklist (HUMAN-REQUIRED)

## 1. Why "Glow-Up" Must Not Be Relied Upon as Primary Brand Name
- Multiple third-party apps and beauty/styling products already use variations of **"Glow Up"** in the UK, EU, US, and Australia—including a mobile app named *"Glow Up"* that was the subject of a UK Advertising Standards Authority (ASA) ruling regarding appearance/filter advertising.
- Using *"Glow-Up"* as a standalone brand name creates both **Class 9 / Class 41 / Class 42 / Class 44 trademark collision risk** and **brand-search confusion** with unrelated subscription apps.
- **Scaffolding Implemented in Code:** All generators (`links.config.json`, `build_web_studios.py`, `build_web_pages.py`, `build_documents.py`, `build_final_portal.py`) now read `brand_name` (`"Capsule Glow Studio"` placeholder—replace once cleared!) and `edition_label` (`"2027 edition"`) from `links.config.json`. Changing your brand or year takes a single edit in `links.config.json` + `python build_all.py`.

## 2. Human Trademark Search Steps Before Paid Scale
1. **USPTO (US — TESS / Trademark Search):** Search Classes `009` (downloadable digital publications/software), `041` (online non-downloadable styling guides), and `042` (browser web tools).
2. **UKIPO (UK):** Search Classes `9`, `41`, `42`, `45` (personal wardrobe styling information).
3. **EUIPO (TMview — EU & Italy):** Search across all EU member states + WIPO Madrid designations.
4. **CIPO (Canada), IP Australia, IGE/IPI (Switzerland):** Verify zero conflicting registered marks in Classes `9` / `41` / `45`.
5. **Domain & Social Handle Check:** Secure matching `.com` (plus `.co.uk` / `.eu` if scaling regionally) and set up a branded mailbox (`support@yourbrand.com`) to replace `dhinetrya@gmail.com` in `links.config.json`.
