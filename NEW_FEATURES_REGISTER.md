# New Features Register

Only features that exist in code are listed. Status uses the same terms as the existing register.

| ID | Feature | Status | Evidence | Limitation |
|---|---|---|---|---|
| NF-01 | Shared Personal Style Profile store (`glowup.v3.profile`) | **Library verified; not yet visible to customers** | 28 Node unit tests; real-Chromium check (save, reload, persist) | No screen uses it yet. Dashboard and editing UI come in Stage 7. |
| NF-02 | Separate wardrobe store (`glowup.v3.wardrobe`, max 500 items) | **Library verified; not yet visible to customers** | Same tests | No inventory screen yet (Stage 5). |
| NF-03 | Link profile to an existing saved colour result | **Library verified; not yet visible to customers** | Unit tests and real-browser check; `glowup.v2.results` stayed byte-identical | Needs a button in Module 1 (Stage 3). |
| NF-04 | Safe cost-per-wear calculation | **Library verified** | Unit tests for normal, zero, blank, invalid and missing price | Not yet shown in any customer screen. The `.xlsx` has its own separate formulas (see BUG-06 to BUG-08). |
| NF-05 | Export, import and reset of profile and wardrobe | **Library verified; not yet visible to customers** | Unit tests: round trip, atomic import, refuses overwrite without confirmation, reset keeps colour results unless asked | Import does not restore colour results. No buttons yet. |
| NF-06 | Report service (only completed sections) | **Library verified; not yet visible to customers** | Unit tests including HTML escaping and empty-data behaviour | Covers colour direction, preferences, budget, closet summary, shopping priorities only. Capsule, occasion and audit-decision sections do not exist yet. |
| NF-07 | Corrupt and newer-version data protection | **Library verified** | Unit tests: backup copy, no silent overwrite | Customer-facing warning messages not written yet. |

## Not built yet (from the master prompt)
Dashboard, Modules 1 and 2 upgrades, Buy-or-Skip, Capsule Builder, web Closet Audit inventory and Impulse Shield, Occasion Planner, enriched Prompt Vault, unified downloadable report screen, progress tracking.
