"""
Refund & Quality Analytics Engine (`src/refunds/refund_analytics.py`).
Section 7F metrics: total orders, refund requests, refund approval rate, refund rate by country,
refund reason breakdown, product defect rate, download failure rate, customer-support resolution
time, duplicate-payment rate, chargeback rate, and customer satisfaction.
"""
from __future__ import annotations

import datetime
import sqlite3
from typing import Any, Dict


def compute_refund_analytics(conn: sqlite3.Connection) -> Dict[str, Any]:
    total_orders = int(conn.execute("SELECT COUNT(*) FROM orders WHERE payment_status IN ('succeeded','refunded','refunded_partial','chargeback')").fetchone()[0])
    total_requests = int(conn.execute("SELECT COUNT(*) FROM refund_requests").fetchone()[0])
    approved_requests = int(conn.execute("SELECT COUNT(*) FROM refund_requests WHERE decision = 'approved_full_refund'").fetchone()[0])
    chargebacks = int(conn.execute("SELECT COUNT(*) FROM orders WHERE payment_status = 'chargeback'").fetchone()[0])

    by_reason: Dict[str, int] = {}
    for cat, cnt in conn.execute("SELECT refund_category, COUNT(*) FROM refund_requests GROUP BY refund_category").fetchall():
        by_reason[cat] = int(cnt)

    orders_by_country = {c: int(n) for c, n in conn.execute("SELECT billing_country, COUNT(*) FROM orders WHERE payment_status != 'pending' GROUP BY billing_country").fetchall()}
    refunds_by_country = {c: int(n) for c, n in conn.execute("SELECT country_code, COUNT(*) FROM refund_requests WHERE decision = 'approved_full_refund' GROUP BY country_code").fetchall()}
    rate_by_country: Dict[str, float] = {}
    for c, o_cnt in orders_by_country.items():
        rate_by_country[c] = round((refunds_by_country.get(c, 0) / float(o_cnt)) * 100.0, 2) if o_cnt else 0.0

    defect_cnt = by_reason.get("digital_content_non_conformity", 0) + by_reason.get("digital_service_failure", 0)
    dl_fail_cnt = by_reason.get("defective_download", 0) + by_reason.get("broken_access", 0)
    dup_cnt = by_reason.get("duplicate_payment", 0)

    # Mean support resolution hours
    res_rows = conn.execute("SELECT created_at, resolved_at, satisfaction_score FROM support_tickets WHERE resolved_at IS NOT NULL").fetchall()
    res_hours = []
    sat_scores = []
    for c_at, r_at, sat in res_rows:
        try:
            dt1 = datetime.datetime.fromisoformat(c_at.replace("Z", "+00:00"))
            dt2 = datetime.datetime.fromisoformat(r_at.replace("Z", "+00:00"))
            res_hours.append(max(0.0, (dt2 - dt1).total_seconds() / 3600.0))
        except Exception:
            pass
        if sat is not None:
            sat_scores.append(float(sat))

    denom = float(total_orders) if total_orders > 0 else 1.0
    return {
        "total_orders": total_orders,
        "refund_requests": total_requests,
        "approved_refunds": approved_requests,
        "refund_approval_rate_pct": round((approved_requests / float(total_requests)) * 100.0, 2) if total_requests else 0.0,
        "refund_rate_by_country_pct": rate_by_country,
        "refund_reasons_count": by_reason,
        "product_defect_rate_pct": round((defect_cnt / denom) * 100.0, 2) if total_orders else 0.0,
        "download_failure_rate_pct": round((dl_fail_cnt / denom) * 100.0, 2) if total_orders else 0.0,
        "duplicate_payment_rate_pct": round((dup_cnt / denom) * 100.0, 2) if total_orders else 0.0,
        "chargeback_rate_pct": round((chargebacks / denom) * 100.0, 2) if total_orders else 0.0,
        "mean_support_resolution_hours": round(sum(res_hours) / len(res_hours), 2) if res_hours else None,
        "mean_customer_satisfaction_5pt": round(sum(sat_scores) / len(sat_scores), 2) if sat_scores else None,
    }
