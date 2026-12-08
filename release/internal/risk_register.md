# Master Risk Register & v3 Independent Audit Remediation Tracker (`internal/risk_register.md`)

Updated for **Stage E (E2)** — Tracks both the **11 defects found in the independent v2 audit (`B1`–`B4`, `H1`–`H7`)** and the **36 commercial/operational launch risk factors**.

---

## 1. Independent v2 Audit Defects & v3 Remediation Status

| Audit ID | Defect Found in v2 Audit | Severity | v3 Code Remediation & Gate | Current Status |
|---|---|---|---|---|
| **B1** | All 6 Buy buttons linked to same-page anchors (`/sales/#checkout`, `/sales/#gift-checkout`); `checkout_url_*` pointed to `web_base_url`. | Blocker | Superseded by **Amendment 1 (`G0`–`G7`)**: Gumroad is Merchant of Record (`checkout_provider: "gumroad"`, `checkout_allowed_hosts: ["gumroad.com", "*.gumroad.com"]`, `sales_page_mode: "landing" | "off"`, `checkout_ready` removed). Missing/disallowed URLs render disabled `Opening soon` buttons (no `href`); Packager Gate 5B (`G4`) blocks same-host Buy links, non-Gumroad Buy hosts, and on-site payment claims; `G5` generates `internal/gumroad_listing_copy.md` + 3 PNGs; `G6` enforces 7-link standalone delivery parity. | **Code Fixed & Gated** (`HUMAN-REQUIRED G7.1–G7.3` to create 2 Gumroad products & paste real URLs) |
| **B2** | `71/131` (`54%`) colour-word new swatch names contradicted their hex (`"Turquoise Reef" #FF585D`, `"Royal Fuchsia" #369365`). | Blocker | Built `tools/color_names.py` (`A1` HSL hue + Lab `L*`/`C*` validator + `A2` deterministic name generator). Remediated all 288 new names + flagged originals -> **`0 / 640` mismatches** enforced by Packager Gate 2B (`A5`). | **Resolved & Gated** (`HUMAN-REQUIRED #4` colourist sign-off) |
| **B3** | `19/32` new `power_neutrals` had `C* > 25` (`9/32 > 40`, e.g. `"Oatmeal Cream" #CC4D2F`). | Blocker | Implemented `A3` undertone-hue Lab grid search (`C* <= 20`, `min DE00 >= 6.0` to original neutrals & each other, round-trip gamut `< 1.0 DE00`) + Packager Gate 2B (`C* <= 20`). | **Resolved & Gated** |
| **B4** | Customer `terms`, `privacy`, `licence` pages displayed `"Internal Status: DRAFT — lawyer review required"`. | Blocker | Stripped internal draft banner from customer pages (`tools/build_web_pages.py`); preserved internal copy in `release/internal/legal_drafts_internal.md`; added Packager Gate 5 scanning HTML/JS/JSON/PDF in `web`, `customer_bundle`, and `ship`. | **Resolved & Gated** (`HUMAN-REQUIRED #5` counsel review) |
| **H1** | Doubled crosswalk titles (`"True Winter (True Winter (12-Season Core))"`) on True Spring/Summer/Autumn/Winter. | High | Added `crosswalk_distinct_label()` across Full Cards, Quick Cards, Lookbooks, Studio, App Hub, and Free Taster (`B3`); tested across all 16 seasons. | **Resolved & Tested** |
| **H2** | Sales page made unsupported generalisations about `"Typical Free AI / Quiz Apps"`. | High | Rewrote `/sales/` table (`B5`) to state demonstrable facts about this kit only; added Claim Linter rule (`Gate 8`) blocking competitor generalisations. | **Resolved & Gated** |
| **H3** | Personal Gmail (`dhinetrya@gmail.com`) in `support_email` across pages and PDFs. | High | Expanded `FREE_MAIL_DOMAINS` (`gmail.com`, `outlook.com`, `yahoo.com`, `hotmail.com`, `icloud.com`, `proton.me`) to fail `--strict` (`B4`) + wrote `docs/BRAND_EMAIL_MIGRATION.md`. | **Gated & Documented** (`HUMAN-REQUIRED #3` branded mailbox) |
| **H4** | Closet Audit accepted `< 10` photos silently despite `10–30` spec. | High | Added `#closetMinConfirmBanner` (`"Add at least 10 photos for a useful audit"`) requiring explicit user confirmation before running `< 10` photos (`B6`). | **Resolved & Tested** |
| **H5** | `/free-taster/` missing from `sw.js` offline precache. | High | Added `./free-taster/`, `./whats-new/`, `./help/`, and WOFF2 fonts to `sw.js` `PRECACHE_URLS` (`< 12 MB`), bumped `glowup-v3-*` cache hash, and tested offline (`B7`). | **Resolved & Tested** |
| **H6** | Footer links (`28 px` tall) missed `44 x 44 px` touch target minimum. | High | Updated footer & inline link CSS across Studio, Sales/Legal/Help, Taster, and App Hub (`min-height: 44px; min-width: 44px; inline-flex`) + Playwright bounding-box audit (`B8`). | **Resolved & Tested** |
| **H7** | Deliverable root mixed `.venv`, `__pycache__`, scripts, and internal reports. | High | Packager (`B9`) builds clean `release/ship/` containing **only** `web/` (+ `manifest.json`) and `customer_bundle/`, printing file count & byte size and gating forbidden extensions/folders. | **Resolved & Gated** |

