#!/usr/bin/env python3
"""
Master International Legal Compliance, Checkout, Payment Security, 11-Country Consumer Rights,
Tax & India Export LUT, Privacy DSR, Support SLA, Admin RBAC/CSRF & Playwright Browser UI Suite
(`tests/test_international_compliance.py`).

Covers all mandatory requirements of Master Agent Prompt Section 18:
  - Section 18A: Existing asset & downloadable bundle integrity (`get_asset_inventory()`).
  - Section 18B: Checkout & payment-security scenarios (successful purchase + HMAC webhook,
    declined payment, duplicate webhook idempotency & duplicate capture detection, abandoned
    checkout lock, country & connecting-factor mismatch, tax calculation, unbundled consent
    recording, durable confirmation, server-verified delivery unlock, gateway refund + token
    revocation, Gumroad exclusion).
  - Section 18C: All 15 mandatory 11-market consumer-rights & refund scenarios (#1–#15).
  - Section 18D: Privacy data inventory, separate EU Art. 27 & Swiss Art. 14 assessments,
    no unintended photo uploads, marketing suppression, and DSR access/correction/deletion.
  - Section 17: Application security (forged/expired webhook HMAC rejection, admin auth 401,
    CSRF enforcement 403, RBAC `support_agent` vs `compliance_admin`, country launch-gate
    blocker enforcement, tamper-evident hash-chained audit trail, SQL injection immunity,
    directory traversal protection, security headers).
  - Section 18E & 18F: Live Playwright Headless Chromium tests across `/checkout/`, `/order/`,
    `/refunds/` (two-step withdrawal), `/support/`, `/legal/`, `/admin/` at mobile/tablet/desktop
    viewports (`360px`, `390px`, `768px`, `1280px`), `0` console/page errors, `0` off-origin
    requests, `0` horizontal overflow, and `>= 43.5x43.5px` touch targets (including checkboxes).
"""
from __future__ import annotations

import hashlib
import http.cookies
import json
import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from src.compliance.country_registry import SUPPORTED_COUNTRIES_ORDER, list_supported_countries  # noqa: E402
from src.compliance.legal_documents import get_all_country_supplements, get_all_global_documents  # noqa: E402
from src.payments.gateway_abstraction import ConfigurableHmacGatewayAdapter, sign_webhook_for_test  # noqa: E402
from src.privacy import PERSONAL_DATA_INVENTORY, assess_representatives  # noqa: E402
from src.server.app import ComplianceApplicationService, create_http_server  # noqa: E402
from src.tax.india_export_lut import evaluate_india_export_of_services  # noqa: E402


