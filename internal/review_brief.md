# Colour-Analyst Review Brief (`internal/review_brief.md`)

**Scope:** `640` seasonal palette swatches (`16 seasons × 40 colours`) + `16` Hair, Makeup, Gemstone & Outfit Board guides  
**Files Provided:** `internal/palette_review.xlsx` (3 sheets) or `internal/palette_review.csv`, plus the 32 PNG Pocket Cards and 16 2-Page Lookbook PDFs  
**Estimated Review Time:** `3.5 to 5 hours`

---

## 1. Purpose

Before removing `"pending"` review status for scale, an experienced human colour analyst reviews every generated swatch, colour name, and styling guide row to confirm visual seasonal harmony across all 16 palettes.

## 2. Reviewer Qualification

The reviewer must be a practising personal colour analyst with demonstrated experience draping clients across **fair, light-medium, olive (cool and warm olive), warm brown, and rich deep complexions** in natural daylight.

## 3. Mandatory Ground Rules

1. **Never default brown or deep skin to Deep Autumn or Deep Winter:** Any skin depth can suit Light, Soft, Bright, Warm, Cool, True, or Deep seasons.
2. **Positive, non-shaming wording only:** Use *"style with caution"* or *"wear with a neckline buffer"* — never *"avoid"*, *"makes you look tired"*, or *"sallow"*.
3. **Zero commercial brand names or salon chemical formulas:** Keep makeup to general shade families (e.g., *"sheer peach-coral balm"*) and hair notes to visual tonal reflections (never developer volumes, bleach levels, or dye box numbers).
4. **Name-to-hue honesty (`<= 28` characters):** Every suggested swatch name must match its actual hex hue, stay unique across all 640 swatches, contain no digits, and be at most `28` characters. New power neutrals (`power_neutrals` rows 7–8 per season) must keep CIE Lab chroma `C* <= 20`.

## 4. Step-by-Step Rating Instructions

1. **Sheet 1 — `Palette Review (640)`:**
   - Inspect each row alongside that season's `*_Full_Card.png`.
   - Fill Column **M** (`Belongs to this season`): `Yes`, `No`, or `Unsure`.
   - Fill Column **N** (`Name fits colour`): `Yes` or `No`.
   - If you mark `No` or `Unsure`, optionally enter a replacement `#RRGGBB` in Column **O** (`Suggested hex`), a replacement name (`<= 28` chars) in Column **P** (`Suggested name`), and your note in Column **Q** (`Comment`).
2. **Sheet 2 — `Guides Review (16)`:**
   - Review the 4 guide sections per season (`Hair Shades & Salon Brief`, `Makeup Shade Families`, `Gemstones, Metals & Frames`, `4 Outfit Boards`) against Page 2 of each Lookbook PDF.
   - Fill Column **E** (`Decision`): `Approve`, `Change`, or `Remove`, with revision notes in Column **F** (`Comment`).
3. **Sheet 3 — `Summary`:**
   - Confirm all 640 palette rows and 64 guide rows have ratings recorded, save the file, and return it so engineering can run `python tools/apply_review.py --input <returned_file>`.
