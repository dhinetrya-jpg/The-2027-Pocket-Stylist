# KNOWN ISSUES & LIMITATIONS REGISTER

This document records **all resolved baseline defects** and **all remaining technical, content-review, environment, and commercial limitations** as of release build verification. Nothing is hidden or silently suppressed.

---

## 1. Baseline Bugs Resolved During Upgrade

| ID | Description | Status | Resolution |
|---|---|---|---|
| **BUG-01** | `package_release.py` Gate 5B false-failed on `${giftHref}` inside `<script>` in `draping-studio/index.html` (`LAUNCH BLOCKED`) | **RESOLVED** | Studio gift CTA pre-rendered in Python (`tools/build_web_studios.py`); `<script>` blocks stripped before DOM link regex scan in `package_release.py`. |
| **BUG-02** | `tools/build_web_pages.py` threw `FileNotFoundError` on `internal_qa/india_not_in_scope.md` in isolated directory builds (`test_v3_g0_g4`) | **RESOLVED** | Added `(root / "internal_qa").mkdir(parents=True, exist_ok=True)` in `tools/build_web_pages.py`. |
| **BUG-04** | `/app/` had `367px > 360px` horizontal overflow on `360x780` mobile viewport | **RESOLVED** | Responsive `minmax(min(100%, ...), 1fr)` grids + `overflow-wrap: anywhere` in `tools/build_pwa.py`; verified `0px` overflow across `360/390/768/1280`. |
| **BUG-05** | `/gift-studio/` had `0` header/footer navigation links | **RESOLVED** | Added `>=44x44px` header link and full footer navigation across `/gift-studio/`. |
| **BUG-06** | `.xlsx` `START & SETUP` `Average Cost-Per-Wear` averaged only `G2:G6` instead of `G2:G500` | **RESOLVED** | Updated to `IFERROR(AVERAGE('CLOSET AUDIT'!G2:G500),0)` in `tools/build_tracker_xlsx.py`. |
| **BUG-07** | `.xlsx` threw `#DIV/0!` when sample rows were cleared and `#VALUE!` if text was entered in `Times Worn` | **RESOLVED** | Wrapped dashboard ratios in `IFERROR(...,0)` and hardened row CPW formulas with `ISNUMBER` checks across rows `2..200`. |
| **BUG-08** | `.xlsx` lacked pre-filled formula rows beyond row 6/7, `styles.xml`, dropdown `<dataValidations>`, frozen panes, and palette protection | **RESOLVED** | Added `xl/styles.xml`, pre-filled rows `2..200`, `<dataValidations>` on tabs 1–5, frozen headers, column widths, and `<sheetProtection>` on `PALETTE REFERENCE`. |

---

## 2. Remaining Known Limitations & Open Items

### A. Developer Environment Issue (Non-Customer-Facing)
- **BUG-03 — Copied `.venv/` Directory Points to Old Path (`LOW` / Dev-Only):**
  - **Details:** The untracked local `.venv/` folder in the workspace was copied from an earlier folder (`ver2/...`) with `include-system-site-packages = false` and lacks `Pillow`, `pypdf`, and `playwright` in `.venv/Lib/site-packages`.
  - **Impact on Customer Deliverable:** **None.** `.venv/` is excluded from Git and excluded from `release/` and `release/ship/`.
  - **Workaround:** Run builds and tests with system Python 3.12 (`python build_all.py`) or recreate `.venv` cleanly (`python -m venv --clear .venv && .venv\Scripts\pip install pillow pypdf playwright`).

### B. Product Architecture Limitations (By Design — Disclosed to Customers)
1. **Device-Local Persistence Only (No Cloud Account Sync):**
   - Saved results (`glowup.v2.results`) and v3 workspace records (`glowup.v3.*`) live in the customer's browser `localStorage` on one device. Switching devices or clearing browser storage does not transfer data automatically. Mitigated by **Export Full Backup (.json)** and **Import Backup (.json)** in `/app/` (plus My Palette JSON export in `/draping-studio/`).
2. **Photo-Based Colour Exploration Limitations:**
   - Phone camera auto-white-balance, indoor bulbs, shadows, retailer photo retouching, fabric sheen/texture, and uncalibrated consumer screens affect perceived colour. Mitigated by the Linear-RGB Lighting Fix tool, 7x7 patch quality analyzer warnings, honest uncertainty handling in the 4-Dimension Guide (`Close call` shortlists), and clear daylight verification guidance.
