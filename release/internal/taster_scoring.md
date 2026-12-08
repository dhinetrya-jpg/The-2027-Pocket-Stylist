# T14 Free Taster Scoring Specification

## 1. Design Principles
- **Five non-photo questions** evaluating three orthogonal axes:
  - **W (Temperature / Undertone):** Warm (`+`) vs. Cool (`-`)
  - **V (Value / Contrast Lightness):** Light (`+`) vs. Deep (`-`)
  - **C (Chroma / Clarity):** Clear/Bright (`+`) vs. Soft/Muted (`-`)
- **Zero skin-depth bias:** Skin depth is never asked and never mapped to `Deep Autumn` or `Deep Winter`. Every skin depth can reach any of the 4 families and all 16 sub-seasons.
- **No email gate by default**; zero network calls with user answers.

## 2. Question Weights (`[W, V, C]`)

| Question | Option 0 | Option 1 | Option 2 |
|---|---|---|---|
| **Q1 · Jewellery metal harmony** | Yellow gold / brass (`+2, 0, +1`) | Silver / platinum (`-2, 0, +1`) | Champagne / pewter (`0, 0, -1`) |
| **Q2 · White vs. cream drape** | Warm ivory / cream (`+2, +1, 0`) | Pure crisp white (`-2, -1, +1`) | Soft off-white / dove (`0, 0, -2`) |
| **Q3 · Feature contrast** | Delicate / airy (`0, +2, 0`) | Blended / velvety (`0, 0, -2`) | Defined / grounded (`0, -2, +1`) |
| **Q4 · Bright vs. muted energy** | Luminous brights (`0, +1, +2`) | Dusty / smoky / earthy (`0, 0, -2`) | Grounded jewel / burnished (`0, -2, 0`) |
| **Q5 · Everyday compliment family** | Coral / marigold / warm aqua (`+2, +1, +1`) | Terracotta / olive / ochre (`+2, -1, -1`) | Dusty rose / berry / cobalt (`-2, 0, 0`) |

## 3. Family & Sub-Season Routing
1. **Warm Hemisphere (`W > 0` or `W == 0 and V >= 1`):**
   - If `C >= 0 and V >= 0` → **Spring Family**:
     - `V >= 2` → `Light Spring` & `True Spring`
     - `C >= 2` → `Bright Spring` & `True Spring`
     - `W >= 4` → `Warm Spring` & `True Spring`
     - Else → `True Spring` & `Light Spring`
   - Else → **Autumn Family**:
     - `V <= -2` → `Deep Autumn` & `True Autumn`
     - `C <= -2` → `Soft Autumn` & `True Autumn`
     - `W >= 4` → `Warm Autumn` & `True Autumn`
     - Else → `True Autumn` & `Soft Autumn`
2. **Cool Hemisphere (`W < 0` or `W == 0 and V < 1`):**
   - If `C <= 0 or V >= 2` → **Summer Family**:
     - `V >= 2` → `Light Summer` & `True Summer`
     - `C <= -2` → `Soft Summer` & `True Summer`
     - `W <= -4` → `Cool Summer` & `True Summer`
     - Else → `True Summer` & `Cool Summer`
   - Else → **Winter Family**:
     - `V <= -2` → `Deep Winter` & `Cool Winter`
     - `C >= 3` → `Bright Winter` & `True Winter`
     - `W <= -4` → `Cool Winter` & `True Winter`
     - Else → `True Winter` & `Bright Winter`

## 4. Synthetic Distribution Verification
Tested automatically in `tests/test_release_suite.py` across all `3^5 = 243` synthetic answer combinations:
- All 4 families (`Spring`, `Summer`, `Autumn`, `Winter`) reachable.
- No single family exceeds `40%` of synthetic profiles.
- All 16 sub-seasons reachable as `sub1` or `sub2`.