---

## 2. Commercial, Technical & Regulatory Risk Register (36 Factors)

| # | Failure Factor | Likelihood | Impact | Implemented Mitigation |
|---|---|---|---|---|
| 1 | Free colour quizzes reducing paid conversion | High | High | Free offline 60-second Taster funnel + factual kit specification table on `/sales/` (`B5`). |
| 2 | Seasonal colour social trend cooling | Medium | Medium | Evergreen capsule planner, Closet Audit, & Cost-Per-Wear tracker (`Sheets + .xlsx`). |
| 3 | Retail/beauty brand free colour tools | Medium | Medium | Brand-free shade families + partner co-branding support on `/free-taster/?partner=`. |
| 4 | Price anchor vs. cheap static PDFs | Medium | Medium | `$19` one-time payment bundling 8 interactive on-device browser tools + 32 cards + 16 lookbooks. |
| 5 | Inclusivity scepticism on brown/deep/olive skin | Medium | High | Dedicated Olive & Rich-Skin Calibration drapes, zero Deep-defaulting rules, and `D2` 20-volunteer (`>=8` olive/brown/deep) blind validation pack. |
| 6 | Platform fee & discovery squeeze | Medium | Medium | Editable platform fee calculator in `internal/kpi_sheet.xlsx` (`$16.60` net on `$19`). |
| 7 | Near-duplicate palettes or mismatched colour names | Low | High | `C1` 120-pair CIE76 `>= 12.0`, intra-season DE00 `>= 4.0`, `A1` `0/640` hue-name validator, `A3` neutral `C* <= 20`, and `D1` colourist review pack. |
| 8 | Thin self-guided instructions | Low | Medium | 7-page dense A4 Method Guide + Printable Calibration Card + Settle-It split-drape mode. |
| 9 | Multi-link onboarding friction | Medium | Medium | Installable `/app/` offline PWA hub + 7-link `START_HERE` PDF + `OPTIONAL_OFFLINE_BACKUP.zip`. |
| 10 | Google sign-in wall / no Google account | Medium | Medium | Standalone 6-tab Microsoft Excel (`.xlsx`) Wardrobe Tracker bundled alongside Google Sheets `/copy`. |
| 11 | Link sharing & bundle piracy | High | Low | `noindex` headers, personal-use licence, and link-rotation support via single `links.config.json`. |
| 12 | Misleading "private gift link" expectation | Low | High | Zero `"private"` wording in gift assets (`Gate 5`); separate gift checkout SKU documented. |
| 13 | One-and-done usage / buyer cool-off | Medium | Medium | Saved My Palette JSON, Closet Audit gap finder, and 9-part onboarding email templates. |
| 14 | Hardcoded edition title dating the product | Low | Medium | Config-driven `brand_name` and `edition_label` in `links.config.json`. |
| 15 | Unprofitable cold paid ads (`CPP > $16.60` net) | High | High | Hard `$16.00` CPP stop-loss gate in `kpi_sheet.xlsx` and `docs/POST_LAUNCH_RUNBOOK.md`. |
| 16 | TikTok Shop digital-goods restrictions | Low | High | Route via bio `/free-taster/` and external website checkout once `checkout_ready: true`. |
| 17 | Ad-account bans (shaming / before-after claims) | Medium | High | Automated `Gate 8` Claim Linter blocking `"sallow"`, `"tired"`, `"accurate"`, `"guarantee"`, `"diagnosis"`. |
| 18 | Creative fatigue | Medium | Medium | Multiple angles: Undertone metals, Settle-It split drape, Closet Audit score card, Gifting. |
| 19 | Single-creator bottleneck | Medium | Medium | Shareable Free Taster PNG card + affiliate UTM parameters (`?ref=`). |
| 20 | Social algorithm volatility | High | Medium | Owned opt-in email lifecycle + offline installable `/app/`. |
| 21 | Seasonal Q4/Q1 calendar shifts | Medium | Medium | Gift Voucher Studio (holidays/birthdays) + New Year Wardrobe Audit & Impulse Shield. |
| 22 | Thin per-unit dollar margin at `$19` | Medium | Medium | Optional `$9` brand-free Makeup Shade Family Directory order bump PDF. |
| 23 | Processor payout holds & cash-flow crunch | Medium | High | Daily ad spend capped to `1/7th` of cleared cash balance in `kpi_sheet.xlsx`. |
| 24 | Refunds & chargebacks threatening merchant account | Low | High | 7-Day Fix-or-Refund Promise + `< 5%` refund and `< 0.5%` chargeback circuit breakers (`E1`). |
| 25 | Self-linked or broken checkout buttons | Low | Critical | `B1` `checkout_ready` gate + `tools/verify_live_links.py` + regional mobile purchase checklist (`C3`). |
| 26 | Foreign currency & VAT/GST surprises | Medium | High | Multi-currency display + `"tax shown at checkout"` + `internal/accountant_pack.md` (`D3`). |
| 27 | Subscription-trap stigma in colour category | High | High | `"One payment, no subscription, no auto-renew."` across `/sales/`, `/terms/`, and `START_HERE` PDF. |
| 28 | UK/EU 14-day cooling-off, Quebec French & AU ACL | Medium | High | `policy.md` UK/EU & ACL notices + `internal/legal_review_pack.md` counsel questions incl. Quebec & Italy (`D3`). |
| 29 | GDPR / privacy complaint from photo uploads or fonts | Low | High | 100% on-device canvas processing, self-hosted WOFF2 fonts (`Gate 4`), zero third-party requests. |
| 30 | Trademark conflict on brand/kit name | Medium | High | `internal/trademark_domain_checklist.md` covering US, UK, EU/IT, CA, AU, CH, GE registers (`D3`). |
| 31 | Over-claiming or unverified testimonials | Low | High | `Gate 8` Claim Linter + consent-gated `/proof/` gallery (`E3` test with `consent: false`). |
| 32 | Free-mail support address hurting trust | Medium | Medium | `B4` `--strict` gate + `docs/BRAND_EMAIL_MIGRATION.md` (`HUMAN-REQUIRED #3`). |
| 33 | Support inbox overload | Medium | Medium | Offline-cached `/help/` troubleshooting centre + 1-business-day SLA runbook (`E1`). |
| 34 | Silent drift between local build and live CDN/Worker | Medium | High | `C2` `release/ship/web/manifest.json` + `tools/deploy_parity.py` SHA-256 verification. |
| 35 | Script-rendered Drive/Notion links giving false green | Medium | High | `C1` `tools/verify_live_links.py` marks Drive/Notion/Sheets `WARN: manual check required` (`C3`). |
| 36 | Shipping repo junk (`.venv`, `.py`, drafts) to buyers | Low | Critical | `B2` draft-leak gate + `B9` clean `release/ship/` containing only `web/` and `customer_bundle/`. |
