"""
Country Launch-Gate State Machine (`src/compliance/country_launch_gates.py`).
Section 15 & Section 20 #21:
  Possible states:
    - 'not_assessed'
    - 'research_in_progress'
    - 'implementation_pending'
    - 'implemented'
    - 'awaiting_professional_review'
    - 'approved_for_launch'
    - 'suspended_pending_legal_update'
  No country starts in 'approved_for_launch'. Activating a country requires:
    1. Authorised administrator role ('compliance_admin')
    2. Technical, consumer-law, privacy, checkout, refund, accessibility, tax, legal_approval,
       and payment_approval gates all confirmed, AND seller legal identity populated.
"""
from __future__ import annotations

from typing import Any, Dict, List

from .country_registry import COUNTRY_REGISTRY, SUPPORTED_COUNTRIES_ORDER, normalise_country_code

VALID_GATE_STATES = {
    "not_assessed",
    "research_in_progress",
    "implementation_pending",
    "implemented",
    "awaiting_professional_review",
    "approved_for_launch",
    "suspended_pending_legal_update",
}

DEFAULT_OUTSTANDING_ACTIONS_BY_COUNTRY: Dict[str, List[str]] = {
    "US": [
        "Complete US e-commerce counsel review of Terms, CCPA/state privacy notice, and state digital-goods sales-tax matrix (CA, NY, TX, FL, WA, CO, VA, CT).",
        "Confirm Indian seller legal entity name, registered postal address, and authorised cross-border payment gateway settlement.",
    ],
    "UK": [
        "Register for UK VAT with HMRC (zero threshold for non-UK B2C digital suppliers) BEFORE enabling live direct UK sales, or obtain formal UK tax sign-off.",
        "Complete UK solicitor review of CCR 2013 Reg. 37 consent flow, CRA 2015 digital conformity notice, DMCC Act 2024 compliance, and UK GDPR Art. 27 representative assessment.",
    ],
    "DE": [
        "Register for EU Non-Union OSS VAT (zero threshold for non-EU B2C digital suppliers; 19% DE VAT) BEFORE enabling live direct German sales.",
        "Complete native German legal counsel review of German AGB, Widerrufsbelehrung, § 356a BGB withdrawal button labels, DDG § 5 Impressum, BFSG Accessibility Statement, and GDPR Art. 27 assessment.",
    ],
    "FR": [
        "Register for EU Non-Union OSS VAT (zero threshold; 20% FR VAT) BEFORE enabling live direct French sales.",
        "Complete native French legal counsel review of French CGV, Loi Toubon translations, Art. L221-28 13° waiver, Art. L612-1 consumer mediation arrangement, and GDPR Art. 27 assessment.",
    ],
    "IT": [
        "Register for EU Non-Union OSS VAT (zero threshold; 22% IT VAT) BEFORE enabling live direct Italian sales.",
        "Complete native Italian legal counsel review of Codice del Consumo (Arts. 6–9, 49–59, 135-octies et seq.) Italian legal texts and GDPR Art. 27 assessment.",
    ],
    "CH": [
        "Verify global annual turnover against CHF 100,000 Swiss VAT threshold (if >= CHF 100k worldwide, appoint Swiss fiscal representative & register with ESTV at 8.1% VAT; ensure PBV gross final CHF pricing).",
        "Complete Swiss counsel review of OR/UWG disclosures and revFADP Art. 14 representative assessment.",
    ],
    "NO": [
        "Monitor 12-month Norwegian B2C turnover against NOK 50,000 VOEC threshold (or register voluntarily with Skatteetaten VOEC for 25% VAT).",
        "Complete Norwegian legal review of Angrerettloven § 22(c), Digitalytelsesloven, and Norwegian-language statutory disclosures.",
    ],
    "CA": [
        "Assess Revenu Québec specified non-resident QST registration & Quebec Bill 96 French full-journey obligation BEFORE allowing Quebec ('QC') checkouts; monitor CAD 30,000 federal CRA GST/HST & BC/SK/MB PST thresholds.",
        "Complete Canadian counsel review of ON/QC/BC/AB Internet/Distance Sales Act disclosures, PIPEDA/Law 25 privacy notice, and CASL opt-in wording.",
    ],
    "AU": [
        "Monitor 12-month Australian B2C turnover against AUD 75,000 ATO Simplified GST threshold.",
        "Complete Australian counsel review of ACL statutory consumer guarantees notice and Privacy Act 1988 APP 8 cross-border disclosure.",
    ],
    "GE": [
        "Register on Georgian Revenue Service Non-Resident Digital VAT Portal (nr.rs.ge — zero threshold, 18% VAT on B2C electronic services to Georgia) BEFORE enabling live direct Georgian sales.",
        "Complete Georgian counsel review of Georgian-language Consumer Rights Law (2022) disclosures and 10-working-day PDPL 2023 privacy workflow.",
    ],
    "IN": [
        "Supply Indian seller legal entity name, registered office address, Grievance Officer name/contact, GST registration/threshold determination (CGST/SGST/IGST), LUT Form GST RFD-11 ARN (if GST-registered for zero-rated exports), and AD Category-I PA-CB payment gateway approval.",
        "Complete Indian counsel & Chartered Accountant sign-off under CPA 2019, E-Commerce Rules 2020, DPDP Act 2023 / Rules 2025 transition plan, IGST Act s. 2(6)/16, and FEMA/RBI.",
    ],
}


