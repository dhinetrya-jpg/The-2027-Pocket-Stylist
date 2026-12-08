# One-Page Design Note: `palette_twins` (Flag Off: `"palette_twins": false`)

> **Status:** Optional post-R2.2 design note only (`config/features.json -> "palette_twins": false`). Do not implement until all Section 9 gates and live device checks are green.

## 1. User Problem & Goal
Two people shopping together (sisters, mother & daughter, bridal party, or a single buyer bridging two close sister palettes) want to see which colours work harmoniously for **both** palettes—for shared scarves/coats, coordinated group photos, or a 2-season bridge capsule.

## 2. Proposed On-Device Architecture
- **Inputs:** Two `<select>` dropdowns (`Season 1` and `Season 2`, defaulting to the user's saved `season` and `runnerUp` from `glowup.v2.results`).
- **Deterministic CIEDE2000 Overlap Algorithm (uses `GlowColor.ciede2000Lab`):**
  - Evaluates all `36 x 36 = 1,296` non-caution swatch pairs between `Season 1` and `Season 2`:
    1. **Shared Twin Shades (`CIEDE2000 <= 6.0`):** Swatches that count as *In Palette* for both seasons simultaneously.
    2. **Harmonious Bridge Shades (`6.0 < CIEDE2000 <= 10.0`):** Midpoint Lab swatches (`0.5 * Lab_A + 0.5 * Lab_B`) that sit within `<= 6.0` of both palettes and stay `> 8.0` away from both seasons' `caution_colors`.
    3. **Complementary Photo Pairings:** Pairs of outfits (`Swatch A` on Person 1 + `Swatch B` on Person 2) sharing matched chroma/value balance for wedding or family photos.
- **Export:** Single `1080 x 1350` Shared Shopping Card PNG (swatches, names, and hexes only; zero photos).

## 3. Privacy, Accessibility & Performance Guardrails
- Pure synchronous math over `1,296` Lab pairs executes in `< 3 ms` in JavaScript with zero network calls and zero new dependencies.
- Every overlap chip displays both season names, swatch names, `#HEX` codes, and `ΔE00` distance (`>= 12 px` text, `>= 44 px` tap targets).
