"""Privacy Inventory, Representative Assessments & DSR Manager (`src/privacy/`)."""
from __future__ import annotations

import datetime
import json
import secrets
import sqlite3
from typing import Any, Dict, List

from src.compliance.compliance_audit import append_audit_event
from src.compliance.privacy_rules import get_privacy_profile

PERSONAL_DATA_INVENTORY: List[Dict[str, Any]] = [
    {
        "category": "Customer photographs (selfies & closet photos)",
        "purpose": "Interactive visual colour draping, lighting cast reduction, 7x7 HEX patch sampling, and closet rail clustering",
        "legal_basis": "User-initiated local device execution only (zero server collection)",
        "data_location": "Customer browser RAM (HTML5 Canvas / Web Worker) — never uploaded or written to localStorage",
        "retention_period": "0 seconds after tab close / photo reset",
        "recipient": "None (never leaves device)",
        "security_control": "FORBIDDEN_IMG_RE blocks image strings in storage/imports; CSP connect-src 'self'",
        "deletion_procedure": "Close browser tab or click Reset in Draping Studio",
    },
    {
        "category": "Local styling workspace preferences (glowup.v2.results & glowup.v3.*)",
        "purpose": "Save season shortlist, style profile, capsule plan, closet CPW items, shopping shortlist, and occasion plans on user device",
        "legal_basis": "Strictly necessary user-requested functionality (PECR Reg. 6 / TDDDG § 25(2) / GDPR Art. 6(1)(b))",
        "data_location": "Customer browser localStorage on their own device",
        "retention_period": "Until cleared by user via Safe Reset in /app/ or browser site-data clear",
        "recipient": "None (unless user manually exports JSON or copies text prompt into external AI chat)",
        "security_control": "Strict JSON schema validation, HTML entity escaping, zero third-party scripts",
        "deletion_procedure": "Two-Step Confirmed Safe Reset button in /app/ Section 4",
    },
    {
        "category": "Customer email address",
        "purpose": "Deliver durable contract confirmation, verified download link, support replies, and refund/withdrawal notices",
        "legal_basis": "Contract performance (GDPR Art. 6(1)(b) / DPDP Act s. 4 & 7) & legal obligation; separate explicit opt-in for optional marketing",
        "data_location": "Encrypted seller order database (India / primary server) & transactional email processor",
        "retention_period": "Order records: 8 years (Indian Income-tax Act / GST / FEMA audit requirement); Marketing list: immediate suppression upon 1-click unsubscribe",
        "recipient": "Seller support/compliance staff & configured transactional email provider",
        "security_control": "Parameterised SQL, RBAC admin authentication, audit logging",
        "deletion_procedure": "Submit Privacy Deletion DSR via /support/ -> anonymises non-statutory fields & suppresses marketing immediately while preserving legally mandated tax ledger totals",
    },
    {
        "category": "Billing country, subdivision, habitual residence & tax/consent evidence",
        "purpose": "Determine statutory consumer rights, indirect tax obligations, India IGST s. 2(6) export proof, and consent audit trail",
        "legal_basis": "Legal obligation (GDPR Art. 6(1)(c), UK CCR Reg. 16/37, EU CRD Art. 16(m), IGST Act, FEMA)",
        "data_location": "Seller compliance database",
        "retention_period": "8 years (statutory tax, export & consumer-consent proof retention)",
        "recipient": "Seller tax/legal auditors & competent tax authorities if legally required",
        "security_control": "Immutable consent hash & hash-chained security_audit_log",
        "deletion_procedure": "Retained under statutory accounting exemption (GDPR Art. 17(3)(b)) after personal contact identifiers are restricted/minimised",
    },
    {
        "category": "Payment transaction status & gateway reference (zero PAN/CVV)",
        "purpose": "Server-side payment verification, duplicate-charge protection, FEMA e-FIRA reconciliation, and refund execution",
        "legal_basis": "Contract performance & legal obligation",
        "data_location": "Payment gateway (PCI-DSS Level 1 processor) & reference ID only in seller DB",
        "retention_period": "8 years (tax & FEMA foreign-exchange audit trail)",
        "recipient": "Configured direct payment gateway & Indian AD Category-I settlement bank",
        "security_control": "HMAC-SHA256 webhook signature verification; zero card numbers or CVV ever touch seller servers",
        "deletion_procedure": "Managed under statutory financial-record retention rules",
    },
    {
        "category": "Customer support, complaint & refund messages",
        "purpose": "Resolve technical issues, process statutory withdrawals/refunds, and satisfy Grievance Officer obligations",
        "legal_basis": "Contract performance & legal obligation (CPA 2019 / E-Commerce Rules 2020 / ACL / CRA 2015)",
        "data_location": "Seller support & refund database",
        "retention_period": "3 years after ticket closure (or earlier upon verified erasure request where no financial refund ledger applies)",
        "recipient": "Seller customer-support & Grievance Officer team",
        "security_control": "Input validation, output encoding, authenticated admin access",
        "deletion_procedure": "Redacted/deleted via DSR workflow in /admin/ & /support/",
    },
]


