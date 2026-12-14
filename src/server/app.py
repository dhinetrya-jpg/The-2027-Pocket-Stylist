"""
Complete International Compliance, Checkout, Webhook, Delivery, Refund, Support & Admin Application Service
(`src/server/app.py`).
Exposes:
  1. `ComplianceApplicationService`: clean Python service API callable directly or over HTTP/WSGI.
  2. `create_http_server`: standard-library `ThreadingHTTPServer` serving both `release/ship/web/`
     static studios and all `/api/v1/*` JSON endpoints with security headers, rate-limiting,
     admin session + CSRF protection, and HMAC-verified payment webhooks.
"""
from __future__ import annotations

import datetime
import http.cookies
import http.server
import json
import mimetypes
import os
import secrets
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from src.compliance.checkout_disclosure import build_checkout_Context, validate_checkout_consents
from src.compliance.compliance_audit import append_audit_event, list_recent_audit_events
from src.compliance.country_launch_gates import VALID_GATE_STATES, evaluate_can_approve_country_for_launch
from src.compliance.country_registry import SUPPORTED_COUNTRIES_ORDER, list_supported_countries, normalise_country_code
from src.compliance.legal_documents import get_all_country_supplements, get_all_global_documents, get_supplement_for_country
from src.payments.gateway_abstraction import ConfigurableHmacGatewayAdapter, GATEWAY_EVALUATION_MATRIX_INDIA
from src.privacy import PERSONAL_DATA_INVENTORY, assess_representatives, submit_dsr_request
from src.refunds.refund_analytics import compute_refund_analytics
from src.refunds.refund_engine import REFUND_CATEGORIES, evaluate_refund_request
from src.support import SUPPORT_CATEGORIES, create_support_ticket, list_open_tickets_with_deadline_flags
from src.tax.tax_calculator import calculate_order_pricing_and_tax, compute_threshold_alerts
from src.tax.tax_registry import TAX_REGISTRY
from .db import DEFAULT_DB_PATH, ROOT, connect_db, get_seller_profile
from .security import (
    SECURITY_HEADERS,
    AdminSessionStore,
    SlidingWindowRateLimiter,
    generate_delivery_token,
    hash_token,
    is_valid_email,
)


