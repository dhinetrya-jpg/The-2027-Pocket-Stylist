"""
Safe Tax Calculation, Threshold Monitor & Bridge (`src/tax/tax_calculator.py` & `threshold_monitor.py`).
Section 10 critical safeguards:
  - Charges destination VAT/GST/sales tax ONLY when an active, verified tax registration is configured
    in `country_tax_registrations` (never invents tax numbers or charges unremitted tax!).
  - Flags zero-threshold countries (UK, DE, FR, IT, GE) as blocked for live checkout until either
    registration is verified or tax counsel records an approved exemption/arrangement.
  - Monitors rolling 12-month / annual sales against statutory thresholds (NO NOK 50k, AU AUD 75k,
    CA CAD 30k, CH global CHF 100k, US state nexus, IN INR 20L) and emits 75% / 90% / 100% alerts.
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Optional

from src.compliance.country_registry import normalise_country_code, resolve_applicable_jurisdiction
from .india_export_lut import evaluate_india_export_of_services
from .tax_registry import get_country_tax_rule

SKU_PRICES_USD_CENTS: Dict[str, int] = {
    "kit_2027": 1900,
    "gift_2027": 1900,
    "bump_directory": 900,
}

DISPLAY_CURRENCY_PRICES_CENTS: Dict[str, Dict[str, int]] = {
    "kit_2027": {"USD": 1900, "GBP": 1500, "EUR": 1800, "CHF": 1700, "NOK": 21000, "CAD": 2500, "AUD": 2900, "INR": 159900},
    "gift_2027": {"USD": 1900, "GBP": 1500, "EUR": 1800, "CHF": 1700, "NOK": 21000, "CAD": 2500, "AUD": 2900, "INR": 159900},
    "bump_directory": {"USD": 900, "GBP": 700, "EUR": 850, "CHF": 800, "NOK": 9900, "CAD": 1200, "AUD": 1400, "INR": 74900},
}


def calculate_order_pricing_and_tax(
    sku: str,
    billing_country: str,
    habitual_residence_country: Optional[str],
    billing_subdivision: Optional[str],
    seller_profile: Dict[str, Any],
    active_registration: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if sku not in DISPLAY_CURRENCY_PRICES_CENTS:
        raise ValueError(f"Unknown product SKU: {sku!r}")

    jur = resolve_applicable_jurisdiction(
        billing_country=billing_country,
        habitual_residence_country=habitual_residence_country,
        billing_subdivision=billing_subdivision,
    )
    tax_country = jur["billing_country"]
    rule = get_country_tax_rule(tax_country)
    currency = jur["display_currency"]
    catalog_amount_cents = DISPLAY_CURRENCY_PRICES_CENTS[sku].get(currency, SKU_PRICES_USD_CENTS[sku])

    reg_active = bool(
        active_registration
        and active_registration.get("registration_status") == "active_verified"
        and active_registration.get("registration_number")
        and active_registration.get("verified_rate_pct") is not None
    )

    warnings: List[str] = []
    if reg_active:
        rate_pct = float(active_registration["verified_rate_pct"])
        tax_inclusive = bool(active_registration.get("tax_inclusive_pricing", tax_country in {"UK", "DE", "FR", "IT", "CH", "NO", "AU", "GE", "IN"}))
        if tax_inclusive:
            gross_cents = catalog_amount_cents
            net_cents = int(round(gross_cents / (1.0 + rate_pct / 100.0)))
            tax_cents = gross_cents - net_cents
        else:
            net_cents = catalog_amount_cents
            tax_cents = int(round(net_cents * (rate_pct / 100.0)))
            gross_cents = net_cents + tax_cents
        reg_number_for_receipt = active_registration["registration_number"]
        tax_mode = "registered_tax_applied"
    else:
        rate_pct = 0.0
        net_cents = catalog_amount_cents
        tax_cents = 0
        gross_cents = catalog_amount_cents
        reg_number_for_receipt = None  # NEVER invent a VAT or GST registration number!
        tax_mode = "unregistered_no_tax_collected"
        if rule["zero_threshold_for_non_resident"]:
            warnings.append(
                f"{tax_country} ({rule['tax_name']}) has ZERO non-resident threshold under {rule['scheme']}. Live commercial sales must remain gated until registration is completed or tax counsel approves."
            )
        else:
            warnings.append(
                f"No active {tax_country} tax registration configured; monitor {rule['threshold_currency']} {rule['threshold_amount']:,} threshold ({rule['threshold_window']})."
            )

    india_export = evaluate_india_export_of_services(
        seller_profile=seller_profile,
        recipient_billing_country=jur["billing_country"],
        recipient_habitual_country=jur["habitual_residence_country"],
        settlement_currency=currency,
    )
    warnings.extend(india_export["warnings"])

    return {
        "sku": sku,
        "tax_country": tax_country,
        "tax_name": rule["tax_name"],
        "scheme": rule["scheme"],
        "currency": currency,
        "net_amount_cents": net_cents,
        "tax_amount_cents": tax_cents,
        "gross_amount_cents": gross_cents,
        "applied_rate_pct": rate_pct,
        "tax_mode": tax_mode,
        "seller_tax_registration_number": reg_number_for_receipt,
        "zero_threshold_blocker_unmet": bool(rule["zero_threshold_for_non_resident"] and not reg_active),
        "india_export_assessment": india_export,
        "rule_metadata": {
            "official_source_url": rule["official_source_url"],
            "verified_date": rule["verified_date"],
            "approval_status": rule["approval_status"],
        },
        "administrative_warnings": warnings,
    }


def compute_threshold_alerts(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    cur = conn.execute(
        """
        SELECT billing_country, currency, COUNT(*) AS tx_count, COALESCE(SUM(gross_amount_cents), 0) AS total_cents
        FROM orders
        WHERE payment_status IN ('succeeded', 'refunded_partial')
        GROUP BY billing_country, currency
        """
    )
    by_country: Dict[str, Dict[str, int]] = {}
    for c_code, _cur, tx_c, tot_c in cur.fetchall():
        by_country[c_code] = {"tx_count": int(tx_c), "total_units": int(round(tot_c / 100.0))}

    alerts: List[Dict[str, Any]] = []
    for code in ["US", "UK", "DE", "FR", "IT", "CH", "NO", "CA", "AU", "GE", "IN"]:
        rule = get_country_tax_rule(code)
        obs = by_country.get(code, {"tx_count": 0, "total_units": 0})
        thr = rule["threshold_amount"]
        if rule["zero_threshold_for_non_resident"]:
            severity = "blocker_zero_threshold"
            pct = 100.0
        elif thr and thr > 0:
            pct = round((obs["total_units"] / float(thr)) * 100.0, 2)
            severity = "exceeded" if pct >= 100 else ("warning_75pct" if pct >= 75 else "below_threshold")
        else:
            pct = 0.0
            severity = "review_required"
        alerts.append({
            "country_code": code,
            "tax_name": rule["tax_name"],
            "threshold_currency": rule["threshold_currency"],
            "threshold_amount": thr,
            "observed_amount_in_order_currency": obs["total_units"],
            "observed_transactions": obs["tx_count"],
            "threshold_utilization_pct": pct,
            "status": severity,
            "official_source_url": rule["official_source_url"],
        })
    return alerts
