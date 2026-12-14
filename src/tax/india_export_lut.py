"""
India Export-of-Services (IGST Act s. 2(6)), Zero-Rated LUT (s. 16(3) Form GST RFD-11),
and FEMA / RBI e-FIRA Classification & Recordkeeping Engine (`src/tax/india_export_lut.py`).
Section 6I & Section 10 rule #5: Never claims export-of-services treatment without verifying
all five cumulative statutory conditions under Section 2(6) of the IGST Act, 2017.
"""
from __future__ import annotations

from typing import Any, Dict, List


def evaluate_india_export_of_services(
    seller_profile: Dict[str, Any],
    recipient_billing_country: str,
    recipient_habitual_country: str,
    settlement_currency: str,
    rbi_permitted_inr_vostro: bool = False,
    distinct_person_same_entity: bool = False,
) -> Dict[str, Any]:
    """
    Verify all 5 cumulative conditions of Section 2(6) of the IGST Act, 2017:
      (i)   Supplier of service is located in India;
      (ii)  Recipient of service is located outside India;
      (iii) Place of supply of service (under Section 13 IGST Act) is outside India;
      (iv)  Payment is received in convertible foreign exchange (or RBI-permitted INR);
      (v)   Supplier and recipient are not merely establishments of a distinct person.
    """
    b_out = str(recipient_billing_country or "").upper() != "IN"
    r_out = str(recipient_habitual_country or "").upper() != "IN"
    cur = str(settlement_currency or "").upper()
    fx_ok = (cur != "INR" and len(cur) == 3) or bool(rbi_permitted_inr_vostro)

    conditions = {
        "1_supplier_in_india": str(seller_profile.get("seller_country", "IN")).upper() == "IN",
        "2_recipient_outside_india": b_out and r_out,
        "3_place_of_supply_outside_india_sec13": b_out and r_out,
        "4_convertible_fx_or_rbi_permitted_inr": fx_ok,
        "5_not_merely_establishments_of_distinct_person": not bool(distinct_person_same_entity),
    }
    qualifies_export = all(conditions.values())

    gst_registered = seller_profile.get("india_gst_status") == "registered" and bool(seller_profile.get("india_gstin"))
    lut_active = bool(seller_profile.get("india_lut_arn")) and seller_profile.get("india_lut_status") == "filed_verified"

    warnings: List[str] = []
    if not qualifies_export:
        classification = "domestic_or_non_qualifying_supply"
        warnings.append("Does NOT satisfy all 5 IGST s. 2(6) export-of-services conditions; treat as Indian GST-assessable supply.")
    elif gst_registered and lut_active:
        classification = "zero_rated_export_under_lut_sec16_3_a"
    elif gst_registered and not lut_active:
        classification = "export_requires_lut_or_igst_payment_sec16_3_b"
        warnings.append("Seller is GST-registered in India, so exporting without paying 18% IGST requires a verified annual Letter of Undertaking (Form GST RFD-11 ARN).")
    else:
        classification = "unregistered_supplier_export_ca_review_required"
        warnings.append("Seller GST status is currently unregistered/unverified; Indian Chartered Accountant must confirm CGST s. 24 inter-state/export compulsory-registration applicability before live export invoicing.")

    return {
        "qualifies_igst_sec_2_6_export": qualifies_export,
        "conditions": conditions,
        "gst_treatment": classification,
        "fema_rbi_requirements": [
            "Route cross-border collections only through an RBI-authorised Payment Aggregator – Cross Border (PA-CB) / AD Category-I bank.",
            "Record RBI Export Purpose Code (e.g., P0802 / P0807 — confirm exact software/information service purpose code with AD bank) and retain digital e-FIRA / FIRC advice matched to order_id.",
            "Reconcile gross buyer charge, gateway fee deduction, FX conversion rate, and net INR bank credit for Income-tax Act s. 44AA books and GSTR-1 Table 6A.",
        ],
        "warnings": warnings,
    }