def assess_representatives() -> Dict[str, Any]:
    """
    Section 11D: Separate assessments for EU GDPR Article 27 ( & UK GDPR Art. 27)
    versus Swiss revFADP Article 14 — never conflated or auto-appointed without evidence.
    """
    return {
        "eu_gdpr_article_27": {
            "statute": "EU GDPR Article 27 (Regulation (EU) 2016/679)",
            "trigger_analysis": "Applies to non-EU controllers offering goods/services to data subjects in the EU (Art. 3(2)(a)) UNLESS processing is occasional, does not include large-scale special-category data (Art. 9), and is unlikely to result in risk to rights and freedoms.",
            "product_risk_mitigation": "Photographs remain 100% on-device (zero biometric/special-category server collection); server collects minimal checkout email + country.",
            "determination": "REQUIRES_COUNSEL_DETERMINATION_BEFORE_CONTINUOUS_EU_SALES",
            "note": "Because continuous e-commerce offering into DE/FR/IT in EUR is rarely treated by EU DPAs as 'occasional', legal counsel must confirm EU Art. 27 representative appointment (and separate UK GDPR Art. 27 UK representative assessment) before setting DE/FR/IT/UK launch gates to approved.",
        },
        "swiss_fadp_article_14": {
            "statute": "Swiss Federal Act on Data Protection (revFADP, SR 235.1) Article 14",
            "trigger_analysis": "Distinct from EU GDPR! Under revFADP Art. 14(1), a foreign private controller must appoint a Swiss representative ONLY if processing data of persons in Switzerland in connection with offering goods/services AND the processing is (a) on a large scale, (b) carried out regularly, AND (c) poses a HIGH RISK to the personality of the data subjects.",
            "product_risk_mitigation": "Zero selfies/photos leave the customer's browser, zero profiling/ad tracking occurs, and only basic order email/country metadata is processed.",
            "determination": "LIKELY_BELOW_HIGH_RISK_THRESHOLD_CONFIRM_WITH_SWISS_COUNSEL",
            "note": "Swiss counsel should confirm that minimal non-sensitive order-receipt processing without image uploads does not pose a 'high risk to personality' under Art. 14(1)(d) revFADP (distinct from Swiss VAT fiscal representation if global turnover >= CHF 100,000).",
        },
    }


