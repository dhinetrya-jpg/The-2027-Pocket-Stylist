# PERSONAL STYLE PROFILE SCHEMA

Implemented in `dist/deploy_web/js/shared_store.js` (`validateProfile`, `emptyProfile`, `updateProfile`, `linkColourResult`), verified by `31` Node unit tests (`tests/js/shared_store.test.js`) and Headless Chromium end-to-end tests (`tests/test_v3_upgrade_e2e.py`), and actively connected across `/app/`, `/draping-studio/`, `/blueprint/`, and `/planner/`.

---

## 1. Design Principles
- **Single Canonical Profile (`glowup.v3.profile`):** Every module reads and updates the same profile structure—zero duplicate competing profile copies.
- **Small & Bounded:** Wardrobe items (`glowup.v3.wardrobe`), shopping checks (`glowup.v3.shopping`), capsule slots (`glowup.v3.capsule`), and occasion plans (`glowup.v3.occasions`) live in separate `localStorage` keys so `glowup.v3.profile` stays under `4 KB`.
- **100% Optional & Privacy-Minimised:** No name, email, street address, birth date, or photograph field exists. Unknown/unset fields remain `null` or `[]` (never fabricated defaults). Any payload matching `data:image/`, `blob:`, `base64,`, `JFIF`, or `iVBORw0KGgo` is rejected.
- **Strict Schema Validation:** Unknown top-level or nested keys, out-of-range numbers, or non-enum values fail validation cleanly without modifying stored data.

---

## 2. JSON Schema (`glowup.v3.profile`, `schemaVersion: 1`)

```json
{
  "schemaVersion": 1,
  "profileId": "prof-m4k8x1-0a9f32",
  "createdAt": "2026-12-13T10:00:00.000Z",
  "updatedAt": "2026-12-13T10:15:00.000Z",
  "colour": {
    "resultId": "res-1765620000000",
    "primarySeason": "True Autumn",
    "alternativeSeason": "Warm Autumn",
    "undertone": "warm",
    "depth": "medium",
    "chroma": "soft",
    "contrast": "medium",
    "confidence": "Leaning"
  },
  "style": {
    "preferredStyles": ["relaxed tailoring", "minimal classic"],
    "lifestyle": ["hybrid office", "weekends"],
    "climate": "temperate"
  },
  "budget": {
    "currency": "GBP",
    "amount": 240
  },
  "fit": {
    "notes": "breathable natural fabrics"
  },
  "wardrobe": {
    "notes": "plenty of dark coats, looking for lighter warm tops"
  }
}
```

### Field Reference & Validation Constraints

| Field Path | Type | Allowed Values / Constraints | Default (Empty Profile) |
|---|---|---|---|
| `schemaVersion` | `integer` | Must equal `1` | `1` |
| `profileId` | `string` | Non-empty string, `1..64` chars, generated locally | `"prof-..."` |
| `createdAt` | `string` | ISO-8601 timestamp string | Current ISO timestamp |
| `updatedAt` | `string` | ISO-8601 timestamp string | Current ISO timestamp |
| `colour.resultId` | `string \| null` | ID of linked record in `glowup.v2.results` (`1..64` chars) or `null` | `null` |
| `colour.primarySeason` | `string \| null` | Exact match to one of the 16 seasons in `master_16_seasons.json` or `null` | `null` |
| `colour.alternativeSeason` | `string \| null` | Exact match to one of the 16 seasons in `master_16_seasons.json` or `null` | `null` |
| `colour.undertone` | `string \| null` | `"warm"`, `"cool"`, `"neutral"`, `"olive"`, `"unsure"`, or `null` | `null` |
| `colour.depth` | `string \| null` | `"light"`, `"medium"`, `"deep"`, `"unsure"`, or `null` | `null` |
| `colour.chroma` | `string \| null` | `"soft"`, `"medium"`, `"clear"`, `"unsure"`, or `null` | `null` |
| `colour.contrast` | `string \| null` | `"low"`, `"medium"`, `"high"`, `"unsure"`, or `null` | `null` |
| `colour.confidence` | `string \| null` | `"Clear"`, `"Leaning"`, `"Close call"`, or `null` | `null` |
| `style.preferredStyles` | `string[]` | Up to `8` non-empty trimmed strings, each `<= 40` chars | `[]` |
| `style.lifestyle` | `string[]` | Up to `8` non-empty trimmed strings, each `<= 40` chars | `[]` |
| `style.climate` | `string \| null` | Broad climate label (`<= 60` chars, e.g. `"temperate"`, `"warm-humid"`, `"cold-winter"`) or `null` | `null` |
| `budget.currency` | `string \| null` | 3-letter uppercase ISO currency code (`^[A-Z]{3}$`, e.g. `USD`, `GBP`, `EUR`, `CAD`, `AUD`, `CHF`, `GEL`) or `null` | `null` |
| `budget.amount` | `number \| null` | Finite number `0 <= amount <= 1,000,000,000` or `null` | `null` |
| `fit.notes` | `string` | Optional comfort/fabric/fit preferences, `0..500` chars | `""` |
| `wardrobe.notes` | `string` | Optional existing closet summary notes, `0..500` chars | `""` |

---

## 3. Cross-Module Reuse Matrix

| Consumer Module | Route | Fields Read | Fields Updated |
|---|---|---|---|
| **Central Dashboard & Profile Editor** | `/app/` | All profile sections | All profile sections via `#profileForm`; Unified Report via `buildReport()` |
| **Module 1: Colour Discovery Studio** | `/draping-studio/` | `colour.*` | `colour.*` when saving shortlist (`linkColourResult`), saving 4-Dimension Guide (`#saveAssessProfileBtn`), or selecting active entry in My Palette |
| **Module 2: Colour & Beauty Blueprint** | `/blueprint/` | `colour.primarySeason`, `colour.alternativeSeason`, `colour.confidence` | `colour.primarySeason`, `colour.alternativeSeason`, `colour.confidence` via `#saveSeasonToProfileBtn` |
| **Module 3: Shopping & Buy-or-Skip** | `/draping-studio/?tool=match` | `colour.primarySeason`, `budget.currency`, `budget.amount` (+ `glowup.v3.wardrobe`) | Writes matched/shortlisted items to `glowup.v3.shopping` |
| **Module 4: AI Stylist & Prompt Vault** | `/planner/?tab=prompts` | `colour.*`, `style.*`, `budget.*`, `fit.notes`, `wardrobe.notes` (+ owned closet summary) | Populates editable `#aiProfileArea` for manual copy-paste into external AI assistants |
| **Module 5: Capsule Wardrobe Builder** | `/planner/?tab=capsule` | `colour.primarySeason`, `style.climate`, `style.preferredStyles`, `style.lifestyle`, `budget.*` (+ owned closet items) | Saves capsule plan to `glowup.v3.capsule` |
| **Module 6: Closet Audit & Impulse Shield** | `/planner/?tab=closet` & `?tab=impulse` | `colour.primarySeason`, `budget.currency`, `budget.amount` | Writes inventory items to `glowup.v3.wardrobe` and reflection pauses to `glowup.v3.shopping` |
| **Module 7: Style & Occasion Planner** | `/planner/?tab=occasions` | `colour.primarySeason`, `style.climate`, `style.preferredStyles`, `fit.notes`, `budget.*` (+ owned closet items) | Saves occasion outfit plans to `glowup.v3.occasions` |