3. **Offline Asset Scope:**
   - Core interactive studios (`/`, `/app/`, `/draping-studio/`, `/blueprint/`, `/planner/`, `/gift-studio/`, `/free-taster/`, `/whats-new/`, `/help/`) are precached immediately on first `/app/` visit (`1.19 MB`). The 32 PNG swatch cards and 16 PDF lookbooks under `/assets/` are lazy-cached upon first open so initial install stays fast, and external links (Google Drive folder, Google Sheets `/copy`, Notion Prompt Vault, external AI chat tools) require internet access.
4. **Impulse Shield Timer Is Passive (No Background Push Notifications):**
   - Consistent with zero-permission, zero-server privacy design, 24h/48h Impulse Shield timers store an ISO timestamp locally and display remaining reflection hours when `/planner/?tab=impulse` or `/app/` is opened rather than requesting OS push notification permissions.
5. **Browser `MediaRecorder` Codec Matrix for 9:16 Drape Reveal Video:**
   - Desktop/Android Chromium and Firefox record `video/webm` (`VP9`/`VP8`), while Safari 14.5+ on macOS/iOS negotiates `video/mp4` (`avc1`) where canvas `captureStream` + `MediaRecorder` are enabled. Older iOS builds or restricted social in-app webviews (Instagram/TikTok) that lack `MediaRecorder` or supported codecs automatically fall back to a `1080x1920` split-screen PNG plus 4 keyframe PNGs with a clear notice (`"Video isn't supported on this browser — here are share-ready images instead."`). Physical iPhone Safari verification remains part of `QA-01` before scaling paid social campaigns.

### C. Specialist Review & Owner Configuration Blockers Before Scaling Paid Ads
1. **REVIEW-01 — Human Colourist Review Pending on 288 Extended Swatches & 16 Guides (`REQUIRES PROFESSIONAL REVIEW`):**
   - All 640 swatches pass automated mathematical gates (`0/640` hue-name mismatches, `32/32` new neutrals $C^* \le 20$, intra-season $\Delta E_{00} \ge 4.12$, WCAG contrast $\ge 4.58:1$), **but** the 288 v2-added swatches and 16 `season_guides.json` records still have `review_status: "pending"`. Running `python tools/apply_review.py --require-review` intentionally blocks until a human specialist reviews `release/internal/palette_review.xlsx` and imports approvals.
2. **REVIEW-02 — Blind 20-Person Human Validation Protocol Not Yet Executed (`REQUIRES PROFESSIONAL REVIEW`):**
   - Scoring tooling (`tools/score_validation.py`) and protocol (`internal/validation_protocol.md`) are built and unit-tested, and `/proof/` enforces `consent === true` (rendering an honest empty callout today), but real human participant sessions and signed consent releases have not yet been collected.
3. **REVIEW-03 — Multi-Jurisdiction Legal & Tax Review (`REQUIRES PROFESSIONAL REVIEW`):**
   - Customer legal pages (`/privacy/`, `/terms/`, `/licence/`) and `internal/legal_review_pack.md` + `internal/accountant_pack.md` are prepared, but qualified legal/tax review is required across target markets (US, UK, EU/Italy, Canada incl. Quebec language/consumer rules, Australia ACL, Switzerland, Georgia), plus trader identity disclosures where legally mandated.
4. **CONFIG-01 — Blank Gumroad Checkout URLs (`REQUIRES OWNER ACTION`):**
   - `checkout_url_global` and `checkout_url_gift` in `links.config.json` are intentionally `""` so buy buttons safely render disabled `Opening soon` controls until the owner creates the live Gumroad products and pastes verified `https://*.gumroad.com/...` URLs.
5. **CONFIG-02 — Free-Mail Support Address (`REQUIRES OWNER ACTION`):**
   - `support_email` in `links.config.json` is currently `"dhinetrya@gmail.com"`, which triggers Gate 9 `[WARN]` and fails `--strict`. Owner should switch to a custom branded domain mailbox before scaling paid traffic (`docs/BRAND_EMAIL_MIGRATION.md`).
6. **QA-01 — Physical Safari/iOS, Android & Desktop Firefox Manual Verification (`REQUIRES OWNER ACTION`):**
   - Automated Playwright verification ran in Headless Chromium across `360/390/768/1280` viewports; physical iPhone/iOS Safari, Android Chrome, and Firefox checks in `internal/device_test_checklist.md` and post-deploy `python tools/verify_live_links.py` in `internal/live_check_checklist.md` must be completed by the owner on the live deployed URL.
