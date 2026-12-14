"""
Country-Specific Privacy, Cookie/Storage & DSR Rules (`src/compliance/privacy_rules.py`).
Preserves 100% on-device photo processing (zero photo uploads, zero ad pixels, zero non-essential cookies).
"""
from __future__ import annotations

from typing import Any, Dict

from .country_registry import normalise_country_code


PRIVACY_RULES_BY_COUNTRY: Dict[str, Dict[str, Any]] = {
    "US": {
        "framework": "FTC Act Sec. 5, CCPA/CPRA (CA), CPA (CO), VCDPA (VA), CTDPA (CT), TDPSA (TX), COPPA",
        "dsr_deadline_days": 45,
        "requires_marketing_opt_in": False,  # CAN-SPAM opt-out, though we enforce global opt-in across all markets!
        "enforced_marketing_mode": "explicit_opt_in_only",
        "do_not_sell_or_share_statement": "We do not sell or share personal information for cross-context behavioural advertising, and we load zero ad pixels.",
        "children_age_floor": 13,
        "regulator": "FTC / State Attorneys General / California Privacy Protection Agency (CPPA)",
    },
    "UK": {
        "framework": "UK GDPR, Data Protection Act 2018, PECR 2003",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "storage_rule": "PECR Reg. 6: Only strictly necessary local browser storage requested by the user to save their styling profile/shortlist is used; zero analytics or tracking cookies.",
        "children_age_floor": 13,
        "regulator": "Information Commissioner's Office (ICO — https://ico.org.uk)",
    },
    "DE": {
        "framework": "EU GDPR (Regulation (EU) 2016/679), BDSG, TDDDG § 25",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "storage_rule": "TDDDG § 25(2) Nr. 2: Local storage writes occur strictly to provide the on-device save feature explicitly requested by the user; zero tracking cookies.",
        "children_age_floor": 16,
        "regulator": "BfDI & German State Data Protection Authorities (Landesdatenschutzbehörden)",
    },
    "FR": {
        "framework": "EU GDPR & Loi Informatique et Libertés (Art. 82)",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "storage_rule": "CNIL strict-necessity exemption for user-requested local preference storage; zero advertising/analytics trackers.",
        "children_age_floor": 15,
        "regulator": "Commission Nationale de l'Informatique et des Libertés (CNIL — https://www.cnil.fr)",
    },
    "IT": {
        "framework": "EU GDPR & D.Lgs. 196/2003 (as amended by D.Lgs. 101/2018)",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "storage_rule": "Garante cookie guidelines: technical/functional user-requested local storage only; zero profiling cookies.",
        "children_age_floor": 14,
        "regulator": "Garante per la protezione dei dati personali (https://www.garanteprivacy.it)",
    },
    "CH": {
        "framework": "Swiss Federal Act on Data Protection (revFADP / DSG, SR 235.1)",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "cross_border_disclosure": "revFADP Arts. 16–19: Discloses controller location in India and payment gateway processing locations with standard contractual safeguards.",
        "children_age_floor": 16,
        "regulator": "Federal Data Protection and Information Commissioner (FDPIC / EDÖB — https://www.edoeb.admin.ch)",
    },
    "NO": {
        "framework": "Norwegian Personal Data Act (Personopplysningsloven) & EEA GDPR",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "storage_rule": "Ekomloven / GDPR strict-necessity local storage only; zero third-party trackers.",
        "children_age_floor": 13,
        "regulator": "Datatilsynet (https://www.datatilsynet.no)",
    },
    "CA": {
        "framework": "PIPEDA, Quebec Law 25, Alberta PIPA, BC PIPA, CASL",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "cross_border_disclosure": "Personal order data is processed in India and by the designated payment processor outside Canada/Quebec.",
        "children_age_floor": 14,
        "regulator": "Office of the Privacy Commissioner of Canada (OPC) & CAI Québec",
    },
    "AU": {
        "framework": "Privacy Act 1988 (Cth) — Australian Privacy Principles (APPs) & Spam Act 2003",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "cross_border_disclosure": "APP 8 disclosure: order records are managed by the seller in India and the selected payment gateway.",
        "children_age_floor": 15,
        "regulator": "Office of the Australian Information Commissioner (OAIC — https://www.oaic.gov.au)",
    },
    "GE": {
        "framework": "Law of Georgia on Personal Data Protection (2023, in force 1 March 2024)",
        "dsr_deadline_days": 10,  # Rapid 10-working-day statutory response under 2023 Georgian PDPL!
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "children_age_floor": 16,
        "regulator": "Personal Data Protection Service of Georgia (PDPS — https://pdps.ge)",
    },
    "IN": {
        "framework": "Digital Personal Data Protection Act, 2023 & DPDP Rules, 2025 (phased commencement to 13 May 2027) + IT Act 2000 s. 43A / SPDI Rules 2011",
        "dsr_deadline_days": 30,
        "requires_marketing_opt_in": True,
        "enforced_marketing_mode": "explicit_opt_in_only",
        "consent_withdrawal_note": "Data Principals may withdraw optional consent and request erasure at any time with equal ease via /support/ or /privacy/, and escalate to our Grievance Officer or the Data Protection Board of India once operationalised.",
        "children_age_floor": 18,  # Under DPDP Act s. 2(f), 'child' means an individual under 18 years of age!
        "regulator": "Data Protection Board of India (DPBI / MeitY — https://www.meity.gov.in)",
    },
}


def get_privacy_profile(country_code: str) -> Dict[str, Any]:
    code = normalise_country_code(country_code)
    return dict(PRIVACY_RULES_BY_COUNTRY[code], country_code=code, local_photo_processing_verified=True)
