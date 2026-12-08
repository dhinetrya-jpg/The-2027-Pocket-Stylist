# v3 Audit-Fix Build & Verification Evidence (`docs/V3_EVIDENCE.md`)

- **Generated Automatically From Real Command Execution At:** `2026-12-07T18:15:01Z`
- **Automated Pipeline Run Result:** `PARTIAL / FAILED — SEE NON-ZERO COMMAND BELOW`
- **Live Deployment Status:** `STATIC GATES PASSED - NOT LIVE-TESTED` (Human deployment & live checks in `internal/live_check_checklist.md` and `internal/device_test_checklist.md` are required before claiming live verification.)

## 1. `python tools/audit_names.py --input internal_qa/v2_master_16_seasons_before_v3.json --output internal_qa/v3_before.json --label "T00 BEFORE v3 (v2 Audit Baseline)"` (exit code `0`)

```text
=== T00 BEFORE v3 (v2 Audit Baseline) (tools/audit_names.py) ===
Total colours: 640
Names containing an A1 colour/neutral/brown token: 468 (originals: 278/352, new: 190/288)
A1 validator mismatches: 163 (originals: 48, new: 115) [Audit heuristic B2: 71/131 new]
Mismatches by group: core_colors=28, extended_core_colors=41, accent_colors=63, power_neutrals=24, avoid_colors=7
Mismatches by season: True Spring=10, Warm Spring=10, Light Spring=12, Bright Spring=9, True Summer=11, Cool Summer=12, Light Summer=13, Soft Summer=6, True Autumn=11, Warm Autumn=7, Soft Autumn=6, Deep Autumn=7, True Winter=14, Cool Winter=15, Bright Winter=13, Deep Winter=7
All 128 neutrals: C* > 20 = 49, C* > 40 = 13
Original 96 neutrals: mean C* = 16.46, max C* = 44.43 [Audit B3: mean 16.5]
New 32 neutrals: C* > 20 = 19/32, C* > 25 = 19/32, C* > 40 = 9/32, mean C* = 32.59, max C* = 78.28 [Audit B3: 19/32 > 25, 9/32 > 40]
Saved JSON report -> C:\Users\Ajay Kumar\Documents\bidea\aicompanion\ver2\2027_Glow_Up_Kit_Wave1_Ready\internal_qa\v3_before.json
```

## 2. `python tools/apply_review.py` (exit code `0`)

```text
Review check complete: 288 swatch(es) pending/flagged, 16 guide(s) pending/flagged.
```

## 3. `python build_final_portal.py` (exit code `0`)

```text
Built START_HERE_2027_Glow_Up_Kit.pdf (236,630 B) and START_HERE_Mobile_9x16.pdf (236,654 B)

WARNING: support_email 'dhinetrya@gmail.com' uses free-mail domain 'gmail.com' � use a branded mailbox before scaling.
```

## 4. `python package_release.py` (exit code `1`)

```text
Assembled release/ship/ -> 129 files, 32,930,625 bytes (31.41 MB)

=== v3 RELEASE QUALITY GATES ===
[PASS] 1. Release & Ship Hygiene (B9 & Schemas)   | release/ship clean (129 files, web + customer_bundle only)
[PASS] 2. Palettes (16x40) & 32 Cards (>=24px)    | 16+16 PNGs (min 24px), min CIE76 14.86, WCAG 4.58:1
[PASS] 2B. Name-Hue, Neutral C*<=20 & F3 (A5)     | 0/640 name mismatches; 32/32 new neutrals C*<=20; 640/640 F3 matches
[PASS] 3. PDFs (A4/9:16, 2p Lookbooks & Hexes)    | Verified 23 vector PDFs
[PASS] 4. Privacy, Fonts, Offline & JS Budget     | 0 external assets; /free-taster/ precached; JS 50.4 KB gz
[PASS] 5. Zero 'private' & Zero Draft Leaks (B2/C4) | 0 'DRAFT'/'Internal Status'/'lawyer review' in web, bundle & ship
[FAIL] 5B. Gumroad Checkout & Mode Gate (G0�G4)   | Issues: ['G4a:draping-studio/index.html:buy_link_same_host:${giftHref}']
[PASS] 6. Delivery Parity: PDFs & ZIP (C8/G6)     | A4+9:16 PDFs & ZIP match all 7/7 config links (0 /sales/ dependency)
[PASS] 7. Cross-Asset Counts & Policy (C7)        | Synced (32 cards, 2p lookbooks, 40 colours)
[PASS] 8. Claim & Brand Linter (B5 & Gate 8)      | 0 prohibited claims, generalisations, or brand names
[WARN] 9. Support Mailbox Check (B4 / C10)        | Free-mail 'gmail.com' � warns by default, fails under --strict
[PASS] 10. Live URL Reachability (C1)             | STATIC GATES PASSED - NOT LIVE-TESTED (run tools/verify_live_links.py after deploy)
------------------------------------------------------------------------------------------
LAUNCH BLOCKED - FIX FAILING QA GATES ABOVE

WARNING: support_email 'dhinetrya@gmail.com' uses free-mail domain 'gmail.com' � use a branded mailbox before scaling.
```
