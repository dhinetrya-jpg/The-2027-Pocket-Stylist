# Implementation Changelog

Work is on branch `feat/glowup-2027-upgrade`. Rollback to the untouched original: `git checkout baseline-wave1-untouched`.

## Stage 1: Audit (complete)
- Added `PROJECT_BASELINE_AUDIT.md` and `EXISTING_FEATURES_REGISTER.md`. No product files changed.

## Stage 2: Architecture, protection and baseline fixes (complete)
**Bug fixes (all in generator scripts, not hand-edited output)**
| Bug | File | Change |
|---|---|---|
| BUG-01 Gate 5B false failure | `package_release.py`, `tools/build_web_studios.py` | Gate ignores `<script>` text. Studio gift button is now rendered in Python, so the page no longer contains `href="${giftHref}"`. Behaviour for customers is unchanged: disabled "Opening soon" until the owner supplies a verified Gumroad URL. |
| BUG-02 crash building into a fresh folder | `tools/build_web_pages.py` | Creates `internal_qa/` before writing. |
| BUG-04 `/app/` overflow at 360px | `tools/build_pwa.py` | Overflow-safe grid, wrapping prompt text, `overflow-x:hidden`. |
| BUG-05 gift studio had no navigation | `tools/build_web_studios.py` | Header link and footer links (App Hub, Draping Studio, Help, Privacy, Terms, Licence). |

**Added**
- `dist/deploy_web/js/shared_store.js`: profile store, separate wardrobe store, cost per wear, export/import/reset, report service.
- `tests/js/shared_store.test.js` (28 tests) and `tests/test_shared_store.py` (runs them under Node; fails if Node is missing).
- `tools/build_pwa.py`: `shared_store.js` added to the offline precache and cache-version hash.
- `build_all.py`: new test step "Tests D".
- `DATA_ARCHITECTURE.md`, `PERSONAL_STYLE_PROFILE_SCHEMA.md`.

**Test fixes made along the way**
- Real defect found by the new tests and fixed: adding or updating a wardrobe item silently ignored unknown fields; it now rejects them.
- One test had a wrong expected value (average cost per wear is 32.50, not 32.00). The test was corrected; the code was right.

**Not changed**
- No existing storage key, URL, file name, feature flag or data format. `glowup.v2.results` is untouched (verified byte-for-byte).
- Feature flags `human_review`, `drape_duel`, `palette_twins` remain `false`.

## Known gaps carried forward
- `.venv` is still broken (BUG-03). Use system `python`.
- `.xlsx` formula and validation issues (BUG-06 to BUG-08) are scheduled for Stage 5.
- `build_all.py --verify-only` was used; a full PDF re-render has not been run since Stage 1 (no PDF source changed).