class ComplianceApplicationService:
    def __init__(
        self,
        db_path: Path | str = DEFAULT_DB_PATH,
        webhook_secret: str | None = None,
        admin_token: str | None = None,
        support_token: str | None = None,
        ship_root: Path | None = None,
    ) -> None:
        self.conn: sqlite3.Connection = connect_db(db_path)
        self.webhook_secret = webhook_secret or os.environ.get("GLOWUP_WEBHOOK_SECRET", "dev-only-override-in-prod-env")
        adm_tok = admin_token or os.environ.get("GLOWUP_ADMIN_TOKEN", "")
        sup_tok = support_token or os.environ.get("GLOWUP_SUPPORT_TOKEN", "")
        self.sessions = AdminSessionStore(adm_tok, sup_tok or None)
        self.ship_root = ship_root or (ROOT / "release" / "ship")

    def _now_iso(self) -> str:
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _get_gate_row(self, country_code: str) -> Dict[str, Any]:
        code = normalise_country_code(country_code)
        row = self.conn.execute("SELECT * FROM country_compliance_gates WHERE country_code = ?", (code,)).fetchone()
        d = dict(row)
        d["outstanding_actions"] = json.loads(d.pop("outstanding_actions_json") or "[]")
        return d

    def _get_tax_reg(self, country_code: str) -> Optional[Dict[str, Any]]:
        code = normalise_country_code(country_code)
        row = self.conn.execute("SELECT * FROM country_tax_registrations WHERE country_code = ?", (code,)).fetchone()
        return dict(row) if row else None

    def get_asset_inventory(self) -> Dict[str, Any]:
        web_dir = self.ship_root / "web"
        bundle_dir = self.ship_root / "customer_bundle"
        cards = sorted((web_dir / "assets" / "cards").glob("*.png")) if (web_dir / "assets" / "cards").exists() else []
        lbs = sorted((web_dir / "assets" / "lookbooks").glob("*.pdf")) if (web_dir / "assets" / "lookbooks").exists() else []
        pdfs = sorted(bundle_dir.rglob("*.pdf")) if bundle_dir.exists() else []
        xlsx = bundle_dir / "google_drive_bundle" / "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx"
        zip_p = bundle_dir / "OPTIONAL_OFFLINE_BACKUP.zip"
        return {
            "verified": len(cards) == 32 and len(lbs) == 16 and len(pdfs) >= 22 and xlsx.is_file() and zip_p.is_file(),
            "swatch_cards_png_count": len(cards),
            "web_lookbooks_pdf_count": len(lbs),
            "bundle_pdfs_count": len(pdfs),
            "excel_tracker_present": xlsx.is_file(),
            "offline_backup_zip_present": zip_p.is_file(),
            "offline_backup_zip_bytes": zip_p.stat().st_size if zip_p.is_file() else 0,
        }

    def get_checkout_context(
        self,
        billing_country: str,
        habitual_residence_country: Optional[str] = None,
        billing_subdivision: Optional[str] = None,
        preferred_language: Optional[str] = None,
        sku: str = "kit_2027",
    ) -> Dict[str, Any]:
        b_code = normalise_country_code(billing_country)
        seller = get_seller_profile(self.conn)
        tax_reg = self._get_tax_reg(b_code)
        tax_quote = calculate_order_pricing_and_tax(
            sku=sku,
            billing_country=b_code,
            habitual_residence_country=habitual_residence_country,
            billing_subdivision=billing_subdivision,
            seller_profile=seller,
            active_registration=tax_reg,
        )
        r_code = normalise_country_code(habitual_residence_country) if habitual_residence_country else b_code
        gate_b = self._get_gate_row(b_code)
        gate_r = self._get_gate_row(r_code)
        # Both billing and residence countries must be approved for live commercial checkout!
        eff_gate = gate_b if gate_b["launch_decision"] != "approved_for_launch" else gate_r
        return build_checkout_Context(
            billing_country=b_code,
            habitual_residence_country=r_code,
            billing_subdivision=billing_subdivision,
            preferred_language=preferred_language,
            sku=sku,
            tax_quote=tax_quote,
            seller_profile=seller,
            gate_row=eff_gate,
        )

    def create_order(self, payload: Dict[str, Any], return_base_url: str = "https://glowup-studio-2027.dhinetrya.workers.dev") -> Dict[str, Any]:
        email = str(payload.get("customer_email") or "").strip().lower()
        if not is_valid_email(email):
            raise ValueError("A valid customer email address is required for durable contract confirmation and delivery.")

        b_country = normalise_country_code(payload.get("billing_country"))
        r_country = normalise_country_code(payload.get("habitual_residence_country") or b_country)
        sub = str(payload.get("billing_subdivision") or "").strip().upper() or None
        lang = str(payload.get("preferred_language") or "").strip().lower() or None
        sku = str(payload.get("sku") or "kit_2027").strip()
        sandbox_mode = bool(payload.get("sandbox_simulation", False))

        ctx = self.get_checkout_context(b_country, r_country, sub, lang, sku)
        if not ctx["country_launch_gate"]["purchasable_live"] and not sandbox_mode:
            raise PermissionError(
                f"Commercial launch gate for {b_country}/{r_country} is currently '{ctx['country_launch_gate']['launch_decision']}'. "
                "Live orders cannot be accepted until legal, tax, and payment approvals are completed."
            )

        consents_in = payload.get("consents") or {}
        consent_errors = validate_checkout_consents(ctx, consents_in)
        if consent_errors:
            raise ValueError("; ".join(consent_errors))

        seller = get_seller_profile(self.conn)
        adapter = ConfigurableHmacGatewayAdapter(
            seller["payment_gateway_provider"],
            live_api_configured=bool(seller["payment_gateway_live_approved"]) and not sandbox_mode,
        )

        order_id = "ORD-" + secrets.token_hex(6).upper()
        now_iso = self._now_iso()
        tq = ctx["pricing_and_tax"]
        jur = ctx["jurisdiction"]
        vers = ctx["versions"]

        order_dict = {
            "order_id": order_id,
            "sku": sku,
            "currency": tq["currency"],
            "gross_amount_cents": tq["gross_amount_cents"],
        }
        gw_session = adapter.create_checkout_session(order_dict, return_base_url)

        self.conn.execute(
            """
            INSERT INTO orders (
              order_id, sku, product_version, customer_email, billing_country, billing_subdivision,
              habitual_residence_country, connecting_factor_mismatch, preferred_language, currency,
              net_amount_cents, tax_amount_cents, gross_amount_cents, applied_tax_rate_pct,
              tax_mode, india_export_treatment, payment_provider, gateway_order_ref, payment_status,
              durable_confirmation_sent, precontract_disclosures_complete, is_sandbox_order, created_at, updated_at
            ) VALUES (?, ?, '3.1.0', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', 0, 1, ?, ?, ?)
            """,
            (
                order_id, sku, email, jur["billing_country"], jur["billing_subdivision"],
                jur["habitual_residence_country"], 1 if jur["connecting_factor_mismatch"] else 0,
                ctx["language"], tq["currency"], tq["net_amount_cents"], tq["tax_amount_cents"],
                tq["gross_amount_cents"], tq["applied_rate_pct"], tq["tax_mode"],
                tq["india_export_assessment"]["gst_treatment"], adapter.provider_id,
                gw_session["gateway_order_ref"], 1 if sandbox_mode else 0, now_iso, now_iso,
            ),
        )
        self.conn.execute(
            """
            INSERT INTO order_consents (
              order_id, terms_version, privacy_version, refund_policy_version, consent_wording_sha256,
              terms_accepted, immediate_delivery_consent, withdrawal_loss_acknowledged, marketing_opt_in,
              user_agent_summary, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_id, vers["terms_version"], vers["privacy_version"], vers["refund_policy_version"],
                vers["consent_wording_sha256"],
                1 if consents_in.get("terms_accepted") is True else 0,
                1 if consents_in.get("immediate_delivery_consent") is True else 0,
                1 if consents_in.get("withdrawal_loss_acknowledged") is True else 0,
                1 if consents_in.get("marketing_opt_in") is True else 0,
                str(payload.get("user_agent") or "")[:180],
                now_iso,
            ),
        )
        if consents_in.get("marketing_opt_in") is not True:
            # Never opt customer in silently
            pass
        append_audit_event(self.conn, "checkout", "order_created_pending_payment", "order", order_id, {"country": jur["billing_country"], "sku": sku, "sandbox": sandbox_mode})
        self.conn.commit()
        return {
            "order_id": order_id,
            "payment_status": "pending",
            "product_unlocked": False,  # NEVER unlocked before verified server payment webhook!
            "gateway_session": gw_session,
            "pricing_and_tax": tq,
            "recorded_versions": vers,
        }

    def process_payment_webhook(
        self,
        raw_body: bytes,
        signature_header: str,
        timestamp_header: str,
    ) -> Dict[str, Any]:
        seller = get_seller_profile(self.conn)
        adapter = ConfigurableHmacGatewayAdapter(seller["payment_gateway_provider"])
        if not adapter.verify_webhook_signature(raw_body, signature_header, timestamp_header, self.webhook_secret):
            append_audit_event(self.conn, "webhook", "webhook_signature_rejected", "webhook", "unverified", {"sig_present": bool(signature_header)})
            self.conn.commit()
            raise PermissionError("Invalid or expired webhook HMAC signature.")

        evt = json.loads(raw_body.decode("utf-8"))
        event_id = str(evt.get("event_id") or "").strip()
        event_type = str(evt.get("event_type") or "").strip()
        order_id = str(evt.get("order_id") or "").strip()
        if not event_id or not event_type or not order_id:
            raise ValueError("Webhook payload missing event_id, event_type, or order_id.")

        # Idempotent duplicate-event guard!
        existing = self.conn.execute("SELECT event_id FROM webhook_events WHERE event_id = ?", (event_id,)).fetchone()
        if existing:
            return {"status": "duplicate_ignored", "event_id": event_id, "order_id": order_id}

        order_row = self.conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not order_row:
            raise LookupError(f"Order not found: {order_id}")

        now_iso = self._now_iso()
        self.conn.execute(
            "INSERT INTO webhook_events (event_id, provider, event_type, order_id, signature_verified, payload_json, processed_at) VALUES (?, ?, ?, ?, 1, ?, ?)",
            (event_id, adapter.provider_id, event_type, order_id, raw_body.decode("utf-8"), now_iso),
        )

        delivery_token_raw: Optional[str] = None
        if event_type == "payment.succeeded":
            # Detect accidental duplicate charge against an already-succeeded order!
            if order_row["payment_status"] == "succeeded":
                append_audit_event(self.conn, "webhook", "duplicate_capture_detected", "order", order_id, {"event_id": event_id})
                self.conn.commit()
                return {"status": "duplicate_charge_flagged", "event_id": event_id, "order_id": order_id}

            delivery_token_raw, token_hash = generate_delivery_token()
            efira_ref = str(evt.get("efira_firc_ref") or f"EFIRA-PENDING-{order_id}")
            self.conn.execute(
                """
                UPDATE orders
                SET payment_status = 'succeeded',
                    durable_confirmation_sent = 1,
                    delivery_token_hash = ?,
                    efira_firc_ref = ?,
                    updated_at = ?
                WHERE order_id = ?
                """,
                (token_hash, efira_ref, now_iso, order_id),
            )
            append_audit_event(self.conn, "webhook", "payment_confirmed_and_durable_receipt_issued", "order", order_id, {"event_id": event_id})
        elif event_type == "payment.failed":
            self.conn.execute(
                "UPDATE orders SET payment_status = 'failed', updated_at = ? WHERE order_id = ? AND payment_status = 'pending'",
                (now_iso, order_id),
            )
            append_audit_event(self.conn, "webhook", "payment_failed", "order", order_id, {"event_id": event_id})
        elif event_type == "payment.chargeback":
            self.conn.execute(
                "UPDATE orders SET payment_status = 'chargeback', delivery_token_hash = NULL, updated_at = ? WHERE order_id = ?",
                (now_iso, order_id),
            )
            append_audit_event(self.conn, "webhook", "chargeback_recorded", "order", order_id, {"event_id": event_id})

        self.conn.commit()
        return {
            "status": "processed",
            "event_id": event_id,
            "order_id": order_id,
            "event_type": event_type,
            "delivery_token": delivery_token_raw,
        }

    def access_verified_delivery(self, order_id: str, delivery_token: str) -> Dict[str, Any]:
        if not order_id or not delivery_token:
            raise PermissionError("Missing order_id or server-verified delivery token.")
        row = self.conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not row or row["payment_status"] != "succeeded" or not row["delivery_token_hash"]:
            raise PermissionError("Product access denied: order payment has not been confirmed by the server.")
        if hash_token(delivery_token) != row["delivery_token_hash"]:
            raise PermissionError("Invalid or revoked delivery token.")

        now_iso = self._now_iso()
        if not row["delivery_accessed_at"]:
            self.conn.execute("UPDATE orders SET delivery_accessed_at = ?, updated_at = ? WHERE order_id = ?", (now_iso, now_iso, order_id))
            append_audit_event(self.conn, "customer", "digital_content_accessed", "order", order_id, {"first_accessed_at": now_iso})
            self.conn.commit()

        return {
            "order_id": order_id,
            "sku": row["sku"],
            "access_granted": True,
            "first_accessed_at": row["delivery_accessed_at"] or now_iso,
            "deliverables": {
                "app_hub_url": "/app/",
                "draping_studio_url": "/draping-studio/",
                "blueprint_url": "/blueprint/",
                "planner_url": "/planner/",
                "gift_studio_url": "/gift-studio/",
                "start_here_a4_pdf": "START_HERE_2027_Glow_Up_Kit.pdf",
                "start_here_mobile_pdf": "START_HERE_Mobile_9x16.pdf",
                "offline_backup_zip": "OPTIONAL_OFFLINE_BACKUP.zip",
                "excel_tracker": "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx",
            },
        }

    def submit_refund_or_withdrawal(
        self,
        order_id: str,
        customer_email: str,
        refund_category: str,
        reason_detail: str = "",
        request_timestamp_iso: Optional[str] = None,
        defect_verified: bool = False,
        repair_attempted_and_failed: bool = False,
        customer_elects_refund_on_major_failure: bool = False,
        duplicate_charge_verified: bool = False,
        fraud_verified: bool = False,
    ) -> Dict[str, Any]:
        o_row = self.conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not o_row or o_row["customer_email"].lower() != str(customer_email or "").strip().lower():
            raise LookupError("Order not found for the supplied order ID and email address.")
        c_row = self.conn.execute("SELECT * FROM order_consents WHERE order_id = ?", (order_id,)).fetchone()
        order = dict(o_row)
        consent = dict(c_row) if c_row else {}
        req_iso = request_timestamp_iso or self._now_iso()

        result = evaluate_refund_request(
            order=order,
            consent=consent,
            refund_category=refund_category,
            request_timestamp_iso=req_iso,
            defect_verified=defect_verified,
            repair_attempted_and_failed=repair_attempted_and_failed,
            customer_elects_refund_on_major_failure=customer_elects_refund_on_major_failure,
            duplicate_charge_verified=duplicate_charge_verified,
            fraud_verified=fraud_verified,
            precontract_disclosures_complete=bool(order.get("precontract_disclosures_complete", 1)),
        )

        refund_id = "RFD-" + secrets.token_hex(5).upper()
        gw_refund_ref: Optional[str] = None
        resolved_iso: Optional[str] = req_iso if result["decision"] != "pending_verification" else None

        if result["decision"] == "approved_full_refund" and int(result["approved_amount_cents"]) > 0:
            seller = get_seller_profile(self.conn)
            adapter = ConfigurableHmacGatewayAdapter(seller["payment_gateway_provider"])
            gw_res = adapter.initiate_refund(order, int(result["approved_amount_cents"]), result["decision_reason"])
            gw_refund_ref = gw_res["gateway_refund_ref"]
            self.conn.execute(
                "UPDATE orders SET payment_status = 'refunded', delivery_token_hash = NULL, updated_at = ? WHERE order_id = ?",
                (req_iso, order_id),
            )

        self.conn.execute(
            """
            INSERT INTO refund_requests (
              refund_id, order_id, customer_email, country_code, refund_category, reason_detail,
              applicable_legal_rule, requested_amount_cents, approved_amount_cents, currency,
              decision, decision_reason, decision_trace_json, gateway_refund_ref, requested_at, resolved_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                refund_id, order_id, order["customer_email"], order["billing_country"],
                refund_category, reason_detail[:1000], result["applicable_legal_rule"],
                result["requested_amount_cents"], result["approved_amount_cents"], order["currency"],
                result["decision"], result["decision_reason"], json.dumps(result["decision_trace"]),
                gw_refund_ref, req_iso, resolved_iso,
            ),
        )
        append_audit_event(
            self.conn, "refund_engine", f"refund_{result['decision']}", "refund", refund_id,
            {"order_id": order_id, "category": refund_category, "country": order["billing_country"], "approved_cents": result["approved_amount_cents"]},
        )
        self.conn.commit()
        result["refund_id"] = refund_id
        result["gateway_refund_ref"] = gw_refund_ref
        # EU Directive (EU) 2023/2673 Art. 11a immediate durable acknowledgement payload
        result["durable_withdrawal_acknowledgement"] = {
            "acknowledgement_id": f"ACK-{refund_id}",
            "order_id": order_id,
            "submitted_at": req_iso,
            "category": refund_category,
            "content_summary": reason_detail[:300] or REFUND_CATEGORIES[refund_category],
            "decision": result["decision"],
        }
        return result

    def update_seller_profile(self, actor_role: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        if actor_role != "compliance_admin":
            raise PermissionError("Only 'compliance_admin' may update seller legal configuration.")
        allowed = {
            "legal_entity_name", "trading_name", "registered_address", "business_registration_ref",
            "india_gst_status", "india_gstin", "india_lut_status", "india_lut_arn",
            "support_email", "grievance_officer_name", "grievance_officer_designation",
            "grievance_officer_email", "payment_gateway_provider", "payment_gateway_live_approved",
            "eu_art27_rep_status", "uk_art27_rep_status", "ch_art14_rep_status",
        }
        updates = {k: v for k, v in patch.items() if k in allowed}
        if "payment_gateway_provider" in updates and "gumroad" in str(updates["payment_gateway_provider"]).lower():
            raise ValueError("Gumroad is excluded; configure a direct payment gateway.")
        if not updates:
            return get_seller_profile(self.conn)
        now_iso = self._now_iso()
        updates["updated_at"] = now_iso
        cols_sql = ", ".join(f"{k} = ?" for k in updates.keys())
        self.conn.execute(f"UPDATE seller_profile_config SET {cols_sql} WHERE id = 1", list(updates.values()))
        append_audit_event(self.conn, actor_role, "seller_profile_updated", "seller_profile", "1", {"fields": sorted(updates.keys())})
        self.conn.commit()
        return get_seller_profile(self.conn)

    def update_tax_registration(self, actor_role: str, country_code: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        if actor_role != "compliance_admin":
            raise PermissionError("Only 'compliance_admin' may configure tax registrations.")
        code = normalise_country_code(country_code)
        status = str(patch.get("registration_status") or "unregistered")
        if status not in {"unregistered", "pending_filing", "active_verified", "exempt_counsel_approved"}:
            raise ValueError("Invalid tax registration_status.")
        reg_num = str(patch.get("registration_number") or "").strip() or None
        if status == "active_verified" and not reg_num:
            raise ValueError("Cannot mark tax registration 'active_verified' without a verified registration number.")
        rate = float(patch["verified_rate_pct"]) if patch.get("verified_rate_pct") is not None else None
        inc = 1 if patch.get("tax_inclusive_pricing", True) else 0
        now_iso = self._now_iso()
        self.conn.execute(
            """
            UPDATE country_tax_registrations
            SET registration_status = ?, registration_number = ?, verified_rate_pct = ?,
                tax_inclusive_pricing = ?, verified_by = ?, updated_at = ?
            WHERE country_code = ?
            """,
            (status, reg_num, rate, inc, actor_role, now_iso, code),
        )
        append_audit_event(self.conn, actor_role, "tax_registration_updated", "tax_registration", code, {"status": status, "rate": rate})
        self.conn.commit()
        return self._get_tax_reg(code) or {}

    def update_country_launch_gate(self, actor_role: str, country_code: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        if actor_role != "compliance_admin":
            raise PermissionError("Only an authorised 'compliance_admin' may modify country launch gates.")
        code = normalise_country_code(country_code)
        cur_gate = self._get_gate_row(code)
        state_cols = [
            "research_status", "tax_status", "privacy_status", "consumer_law_status",
            "checkout_status", "refund_status", "accessibility_status", "language_status",
            "legal_approval_status", "payment_approval_status", "launch_decision",
        ]
        merged = dict(cur_gate)
        for sc in state_cols:
            if sc in patch:
                val = str(patch[sc])
                if val not in VALID_GATE_STATES:
                    raise ValueError(f"Invalid gate state {val!r} for {sc}.")
                merged[sc] = val

        now_iso = self._now_iso()
        approved_by = merged.get("approved_by")
        approved_at = merged.get("approved_at")
        if merged["launch_decision"] == "approved_for_launch":
            seller = get_seller_profile(self.conn)
            chk = evaluate_can_approve_country_for_launch(merged, seller, actor_role)
            if not chk["allowed"]:
                raise PermissionError("Country launch approval blocked: " + " | ".join(chk["blockers"]))
            approved_by = actor_role
            approved_at = now_iso

        self.conn.execute(
            """
            UPDATE country_compliance_gates
            SET research_status = ?, tax_status = ?, privacy_status = ?, consumer_law_status = ?,
                checkout_status = ?, refund_status = ?, accessibility_status = ?, language_status = ?,
                legal_approval_status = ?, payment_approval_status = ?, launch_decision = ?,
                approved_by = ?, approved_at = ?, updated_at = ?
            WHERE country_code = ?
            """,
            (
                merged["research_status"], merged["tax_status"], merged["privacy_status"],
                merged["consumer_law_status"], merged["checkout_status"], merged["refund_status"],
                merged["accessibility_status"], merged["language_status"], merged["legal_approval_status"],
                merged["payment_approval_status"], merged["launch_decision"],
                approved_by, approved_at, now_iso, code,
            ),
        )
        append_audit_event(self.conn, actor_role, "country_gate_updated", "country_gate", code, {"launch_decision": merged["launch_decision"]})
        self.conn.commit()
        return self._get_gate_row(code)

    def get_admin_dashboard_overview(self) -> Dict[str, Any]:
        """Returns all 13 Administrative Dashboard sections (Section 15)."""
        gates = [self._get_gate_row(c) for c in SUPPORTED_COUNTRIES_ORDER]
        orders = [
            dict(r)
            for r in self.conn.execute(
                """
                SELECT o.*, c.terms_version, c.consent_wording_sha256, c.immediate_delivery_consent,
                       c.withdrawal_loss_acknowledged, c.marketing_opt_in
                FROM orders o
                LEFT JOIN order_consents c ON o.order_id = c.order_id
                ORDER BY o.created_at DESC LIMIT 100
                """
            ).fetchall()
        ]
        refunds = [
            dict(r)
            for r in self.conn.execute("SELECT * FROM refund_requests ORDER BY requested_at DESC LIMIT 100").fetchall()
        ]
        docs = [dict(r) for r in self.conn.execute("SELECT * FROM legal_document_versions ORDER BY doc_key").fetchall()]
        tax_regs = {r["country_code"]: dict(r) for r in self.conn.execute("SELECT * FROM country_tax_registrations").fetchall()}
        dsrs = [dict(r) for r in self.conn.execute("SELECT * FROM privacy_dsr_requests ORDER BY created_at DESC LIMIT 50").fetchall()]

        return {
            "1_product_management": {
                "product_name": "2027 Glow-Up Kit – Capsule Glow Studio",
                "skus": ["kit_2027 (USD 19)", "gift_2027 (USD 19)", "bump_directory (USD 9)"],
                "asset_inventory": self.get_asset_inventory(),
            },
            "2_country_configuration": list_supported_countries(),
            "3_legal_document_management": docs,
            "4_consumer_rights_configuration": {"categories": REFUND_CATEGORIES, "online_withdrawal_button_enabled": True},
            "5_refund_management": {"requests": refunds, "analytics": compute_refund_analytics(self.conn)},
            "6_tax_configuration": {
                "seller_profile": get_seller_profile(self.conn),
                "registry": TAX_REGISTRY,
                "registrations": tax_regs,
                "threshold_alerts": compute_threshold_alerts(self.conn),
            },
            "7_privacy_management": {
                "data_inventory": PERSONAL_DATA_INVENTORY,
                "representative_assessments": assess_representatives(),
                "dsr_requests": dsrs,
            },
            "8_customer_complaints": {
                "categories": SUPPORT_CATEGORIES,
                "open_tickets": list_open_tickets_with_deadline_flags(self.conn),
            },
            "9_orders_and_payments": {
                "gateway_evaluation_matrix": GATEWAY_EVALUATION_MATRIX_INDIA,
                "recent_orders": orders,
            },
            "10_product_delivery": {
                "delivered_orders_count": sum(1 for o in orders if o.get("delivery_accessed_at")),
            },
            "11_security_and_audit_logs": list_recent_audit_events(self.conn, 40),
            "12_compliance_readiness": gates,
            "13_launch_approval": {
                "approved_countries": [g["country_code"] for g in gates if g["launch_decision"] == "approved_for_launch"],
                "gated_countries": [g["country_code"] for g in gates if g["launch_decision"] != "approved_for_launch"],
            },
        }


def create_http_server(
    service: ComplianceApplicationService,
    host: str = "127.0.0.1",
    port: int = 0,
) -> http.server.ThreadingHTTPServer:
    limiter = SlidingWindowRateLimiter(max_requests=180, window_seconds=60)
    web_root = (service.ship_root / "web").resolve()

    class ComplianceRequestHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            pass

        def _send_json(self, status: int, data: Dict[str, Any], extra_headers: Optional[Dict[str, str]] = None) -> None:
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            for hk, hv in SECURITY_HEADERS.items():
                self.send_header(hk, hv)
            if extra_headers:
                for hk, hv in extra_headers.items():
                    self.send_header(hk, hv)
            self.end_headers()
            self.wfile.write(raw)

        def _read_body(self, max_bytes: int = 131072) -> bytes:
            ln = int(self.headers.get("Content-Length") or "0")
            if ln < 0 or ln > max_bytes:
                raise ValueError("Payload too large.")
            return self.rfile.read(ln) if ln > 0 else b"{}"

        def _admin_role(self, require_csrf: bool = False) -> Optional[str]:
            cookie_hdr = self.headers.get("Cookie") or ""
            jar = http.cookies.SimpleCookie()
            jar.load(cookie_hdr)
            sid = jar["glowup_admin_sid"].value if "glowup_admin_sid" in jar else None
            csrf = self.headers.get("X-CSRF-Token")
            return service.sessions.verify(sid, csrf_token=csrf, require_csrf=require_csrf)

        def do_GET(self) -> None:  # noqa: N802
            if not limiter.allow(self.client_address[0]):
                self._send_json(429, {"error": "Rate limit exceeded."})
                return
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            try:
                if path == "/api/v1/health":
                    self._send_json(200, {"ok": True, "version": "3.1.0"})
                    return
                if path == "/api/v1/assets/inventory":
                    self._send_json(200, service.get_asset_inventory())
                    return
                if path == "/api/v1/checkout/context":
                    ctx = service.get_checkout_context(
                        billing_country=(qs.get("country") or ["US"])[0],
                        habitual_residence_country=(qs.get("residence") or [None])[0],
                        billing_subdivision=(qs.get("subdivision") or [None])[0],
                        preferred_language=(qs.get("lang") or [None])[0],
                        sku=(qs.get("sku") or ["kit_2027"])[0],
                    )
                    self._send_json(200, ctx)
                    return
                if path == "/api/v1/legal/documents":
                    c_code = (qs.get("country") or ["US"])[0]
                    self._send_json(200, {
                        "global_documents": get_all_global_documents(),
                        "country_supplement": get_supplement_for_country(c_code),
                        "all_supplements": get_all_country_supplements(),
                    })
                    return
                if path == "/api/v1/admin/overview":
                    role = self._admin_role(require_csrf=False)
                    if not role:
                        self._send_json(401, {"error": "Admin authentication required."})
                        return
                    self._send_json(200, service.get_admin_dashboard_overview())
                    return
            except (ValueError, KeyError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

            # Serve static files from release/ship/web/ with directory index support & traversal protection
            rel_req = path.lstrip("/")
            candidate = (web_root / rel_req).resolve()
            if not str(candidate).startswith(str(web_root)):
                self._send_json(403, {"error": "Forbidden"})
                return
            if candidate.is_dir():
                candidate = candidate / "index.html"
            if not candidate.is_file():
                self._send_json(404, {"error": "Not found"})
                return
            ctype, _ = mimetypes.guess_type(str(candidate))
            data = candidate.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            for hk, hv in SECURITY_HEADERS.items():
                self.send_header(hk, hv)
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self) -> None:  # noqa: N802
            if not limiter.allow(self.client_address[0]):
                self._send_json(429, {"error": "Rate limit exceeded."})
                return
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                raw = self._read_body()
                if path == "/api/v1/webhooks/payment":
                    sig = self.headers.get("X-Gateway-Signature") or ""
                    ts = self.headers.get("X-Gateway-Timestamp") or ""
                    res = service.process_payment_webhook(raw, sig, ts)
                    self._send_json(200, res)
                    return

                body = json.loads(raw.decode("utf-8") or "{}")
                if path == "/api/v1/checkout/orders":
                    base_u = f"http://{self.headers.get('Host', '127.0.0.1')}"
                    body["user_agent"] = self.headers.get("User-Agent", "")
                    res = service.create_order(body, return_base_url=base_u)
                    self._send_json(201, res)
                    return
                if path == "/api/v1/delivery/access":
                    res = service.access_verified_delivery(str(body.get("order_id") or ""), str(body.get("delivery_token") or ""))
                    self._send_json(200, res)
                    return
                if path in {"/api/v1/refunds/request", "/api/v1/withdrawal/confirm"}:
                    cat = "statutory_withdrawal" if path.endswith("/confirm") else str(body.get("refund_category") or "voluntary_change_of_mind")
                    res = service.submit_refund_or_withdrawal(
                        order_id=str(body.get("order_id") or ""),
                        customer_email=str(body.get("customer_email") or ""),
                        refund_category=cat,
                        reason_detail=str(body.get("reason_detail") or ""),
                        defect_verified=bool(body.get("defect_verified", False)),
                        repair_attempted_and_failed=bool(body.get("repair_attempted_and_failed", False)),
                        customer_elects_refund_on_major_failure=bool(body.get("customer_elects_refund_on_major_failure", False)),
                        duplicate_charge_verified=bool(body.get("duplicate_charge_verified", False)),
                    )
                    self._send_json(200, res)
                    return
                if path == "/api/v1/support/tickets":
                    res = create_support_ticket(
                        service.conn,
                        customer_email=str(body.get("customer_email") or ""),
                        country_code=str(body.get("country_code") or "US"),
                        category=str(body.get("category") or "general_complaint"),
                        message_text=str(body.get("message_text") or ""),
                        order_id=str(body.get("order_id") or "").strip() or None,
                    )
                    service.conn.commit()
                    self._send_json(201, res)
                    return
                if path in {"/api/v1/privacy/dsr", "/api/v1/privacy/unsubscribe"}:
                    rtype = "unsubscribe" if path.endswith("/unsubscribe") else str(body.get("request_type") or "access")
                    res = submit_dsr_request(
                        service.conn,
                        customer_email=str(body.get("customer_email") or ""),
                        country_code=str(body.get("country_code") or "US"),
                        request_type=rtype,
                        details=str(body.get("details") or ""),
                    )
                    service.conn.commit()
                    self._send_json(200, res)
                    return
                if path == "/api/v1/admin/login":
                    sess = service.sessions.login(str(body.get("admin_token") or ""))
                    if not sess:
                        append_audit_event(service.conn, "anonymous", "admin_login_failed", "admin_session", "failed", {})
                        service.conn.commit()
                        self._send_json(401, {"error": "Invalid administrative credential."})
                        return
                    append_audit_event(service.conn, sess["role"], "admin_login_succeeded", "admin_session", sess["role"], {})
                    service.conn.commit()
                    cookie_val = f"glowup_admin_sid={sess['session_id']}; HttpOnly; SameSite=Strict; Path=/"
                    self._send_json(200, {"ok": True, "role": sess["role"], "csrf_token": sess["csrf_token"]}, {"Set-Cookie": cookie_val})
                    return
                if path == "/api/v1/admin/seller-profile":
                    role = self._admin_role(require_csrf=True)
                    if not role:
                        self._send_json(403, {"error": "Authenticated admin session & valid CSRF token required."})
                        return
                    self._send_json(200, service.update_seller_profile(role, body))
                    return
                if path == "/api/v1/admin/tax-registration":
                    role = self._admin_role(require_csrf=True)
                    if not role:
                        self._send_json(403, {"error": "Authenticated admin session & valid CSRF token required."})
                        return
                    self._send_json(200, service.update_tax_registration(role, str(body.get("country_code") or ""), body))
                    return
                if path == "/api/v1/admin/country-gate":
                    role = self._admin_role(require_csrf=True)
                    if not role:
                        self._send_json(403, {"error": "Authenticated admin session & valid CSRF token required."})
                        return
                    self._send_json(200, service.update_country_launch_gate(role, str(body.get("country_code") or ""), body))
                    return

                self._send_json(404, {"error": "Unknown API endpoint."})
            except PermissionError as exc:
                self._send_json(403, {"error": str(exc)})
            except LookupError as exc:
                self._send_json(404, {"error": str(exc)})
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})

    class QuietThreadingServer(http.server.ThreadingHTTPServer):
        allow_reuse_address = True

        def handle_error(self, request: Any, client_address: Any) -> None:
            pass

    return QuietThreadingServer((host, port), ComplianceRequestHandler)


if __name__ == "__main__":
    srv = create_http_server(ComplianceApplicationService(), host="127.0.0.1", port=8080)
    print("Serving 2027 Glow-Up Kit & International Compliance API on http://127.0.0.1:8080")
    srv.serve_forever()
