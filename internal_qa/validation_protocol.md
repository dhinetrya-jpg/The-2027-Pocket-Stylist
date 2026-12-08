# Real-Face Blind Validation Protocol (`internal_qa/validation_protocol.md`)

Task **D2** — Human-executed blind validation study required before scaling paid acquisition or publishing accuracy-related learnings.

---

## 1. Cohort Composition & Inclusivity Quotas

- **Minimum Sample Size:** **20 adult (`18+`) volunteers** who have signed `internal/consent_form.md`.
- **Mandatory Skin-Depth Representation:** At least **8 of the 20 volunteers (`>= 40%`)** must have **olive, warm brown, or rich deep skin tones** (`skin_depth_group` in `{olive_medium, warm_brown, deep_rich}`), alongside `fair` and `light_medium` volunteers, plus volunteers with dyed hair and natural silver/grey hair.

## 2. Standardised Photo Rules

1. **Lighting:** Stand `2–3 feet` facing an open daytime window (indirect natural daylight; **all** indoor bulbs switched off).
2. **Camera Setup:** Zero beauty filters, portrait relighting, bronzer, or opaque lip colour. Tap-and-hold on the cheek to lock camera exposure (`AE/AF Lock`). Pull dyed hair back with a neutral headband.
3. **Reference Shots:** Capture two photos at the exact same position: (a) bare collarbone, and (b) holding the printed `06_Printable_Calibration_Card.pdf` flat below the chin without glare.

## 3. How to Run the Studio Result (Unassisted Volunteer Run)

1. Volunteer opens `/draping-studio/` on their own phone or laptop (offline-capable, zero upload).
2. Uploads the window selfie; if indoor cast was present, optionally samples the grey patch in `Fix photo lighting`.
3. Completes **Tab 1 (Undertone & Metals)** -> **Tab 2 (Inclusive Calibration)** -> **Tab 3 (All 16 Seasons)** -> **Tab 5 (Settle It)** on their top two candidates.
4. Records in `internal_qa/validation_scoring_template.csv`:
   - `studio_top_season` (e.g., `Cool Summer`)
   - `studio_runner_up` (e.g., `True Summer`)
   - `studio_family` (`Spring` | `Summer` | `Autumn` | `Winter`, derived from `studio_top_season`)
   - `minutes_to_complete`

## 4. Blind Independent Analyst Scoring

1. **2 to 3 independent trained colour analysts** inspect the exact same two daylight photos per volunteer.
2. **Strict Blindness:** Analysts **do not** see the volunteer's `studio_top_season`, `studio_runner_up`, or each other's ratings until their CSV columns (`analyst1_*`, `analyst2_*`, `analyst3_*`) are locked.
3. **Consensus Rule:** Record the majority season family in `panel_consensus_family` (and `panel_consensus_subseason` where 2+ analysts agree; if split 3 ways, log `"split"` and review tie-breaker notes).

## 5. Scoring Command & Pass Threshold

Run the deterministic scorer:

```powershell
python tools/score_validation.py --input internal_qa/validation_scoring_template.csv
```

- **Primary Pass Line:** **Season-family agreement >= 80%** (volunteer's studio family / 2-season shortlist vs. `panel_consensus_family`), reported overall and split by `skin_depth_group`.
- **Reported Separately:** Exact sub-season agreement (Top-1 and Top-2 shortlist) and full `4 × 4` family confusion matrix.

## 6. Consent, Privacy & 30-Day Deletion Rule

- Raw volunteer photos are stored only in an access-restricted folder for the blind analyst panel and **must be permanently deleted within 30 days** of scoring (`photo_deletion_due_date`), unless the volunteer separately ticked the `web/proof/` public gallery opt-in on `internal/consent_form.md`.