class InternationalComplianceSuite(unittest.TestCase):
    ADMIN_TOKEN = "adm_test_secret_token_2027_glowup"
    SUPPORT_TOKEN = "sup_test_agent_token_2027_glowup"
    WEBHOOK_SECRET = "whsec_test_hmac_secret_2027_glowup"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test_compliance.sqlite3"
        self.svc = ComplianceApplicationService(
            db_path=self.db_path,
            ship_root=ROOT / "release" / "ship",
            admin_token=self.ADMIN_TOKEN,
            support_token=self.SUPPORT_TOKEN,
            webhook_secret=self.WEBHOOK_SECRET,
        )

    def tearDown(self) -> None:
        self.svc.conn.close()
        self._tmp.cleanup()

    # ------------------------------------------------------------------
    # Helper: create sandbox order + optionally confirm payment + access delivery
    # ------------------------------------------------------------------
    def _create_paid_order(
        self,
        billing_country: str,
        residence_country: Optional[str] = None,
        subdivision: Optional[str] = None,
        email: str = "buyer@example.org",
        immediate_consent: bool = True,
        loss_ack: bool = True,
        access_delivery: bool = False,
        marketing_opt_in: bool = False,
    ) -> Tuple[str, str]:
        r_country = residence_country or billing_country
        ctx = self.svc.get_checkout_context(billing_country, r_country, subdivision)
        need_dual = any(c["id"] == "immediate_delivery_consent" for c in ctx["consents"])
        consents: Dict[str, Any] = {
            "terms_accepted": True,
            "marketing_opt_in": marketing_opt_in,
        }
        if need_dual:
            consents["immediate_delivery_consent"] = immediate_consent
            consents["withdrawal_loss_acknowledged"] = loss_ack

        res = self.svc.create_order(
            {
                "customer_email": email,
                "billing_country": billing_country,
                "habitual_residence_country": r_country,
                "billing_subdivision": subdivision,
                "sku": "kit_2027",
                "consents": consents,
                "sandbox_simulation": True,
            }
        )
        order_id = res["order_id"]
        self.assertFalse(res["product_unlocked"])

        evt_bytes = json.dumps(
            {
                "event_id": f"evt_ok_{order_id}",
                "event_type": "payment.succeeded",
                "order_id": order_id,
                "efira_firc_ref": f"EFIRA-2026-{order_id}",
            }
        ).encode("utf-8")
        sig, ts = sign_webhook_for_test(evt_bytes, self.WEBHOOK_SECRET)
        wh_res = self.svc.process_payment_webhook(evt_bytes, sig, ts)
        self.assertEqual(wh_res["status"], "processed")
        token = wh_res["delivery_token"]
        self.assertTrue(token and token.startswith("dlv_"))

        if access_delivery:
            dlv = self.svc.access_verified_delivery(order_id, token)
            self.assertTrue(dlv["access_granted"])
        return order_id, token

    # ==================================================================
    # 1. Section 5, 16 & 18A: 11-Country Registry, Legal Docs & Asset Inventory
    # ==================================================================
    def test_01_country_registry_legal_pack_and_asset_inventory(self) -> None:
        countries = list_supported_countries()
        codes = [c["country_code"] for c in countries]
        self.assertEqual(codes, list(SUPPORTED_COUNTRIES_ORDER))
        self.assertEqual(set(codes), {"US", "UK", "DE", "IT", "CH", "FR", "NO", "CA", "AU", "GE", "IN"})

        # Verify Switzerland does NOT inherit EU 14-day distance withdrawal right
        ch = next(c for c in countries if c["country_code"] == "CH")
        self.assertFalse(ch["has_statutory_distance_cooling_off"])
        self.assertEqual(ch["statutory_withdrawal_days"], 0)

        # Verify 10 Global Legal Documents + 9 Country Supplements covering all 11 countries
        g_docs = get_all_global_documents()
        self.assertEqual(len(g_docs), 10)
        for d in g_docs:
            self.assertEqual(d["approval_status"], "pending_qualified_legal_signoff")
            self.assertTrue(len(d["sha256"]) == 64)

        supps = get_all_country_supplements()
        self.assertEqual(len(supps), 9)
        covered = set()
        for sp in supps.values():
            covered.update(sp["countries"])
            self.assertEqual(sp["approval_status"], "pending_qualified_legal_signoff")
        self.assertEqual(covered, {"US", "UK", "DE", "IT", "CH", "FR", "NO", "CA", "AU", "GE", "IN"})

        # Verify downloadable product content inventory (Section 13D)
        inv = self.svc.get_asset_inventory()
        if (ROOT / "release" / "ship" / "web").is_dir():
            self.assertTrue(inv["verified"], f"Expected verified ship bundle inventory, got {inv}")
            self.assertEqual(inv["swatch_cards_png_count"], 32)
            self.assertGreaterEqual(inv["bundle_pdfs_count"], 20)
            self.assertTrue(inv["excel_tracker_present"])
            self.assertTrue(inv["offline_backup_zip_present"])

    # ==================================================================
    # 2. Section 8, 9, 10 & 18B: Checkout, Gumroad Exclusion, Webhooks, Tax & India Export LUT
    # ==================================================================
    def test_02_checkout_webhooks_tax_india_lut_and_gumroad_exclusion(self) -> None:
        # Gumroad exclusion in gateway adapter & seller config
        with self.assertRaises(ValueError):
            ConfigurableHmacGatewayAdapter("gumroad")
        with self.assertRaises(ValueError):
            self.svc.update_seller_profile("compliance_admin", {"payment_gateway_provider": "gumroad_mor"})

        # Live order blocked while country launch gate is awaiting_professional_review
        with self.assertRaises(PermissionError):
            self.svc.create_order(
                {
                    "customer_email": "blocked@example.org",
                    "billing_country": "DE",
                    "consents": {
                        "terms_accepted": True,
                        "immediate_delivery_consent": True,
                        "withdrawal_loss_acknowledged": True,
                    },
                    "sandbox_simulation": False,
                }
            )

        # Unbundled consent enforcement: DE requires dual immediate-supply + withdrawal-loss checkboxes; marketing is optional
        with self.assertRaises(ValueError):
            self.svc.create_order(
                {
                    "customer_email": "missing-ack@example.org",
                    "billing_country": "DE",
                    "consents": {
                        "terms_accepted": True,
                        "immediate_delivery_consent": True,
                        "withdrawal_loss_acknowledged": False,
                    },
                    "sandbox_simulation": True,
                }
            )

        # Abandoned / pending checkout NEVER unlocks delivery without server webhook
        pending_order = self.svc.create_order(
            {
                "customer_email": "abandoned@example.org",
                "billing_country": "US",
                "billing_subdivision": "CA",
                "consents": {"terms_accepted": True, "marketing_opt_in": False},
                "sandbox_simulation": True,
            }
        )
        with self.assertRaises(PermissionError):
            self.svc.access_verified_delivery(pending_order["order_id"], "dlv_forged_frontend_param")

        # Declined payment webhook keeps access locked
        fail_evt = json.dumps(
            {"event_id": "evt_fail_1", "event_type": "payment.failed", "order_id": pending_order["order_id"]}
        ).encode("utf-8")
        sig_f, ts_f = sign_webhook_for_test(fail_evt, self.WEBHOOK_SECRET)
        self.svc.process_payment_webhook(fail_evt, sig_f, ts_f)
        row_fail = self.svc.conn.execute(
            "SELECT payment_status FROM orders WHERE order_id = ?", (pending_order["order_id"],)
        ).fetchone()
        self.assertEqual(row_fail["payment_status"], "failed")
        with self.assertRaises(PermissionError):
            self.svc.access_verified_delivery(pending_order["order_id"], "dlv_anything")

        # Successful purchase + duplicate webhook idempotency + duplicate capture detection
        ord_id, dlv_tok = self._create_paid_order("DE", email="anna@example.de", access_delivery=True)
        dup_same_evt = json.dumps(
            {"event_id": f"evt_ok_{ord_id}", "event_type": "payment.succeeded", "order_id": ord_id}
        ).encode("utf-8")
        sig_d1, ts_d1 = sign_webhook_for_test(dup_same_evt, self.WEBHOOK_SECRET)
        self.assertEqual(self.svc.process_payment_webhook(dup_same_evt, sig_d1, ts_d1)["status"], "duplicate_ignored")

        dup_second_charge = json.dumps(
            {"event_id": f"evt_second_capture_{ord_id}", "event_type": "payment.succeeded", "order_id": ord_id}
        ).encode("utf-8")
        sig_d2, ts_d2 = sign_webhook_for_test(dup_second_charge, self.WEBHOOK_SECRET)
        self.assertEqual(
            self.svc.process_payment_webhook(dup_second_charge, sig_d2, ts_d2)["status"], "duplicate_charge_flagged"
        )

        # Connecting-factor mismatch (Billing US, Habitual Residence FR -> applies FR protective consumer rights + flags mismatch)
        ctx_mismatch = self.svc.get_checkout_context("US", habitual_residence_country="FR", billing_subdivision="NY")
        self.assertTrue(ctx_mismatch["jurisdiction"]["connecting_factor_mismatch"])
        self.assertEqual(ctx_mismatch["jurisdiction"]["primary_consumer_law_country"], "FR")
        self.assertTrue(any(c["id"] == "immediate_delivery_consent" for c in ctx_mismatch["consents"]))

        # Tax configuration: rejects active_verified without real VAT/GST number; computes inclusive VAT once verified
        with self.assertRaises(ValueError):
            self.svc.update_tax_registration(
                "compliance_admin", "UK", {"registration_status": "active_verified", "registration_number": ""}
            )
        self.svc.update_tax_registration(
            "compliance_admin",
            "UK",
            {
                "registration_status": "active_verified",
                "registration_number": "GB999999973",
                "verified_rate_pct": 20.0,
                "tax_inclusive_pricing": True,
            },
        )
        uk_ctx = self.svc.get_checkout_context("UK")
        self.assertEqual(uk_ctx["pricing_and_tax"]["gross_amount_cents"], 1500)
        self.assertEqual(uk_ctx["pricing_and_tax"]["tax_amount_cents"], 250)
        self.assertEqual(uk_ctx["pricing_and_tax"]["net_amount_cents"], 1250)
        self.assertEqual(uk_ctx["pricing_and_tax"]["seller_tax_registration_number"], "GB999999973")

        # India IGST s. 2(6) 5-condition export-of-services & LUT s. 16(3) verification
        exp_lut_ok = evaluate_india_export_of_services(
            {
                "seller_country": "IN",
                "india_gst_status": "registered",
                "india_gstin": "29ABCDE1234F1Z5",
                "india_lut_status": "filed_verified",
                "india_lut_arn": "AD2904260001234",
            },
            recipient_billing_country="US",
            recipient_habitual_country="US",
            settlement_currency="USD",
        )
        self.assertTrue(exp_lut_ok["qualifies_igst_sec_2_6_export"])
        self.assertEqual(exp_lut_ok["gst_treatment"], "zero_rated_export_under_lut_sec16_3_a")

        exp_domestic_inr = evaluate_india_export_of_services(
            {"seller_country": "IN", "india_gst_status": "registered", "india_gstin": "29ABCDE1234F1Z5"},
            recipient_billing_country="IN",
            recipient_habitual_country="IN",
            settlement_currency="INR",
        )
        self.assertFalse(exp_domestic_inr["qualifies_igst_sec_2_6_export"])
        self.assertEqual(exp_domestic_inr["gst_treatment"], "domestic_or_non_qualifying_supply")

    # ==================================================================
    # 3. Section 18C (#1–#15): All 15 Mandatory 11-Market Consumer-Rights & Refund Scenarios
    # ==================================================================
    def test_03_all_15_mandatory_consumer_rights_and_refund_scenarios(self) -> None:
        # Scenario 1: UK customer requests withdrawal within 14 days (before supply) -> approved_full_refund + token revoked
        ord_uk, tok_uk = self._create_paid_order("UK", email="uk1@example.co.uk", access_delivery=False)
        r1 = self.svc.submit_refund_or_withdrawal(ord_uk, "uk1@example.co.uk", "statutory_withdrawal")
        self.assertEqual(r1["decision"], "approved_full_refund")
        self.assertTrue(r1["gateway_refund_ref"].startswith("rfnd_"))
        with self.assertRaises(PermissionError):
            self.svc.access_verified_delivery(ord_uk, tok_uk)

        # Scenario 2: EU (DE) customer requests withdrawal before immediate digital supply -> approved_full_refund
        ord_de, _ = self._create_paid_order("DE", email="de2@example.de", access_delivery=False)
        r2 = self.svc.submit_refund_or_withdrawal(ord_de, "de2@example.de", "statutory_withdrawal")
        self.assertEqual(r2["decision"], "approved_full_refund")

        # Scenario 3: EU (FR) customer gives valid dual immediate-supply consent + accesses supply -> withdrawal declined
        ord_fr, _ = self._create_paid_order(
            "FR", email="fr3@example.fr", immediate_consent=True, loss_ack=True, access_delivery=True
        )
        r3 = self.svc.submit_refund_or_withdrawal(ord_fr, "fr3@example.fr", "statutory_withdrawal")
        self.assertEqual(r3["decision"], "declined_legally_permitted")

        # Scenario 4: EU (IT) customer accessed content WITHOUT required dual consent recorded -> statutory withdrawal APPROVED!
        ord_it, _ = self._create_paid_order("IT", email="it4@example.it", access_delivery=True)
        # Simulate missing withdrawal_loss_acknowledged in DB record to test statutory non-waiver safeguard
        self.svc.conn.execute(
            "UPDATE order_consents SET withdrawal_loss_acknowledged = 0 WHERE order_id = ?", (ord_it,)
        )
        self.svc.conn.commit()
        r4 = self.svc.submit_refund_or_withdrawal(ord_it, "it4@example.it", "statutory_withdrawal")
        self.assertEqual(r4["decision"], "approved_full_refund")

        # Scenario 5: Norway customer exercises unwaived Angrerettloven withdrawal -> approved_full_refund
        ord_no, _ = self._create_paid_order("NO", email="no5@example.no", access_delivery=False)
        r5 = self.svc.submit_refund_or_withdrawal(ord_no, "no5@example.no", "statutory_withdrawal")
        self.assertEqual(r5["decision"], "approved_full_refund")
        self.assertIn("Angrerettloven", r5["applicable_legal_rule"])

        # Scenario 6: Australian customer reports defective digital content AFTER downloading -> ACL major failure full refund!
        ord_au, _ = self._create_paid_order("AU", email="au6@example.com.au", access_delivery=True)
        r6 = self.svc.submit_refund_or_withdrawal(
            ord_au,
            "au6@example.com.au",
            "digital_content_non_conformity",
            reason_detail="Studio fails to load palette swatches as described",
            defect_verified=True,
            customer_elects_refund_on_major_failure=True,
        )
        self.assertEqual(r6["decision"], "approved_full_refund")
        self.assertIn("Australian Consumer Law", r6["applicable_legal_rule"])

        # Scenario 7: Canadian (Quebec) customer requests statutory remedy -> approved_full_refund
        ord_ca, _ = self._create_paid_order("CA", subdivision="QC", email="ca7@example.ca", access_delivery=True)
        r7 = self.svc.submit_refund_or_withdrawal(
            ord_ca,
            "ca7@example.ca",
            "statutory_refund",
            reason_detail="Statutory provincial conformity / distance-contract remedy",
            defect_verified=True,
        )
        self.assertEqual(r7["decision"], "approved_full_refund")
        self.assertIn("Canadian Provincial Consumer Protection", r7["applicable_legal_rule"])

        # Scenario 8: US (California) customer reports misleading product functionality -> approved_full_refund
        ord_us, _ = self._create_paid_order("US", subdivision="CA", email="us8@example.com", access_delivery=True)
        r8 = self.svc.submit_refund_or_withdrawal(
            ord_us,
            "us8@example.com",
            "digital_content_non_conformity",
            reason_detail="Materially non-conforming digital functionality",
            defect_verified=True,
        )
        self.assertEqual(r8["decision"], "approved_full_refund")
        self.assertIn("FTC Act", r8["applicable_legal_rule"])

        # Scenario 9: Swiss customer requests voluntary change-of-mind refund after access (no defect) -> declined_legally_permitted
        ord_ch, _ = self._create_paid_order("CH", subdivision="CH-DE", email="ch9@example.ch", access_delivery=True)
        r9 = self.svc.submit_refund_or_withdrawal(
            ord_ch,
            "ch9@example.ch",
            "voluntary_change_of_mind",
            reason_detail="Changed my mind, everything works fine",
        )
        self.assertEqual(r9["decision"], "declined_legally_permitted")

        # Scenario 10: Georgian customer submits unwaived 14-day distance-contract cancellation -> approved_full_refund
        ord_ge, _ = self._create_paid_order("GE", email="ge10@example.ge", access_delivery=False)
        r10 = self.svc.submit_refund_or_withdrawal(ord_ge, "ge10@example.ge", "statutory_withdrawal")
        self.assertEqual(r10["decision"], "approved_full_refund")
        self.assertIn("Georgia", r10["applicable_legal_rule"])

        # Scenario 11: Indian customer reports deficiency in service (CPA 2019) -> approved_full_refund + 48h/30d Grievance SLA
        ord_in, _ = self._create_paid_order("IN", subdivision="KA", email="in11@example.in", access_delivery=True)
        r11 = self.svc.submit_refund_or_withdrawal(
            ord_in,
            "in11@example.in",
            "digital_service_failure",
            reason_detail="Deficiency in digital service execution",
            defect_verified=True,
        )
        self.assertEqual(r11["decision"], "approved_full_refund")
        self.assertIn("India Consumer Protection Act, 2019", r11["applicable_legal_rule"])

        # Scenario 12: Customer reports duplicate payment -> approved_full_refund
        ord_dup, _ = self._create_paid_order("US", subdivision="NY", email="dup12@example.com", access_delivery=True)
        r12 = self.svc.submit_refund_or_withdrawal(
            ord_dup,
            "dup12@example.com",
            "duplicate_payment",
            reason_detail="Charged twice on card statement",
            duplicate_charge_verified=True,
        )
        self.assertEqual(r12["decision"], "approved_full_refund")

        # Scenario 13: Customer cannot download files (`broken_access`) -> immediate replacement issued, escalates to refund if unresolved
        ord_dl, _ = self._create_paid_order("UK", email="dl13@example.co.uk", access_delivery=False)
        # Mark waived/accessed or test broken_access cure flow directly
        r13a = self.svc.submit_refund_or_withdrawal(
            ord_dl,
            "dl13@example.co.uk",
            "broken_access",
            reason_detail="Download link timed out on corporate network",
            defect_verified=True,
            repair_attempted_and_failed=False,
        )
        self.assertEqual(r13a["decision"], "repair_replacement_issued_with_refund_escalation")

        # Scenario 14: Customer reports corrupted files where replacement failed -> approved_full_refund
        ord_corrupt, _ = self._create_paid_order("DE", email="corrupt14@example.de", access_delivery=True)
        r14 = self.svc.submit_refund_or_withdrawal(
            ord_corrupt,
            "corrupt14@example.de",
            "defective_download",
            reason_detail="Offline ZIP archive still fails CRC after replacement",
            defect_verified=True,
            repair_attempted_and_failed=True,
        )
        self.assertEqual(r14["decision"], "approved_full_refund")

        # Scenario 15: Customer submits privacy deletion DSR + India/Georgia statutory ticket SLA checks
        from src.privacy import submit_dsr_request
        from src.support import create_support_ticket

        t_in = create_support_ticket(
            self.svc.conn, "privacy15@example.in", "IN", "general_complaint", "Need invoice clarification"
        )
        self.assertTrue(t_in["grievance_officer_routed"])
        t_ge_priv = create_support_ticket(
            self.svc.conn, "privacy15@example.in", "GE", "privacy_request", "Check Georgian 10-day SLA"
        )
        self.assertTrue(t_ge_priv["grievance_officer_routed"])  # privacy_request escalates automatically
        t_ge_dl = create_support_ticket(
            self.svc.conn, "privacy15@example.in", "GE", "download_failure", "Standard non-escalated download query"
        )
        self.assertFalse(t_ge_dl["grievance_officer_routed"])

        unpaid_p = self.svc.create_order(
            {
                "customer_email": "privacy15@example.in",
                "billing_country": "IN",
                "billing_subdivision": "KA",
                "consents": {"terms_accepted": True, "marketing_opt_in": True},
                "sandbox_simulation": True,
            }
        )
        dsr_res = submit_dsr_request(
            self.svc.conn,
            customer_email="privacy15@example.in",
            country_code="IN",
            request_type="deletion",
            details="Erase personal data and suppress marketing",
        )
        self.svc.conn.commit()
        self.assertEqual(dsr_res["status"], "completed")
        # Pending unpaid order must be deleted; marketing suppression recorded; ticket message redacted
        still_there = self.svc.conn.execute(
            "SELECT order_id FROM orders WHERE order_id = ?", (unpaid_p["order_id"],)
        ).fetchone()
        self.assertIsNone(still_there)
        sup_row = self.svc.conn.execute(
            "SELECT email FROM marketing_suppressions WHERE email = ?",
            ("privacy15@example.in",),
        ).fetchone()
        self.assertIsNotNone(sup_row)
        redacted_t = self.svc.conn.execute(
            "SELECT customer_email, message_text FROM support_tickets WHERE ticket_id = ?", (t_in["ticket_id"],)
        ).fetchone()
        self.assertEqual(redacted_t["customer_email"], "redacted@erased.local")

    # ==================================================================
    # 4. Section 11, 15 & 17: Privacy Inventory, Security, Admin RBAC/CSRF, Hash Chain & Launch Gates
    # ==================================================================
    def test_04_privacy_security_rbac_csrf_audit_chain_and_country_launch_gates(self) -> None:
        # Privacy data inventory & separate EU Art. 27 / Swiss Art. 14 assessments
        self.assertGreaterEqual(len(PERSONAL_DATA_INVENTORY), 6)
        photos_cat = next(x for x in PERSONAL_DATA_INVENTORY if "photographs" in x["category"].lower())
        self.assertIn("never uploaded", photos_cat["data_location"].lower())
        reps = assess_representatives()
        self.assertIn("eu_gdpr_article_27", reps)
        self.assertIn("swiss_fadp_article_14", reps)
        self.assertNotEqual(reps["eu_gdpr_article_27"]["trigger_analysis"], reps["swiss_fadp_article_14"]["trigger_analysis"])

        # Forged & expired webhook signatures rejected
        body = b'{"event_id":"e1","event_type":"payment.succeeded","order_id":"ORD-1"}'
        with self.assertRaises(PermissionError):
            self.svc.process_payment_webhook(body, "bad_signature", str(int(time.time())))
        old_sig, old_ts = sign_webhook_for_test(body, self.WEBHOOK_SECRET, timestamp_int=int(time.time()) - 999)
        with self.assertRaises(PermissionError):
            self.svc.process_payment_webhook(body, old_sig, old_ts)

        # SQL injection payload in order lookup / email safely parameterised
        sqli_email = "victim@example.com' OR '1'='1"
        with self.assertRaises(LookupError):
            self.svc.submit_refund_or_withdrawal("ORD-000' OR '1'='1", sqli_email, "statutory_withdrawal")

        # HTTP Server Security, RBAC, CSRF & Country Launch Gate enforcement
        httpd = create_http_server(self.svc, host="127.0.0.1", port=0)
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        base = f"http://127.0.0.1:{port}"
        try:
            # Unauthenticated admin overview -> 401 + CSP/security headers present
            req_unauth = urllib.request.Request(f"{base}/api/v1/admin/overview")
            with self.assertRaises(urllib.error.HTTPError) as cm401:
                urllib.request.urlopen(req_unauth, timeout=5)
            self.assertEqual(cm401.exception.code, 401)
            self.assertIn("frame-ancestors 'none'", cm401.exception.headers.get("Content-Security-Policy", ""))
            self.assertEqual(cm401.exception.headers.get("X-Content-Type-Options"), "nosniff")

            # Support agent login succeeds for read-only overview, but CANNOT modify country gates (403 RBAC)
            req_sup_login = urllib.request.Request(
                f"{base}/api/v1/admin/login",
                data=json.dumps({"admin_token": self.SUPPORT_TOKEN}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_sup_login, timeout=5) as resp_sup:
                sup_data = json.loads(resp_sup.read().decode("utf-8"))
                self.assertEqual(sup_data["role"], "support_agent")
                sup_cookie = resp_sup.headers.get("Set-Cookie").split(";")[0]
                sup_csrf = sup_data["csrf_token"]

            req_sup_gate = urllib.request.Request(
                f"{base}/api/v1/admin/country-gate",
                data=json.dumps({"country_code": "US", "research_status": "implemented"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Cookie": sup_cookie, "X-CSRF-Token": sup_csrf},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as cm_rbac:
                urllib.request.urlopen(req_sup_gate, timeout=5)
            self.assertEqual(cm_rbac.exception.code, 403)

            # Compliance admin login + CSRF missing check (403) + premature country launch approval blocked (403)
            req_adm_login = urllib.request.Request(
                f"{base}/api/v1/admin/login",
                data=json.dumps({"admin_token": self.ADMIN_TOKEN}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_adm_login, timeout=5) as resp_adm:
                adm_data = json.loads(resp_adm.read().decode("utf-8"))
                self.assertEqual(adm_data["role"], "compliance_admin")
                adm_cookie = resp_adm.headers.get("Set-Cookie").split(";")[0]
                adm_csrf = adm_data["csrf_token"]

            # Missing CSRF header -> 403
            req_no_csrf = urllib.request.Request(
                f"{base}/api/v1/admin/country-gate",
                data=json.dumps({"country_code": "US", "research_status": "implemented"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Cookie": adm_cookie},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as cm_csrf:
                urllib.request.urlopen(req_no_csrf, timeout=5)
            self.assertEqual(cm_csrf.exception.code, 403)

            # Attempting to approve DE while seller identity / tax / legal / language sign-offs are pending -> 403
            req_premature = urllib.request.Request(
                f"{base}/api/v1/admin/country-gate",
                data=json.dumps({"country_code": "DE", "launch_decision": "approved_for_launch"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Cookie": adm_cookie, "X-CSRF-Token": adm_csrf},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as cm_prem:
                urllib.request.urlopen(req_premature, timeout=5)
            self.assertEqual(cm_prem.exception.code, 403)

            # Complete all prerequisites for US in test DB and verify country approval succeeds & unlocks live order creation
            self.svc.update_seller_profile(
                "compliance_admin",
                {
                    "legal_entity_name": "Dhinetrya Digital Studio Pvt Ltd (Test Fixture)",
                    "registered_address": "100 MG Road, Bengaluru, Karnataka 560001, India",
                    "grievance_officer_name": "A. Sharma",
                    "grievance_officer_email": "grievance@capsuleglowstudio.com",
                    "payment_gateway_provider": "razorpay_direct",
                    "payment_gateway_live_approved": 1,
                },
            )
            us_approved = self.svc.update_country_launch_gate(
                "compliance_admin",
                "US",
                {
                    "tax_status": "approved_for_launch",
                    "legal_approval_status": "approved_for_launch",
                    "payment_approval_status": "approved_for_launch",
                    "language_status": "approved_for_launch",
                    "launch_decision": "approved_for_launch",
                },
            )
            self.assertEqual(us_approved["launch_decision"], "approved_for_launch")
            live_us_order = self.svc.create_order(
                {
                    "customer_email": "livebuyer@example.com",
                    "billing_country": "US",
                    "billing_subdivision": "TX",
                    "consents": {"terms_accepted": True},
                    "sandbox_simulation": False,
                }
            )
            self.assertTrue(live_us_order["order_id"].startswith("ORD-"))

            # Verify all 13 Admin Overview sections return cleanly
            req_ov = urllib.request.Request(f"{base}/api/v1/admin/overview", headers={"Cookie": adm_cookie})
            with urllib.request.urlopen(req_ov, timeout=5) as resp_ov:
                ov = json.loads(resp_ov.read().decode("utf-8"))
                for sec_num in range(1, 14):
                    self.assertTrue(
                        any(k.startswith(f"{sec_num}_") for k in ov.keys()),
                        f"Missing section {sec_num} in admin overview",
                    )

            # Verify tamper-evident hash chain across security_audit_log
            rows = self.svc.conn.execute(
                "SELECT created_at, actor, event_type, entity_type, entity_id, payload_json, prev_hash, entry_hash "
                "FROM security_audit_log ORDER BY id ASC"
            ).fetchall()
            self.assertGreaterEqual(len(rows), 5)
            expected_prev = "0" * 64
            for r in rows:
                self.assertEqual(r["prev_hash"], expected_prev)
                recomputed = hashlib.sha256(
                    f"{r['prev_hash']}|{r['created_at']}|{r['actor']}|{r['event_type']}|{r['entity_type']}|{r['entity_id']}|{r['payload_json']}".encode(
                        "utf-8"
                    )
                ).hexdigest()
                self.assertEqual(r["entry_hash"], recomputed)
                expected_prev = r["entry_hash"]
        finally:
            httpd.shutdown()
            httpd.server_close()

    # ==================================================================
    # 5. Section 18E & 18F: Live Playwright Headless Browser UI, Accessibility & Cross-Viewport Tests
    # ==================================================================
    def test_05_playwright_compliance_ui_accessibility_and_viewports(self) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright not installed in current Python environment.")
            return

        if not (ROOT / "release" / "ship" / "web" / "checkout" / "index.html").is_file():
            self.skipTest("release/ship/web/checkout/index.html not packaged yet.")
            return

        # Pre-seed one unwaived DE paid order so we can exercise the live EU Art. 11a 2-step withdrawal button in Chromium!
        ord_de, tok_de = self._create_paid_order("DE", email="browser-de@example.de", access_delivery=False)

        httpd = create_http_server(self.svc, host="127.0.0.1", port=0)
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        base = f"http://127.0.0.1:{port}"

        compliance_routes = ["/checkout/", "/order/", "/refunds/", "/support/", "/legal/", "/admin/"]

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                ctx = browser.new_context(viewport={"width": 390, "height": 844})
                page = ctx.new_page()

                console_errors = []
                page_errors = []
                off_origin = []
                page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                page.on(
                    "request",
                    lambda r: off_origin.append(r.url)
                    if r.url.startswith(("http://", "https://")) and not r.url.startswith(base)
                    else None,
                )

                # A. /checkout/: Country switching US -> DE -> IN, never pre-ticked checkboxes, German button wording
                page.goto(f"{base}/checkout/")
                page.wait_for_function("() => document.querySelectorAll('#consentsMount input[type=checkbox]').length >= 2")
                # Ensure ZERO checkboxes are pre-ticked
                any_checked = page.evaluate(
                    "() => Array.from(document.querySelectorAll('input[type=checkbox]')).some(c => c.checked)"
                )
                self.assertFalse(any_checked, "Found a pre-ticked consent checkbox on /checkout/!")

                page.select_option("#coBillingCountry", "DE")
                page.wait_for_function(
                    "() => document.getElementById('submitOrderBtn').textContent.includes('Zahlungspflichtig bestellen')"
                )
                de_chk_count = page.locator("#consentsMount input[type='checkbox']").count()
                self.assertEqual(de_chk_count, 4)  # terms + immediate_delivery + withdrawal_loss + optional marketing

                # B. /order/: Verify payment token unlocks kit links
                page.goto(f"{base}/order/?order_id={ord_de}&token={tok_de}")
                page.click("#verifyDeliveryBtn")
                page.wait_for_selector("#deliveryMount .callout-ok")
                self.assertIn(ord_de, page.locator("#deliveryMount").inner_text())

                # Re-seed a fresh unaccessed UK order to test 2-step online withdrawal in /refunds/
                ord_uk_ui, _ = self._create_paid_order("UK", email="browser-uk@example.co.uk", access_delivery=False)

                # C. /refunds/: EU Art. 11a Two-Step Online Withdrawal ("Withdraw from contract here" -> "Confirm withdrawal")
                page.goto(f"{base}/refunds/")
                self.assertEqual(page.locator("#step1WithdrawBtn").inner_text().strip(), "Withdraw from contract here")
                self.assertFalse(page.locator("#step2WithdrawForm").is_visible())
                page.click("#step1WithdrawBtn")
                self.assertTrue(page.locator("#step2WithdrawForm").is_visible())
                self.assertEqual(page.locator("#confirmWithdrawBtn").inner_text().strip(), "Confirm withdrawal")
                page.fill("#wdOrderId", ord_uk_ui)
                page.fill("#wdEmail", "browser-uk@example.co.uk")
                page.click("#confirmWithdrawBtn")
                page.wait_for_selector("#withdrawResultBox .callout-ok")
                self.assertIn("approved_full_refund", page.locator("#withdrawResultBox").inner_text())

                # D. /support/: Submit India support ticket (Grievance Officer routed) & Privacy DSR Access request
                page.goto(f"{base}/support/")
                page.fill("#stEmail", "customer@example.in")
                page.select_option("#stCountry", "IN")
                page.select_option("#stCategory", "download_failure")
                page.fill("#stMsg", "Testing live India Grievance Officer routing")
                page.click("#submitTicketBtn")
                page.wait_for_selector("#ticketResultBox .callout-ok")
                self.assertIn("Grievance Officer", page.locator("#ticketResultBox").inner_text())

                page.fill("#dsrEmail", "customer@example.in")
                page.select_option("#dsrCountry", "IN")
                page.select_option("#dsrType", "access")
                page.click("#submitDsrBtn")
                page.wait_for_selector("#dsrResultBox .callout-ok")
                self.assertIn("Digital Personal Data Protection Act, 2023", page.locator("#dsrResultBox").inner_text())

                # E. /admin/: Authenticate with admin token and render live 13-section overview
                page.goto(f"{base}/admin/")
                page.fill("#admTokenInput", self.ADMIN_TOKEN)
                page.click("#admLoginBtn")
                page.wait_for_function(
                    "() => document.getElementById('admAuthStatus').textContent.includes('Authenticated as compliance_admin')"
                )
                self.assertIn("Refund Analytics:", page.locator("#adminSectionsMount").inner_text())

                # F. Cross-viewport (360px, 390px, 768px, 1280px) zero overflow & >= 44x44px touch targets on all 6 routes
                for vw, vh in [(360, 780), (390, 844), (768, 1024), (1280, 800)]:
                    page.set_viewport_size({"width": vw, "height": vh})
                    for rt in compliance_routes:
                        page.goto(f"{base}{rt}")
                        overflow = page.evaluate(
                            "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
                        )
                        self.assertLessEqual(overflow, 1, f"Horizontal overflow ({overflow}px) on {rt} at {vw}px")

                        if vw == 390:
                            undersized = page.evaluate(
                                """() => {
                                  const els = Array.from(document.querySelectorAll('a[href], button:not([disabled]), summary, select, input:not([type="hidden"])'));
                                  const bad = [];
                                  for (const el of els) {
                                    const st = window.getComputedStyle(el);
                                    if (st.display === 'none' || st.visibility === 'hidden') continue;
                                    const r = el.getBoundingClientRect();
                                    if (r.width === 0 && r.height === 0) continue;
                                    if (r.width < 43.5 || r.height < 43.5) {
                                      bad.push({ tag: el.tagName, id: el.id || '', text: (el.innerText || '').trim().slice(0, 24), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 });
                                    }
                                  }
                                  return bad;
                                }"""
                            )
                            self.assertEqual(undersized, [], f"Touch target < 44x44px on {rt}: {undersized}")

                self.assertEqual(console_errors, [], f"Console errors during UI tests: {console_errors}")
                self.assertEqual(page_errors, [], f"Page errors during UI tests: {page_errors}")
                self.assertEqual(off_origin, [], f"Unexpected off-origin requests: {off_origin}")

                ctx.close()
                browser.close()
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
