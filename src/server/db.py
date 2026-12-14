"""
SQLite WAL Database & Idempotent Schema Migrations (`src/server/db.py`).
Uses 100% parameterised SQL queries; never invents GST/VAT numbers or legal approvals.
"""
from __future__ import annotations

import datetime
import json
import sqlite3
from pathlib import Path
from typing import Any, Dict

from src.compliance.country_launch_gates import build_initial_country_gate_rows
from src.compliance.country_registry import SUPPORTED_COUNTRIES_ORDER
from src.compliance.legal_documents import get_all_country_supplements, get_all_global_documents

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_DB_PATH = ROOT / "var" / "compliance.sqlite3"

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
  migration_id TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS seller_profile_config (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  seller_country TEXT NOT NULL DEFAULT 'IN',
  legal_entity_name TEXT NOT NULL,
  trading_name TEXT NOT NULL,
  registered_address TEXT NOT NULL,
  business_registration_ref TEXT,
  india_gst_status TEXT NOT NULL,
  india_gstin TEXT,
  india_lut_status TEXT NOT NULL,
  india_lut_arn TEXT,
  support_email TEXT NOT NULL,
  grievance_officer_name TEXT NOT NULL,
  grievance_officer_designation TEXT NOT NULL,
  grievance_officer_email TEXT NOT NULL,
  payment_gateway_provider TEXT NOT NULL,
  payment_gateway_live_approved INTEGER NOT NULL DEFAULT 0,
  eu_art27_rep_status TEXT NOT NULL DEFAULT 'assessment_required',
  uk_art27_rep_status TEXT NOT NULL DEFAULT 'assessment_required',
  ch_art14_rep_status TEXT NOT NULL DEFAULT 'assessed_below_high_risk_pending_counsel_confirm',
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS country_compliance_gates (
  country_code TEXT PRIMARY KEY,
  country_name TEXT NOT NULL,
  research_status TEXT NOT NULL,
  applicable_legislation TEXT NOT NULL,
  official_source_url TEXT NOT NULL,
  last_verified_date TEXT NOT NULL,
  tax_status TEXT NOT NULL,
  registration_requirement TEXT NOT NULL,
  privacy_status TEXT NOT NULL,
  consumer_law_status TEXT NOT NULL,
  checkout_status TEXT NOT NULL,
  refund_status TEXT NOT NULL,
  accessibility_status TEXT NOT NULL,
  language_status TEXT NOT NULL,
  legal_approval_status TEXT NOT NULL,
  payment_approval_status TEXT NOT NULL,
  launch_decision TEXT NOT NULL,
  outstanding_actions_json TEXT NOT NULL,
  approved_by TEXT,
  approved_at TEXT,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS country_tax_registrations (
  country_code TEXT PRIMARY KEY,
  registration_status TEXT NOT NULL DEFAULT 'unregistered',
  registration_number TEXT,
  verified_rate_pct REAL,
  tax_inclusive_pricing INTEGER NOT NULL DEFAULT 1,
  verified_by TEXT,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS legal_document_versions (
  doc_key TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  version TEXT NOT NULL,
  country_scope TEXT NOT NULL,
  effective_date TEXT NOT NULL,
  approval_status TEXT NOT NULL,
  last_review_date TEXT,
  sha256_hash TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
  order_id TEXT PRIMARY KEY,
  sku TEXT NOT NULL,
  product_version TEXT NOT NULL,
  customer_email TEXT NOT NULL,
  billing_country TEXT NOT NULL,
  billing_subdivision TEXT,
  habitual_residence_country TEXT NOT NULL,
  connecting_factor_mismatch INTEGER NOT NULL DEFAULT 0,
  preferred_language TEXT NOT NULL,
  currency TEXT NOT NULL,
  net_amount_cents INTEGER NOT NULL,
  tax_amount_cents INTEGER NOT NULL,
  gross_amount_cents INTEGER NOT NULL,
  applied_tax_rate_pct REAL NOT NULL DEFAULT 0.0,
  tax_mode TEXT NOT NULL,
  india_export_treatment TEXT NOT NULL,
  payment_provider TEXT NOT NULL,
  gateway_order_ref TEXT,
  payment_status TEXT NOT NULL DEFAULT 'pending',
  durable_confirmation_sent INTEGER NOT NULL DEFAULT 0,
  precontract_disclosures_complete INTEGER NOT NULL DEFAULT 1,
  delivery_token_hash TEXT,
  delivery_accessed_at TEXT,
  efira_firc_ref TEXT,
  is_sandbox_order INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_consents (
  order_id TEXT PRIMARY KEY REFERENCES orders(order_id) ON DELETE CASCADE,
  terms_version TEXT NOT NULL,
  privacy_version TEXT NOT NULL,
  refund_policy_version TEXT NOT NULL,
  consent_wording_sha256 TEXT NOT NULL,
  terms_accepted INTEGER NOT NULL,
  immediate_delivery_consent INTEGER NOT NULL,
  withdrawal_loss_acknowledged INTEGER NOT NULL,
  marketing_opt_in INTEGER NOT NULL DEFAULT 0,
  user_agent_summary TEXT,
  recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS webhook_events (
  event_id TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  event_type TEXT NOT NULL,
  order_id TEXT NOT NULL,
  signature_verified INTEGER NOT NULL,
  payload_json TEXT NOT NULL,
  processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS refund_requests (
  refund_id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  customer_email TEXT NOT NULL,
  country_code TEXT NOT NULL,
  refund_category TEXT NOT NULL,
  reason_detail TEXT NOT NULL,
  applicable_legal_rule TEXT NOT NULL,
  requested_amount_cents INTEGER NOT NULL,
  approved_amount_cents INTEGER NOT NULL,
  currency TEXT NOT NULL,
  decision TEXT NOT NULL,
  decision_reason TEXT NOT NULL,
  decision_trace_json TEXT NOT NULL,
  gateway_refund_ref TEXT,
  requested_at TEXT NOT NULL,
  resolved_at TEXT
);

CREATE TABLE IF NOT EXISTS support_tickets (
  ticket_id TEXT PRIMARY KEY,
  order_id TEXT,
  customer_email TEXT NOT NULL,
  country_code TEXT NOT NULL,
  category TEXT NOT NULL,
  message_text TEXT NOT NULL,
  status TEXT NOT NULL,
  escalation_level INTEGER NOT NULL DEFAULT 0,
  ack_due_at TEXT NOT NULL,
  resolution_due_at TEXT NOT NULL,
  acknowledged_at TEXT,
  resolved_at TEXT,
  resolution_note TEXT,
  satisfaction_score INTEGER,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS privacy_dsr_requests (
  dsr_id TEXT PRIMARY KEY,
  customer_email TEXT NOT NULL,
  country_code TEXT NOT NULL,
  request_type TEXT NOT NULL,
  details TEXT NOT NULL,
  status TEXT NOT NULL,
  due_at TEXT NOT NULL,
  created_at TEXT NOT NULL,
  resolved_at TEXT,
  resolution_note TEXT
);

CREATE TABLE IF NOT EXISTS marketing_suppressions (
  email TEXT PRIMARY KEY,
  suppressed_at TEXT NOT NULL,
  reason TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS security_audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  actor TEXT NOT NULL,
  event_type TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  prev_hash TEXT NOT NULL,
  entry_hash TEXT NOT NULL
);
"""


def connect_db(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    if str(db_path) != ":memory:":
        p = Path(db_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(p), check_same_thread=False)
    else:
        conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    conn.executescript(SCHEMA_SQL)

    if not conn.execute("SELECT 1 FROM schema_migrations WHERE migration_id = '001_initial_compliance'").fetchone():
        conn.execute(
            "INSERT INTO schema_migrations (migration_id, applied_at) VALUES ('001_initial_compliance', ?)",
            (now_iso,),
        )

    if not conn.execute("SELECT 1 FROM seller_profile_config WHERE id = 1").fetchone():
        conn.execute(
            """
            INSERT INTO seller_profile_config (
              id, seller_country, legal_entity_name, trading_name, registered_address,
              business_registration_ref, india_gst_status, india_gstin, india_lut_status, india_lut_arn,
              support_email, grievance_officer_name, grievance_officer_designation,
              grievance_officer_email, payment_gateway_provider, payment_gateway_live_approved, updated_at
            ) VALUES (
              1, 'IN', '[CONFIGURE_INDIAN_LEGAL_ENTITY_NAME]', 'Capsule Glow Studio',
              '[CONFIGURE_REGISTERED_INDIAN_BUSINESS_ADDRESS]', NULL,
              'unregistered_pending_ca_review', NULL, 'not_filed', NULL,
              'dhinetrya@gmail.com', '[CONFIGURE_GRIEVANCE_OFFICER_NAME]',
              'Grievance Redressal & Data Protection Officer (India)',
              'dhinetrya@gmail.com', 'razorpay_direct', 0, ?
            )
            """,
            (now_iso,),
        )

    for g in build_initial_country_gate_rows():
        if not conn.execute("SELECT 1 FROM country_compliance_gates WHERE country_code = ?", (g["country_code"],)).fetchone():
            conn.execute(
                """
                INSERT INTO country_compliance_gates (
                  country_code, country_name, research_status, applicable_legislation, official_source_url,
                  last_verified_date, tax_status, registration_requirement, privacy_status,
                  consumer_law_status, checkout_status, refund_status, accessibility_status,
                  language_status, legal_approval_status, payment_approval_status, launch_decision,
                  outstanding_actions_json, approved_by, approved_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    g["country_code"], g["country_name"], g["research_status"], g["applicable_legislation"],
                    g["official_source_url"], g["last_verified_date"], g["tax_status"], g["registration_requirement"],
                    g["privacy_status"], g["consumer_law_status"], g["checkout_status"], g["refund_status"],
                    g["accessibility_status"], g["language_status"], g["legal_approval_status"],
                    g["payment_approval_status"], g["launch_decision"], json.dumps(g["outstanding_actions"]),
                    g["approved_by"], g["approved_at"], now_iso,
                ),
            )

    for c_code in SUPPORTED_COUNTRIES_ORDER:
        if not conn.execute("SELECT 1 FROM country_tax_registrations WHERE country_code = ?", (c_code,)).fetchone():
            conn.execute(
                "INSERT INTO country_tax_registrations (country_code, registration_status, updated_at) VALUES (?, 'unregistered', ?)",
                (c_code, now_iso),
            )

    for doc in get_all_global_documents():
        conn.execute(
            """
            INSERT OR REPLACE INTO legal_document_versions
              (doc_key, title, version, country_scope, effective_date, approval_status, last_review_date, sha256_hash, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc["doc_id"], doc["title"], doc["version"], doc["country_scope"],
                doc["effective_date"], doc["approval_status"], doc["last_legal_review_date"], doc["sha256"], now_iso,
            ),
        )
    for skey, supp in get_all_country_supplements().items():
        conn.execute(
            """
            INSERT OR REPLACE INTO legal_document_versions
              (doc_key, title, version, country_scope, effective_date, approval_status, last_review_date, sha256_hash, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (
                supp["supplement_id"], supp["title"], supp["version"], ",".join(supp["countries"]),
                supp["effective_date"], supp["approval_status"], supp["sha256"], now_iso,
            ),
        )
    conn.commit()


def get_seller_profile(conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM seller_profile_config WHERE id = 1").fetchone()
    return dict(row) if row else {}
