"""
11-Category, 8-Step Refund & Consumer-Rights Decision Engine (`src/refunds/refund_engine.py`).
Section 7A & 7B:
  Categories (11):
    1. statutory_withdrawal
    2. statutory_refund
    3. digital_content_non_conformity
    4. digital_service_failure
    5. defective_download
    6. broken_access
    7. duplicate_payment
    8. billing_error
    9. fraudulent_transaction
    10. voluntary_change_of_mind
    11. seven_day_fix_or_refund

  Decision Sequence (Steps 1–8):
    STEP 1: Identify country & applicable law.
    STEP 2: Identify transaction type.
    STEP 3: Identify whether customer has a statutory withdrawal or conformity remedy right.
    STEP 4: Determine whether withdrawal right has been validly waived or an exception applies.
    STEP 5: Check product conformity, technical delivery & duplicate/billing integrity.
    STEP 6: Check the voluntary 7-Day Fix-or-Refund Promise.
    STEP 7: Determine the legally permissible outcome.
    STEP 8: Record the decision & prepare durable customer notification.

  Non-negotiable safeguards:
    - Never rejects a statutory conformity/defect request merely because files were downloaded or accessed.
    - Never uses voluntary 7-day policy to shorten or override statutory rights.
"""
from __future__ import annotations

import datetime
from typing import Any, Dict, List

from src.compliance.country_registry import get_country_config, resolve_applicable_jurisdiction
from src.compliance.withdrawal_rules import evaluate_statutory_withdrawal_status

REFUND_CATEGORIES: Dict[str, str] = {
    "statutory_withdrawal": "Statutory Distance-Contract Withdrawal / Cooling-Off",
    "statutory_refund": "Statutory Consumer Guarantees / Distance-Disclosure Refund",
    "digital_content_non_conformity": "Digital-Content Non-Conformity / Misleading Functionality",
    "digital_service_failure": "Digital-Service / Web Studio Operational Failure",
    "defective_download": "Defective or Corrupted Download File",
    "broken_access": "Broken Access or Missing Delivery Link",
    "duplicate_payment": "Duplicate Payment Charge",
    "billing_error": "Billing or Tax Calculation Error",
    "fraudulent_transaction": "Unauthorised / Fraudulent Transaction Report",
    "voluntary_change_of_mind": "Voluntary Change-of-Mind Request",
    "seven_day_fix_or_refund": "7-Day Fix-or-Refund Commercial Promise",
}


