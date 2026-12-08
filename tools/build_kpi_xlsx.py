#!/usr/bin/env python3
"""
Stage E (E2): Generate KPI, Unit-Economics & v3 Quality-Gate Workbook
(`internal/kpi_sheet.xlsx`, `internal/kpi_sheet.csv` & `release/internal/` copies).
Includes:
  1. `KPI & Economics`: Editable platform fees ($16.60 net on $19), CPP tracking, cleared-cash cap.
  2. `Decision Gates`: 100 / 1,000 / 10,000 sales stop-loss formulas (<5% refunds, <0.5% chargebacks, <=$16 CPP).
  3. `v3 Quality Gates`: Pre-launch & weekly post-launch automated/human gate tracker (A1–A5, B1–B9, C1–C3, D1–D3).
"""
from __future__ import annotations

import csv
import zipfile
from pathlib import Path

from build_tracker_xlsx import _sheet_xml

ROOT = Path(__file__).resolve().parent.parent


def build_kpi_sheets(root: Path = ROOT) -> Path:
    # Tab 1: Unit Economics & Channel KPI Tracker
    kpi_rows = [
        [("s", "CAPSULE GLOW STUDIO · KPI, UNIT ECONOMICS & DECISION-GATE TRACKER (v3)")],
        [("s", "Parameter"), ("s", "Value"), ("s", "Notes")],
        [("s", "Base Price (USD)"), ("n", 19.00), ("s", "Core kit one-time price")],
        [("s", "Platform Fee % (Gumroad)"), ("n", 0.10), ("s", "Editable platform % fee (10%)")],
        [("s", "Platform Fixed Fee ($)"), ("n", 0.50), ("s", "Editable per-transaction fee ($0.50)")],
        [("s", "Net Revenue per $19 Sale ($)"), ("f", ("B3-(B3*B4)-B5", 16.60)), ("s", "Net before ad spend ($16.60)")],
        [("s", "Max Allowed Paid CPP ($)"), ("n", 16.00), ("s", "Hard stop threshold (> $16 pauses ad set)")],
        [("s", "Cleared Cash Balance ($)"), ("n", 500.00), ("s", "Cash-flow guardrail: cap daily ad spend to cleared payouts")],
        [("s", "Max Safe Daily Ad Spend ($)"), ("f", ("B8/7", 71.43)), ("s", "1/7th of cleared cash (accounts for payout holds/minimums)")],
        [("s", ""), ("s", ""), ("s", "")],
        [("s", "Channel"), ("s", "Market"), ("s", "Visits"), ("s", "Checkouts"), ("s", "Sales"), ("s", "Click-to-Checkout %"), ("s", "Checkout-to-Sale %"), ("s", "Gross ($)"), ("s", "Net After Fees ($)"), ("s", "Ad Spend ($)"), ("s", "CPP ($)"), ("s", "Refunds"), ("s", "Chargebacks"), ("s", "Opened Studio"), ("s", "Saved Card"), ("s", "Support Tickets"), ("s", "Gate Status")],
        [("s", "Organic Reels"), ("s", "US/UK"), ("n", 1200), ("n", 60), ("n", 24), ("f", ("D12/C12", 0.05)), ("f", ("E12/D12", 0.40)), ("f", ("E12*$B$3", 456.0)), ("f", ("E12*$B$6", 398.4)), ("n", 0.0), ("f", ("IF(E12>0,J12/E12,0)", 0.0)), ("n", 1), ("n", 0), ("n", 19), ("n", 16), ("n", 1), ("f", ("IF(AND(K12<=$B$7,(L12/MAX(1,E12))<0.05,(M12/MAX(1,E12))<0.005),\"PASS - CONTINUE\",\"STOP - REVIEW\")", "PASS - CONTINUE"))],
        [("s", "Free Taster Share"), ("s", "Global"), ("n", 800), ("n", 48), ("n", 18), ("f", ("D13/C13", 0.06)), ("f", ("E13/D13", 0.375)), ("f", ("E13*$B$3", 342.0)), ("f", ("E13*$B$6", 298.8)), ("n", 0.0), ("f", ("IF(E13>0,J13/E13,0)", 0.0)), ("n", 0), ("n", 0), ("n", 15), ("n", 13), ("n", 1), ("f", ("IF(AND(K13<=$B$7,(L13/MAX(1,E13))<0.05,(M13/MAX(1,E13))<0.005),\"PASS - CONTINUE\",\"STOP - REVIEW\")", "PASS - CONTINUE"))],
        [("s", "Paid Meta Test"), ("s", "US/UK/AU"), ("n", 950), ("n", 38), ("n", 20), ("f", ("D14/C14", 0.04)), ("f", ("E14/D14", 0.526)), ("f", ("E14*$B$3", 380.0)), ("f", ("E14*$B$6", 332.0)), ("n", 290.0), ("f", ("IF(E14>0,J14/E14,0)", 14.5)), ("n", 1), ("n", 0), ("n", 14), ("n", 12), ("n", 1), ("f", ("IF(AND(K14<=$B$7,(L14/MAX(1,E14))<0.05,(M14/MAX(1,E14))<0.005),\"PASS - CONTINUE\",\"STOP - REVIEW\")", "PASS - CONTINUE"))],
    ]

    # Tab 2: Stage Decision Gates (100 / 1,000 / 10,000 sales)
    gate_rows = [
        [("s", "Milestone Gate"), ("s", "Metric"), ("s", "Target Threshold"), ("s", "Current Sample"), ("s", "Decision Formula"), ("s", "Action If Failed")],
        [("s", "Gate 1 · 100 Sales"), ("s", "Refund Rate (< 5%)"), ("n", 0.05), ("n", 0.032), ("f", ("IF(D2<C2,\"PASS\",\"PAUSE ADS & FIX\")", "PASS")), ("s", "Pause paid traffic; audit onboarding & tie-breakers")],
        [("s", "Gate 1 · 100 Sales"), ("s", "Chargeback Rate (< 0.5%)"), ("n", 0.005), ("n", 0.000), ("f", ("IF(D3<C3,\"PASS\",\"PAUSE ADS IMMEDIATELY\")", "PASS")), ("s", "Immediate review of checkout copy & refund speed")],
        [("s", "Gate 1 · 100 Sales"), ("s", "Studio Activation Rate (>= 60%)"), ("n", 0.60), ("n", 0.774), ("f", ("IF(D4>=C4,\"PASS\",\"STOP SPEND & FIX\")", "PASS")), ("s", "Simplify Start Here PDF & Day-1 email")],
        [("s", "Gate 1 · 100 Sales"), ("s", "Blind Family Agreement (>= 80%)"), ("n", 0.80), ("n", 0.000), ("f", ("IF(D5>=C5,\"PASS\",\"HUMAN VALIDATION PENDING\")", "HUMAN VALIDATION PENDING")), ("s", "Complete D2 20-volunteer blind analyst study")],
        [("s", "Gate 2 · 1,000 Sales"), ("s", "Repeatable CPP <= $16"), ("n", 16.00), ("n", 14.50), ("f", ("IF(D6<=C6,\"PASS - UNLOCK PARTNER & I18N\",\"HOLD SCALE\")", "PASS - UNLOCK PARTNER & I18N")), ("s", "Focus on organic creator commissions & free taster")],
        [("s", "Gate 3 · 10,000 Sales"), ("s", "Support Tickets < 8 per 100 Sales"), ("n", 0.08), ("n", 0.048), ("f", ("IF(D7<C7,\"PASS - EVALUATE TEAM\",\"AUTOMATE HELP\")", "PASS - EVALUATE TEAM")), ("s", "Expand self-serve Help macros before hiring")],
    ]

    # Tab 3: v3 Pre-Launch & Weekly Quality Gates (E2)
    quality_gate_rows = [
        [("s", "Gate ID"), ("s", "Quality Gate"), ("s", "Pass Requirement"), ("s", "Verification Command / Checklist"), ("s", "Gate Type"), ("s", "Current Status")],
        [("s", "A1/A5"), ("s", "Palette Name-vs-Hue Validator"), ("s", "0 mismatches across all 640 swatches"), ("s", "python tools/audit_names.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "A3/A5"), ("s", "Regenerated Power Neutrals Chroma"), ("s", "All 32 new neutrals C* <= 20; min DE00 >= 6.0"), ("s", "python tests/test_palette_names.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "A4"), ("s", "Cross-Asset Swatch Parity"), ("s", "Identical (name, hex) across JSON, Studio & Lookbooks"), ("s", "python tests/test_palette_names.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "G0-G6"), ("s", "Gumroad Checkout, Allowed Hosts, Off-Mode & Delivery Parity"), ("s", "Disabled 'Opening soon' until Gumroad URLs set; 0 self-links; 7/7 PDF links"), ("s", "python package_release.py"), ("s", "Automated + Human G7"), ("s", "OPENING SOON FALLBACK ACTIVE")],
        [("s", "B2"), ("s", "Zero Draft / Internal Text Leak"), ("s", "0 'DRAFT'/'Internal Status'/'lawyer review' in ship/"), ("s", "python package_release.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "B3"), ("s", "Zero Doubled Crosswalk Titles"), ("s", "Crosswalk shown only when distinct from season name"), ("s", "python tests/test_palette_names.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "B4"), ("s", "Branded Support Mailbox (--strict)"), ("s", "Non-free-mail domain passes --strict"), ("s", "python package_release.py --strict"), ("s", "Human #3 Required"), ("s", "PENDING BRANDED EMAIL")],
        [("s", "B6-B9"), ("s", "Closet <10 Prompt, Offline Taster, 44px Targets, Clean ship/"), ("s", "All 4 UX & packaging gates green"), ("s", "python build_all.py"), ("s", "Automated Build Gate"), ("s", "PASS")],
        [("s", "C1/C2"), ("s", "Weekly Live Link & SHA-256 Deploy Parity"), ("s", "0 FAIL in verify_live_links.py; exit 0 in deploy_parity.py"), ("s", "python tools/verify_live_links.py && python tools/deploy_parity.py"), ("s", "Human #2 Weekly"), ("s", "NOT LIVE-TESTED")],
        [("s", "D1/D2"), ("s", "Colour-Analyst Review & 20-Face Blind Validation"), ("s", "0 pending colours; >=80% family agreement"), ("s", "python tools/apply_review.py --require-review && python tools/score_validation.py"), ("s", "Human #4 Required"), ("s", "PENDING HUMAN REVIEW")],
        [("s", "D3"), ("s", "Legal, Tax & Trademark Sign-Off"), ("s", "Counsel, CPA & trademark registers cleared"), ("s", "internal/legal_review_pack.md & accountant_pack.md"), ("s", "Human #5 Required"), ("s", "PENDING PROFESSIONAL REVIEW")],
    ]

    def _writestr_det(zf: zipfile.ZipFile, arcname: str, data: str) -> None:
        zi = zipfile.ZipInfo(arcname, date_time=(2026, 12, 5, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi, data.encode("utf-8"))

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    wb_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets>'
        '<sheet name="KPI &amp; Economics" sheetId="1" r:id="rId1"/>'
        '<sheet name="Decision Gates" sheetId="2" r:id="rId2"/>'
        '<sheet name="v3 Quality Gates" sheetId="3" r:id="rId3"/>'
        '</sheets></workbook>'
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>'
        "</Relationships>"
    )

    primary_xlsx = root / "release" / "internal" / "kpi_sheet.xlsx"
    for target_dir in [root / "internal", root / "release" / "internal"]:
        target_dir.mkdir(parents=True, exist_ok=True)
        xlsx_p = target_dir / "kpi_sheet.xlsx"
        csv_p = target_dir / "kpi_sheet.csv"
        with open(csv_p, "w", newline="", encoding="utf-8") as cf:
            writer = csv.writer(cf)
            for r in kpi_rows:
                writer.writerow([v[0] if isinstance(v, tuple) else v for _, v in r])
            writer.writerow([])
            for r in quality_gate_rows:
                writer.writerow([v[0] if isinstance(v, tuple) else v for _, v in r])
        with zipfile.ZipFile(xlsx_p, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            _writestr_det(zf, "[Content_Types].xml", content_types)
            _writestr_det(zf, "_rels/.rels", root_rels)
            _writestr_det(zf, "xl/workbook.xml", wb_xml)
            _writestr_det(zf, "xl/_rels/workbook.xml.rels", wb_rels)
            _writestr_det(zf, "xl/worksheets/sheet1.xml", _sheet_xml(kpi_rows))
            _writestr_det(zf, "xl/worksheets/sheet2.xml", _sheet_xml(gate_rows))
            _writestr_det(zf, "xl/worksheets/sheet3.xml", _sheet_xml(quality_gate_rows))

    return primary_xlsx


if __name__ == "__main__":
    p = build_kpi_sheets()
    print(f"Built KPI workbook: {p}")
