# T29 Consent-Gated Proof Pipeline Runbook

## 1. Non-Negotiable Governance Rules
1. **Zero Fabricated Proof:** Never add invented quotes, star icons, review counts, stock photography, or AI-generated faces anywhere in the codebase.
2. **Code-Enforced Consent Gate:** `dist/deploy_web/proof/index.html` filters `PROOF_ITEMS` at runtime with:
   `item.consent === true && typeof item.consent_date === 'string' && item.consent_date.trim().length >= 10`
   Any entry missing `consent: true` or an ISO date (`YYYY-MM-DD`) will not render, and `tests/test_release_suite.py` fails the build if any item in `PROOF_ITEMS` lacks those fields.

## 2. Step-by-Step Workflow to Add a Real Example
1. Collect a completed, signed `internal_qa/consent_form.md` from an adult (18+) buyer or beta volunteer.
2. Archive the signed release PDF/email in your private off-repo compliance folder (`consent_archive/YYYY-MM-DD_participant_id.pdf`).
3. Strip EXIF GPS/device metadata from any consented screenshot before placing in `dist/deploy_web/proof/assets/`.
4. Append the record to `PROOF_ITEMS` with `consent: true`, `consent_date: "YYYY-MM-DD"`, `skin_depth_note`, `season`, and unaltered quote, then run `python build_all.py`.
5. **Revocation:** If a participant emails to withdraw consent, delete their object from `PROOF_ITEMS` and their image from `assets/`, redeploy within 5 business days, and confirm deletion by email.
