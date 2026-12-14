"""
Consumer Rights & Mandatory Statutory Override Module (`src/compliance/consumer_rights.py`).
Guarantees that seller-defined voluntary refund policies NEVER override mandatory statutory rights.
"""
from __future__ import annotations

from typing import Any, Dict

from .country_registry import get_country_config, resolve_applicable_jurisdiction


def get_consumer_rights_profile(
    billing_country: str,
    habitual_residence_country: str | None = None,
    billing_subdivision: str | None = None,
) -> Dict[str, Any]:
    resolved = resolve_applicable_jurisdiction(
        billing_country=billing_country,
        habitual_residence_country=habitual_residence_country,
        billing_subdivision=billing_subdivision,
    )
    primary_code = resolved["primary_consumer_law_country"]
    cfg = get_country_config(primary_code)
    prot = resolved["effective_protections"]

    mandatory_notices = [
        "Mandatory statutory consumer rights under applicable law always take precedence over our voluntary refund terms.",
        cfg["conformity_summary"],
    ]
    if primary_code == "AU" or resolved["billing_country"] == "AU":
        mandatory_notices.append(
            "Australian Consumer Law Notice: Our digital products come with statutory consumer guarantees that cannot be excluded under the Australian Consumer Law. You are entitled to a replacement or refund for a major failure and compensation for any other reasonably foreseeable loss or damage."
        )
    if primary_code == "IN" or resolved["billing_country"] == "IN":
        mandatory_notices.append(
            "India Consumer Protection Notice: Under the Consumer Protection Act, 2019 and E-Commerce Rules, 2020, complaints are acknowledged within 48 hours and resolved within 1 month by our designated Grievance Officer."
        )
    if prot["french_contract_required_quebec"]:
        mandatory_notices.append(
            "Avis Québec (Loi 96 / Loi sur la protection du consommateur) : Les consommateurs du Québec ont le droit de consulter les conditions précontractuelles et le contrat en français."
        )

    return {
        "jurisdiction": resolved,
        "statutory_cooling_off_applicable": prot["has_statutory_distance_cooling_off"],
        "statutory_cooling_off_days": prot["statutory_withdrawal_days"],
        "immediate_supply_exception_requires_dual_consent": prot["requires_immediate_supply_consent"] and prot["requires_withdrawal_loss_ack"],
        "online_withdrawal_function_required": prot["requires_online_withdrawal_button"],
        "non_excludable_conformity_rights": True,
        "voluntary_7_day_fix_or_refund_additive_only": True,
        "mandatory_notices": mandatory_notices,
    }