def evaluate_refund_request(
    order: Dict[str, Any],
    consent: Dict[str, Any],
    refund_category: str,
    request_timestamp_iso: str,
    defect_verified: bool = False,
    repair_attempted_and_failed: bool = False,
    customer_elects_refund_on_major_failure: bool = False,
    duplicate_charge_verified: bool = False,
    fraud_verified: bool = False,
    precontract_disclosures_complete: bool = True,
) -> Dict[str, Any]:
    if refund_category not in REFUND_CATEGORIES:
        raise ValueError(f"Unsupported refund category: {refund_category!r}")

    steps_trace: List[str] = []

    # STEP 1: Identify country & applicable law
    jur = resolve_applicable_jurisdiction(
        billing_country=order["billing_country"],
        habitual_residence_country=order.get("habitual_residence_country") or order["billing_country"],
        billing_subdivision=order.get("billing_subdivision"),
    )
    primary_country = jur["primary_consumer_law_country"]
    country_cfg = get_country_config(primary_country)
    steps_trace.append(f"STEP 1: Applicable consumer-law jurisdiction resolved to {primary_country} ({country_cfg['name']}).")

    # STEP 2: Identify transaction type
    sku = order.get("sku", "kit_2027")
    gross_cents = int(order["gross_amount_cents"])
    purchase_iso = order["created_at"]
    digital_accessed = bool(order.get("delivery_accessed_at"))
    t_buy = datetime.datetime.fromisoformat(purchase_iso.replace("Z", "+00:00"))
    t_req = datetime.datetime.fromisoformat(request_timestamp_iso.replace("Z", "+00:00"))
    elapsed_days = max(0.0, (t_req - t_buy).total_seconds() / 86400.0)
    steps_trace.append(
        f"STEP 2: One-time digital purchase SKU={sku}, gross={gross_cents} {order['currency']}, elapsed={elapsed_days:.2f}d, digital_accessed={digital_accessed}."
    )

    # STEP 3 & STEP 4: Evaluate statutory withdrawal right & waiver validity
    wd_eval = evaluate_statutory_withdrawal_status(
        billing_country=order["billing_country"],
        habitual_residence_country=order.get("habitual_residence_country") or order["billing_country"],
        purchase_timestamp_iso=purchase_iso,
        request_timestamp_iso=request_timestamp_iso,
        immediate_delivery_consent=bool(consent.get("immediate_delivery_consent")),
        withdrawal_loss_acknowledged=bool(consent.get("withdrawal_loss_acknowledged")),
        durable_confirmation_sent=bool(order.get("durable_confirmation_sent")),
        digital_supply_begun=digital_accessed,
        precontract_disclosures_complete=precontract_disclosures_complete,
    )
    steps_trace.append(f"STEP 3: Statutory withdrawal right exists={wd_eval['has_statutory_right']} ({wd_eval['legal_rule']}).")
    steps_trace.append(f"STEP 4: Withdrawal waived={wd_eval['waived']}; eligible_for_withdrawal={wd_eval['eligible']} ({wd_eval['reason']}).")

    # STEP 5: Check billing errors, fraud, product conformity & technical delivery
    if refund_category in {"duplicate_payment", "billing_error"}:
        if duplicate_charge_verified or refund_category == "billing_error":
            steps_trace.append("STEP 5: Verified duplicate payment or billing error -> mandatory full reversal.")
            return _finalise(
                order, refund_category, "approved_full_refund", gross_cents,
                "Mandatory Payment Rectification / Restitution of Duplicate or Erroneous Charge",
                "Verified duplicate charge or billing error refunded in full immediately.",
                steps_trace,
            )
        steps_trace.append("STEP 5: Duplicate charge awaiting gateway ledger confirmation -> queued for immediate verification.")
        return _finalise(
            order, refund_category, "pending_verification", 0,
            "Payment Ledger Verification Rule",
            "Checking payment gateway ledger for duplicate capture; full refund issues automatically once confirmed.",
            steps_trace,
        )

    if refund_category == "fraudulent_transaction":
        decision = "approved_full_refund" if fraud_verified else "pending_verification"
        amt = gross_cents if fraud_verified else 0
        steps_trace.append(f"STEP 5: Fraudulent transaction check (verified={fraud_verified}) -> {decision}.")
        return _finalise(
            order, refund_category, decision, amt,
            "Unauthorised Payment / Fraud Prevention Rule",
            "Unauthorised transaction refunded and delivery token revoked." if fraud_verified else "Escalated for immediate payment-instrument fraud check.",
            steps_trace,
        )

    # Statutory withdrawal (or statutory distance-disclosure cancellation in CA)
    if refund_category == "statutory_withdrawal" or (refund_category == "statutory_refund" and wd_eval["eligible"]):
        if wd_eval["eligible"]:
            steps_trace.append("STEP 5–7: Statutory withdrawal is valid and unwaived -> full refund approved.")
            return _finalise(
                order, refund_category, "approved_full_refund", gross_cents,
                wd_eval["legal_rule"],
                wd_eval["reason"],
                steps_trace,
            )
        # If customer clicked statutory_withdrawal after valid waiver or in a non-cooling-off country, do not stop before checking conformity/voluntary!
        steps_trace.append("STEP 5: Statutory distance withdrawal not open; checking conformity & voluntary promises before declining.")

    # Digital-content non-conformity, misleading description, service failure, defective download, broken access, or statutory guarantee claim
    conformity_categories = {
        "statutory_refund",
        "digital_content_non_conformity",
        "digital_service_failure",
        "defective_download",
        "broken_access",
    }
    if refund_category in conformity_categories:
        conformity_rule_by_country = {
            "AU": "Australian Consumer Law (Competition and Consumer Act 2010 Sch. 2, ss. 54–59 & 259–266 statutory consumer guarantees)",
            "UK": "UK Consumer Rights Act 2015 ss. 34–45 (digital content quality, fitness & description remedies)",
            "DE": "Germany BGB §§ 327–327u (Directive (EU) 2019/770 digital product conformity)",
            "FR": "France Code de la consommation Arts. L224-25-12 to L224-25-26 (garantie légale de conformité)",
            "IT": "Italy Codice del Consumo Arts. 135-octies to 135-vicies ter (conformità dei contenuti digitali)",
            "NO": "Norway Digitalytelsesloven (LOV-2022-06-17-56 Chapters 3–4 conformity remedies)",
            "CA": "Canadian Provincial Consumer Protection Acts (ON/QC/BC/AB implied warranties & distance-contract remedies) & Competition Act",
            "US": "FTC Act Section 5 (15 U.S.C. § 45) & State UDAP / Express Warranty Conformity Remedies",
            "CH": "Swiss Code of Obligations (OR/CO Arts. 97 & 197 et seq. defect & non-performance remedies)",
            "GE": "Law of Georgia on the Protection of Consumer Rights (2022) Arts. 17–22 (digital conformity)",
            "IN": "India Consumer Protection Act, 2019 ss. 2(10), 2(11), 2(47) & E-Commerce Rules 2020 Rule 4 (defect / deficiency in service)",
        }
        c_rule = conformity_rule_by_country.get(primary_country, country_cfg["conformity_summary"])

        # Major failure / misleading functionality / failed repair / AU or IN deficiency election -> full refund!
        if defect_verified and (
            customer_elects_refund_on_major_failure
            or repair_attempted_and_failed
            or refund_category in {"digital_content_non_conformity", "statutory_refund"}
            or (primary_country in {"AU", "IN", "US", "CA"} and refund_category not in {"defective_download", "broken_access"})
        ):
            steps_trace.append(f"STEP 5 & 7: Verified digital non-conformity / major failure under {c_rule} -> full statutory refund approved (never blocked by prior download).")
            return _finalise(
                order, refund_category, "approved_full_refund", gross_cents,
                c_rule,
                "Mandatory statutory conformity & statutory consumer guarantees remedy: verified defect or material non-conformity entitles customer to a full refund regardless of prior file access.",
                steps_trace,
            )

        # For pure first-report broken link or corrupted download where instant fresh replacement link can cure minor delivery glitch (unless within 7d & customer wants refund after failed fix)
        if refund_category in {"defective_download", "broken_access"} and not repair_attempted_and_failed:
            steps_trace.append(f"STEP 5 & 6: Technical delivery failure reported -> immediate fresh verified download bundle issued + full refund assured if replacement fails ({c_rule}).")
            return _finalise(
                order, refund_category, "repair_replacement_issued_with_refund_escalation", 0,
                c_rule + " + 7-Day Fix-or-Refund Promise",
                "Fresh server-verified download link and offline ZIP checksum re-issued immediately; if the file still fails to open or conform, 1-click full refund is assured.",
                steps_trace,
            )

        if defect_verified:
            steps_trace.append(f"STEP 5 & 7: Defect verified under {c_rule} -> full refund approved.")
            return _finalise(
                order, refund_category, "approved_full_refund", gross_cents,
                c_rule,
                "Verified digital service/file failure refunded in full under statutory conformity rights.",
                steps_trace,
            )

    # STEP 6: Check voluntary 7-Day Fix-or-Refund Promise
    if refund_category == "seven_day_fix_or_refund" and elapsed_days <= 7.0:
        if defect_verified and repair_attempted_and_failed:
            steps_trace.append("STEP 6 & 7: Within 7-Day Fix-or-Refund window and technical issue remained unresolved -> full refund approved.")
            return _finalise(
                order, refund_category, "approved_full_refund", gross_cents,
                "Additive 7-Day Fix-or-Refund Commercial Promise",
                "Technical issue within 7 days could not be resolved immediately; full refund approved under our 7-Day Fix-or-Refund Promise.",
                steps_trace,
            )
        if defect_verified:
            steps_trace.append("STEP 6: Within 7-Day Fix-or-Refund window with technical failure -> immediate repair/replacement issued with full-refund fallback.")
            return _finalise(
                order, refund_category, "repair_replacement_issued_with_refund_escalation", 0,
                "Additive 7-Day Fix-or-Refund Commercial Promise",
                "Immediate verified replacement files dispatched under our 7-Day Fix-or-Refund Promise (escalates automatically to full refund if unresolved).",
                steps_trace,
            )

    # STEP 7: Voluntary change-of-mind (or expired/validly-waived no-defect request)
    # Wait: DOUBLE-CHECK that if customer selected 'voluntary_change_of_mind' in UK/EU/NO/GE/CA
    # while an UNWAIVED statutory withdrawal right actually exists, we STILL HONOUR their statutory right!
    if wd_eval["eligible"]:
        steps_trace.append("STEP 7: Customer classified request as change-of-mind, MUST NOT override active unwaived statutory withdrawal right -> full statutory refund approved!")
        return _finalise(
            order, refund_category, "approved_full_refund", gross_cents,
            wd_eval["legal_rule"],
            "Mandatory statutory priority: although submitted as a change-of-mind request, your statutory distance withdrawal right remains active and unwaived (" + wd_eval["reason"] + ").",
            steps_trace,
        )

    steps_trace.append("STEP 7 & 8: No statutory withdrawal right remains open and no digital conformity/billing defect reported -> voluntary change-of-mind declined per published policy.")
    return _finalise(
        order,
        refund_category,
        "declined_legally_permitted",
        0,
        f"Published Voluntary Refund Policy ({primary_country} statutory conformity rights unaffected)",
        wd_eval["reason"] + " Because no technical defect or non-conformity was reported, voluntary change-of-mind refund after digital supply is declined in accordance with our published policy.",
        steps_trace,
    )


def _finalise(
    order: Dict[str, Any],
    category: str,
    decision: str,
    approved_cents: int,
    legal_rule: str,
    reason: str,
    steps_trace: List[str],
) -> Dict[str, Any]:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "order_id": order["order_id"],
        "customer_email": order["customer_email"],
        "country_code": order["billing_country"],
        "refund_category": category,
        "refund_category_label": REFUND_CATEGORIES[category],
        "applicable_legal_rule": legal_rule,
        "requested_amount_cents": int(order["gross_amount_cents"]),
        "approved_amount_cents": int(approved_cents),
        "currency": order["currency"],
        "decision": decision,
        "decision_reason": reason,
        "decision_trace": steps_trace,
        "evaluated_at": now_iso,
        "customer_notification": {
            "subject": f"Update on your request ({REFUND_CATEGORIES[category]}) — Order {order['order_id']}",
            "summary": reason,
            "legal_basis": legal_rule,
            "approved_amount_cents": int(approved_cents),
            "currency": order["currency"],
            "timestamp": now_iso,
        },
    }