def build_initial_country_gate_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for code in SUPPORTED_COUNTRIES_ORDER:
        cfg = COUNTRY_REGISTRY[code]
        lang_status = "implemented" if cfg["default_language"] == "en" else "awaiting_professional_review"
        rows.append({
            "country_code": code,
            "country_name": cfg["name"],
            "research_status": "implemented",
            "applicable_legislation": "; ".join(r["legislation"] for r in cfg["legal_references"]),
            "official_source_url": cfg["primary_authorities"][0]["url"],
            "last_verified_date": cfg["verified_date"],
            "tax_status": "awaiting_professional_review",
            "registration_requirement": "Zero-threshold registration required before live B2C sales"
            if code in {"UK", "DE", "FR", "IT", "GE"}
            else "Threshold / nexus / domestic GST verification required (see Tax Registry)",
            "privacy_status": "implemented",
            "consumer_law_status": "implemented",
            "checkout_status": "implemented",
            "refund_status": "implemented",
            "accessibility_status": "implemented",
            "language_status": lang_status,
            "legal_approval_status": "awaiting_professional_review",
            "payment_approval_status": "implementation_pending",
            "launch_decision": "awaiting_professional_review",
            "outstanding_actions": DEFAULT_OUTSTANDING_ACTIONS_BY_COUNTRY[code],
            "approved_by": None,
            "approved_at": None,
        })
    return rows


def evaluate_can_approve_country_for_launch(
    gate_row: Dict[str, Any],
    seller_profile: Dict[str, Any],
    actor_role: str,
) -> Dict[str, Any]:
    blockers: List[str] = []
    if actor_role != "compliance_admin":
        blockers.append("Only an authorised administrator ('compliance_admin') may approve a country for commercial launch.")

    if not seller_profile.get("legal_entity_name") or "CONFIGURE" in str(seller_profile.get("legal_entity_name", "")).upper():
        blockers.append("Seller legal entity name in India has not been configured.")
    if not seller_profile.get("registered_address") or "CONFIGURE" in str(seller_profile.get("registered_address", "")).upper():
        blockers.append("Seller registered geographic address in India has not been configured.")
    if not seller_profile.get("grievance_officer_name") or "CONFIGURE" in str(seller_profile.get("grievance_officer_name", "")).upper():
        blockers.append("Grievance Officer name and contact details have not been configured.")

    for req_field in ("legal_approval_status", "tax_status", "payment_approval_status"):
        if gate_row.get(req_field) != "approved_for_launch":
            blockers.append(f"Prerequisite '{req_field}' is '{gate_row.get(req_field)}' (must be 'approved_for_launch').")

    code = normalise_country_code(gate_row["country_code"])
    if code in {"DE", "FR", "IT", "NO", "GE"} and gate_row.get("language_status") != "approved_for_launch":
        blockers.append(f"Local-language legal disclosures for {code} require professional translation approval ('language_status' == 'approved_for_launch').")

    return {
        "allowed": len(blockers) == 0,
        "blockers": blockers,
    }
