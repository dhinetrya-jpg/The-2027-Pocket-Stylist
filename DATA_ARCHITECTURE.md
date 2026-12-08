# Data Architecture (as implemented at end of Stage 2)

This describes what exists in the code today. Features planned for later stages are listed separately and clearly marked as **not implemented**.

## 1. Where data lives
All data is stored in the customer's own browser (`localStorage`) on one device. There is no backend, account, database or cloud synchronisation. Photos are processed in memory and are never stored or uploaded.

| Key | Owner file | Content | Status |
|---|---|---|---|
| `glowup.v2.results` | `dist/deploy_web/js/studio_v2_tools.js` | Up to 20 colour shortlist results (`schemaVersion: 2`) | Existing. **Unchanged.** |
| `glowup.v3.profile` | `dist/deploy_web/js/shared_store.js` | One Personal Style Profile (`schemaVersion: 1`) | New in Stage 2 |
| `glowup.v3.wardrobe` | `dist/deploy_web/js/shared_store.js` | Wardrobe items, max 500 (`schemaVersion: 1`) | New in Stage 2 |
| `<key>.corrupt-backup` | `shared_store.js` | Raw copy of an unreadable profile or wardrobe, kept once | New in Stage 2 |

The wardrobe is deliberately a **separate key** from the profile, so the profile stays small and one cannot corrupt the other.

## 2. Rules the shared store enforces (verified by 28 unit tests)
- `glowup.v2.results` is only ever **read**, never written, migrated or deleted by default. Tests confirm the stored text is byte-identical after every operation.
- The profile links to a saved colour result by ID and copies the season, alternative season and confidence. The result itself is not duplicated into a second competing record.
- Every write is validated first. Invalid input is rejected with a message and nothing is saved.
- Unknown fields, values outside the allowed lists, and any text containing image data (`data:image/`, `blob:`, `base64,`, JPEG/PNG headers) are rejected.
- Corrupt or invalid stored data is reported, copied to a backup key once, and never silently discarded. Data written by a newer schema version is never overwritten.
- If storage is blocked or full, the store reports it (`isPersistent() === false` or `storage_write_failed`) instead of failing silently. When storage is blocked, data lives in memory only and is lost on reload; the interface must say so.
- Export produces one readable JSON file. Import validates the **whole** file first and writes nothing if any part is invalid. Import refuses to overwrite existing data unless `{ replace: true }` is passed after the customer confirms.
- Reset removes the profile, wardrobe and backups. It removes colour results only when called with exactly `{ includeColourResults: true }`.

## 3. Cost per wear
`price / wears`. If wears is 0, blank or not a whole number, the full price is returned and flagged `unworn-full-price` (same convention as the tracker spreadsheets). No price or a negative price returns no value. It never divides by zero.

## 4. Report service
`buildReport` returns only sections that have real data (colour direction, wardrobe preferences, budget, closet summary, shopping priorities). Empty data produces "No completed sections yet", not placeholder text. Output can be plain text or escaped HTML. Capsule plan, closet audit decisions beyond the summary, and occasion plans are **not** report sections yet because those modules do not exist.

## 5. Limits customers must be told about (for Stage 7 interface copy)
- Data is per device and per browser. It does not follow the customer to another phone or browser.
- Clearing browser data, private browsing, or some mobile storage cleanup can erase it. Export is the backup.
- Nothing is synchronised to any cloud.

## 6. Not implemented yet
- No page loads `shared_store.js` yet. The library is shipped and precached for offline use, but no customer-facing screen reads or writes the profile or wardrobe. That is Stage 7 (dashboard) and the module stages.
- Import does not restore colour results (they stay owned by the existing studio code).
- Duplicate-item detection, capsule plans, shopping shortlist and occasion plans have no storage yet.

## 7. Rollback
`git checkout baseline-wave1-untouched` restores the original product. The Stage 2 additions can also be removed by deleting `shared_store.js`, its tests and the two lines in `tools/build_pwa.py`; no existing data format changed.
