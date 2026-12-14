"""
Statutory Withdrawal & Digital-Content Immediate-Supply Exception Engine (`src/compliance/withdrawal_rules.py`).
Implements:
  - UK CCR 2013 Reg. 30 & Reg. 37 (+ Reg. 16 durable confirmation)
  - EU Directive 2011/83/EU Art. 9, Art. 16(m), and Art. 11a (Directive (EU) 2023/2673 two-step online
    withdrawal function effective 19 June 2026: DE BGB §§ 356(5)/356a, FR Art. L221-28 13°, IT Art. 59(1)(o))
  - Norway Angrerettloven §§ 20 & 22(c)
  - Georgia Law on Protection of Consumer Rights (2022) Arts. 13–14
  - Switzerland / US / Australia / India / Canada (no EU-style general 14-day no-fault cooling-off;
    Canada provincial distance-contract disclosure-defect cancellation evaluated separately)
"""
from __future__ import annotations

import datetime
from typing import Any, Dict

from .country_registry import resolve_applicable_jurisdiction


def evaluate_statutory_withdrawal_status(
    billing_country: str,
    habitual_residence_country: str | None,
    purchase_timestamp_iso: str,
    request_timestamp_iso: str,
    immediate_delivery_consent: bool,
    withdrawal_loss_acknowledged: bool,
    durable_confirmation_sent: bool,
    digital_supply_begun: bool,
    precontract_disclosures_complete: bool = True,
) -> Dict[str, Any]:
    resolved = resolve_applicable_jurisdiction(
        billing_country=billing_country,
        habitual_residence_country=habitual_residence_country,
    )
    prot = resolved["effective_protections"]
    primary = resolved["primary_consumer_law_country"]

    t_buy = datetime.datetime.fromisoformat(purchase_timestamp_iso.replace("Z", "+00:00"))
    t_req = datetime.datetime.fromisoformat(request_timestamp_iso.replace("Z", "+00:00"))
    elapsed_days = (t_req - t_buy).total_seconds() / 86400.0

    # Canada provincial Internet / Distance Sales statutory cancellation when required disclosures or
    # contract copy delivery were defective (e.g. ON CPA s. 39-40: 7 days for missing disclosures / 30 days for missing copy)
    if primary == "CA" or resolved["billing_country"] == "CA":
        if not precontract_disclosures_complete and elapsed_days <= 30.0:
            return {
                "has_statutory_right": True,
                "waived": False,
                "eligible": True,
                "elapsed_days": round(elapsed_days, 3),
                "window_days": 30,
                "legal_rule": "Canadian Provincial Consumer Protection Act (ON/QC/BC/AB Internet/Distance Agreement statutory cancellation for incomplete disclosure or missing contract copy)",
                "reason": "Mandatory pre-contract disclosure or durable contract copy was incomplete; provincial statutory distance-contract cancellation applies.",
            }
        if not durable_confirmation_sent and elapsed_days <= 30.0:
            return {
                "has_statutory_right": True,
                "waived": False,
                "eligible": True,
                "elapsed_days": round(elapsed_days, 3),
                "window_days": 30,
                "legal_rule": "Canadian Provincial Consumer Protection Act (missing contract copy within 15 days -> 30-day cancellation right)",
                "reason": "Durable contract copy was not delivered; provincial statutory cancellation right applies.",
            }

    if not prot["has_statutory_distance_cooling_off"]:
        return {
            "has_statutory_right": False,
            "waived": False,
            "eligible": False,
            "elapsed_days": round(elapsed_days, 3),
            "window_days": 0,
            "legal_rule": f"{primary}: No general statutory 14-day distance cooling-off right (conformity/defect remedies still apply).",
            "reason": f"Jurisdiction ({primary}) does not grant a statutory no-fault distance withdrawal period for digital purchases.",
        }

    # Statutory cooling-off exists (UK, DE, FR, IT, NO, GE).
    # Note: Under EU CRD Art. 10 / UK CCR Reg. 31 / NO Angrerettloven § 21, if pre-contract withdrawal
    # information was omitted, the withdrawal window extends up to 12 months + 14 days!
    base_days = prot["statutory_withdrawal_days"]
    effective_window = (base_days + 365) if not precontract_disclosures_complete else base_days

    if elapsed_days > effective_window:
        return {
            "has_statutory_right": True,
            "waived": False,
            "eligible": False,
            "elapsed_days": round(elapsed_days, 3),
            "window_days": effective_window,
            "legal_rule": f"{primary}: {effective_window}-day statutory distance withdrawal window expired.",
            "reason": f"Request submitted {elapsed_days:.1f} days after contract conclusion (statutory limit: {effective_window} days).",
        }

    # Within the 14-day (or extended) window: check all 4 cumulative digital-content exception conditions!
    valid_exception = (
        bool(immediate_delivery_consent)
        and bool(withdrawal_loss_acknowledged)
        and bool(durable_confirmation_sent)
        and bool(digital_supply_begun)
    )

    rule_map = {
        "UK": "UK Consumer Contracts Regulations 2013 Reg. 30 & Reg. 37 (+ Reg. 16 durable confirmation)",
        "DE": "Germany BGB §§ 355, 356 Abs. 5 & § 356a (Directive 2011/83/EU Art. 16(m) & Art. 11a)",
        "FR": "France Code de la consommation Arts. L221-18 & L221-28 13° (+ Art. L221-13 confirmation)",
        "IT": "Italy Codice del Consumo Arts. 52 & 59(1)(o)",
        "NO": "Norway Angrerettloven §§ 20 & 22(c)",
        "GE": "Georgia Law on the Protection of Consumer Rights (2022) Arts. 13 & 14(2)",
    }
    cited_rule = rule_map.get(primary, f"{primary} 14-day statutory distance withdrawal rule")

    if valid_exception:
        return {
            "has_statutory_right": True,
            "waived": True,
            "eligible": False,
            "elapsed_days": round(elapsed_days, 3),
            "window_days": effective_window,
            "legal_rule": cited_rule,
            "reason": "Statutory withdrawal right ended under the digital-content immediate-supply exception: express prior consent, loss-of-right acknowledgement, durable contract confirmation, and commencement of digital supply are all verified.",
        }

    missing_parts = []
    if not immediate_delivery_consent:
        missing_parts.append("express immediate-supply consent was not given")
    if not withdrawal_loss_acknowledged:
        missing_parts.append("loss of withdrawal right was not acknowledged")
    if not durable_confirmation_sent:
        missing_parts.append("durable contract confirmation was not sent")
    if not digital_supply_begun:
        missing_parts.append("digital content delivery/access has not yet begun")

    return {
        "has_statutory_right": True,
        "waived": False,
        "eligible": True,
        "elapsed_days": round(elapsed_days, 3),
        "window_days": effective_window,
        "legal_rule": cited_rule,
        "reason": "Statutory withdrawal right remains active because " + "; ".join(missing_parts) + ".",
    }
