"""
Customer Support, 10-Category Complaint Register & Country Statutory Deadline Manager (`src/support/__init__.py`).
Section 12 requirements:
  - 10 support categories
  - Country-specific statutory acknowledgement & resolution deadlines (e.g., India 48h ack / 30d Grievance
    Officer resolution under Consumer Protection (E-Commerce) Rules 2020; Georgia 10-day PDPL privacy SLA;
    Canada 15d; UK/EU/NO/AU/CH/US 24h operational ack / 14d resolution).
  - Escalation & approaching-deadline admin view.
"""
from __future__ import annotations

import datetime
import secrets
import sqlite3
from typing import Any, Dict, List

from src.compliance.compliance_audit import append_audit_event
from src.compliance.country_registry import get_country_config, normalise_country_code

SUPPORT_CATEGORIES: Dict[str, str] = {
    "payment_problem": "1. Payment problem",
    "purchase_confirmation_missing": "2. Purchase confirmation missing",
    "download_failure": "3. Download failure",
    "application_access_problem": "4. Application access problem",
    "colour_analysis_feature_problem": "5. Colour-analysis feature problem",
    "pwa_offline_issue": "6. PWA / offline issue",
    "incorrect_product_description": "7. Incorrect product description",
    "refund_request": "8. Refund request",
    "privacy_request": "9. Privacy request",
    "general_complaint": "10. General complaint / Grievance Officer escalation",
}


def create_support_ticket(
    conn: sqlite3.Connection,
    customer_email: str,
    country_code: str,
    category: str,
    message_text: str,
    order_id: str | None = None,
) -> Dict[str, Any]:
    if category not in SUPPORT_CATEGORIES:
        raise ValueError(f"Unsupported support category: {category!r}")
    code = normalise_country_code(country_code)
    cfg = get_country_config(code)
    now = datetime.datetime.now(datetime.timezone.utc)
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    ack_hours = int(cfg["support_ack_hours"])
    res_days = 10 if (code == "GE" and category == "privacy_request") else int(cfg["support_resolution_days"])
    ack_due = (now + datetime.timedelta(hours=ack_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    res_due = (now + datetime.timedelta(days=res_days)).strftime("%Y-%m-%dT%H:%M:%SZ")

    ticket_id = "TKT-" + secrets.token_hex(5).upper()
    escalation = 1 if category in {"incorrect_product_description", "general_complaint", "privacy_request"} or code == "IN" else 0

    # Immediate automated durable acknowledgement issued upon submission (satisfies India 48h Rule 4(5) ack!)
    conn.execute(
        """
        INSERT INTO support_tickets
          (ticket_id, order_id, customer_email, country_code, category, message_text, status,
           escalation_level, ack_due_at, resolution_due_at, acknowledged_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'acknowledged', ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            order_id,
            customer_email.strip().lower(),
            code,
            category,
            message_text.strip()[:2000],
            escalation,
            ack_due,
            res_due,
            now_iso,
            now_iso,
        ),
    )
    append_audit_event(conn, "customer", "support_ticket_created", "support_ticket", ticket_id, {"country": code, "category": category})
    return {
        "ticket_id": ticket_id,
        "order_id": order_id,
        "country_code": code,
        "category": category,
        "category_label": SUPPORT_CATEGORIES[category],
        "status": "acknowledged",
        "acknowledged_at": now_iso,
        "ack_statutory_deadline": ack_due,
        "resolution_statutory_deadline": res_due,
        "grievance_officer_routed": code == "IN" or escalation > 0,
    }


def list_open_tickets_with_deadline_flags(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    now = datetime.datetime.now(datetime.timezone.utc)
    cur = conn.execute(
        """
        SELECT ticket_id, order_id, customer_email, country_code, category, status,
               escalation_level, ack_due_at, resolution_due_at, created_at
        FROM support_tickets
        WHERE status NOT IN ('resolved', 'closed')
        ORDER BY resolution_due_at ASC
        """
    )
    cols = [d[0] for d in cur.description]
    out: List[Dict[str, Any]] = []
    for r in cur.fetchall():
        d = dict(zip(cols, r))
        due_dt = datetime.datetime.fromisoformat(d["resolution_due_at"].replace("Z", "+00:00"))
        rem_hours = (due_dt - now).total_seconds() / 3600.0
        d["hours_until_deadline"] = round(rem_hours, 1)
        d["approaching_deadline"] = rem_hours <= 72.0
        out.append(d)
    return out
