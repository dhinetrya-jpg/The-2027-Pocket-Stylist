# Personal Style Profile Schema (design, Stage 2)

**Status: DESIGN ONLY. Not yet implemented in code.** Nothing in the shipped product reads or writes this structure yet. This document will be updated to match the real implementation when it is built.

## Principles
- One profile per device. Every field is optional except the structural ones (`schemaVersion`, `profileId`, `createdAt`, `updatedAt`).
- No names, emails, addresses, dates of birth or photos. Photos are never stored.
- Colour fields come from the existing season results (`glowup.v2.results`). The profile references them; it does not duplicate them.
- Unknown values are `null`, never invented defaults.

## Proposed storage key
`glowup.v3.profile` (new). The existing key `glowup.v2.results` is **unchanged** and remains the source of truth for colour results.

## Proposed structure (schemaVersion 1)
| Field | Type | Notes |
|---|---|---|
| `schemaVersion` | integer | `1` |
| `profileId` | string | random local ID, not derived from personal data |
| `createdAt`, `updatedAt` | ISO string | |
| `colour.resultId` | string or null | ID of an entry in `glowup.v2.results` |
| `colour.primarySeason` | one of the 16 season names or null | copied for convenience |
| `colour.alternativeSeason` | season name or null | |
| `colour.undertone` | `warm`/`cool`/`neutral`/`olive`/`unsure` or null | customer-selected |
| `colour.depth` | `light`/`medium`/`deep`/`unsure` or null | |
| `colour.chroma` | `soft`/`medium`/`clear`/`unsure` or null | |
| `colour.contrast` | `low`/`medium`/`high`/`unsure` or null | |
| `colour.confidence` | `Clear`/`Leaning`/`Close call` or null | same labels as existing results |
| `style.preferredStyles` | string[] | max 8, max 40 chars each |
| `style.lifestyle` | string[] | |
| `style.climate` | string or null | broad only, no location |
| `budget.currency` | ISO 4217 code or null | |
| `budget.monthlyOrSeasonal` | number or null | |
| `fit.notes`, `wardrobe.notes` | string (max 500) | |

## Validation rules (to implement)
- Reject any string containing image data (reuse the existing forbidden-image pattern).
- Reject unknown keys; clamp string lengths; enums must match exactly.
- A corrupt or newer-version payload must never overwrite stored data: keep the old value and show a clear message.

## Not decided yet (needs owner input)
- Whether wardrobe items live inside the profile or in a separate `glowup.v3.wardrobe` key (recommended: separate, to keep the profile small).
