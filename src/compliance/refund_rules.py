"""
Country-Aware Refund Rules Summary (`src/compliance/refund_rules.py`).
Maps how statutory conformity, statutory withdrawal, the additive 7-Day Fix-or-Refund Promise,
and voluntary change-of-mind exclusions interact in each of the 11 markets.
"""
from __future__ import annotations

from typing import Any, Dict

from .country_registry import get_country_config, normalise_country_code


def get_country_refund_policy_matrix(country_code: str) -> Dict[str, Any]:
    code = normalise_country_code(country_code)
    cfg = get_country_config(code)
    return {
        "country_code": code,
        "country_name": cfg["name"],
        "statutory_withdrawal_days": cfg["statutory_withdrawal_days"],
        "immediate_supply_waiver_supported": cfg["requires_immediate_supply_consent"] and cfg["requires_withdrawal_loss_ack"],
        "statutory_conformity_always_protected": True,
        "conformity_basis": cfg["conformity_summary"],
        "duplicate_or_billing_error_full_refund": True,
        "seven_day_fix_or_refund_promise": {
            "window_days": 7,
            "scope": "Additive voluntary promise: if a download link fails or a file does not work as described within 7 calendar days, we repair/resend promptly or issue a full refund.",
            "overrides_statutory_rights": False,
        },
        "voluntary_change_of_mind_after_access": {
            "default_decision": "reject_where_legally_permitted",
            "condition": "Rejected only when no statutory withdrawal right remains open and no digital conformity/delivery defect exists.",
        },
    }
