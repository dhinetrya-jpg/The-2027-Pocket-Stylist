# F9 Specification: Human Second-Opinion / Assisted Shortlist Review (`human_review: false`)

> **Feature Flag Status:** `config/features.json -> "human_review": false` (Specification & disabled UI placeholder only; do NOT enable intake or payment until staffing, legal sign-off, and 30-day auto-deletion storage are operational.)

## 1. Intake Fields & Explicit Photo Consent
1. **Order Reference & Buyer Email** (for delivery of written shortlist note).
2. **Three Daylight Calibration Photos** (all taken 2–3 ft facing indirect daytime window light with indoor bulbs off and camera exposure locked):
   - Photo A: Neutral white/grey paper or white tee near collarbone.
   - Photo B: Warm drape (peach, terracotta, or gold fabric) vs. Cool drape (rose, berry, or silver fabric).
   - Photo C: Lighter/softer fabric vs. Deeper/clearer fabric.
3. **Personal Comfort Note** (colours the buyer loves wearing + any cultural/workwear requirements).
4. **Mandatory Unticked Photo-Processing Consent Checkbox:**
   - *"I consent to submitting my daylight drape photos solely for a one-time human-assisted shortlist review using this kit's styling method. I understand this is an assisted styling opinion (not a professional analysis or clinical assessment), and that all uploaded photos are permanently deleted within 30 days of delivery."*

## 2. Reviewer Rubric (Standardized 4-Part Check)
- **Step 1 — Photo Quality & Lighting Gate:** Verify indirect window light, absence of heavy colour cast or beauty filters, and consistent exposure across shots. If unusable, request 1 free retake within 24 hours rather than guessing.
- **Step 2 — Three Tie-Breaker Checks:**
  1. *Temperature Check:* Warm gold/apricot vs. cool silver/berry jawline & lip harmony.
  2. *Value & Contrast Check:* Airy pastel vs. grounded deep shade at locked exposure (*any skin depth can suit any season; never default brown or deep skin to Deep Autumn or Deep Winter*).
  3. *Chroma Check:* Clear/luminous hue vs. muted/softened hue.
- **Step 3 — Shortlist & Confidence Assignment:** Record Primary Season Family, Top Sub-Season, Close Sister Runner-Up, and Confidence (`Clear` / `Leaning` / `Close call`).
- **Step 4 — Practical Action Notes:** Highlight 4 collar-level Core Shades, 2 Power Neutrals, metal finish, and 1 daylight fabric/lip confirmation test.

## 3. Customer Response Template (Mandatory Disclosure)
```text
Subject: Your Assisted Season Shortlist Note — {{order_id}}

Hi {{first_name}},

Thank you for sharing your daylight calibration photos!

Disclosure: This is an assisted review by a person using this kit's method; not a professional analysis.

- Primary Season Candidate: {{top_season}} ({{family}} Family · 12-Season Match: {{crosswalk_12}})
- Close Sister / Runner-Up: {{runner_up}}
- Shortlist Confidence: {{confidence}} (Clear / Leaning / Close call)

Three Tie-Breaker Observations:
1. Undertone & Metals: {{check_1_note}}
2. Value & Contrast (All-Skin-Depth Check): {{check_2_note}}
3. Clarity vs. Softness: {{check_3_note}}

How to Confirm in Natural Daylight:
Hold a {{swatch_a}} top and a {{swatch_b}} top near your collarbone facing an open daytime window—and remember your personal preference always counts.

Privacy Confirmation: Your submitted photos are scheduled for automatic permanent deletion on {{deletion_date_30d}} (within 30 days) or immediately upon reply request.
```

## 4. Operational Guardrails
- **SLA:** Written response delivered within **48 hours** of valid photo submission.
- **Daily Capacity Cap:** Hard cap of **10 reviews/day per reviewer**; auto-hide/disable slot when queue reaches `2x` daily capacity (`20` open tickets).
- **Data Retention:** Automated 30-day hard deletion of all submitted photos (or immediate deletion on buyer request).
