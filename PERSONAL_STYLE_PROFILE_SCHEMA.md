# Personal Style Profile Schema (implemented in Stage 2)

Implemented in `dist/deploy_web/js/shared_store.js` (`validateProfile`). Verified by unit tests (`tests/js/shared_store.test.js`). **No customer-facing screen uses it yet** (see `DATA_ARCHITECTURE.md` section 6).

## Principles
- One profile per device, stored under `glowup.v3.profile`. Wardrobe items are **not** inside it; they use `glowup.v3.wardrobe`.
- No name, email, address, birth date or photo fields exist. Image data is rejected anywhere in the profile.
- Colour fields reference an existing result in `glowup.v2.results`; that key is never modified.
- Unknown values are `null` or empty, never invented defaults.
- Unknown keys are rejected, not silently dropped.

## Profile (schemaVersion 1)
| Field | Type / allowed values |
|---|---|
| `schemaVersion` | `1` |
| `profileId` | random local string, max 64 characters |
| `createdAt`, `updatedAt` | ISO timestamp strings |
| `colour.resultId` | string (max 64) or `null` |
| `colour.primarySeason`, `colour.alternativeSeason` | one of the 16 season names or `null` (list is tested against `master_16_seasons.json`) |
| `colour.undertone` | `warm`, `cool`, `neutral`, `olive`, `unsure` or `null` |
| `colour.depth` | `light`, `medium`, `deep`, `unsure` or `null` |
| `colour.chroma` | `soft`, `medium`, `clear`, `unsure` or `null` |
| `colour.contrast` | `low`, `medium`, `high`, `unsure` or `null` |
| `colour.confidence` | `Clear`, `Leaning`, `Close call` or `null` (same labels as existing results) |
| `style.preferredStyles`, `style.lifestyle` | up to 8 strings, each up to 40 characters |
| `style.climate` | string up to 60 characters or `null` (broad description, no location) |
| `budget.currency` | 3-letter uppercase code or `null` |
| `budget.amount` | number 0 to 1,000,000,000 or `null` |
| `fit.notes`, `wardrobe.notes` | string up to 500 characters |

## Wardrobe item (inside `glowup.v3.wardrobe`, max 500 items)
`id`, `name` (required, max 60), `category` (`top`, `bottom`, `dress`, `outerwear`, `shoes`, `bag`, `accessory`, `jewellery`, `other`), `colourHex` (`#RRGGBB` or null), `colourName`, `price` (0 or more, or null), `currency` (3 letters or null), `wears` (whole number 0 or more, or null), `condition` (`new`, `good`, `worn`, `damaged`, `unknown`), `lastWorn` (real date `YYYY-MM-DD` or null), `decision` (`undecided`, `keep`, `restyle`, `repair`, `donate`, `sell`), `owned` (true/false), `shoppingPriority` (true/false), `notes` (max 200). Form-style strings such as `"100"` for price are converted to numbers; non-numeric text is rejected with a message.

## Behaviour on bad stored data
Unreadable or invalid data is reported, copied once to `<key>.corrupt-backup`, and only replaced when the customer next saves. Data from a newer schema version is never overwritten.