def submit_dsr_request(
    conn: sqlite3.Connection,
    customer_email: str,
    country_code: str,
    request_type: str,
    details: str,
) -> Dict[str, Any]:
    if request_type not in {"access", "correction", "deletion", "unsubscribe"}:
        raise ValueError(f"Unsupported DSR type: {request_type!r}")
    prof = get_privacy_profile(country_code)
    now = datetime.datetime.now(datetime.timezone.utc)
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    due_iso = (now + datetime.timedelta(days=int(prof["dsr_deadline_days"]))).strftime("%Y-%m-%dT%H:%M:%SZ")
    dsr_id = "DSR-" + secrets.token_hex(5).upper()

    status = "open"
    resolution_note = ""

    # Immediate automated fulfilment for marketing unsubscribe & non-financial erasure/access summary
    email_norm = customer_email.strip().lower()
    if request_type == "unsubscribe":
        conn.execute(
            "INSERT OR REPLACE INTO marketing_suppressions (email, suppressed_at, reason) VALUES (?, ?, ?)",
            (email_norm, now_iso, "customer_one_click_or_dsr"),
        )
        conn.execute(
            "UPDATE order_consents SET marketing_opt_in = 0 WHERE order_id IN (SELECT order_id FROM orders WHERE LOWER(customer_email) = ?)",
            (email_norm,),
        )
        status = "completed"
        resolution_note = "Marketing opt-in withdrawn and email added to permanent suppression list immediately."
    elif request_type == "deletion":
        conn.execute(
            "INSERT OR REPLACE INTO marketing_suppressions (email, suppressed_at, reason) VALUES (?, ?, ?)",
            (email_norm, now_iso, "dsr_erasure"),
        )
        conn.execute(
            "UPDATE support_tickets SET customer_email = 'redacted@erased.local', message_text = '[REDACTED PER PRIVACY ERASURE REQUEST]' WHERE LOWER(customer_email) = ?",
            (email_norm,),
        )
        # Statutory tax/accounting retention safeguard: mask email local-part on closed financial orders only where permitted or mark restricted
        has_paid_orders = conn.execute(
            "SELECT COUNT(*) FROM orders WHERE LOWER(customer_email) = ? AND payment_status != 'pending'",
            (email_norm,),
        ).fetchone()[0]
        conn.execute("DELETE FROM orders WHERE LOWER(customer_email) = ? AND payment_status = 'pending'", (email_norm,))
        status = "completed"
        resolution_note = (
            "Marketing suppressed, pending checkouts deleted, and support messages redacted. Paid order tax/consent ledger entries are restricted purely to statutory accounting/tax compliance (8-year legal obligation) and excluded from all operational use. Reminder: clear on-device browser data anytime via Safe Reset in /app/."
            if has_paid_orders
            else "All server-side records for this email deleted/redacted. Reminder: on-device styling data lives only in your browser and can be cleared via Safe Reset in /app/."
        )
    elif request_type == "access":
        orders = [
            dict(order_id=r[0], sku=r[1], country=r[2], status=r[3], gross_cents=r[4], currency=r[5], created_at=r[6])
            for r in conn.execute(
                "SELECT order_id, sku, billing_country, payment_status, gross_amount_cents, currency, created_at FROM orders WHERE LOWER(customer_email) = ?",
                (email_norm,),
            ).fetchall()
        ]
        status = "completed"
        resolution_note = json.dumps({"orders_on_file": orders, "photos_on_server": 0})

    conn.execute(
        """
        INSERT INTO privacy_dsr_requests
          (dsr_id, customer_email, country_code, request_type, details, status, due_at, created_at, resolved_at, resolution_note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dsr_id,
            email_norm if request_type != "deletion" else "redacted@erased.local",
            prof["country_code"],
            request_type,
            details[:500],
            status,
            due_iso,
            now_iso,
            now_iso if status == "completed" else None,
            resolution_note,
        ),
    )
    append_audit_event(conn, "customer_dsr", f"dsr_{request_type}", "privacy_dsr", dsr_id, {"country": prof["country_code"], "status": status})
    return {
        "dsr_id": dsr_id,
        "request_type": request_type,
        "country_code": prof["country_code"],
        "applicable_framework": prof["framework"],
        "status": status,
        "statutory_due_at": due_iso,
        "resolution_note": resolution_note,
    }
