# T24 Evergreen Rename & 2027–2028 Product Roadmap

## 1. Architectural Tokenisation (Already Live)
All hardcoded `"2027"` title locks have been replaced in the source generators with two config tokens in `links.config.json`:
- `"brand_name"` (e.g., your cleared studio brand name)
- `"edition_label"` (currently `"2027 edition"`, switchable in 10 seconds to `"Evergreen Edition"` or `"2028 Edition"`)

## 2. Staged Rename & Refresh Schedule

| Window | Edition Label in `links.config.json` | Focus & Actions |
|---|---|---|
| **Dec 2026 – Jan 2027** | `"2027 edition"` | Holiday gifting window (through 24 Dec), Boxing Day / New Year wardrobe reset (26 Dec – 31 Jan), Epiphany gifting in Italy (6 Jan). Validate first 100 sales gates. |
| **Feb 2027 (Evergreen Switch)** | `"Updated Evergreen Edition"` | Drop year-dated headline emphasis so spring/bridal/Mother’s Day buyers never feel the kit is "only for January". Update `edition_label` in `links.config.json` and run `python build_all.py`. |
| **May – Sep 2027** | `"2027–2028 Edition"` | Launch approved Italian (`i18n/it.json`) edition after native speaker sign-off; roll out beauty/bridal partner white-label taster (`?partner=`). |
| **Nov 2027 (2028 Refresh)** | `"2028 edition"` | Update tracker start year floor, send free refresh email (`09_2028_edition_refresh.txt`) to opted-in past buyers with optional seasonal lookbook add-on. |
