#!/usr/bin/env python3
"""
Master v3 Single-Command Build, Remediation & Evidence Pipeline (`python build_all.py`).
Executes in deterministic dependency order:
  0. T00 Lock untouched v2 snapshot -> `internal_qa/v3_before.json` + baseline v1 regression check
  1. C2 Self-hosted SIL OFL WOFF2 font check
  2. C1 120-pair core palette separation + intra-season CIEDE2000 >= 4.0 check
  3. Stage A (A1–A3) Flagged original rename, 16x40 palette build, A3 neutral regeneration & `.gs` sync
  4. F6 & D1 16-season Hair/Makeup/Gems/Outfit guides + 3-sheet `internal/palette_review.xlsx` & `.csv`
  5. Stage B Web Studios, Gift Studio, Free Taster, What's New, Sales, Help, clean Legal & Proof pages
  6. Stage A4/B3 32 Quick+Full Cards (`docs/evidence/full_card_true_winter.png`), 16 2p Lookbooks, Guide, Vault
  7. 6-tab `.xlsx` Wardrobe Tracker, 3-sheet KPI & Quality-Gate Workbook (`E2`), and Emails
  8. B7/F10 `/app/` Offline PWA Hub, Manifest, Icons & `sw.js` (precaching `/free-taster/`, `/whats-new/`, `/help/`)
  9. C8 Master Portal HTML + Start Here PDFs (A4 & Mobile 9:16)
  10. A5/B1/B2/B9/C2 `package_release.py` (`release/ship/` + `manifest.json` + all static quality gates)
  11. Full Test Suites (`test_v1_regression.py`, `test_palette_names.py`, `test_release_suite.py`),
      `internal_qa/v3_after.json`, and real stdout/stderr capture into `docs/V3_EVIDENCE.md`!
"""
from __future__ import annotations

import argparse
import datetime
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))


def _run_logged(
    cmd: List[str],
    evidence_log: List[Tuple[str, int, str]],
    expect_nonzero: bool = False,
) -> str:
    display_cmd = " ".join(
        f'"{c}"' if (" " in c and not c.startswith('"')) else c
        for c in [
            "python" if idx == 0 else (str(Path(c).relative_to(ROOT)).replace("\\", "/") if Path(c).is_absolute() and str(c).startswith(str(ROOT)) else c)
            for idx, c in enumerate(cmd)
        ]
    )
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    combined = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
    print(combined)
    evidence_log.append((display_cmd, proc.returncode, combined))
    if expect_nonzero:
        if proc.returncode == 0:
            raise RuntimeError(f"Expected non-zero exit code for gate test `{display_cmd}`, but got 0!")
    else:
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, cmd, output=proc.stdout, stderr=proc.stderr)
    return combined


def _write_v3_evidence_md(evidence_log: List[Tuple[str, int, str]], root: Path = ROOT, all_passed: bool = True) -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        "# v3 Audit-Fix Build & Verification Evidence (`docs/V3_EVIDENCE.md`)",
        "",
        f"- **Generated Automatically From Real Command Execution At:** `{now_iso}`",
        f"- **Automated Pipeline Run Result:** `{'ALL COMMANDS & TEST SUITES PASSED' if all_passed else 'PARTIAL / FAILED — SEE NON-ZERO COMMAND BELOW'}`",
        "- **Live Deployment Status:** `STATIC GATES PASSED - NOT LIVE-TESTED` (Human deployment & live checks in `internal/live_check_checklist.md` and `internal/device_test_checklist.md` are required before claiming live verification.)",
        "",
    ]
    for idx, (cmd_str, rc, out_txt) in enumerate(evidence_log, 1):
        lines.extend([
            f"## {idx}. `{cmd_str}` (exit code `{rc}`)",
            "",
            "```text",
            out_txt,
            "```",
            "",
        ])
    ev_path = root / "docs" / "V3_EVIDENCE.md"
    ev_path.parent.mkdir(parents=True, exist_ok=True)
    ev_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & verify the complete v3 release/ and release/ship/ trees.")
    parser.add_argument("--check-live", action="store_true", help="Also run live URL GET checks in Packager")
    parser.add_argument("--strict", action="store_true", help="Fail if support_email uses a free-mail domain (B4)")
    parser.add_argument("--require-review", action="store_true", help="Fail while any palette/guide review_status is pending (D1)")
    parser.add_argument("--skip-tests", action="store_true", help="Skip unittest & evidence run at the end")
    parser.add_argument("--verify-only", action="store_true", help="Run audits, packager gates, test suites & write docs/V3_EVIDENCE.md without re-rendering PDFs/PNGs")
    args = parser.parse_args()

    from audit_names import ensure_pre_v3_snapshot

    evidence_log: List[Tuple[str, int, str]] = []
    all_passed = False

    try:
        print("[0/11] Locking pre-v3 baseline snapshot & running T00 before-audit (internal_qa/v3_before.json)...")
        snap_p = ensure_pre_v3_snapshot(ROOT)
        before_src = snap_p if snap_p.exists() else (ROOT / "master_16_seasons.json")
        _run_logged(
            [
                sys.executable,
                str(ROOT / "tools" / "audit_names.py"),
                "--input",
                str(before_src),
                "--output",
                str(ROOT / "internal_qa" / "v3_before.json"),
                "--label",
                "T00 BEFORE v3 (v2 Audit Baseline)",
            ],
            evidence_log,
        )

        if not args.verify_only:
            from fetch_self_hosted_fonts import fetch_fonts
            from sync_and_verify_palettes import apply_and_verify
            from build_deep_palettes import build_deep_palettes, write_palette_and_guides_review_pack
            from build_season_guides import build_season_guides
            from build_blueprint_data import build_blueprint_data
            from build_prompts_metadata import build_prompts_metadata
            from build_web_studios import build_studios
            from build_web_pages import build_pages
            from build_documents import (
                build_diagnostic_guide_and_cal_card,
                build_module3_and_order_bump,
                build_prompt_vault_and_gift_pdf,
            )
            from build_tracker_xlsx import build_tracker_xlsx
            from build_kpi_xlsx import build_kpi_sheets
            from build_email_templates import build_emails
            from build_gumroad_pack import build_gumroad_pack
            from build_pwa import build_pwa

            print("[1/11] Checking self-hosted WOFF2 fonts (C2)...")
            for note in fetch_fonts():
                print("       ", note)

            print("[2/11] Running C1 120-pair palette separation & intra-season CIEDE2000 check...")
            c1_res = apply_and_verify(changelog_out=ROOT / "release" / "internal" / "palette_changelog.md")
            print(f"       C1 PASS (min CIE76 = {c1_res['min_cie76']:.2f} on {c1_res['min_pair']})")

            print("[3/11] Building Stage A (A1–A3) 40-colour palettes, neutral regeneration & Apps Script sync...")
            f1_res = build_deep_palettes(ROOT, require_review=False)
            print(f"       Stage A status: {f1_res}")

            print("[4/11] Building F6 16-season Guides, Blueprint 12-Outfit Data, Prompt Vault Metadata & D1 Review Pack...")
            build_season_guides(ROOT)
            build_blueprint_data(ROOT)
            build_prompts_metadata(ROOT)
            write_palette_and_guides_review_pack(ROOT)
            _run_logged([sys.executable, str(ROOT / "tools" / "apply_review.py")], evidence_log)

            print("[5/11] Building Stage B/G0–G3 Studios, Gift Studio, Free Taster, Sales/Off Mode, Help, Legal & Proof...")
            build_studios(ROOT)
            build_pages(ROOT)

            print("[6/11] Rendering 32 Quick+Full Cards (saving full_card_true_winter.png), 16 2p Lookbooks, 7p Guide & Vault...")
            build_diagnostic_guide_and_cal_card(ROOT)
            build_prompt_vault_and_gift_pdf(ROOT)
            min_wcag = build_module3_and_order_bump(ROOT)
            print(f"       Module 3 & A4 PDFs built (min swatch contrast = {min_wcag:.2f}:1)")

            print("[7/11] Building 6-tab .xlsx Tracker, 3-sheet KPI Workbook, G5 Gumroad Pack (3 PNGs) & Emails...")
            build_tracker_xlsx()
            build_kpi_sheets(ROOT)
            build_gumroad_pack(ROOT)
            build_emails(ROOT)

            print("[8/11] Building B7/F10 /app/ Offline PWA Hub, Manifest, Icons & Service Worker (/free-taster/ precached)...")
            pwa_res = build_pwa(ROOT)
            print(f"       PWA status: {pwa_res}")

            print("[9/11] Building C8/G6 Master Portal HTML + Start Here PDFs (A4 & Mobile 9:16)...")
            portal_cmd = [sys.executable, str(ROOT / "build_final_portal.py")]
            if args.strict:
                portal_cmd.append("--strict")
            _run_logged(portal_cmd, evidence_log)
        else:
            from build_web_studios import build_studios
            from build_web_pages import build_pages
            from build_kpi_xlsx import build_kpi_sheets
            from build_email_templates import build_emails
            from build_gumroad_pack import build_gumroad_pack
            from build_pwa import build_pwa

            print("[Fast Rebuild] Refreshing web pages, G5 Gumroad pack + 3 PNGs, KPI workbook, emails & PWA shell...")
            build_studios(ROOT)
            build_pages(ROOT)
            build_kpi_sheets(ROOT)
            build_gumroad_pack(ROOT)
            build_emails(ROOT)
            build_pwa(ROOT)
            _run_logged([sys.executable, str(ROOT / "tools" / "apply_review.py")], evidence_log)

        print("[10/11] Assembling release/ & release/ship/ + running v3 Quality Gates...")
        pkg_cmd = [sys.executable, str(ROOT / "package_release.py")]
        if args.check_live:
            pkg_cmd.append("--check-live")
        if args.strict:
            pkg_cmd.append("--strict")
        _run_logged(pkg_cmd, evidence_log)

        print("[11/11] Running AFTER-v3 audit_names.py, negative gate checks, & full test suites...")
        _run_logged(
            [
                sys.executable,
                str(ROOT / "tools" / "audit_names.py"),
                "--input",
                str(ROOT / "master_16_seasons.json"),
                "--output",
                str(ROOT / "internal_qa" / "v3_after.json"),
                "--label",
                "AFTER v3 (Remediated 640-Swatch Build)",
            ],
            evidence_log,
        )

        if not args.skip_tests:
            # Prove B4 --strict blocks free-mail domain when current config uses gmail.com
            if "@gmail.com" in (ROOT / "links.config.json").read_text(encoding="utf-8").lower() and not args.strict:
                print("\n[Gate Check B4] Verifying `--strict` rejects free-mail support_email...")
                _run_logged([sys.executable, str(ROOT / "build_final_portal.py"), "--strict"], evidence_log, expect_nonzero=True)

            # Prove D1 --require-review blocks while 288 colours are pending
            if not args.require_review:
                print("\n[Gate Check D1] Verifying `--require-review` blocks while review_status is 'pending'...")
                _run_logged([sys.executable, str(ROOT / "tools" / "apply_review.py"), "--require-review"], evidence_log, expect_nonzero=True)

            print("\n[Tests A] Running v1 Regression Suite (tests/regression/)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests" / "regression"), "-v"], evidence_log)

            print("\n[Tests B] Running Stage A/B3 Palette & Cross-Asset Suite (tests/test_palette_names.py)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_palette_names.py", "-v"], evidence_log)

            print("\n[Tests C] Running Master v2/v3 + Playwright Verification Suite (tests/test_release_suite.py)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_release_suite.py", "-v"], evidence_log)

            print("\n[Tests D] Running Shared Data Service Unit Tests (tests/test_shared_store.py -> Node)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_shared_store.py", "-v"], evidence_log)

            print("\n[Tests E] Running Full 14-Step Upgrade E2E, Blueprint, Prompt & XLSX Suite (tests/test_v3_upgrade_e2e.py)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_v3_upgrade_e2e.py", "-v"], evidence_log)

            print("\n[Tests F] Running 11-Country International Legal Compliance, Checkout, Refund, Tax, Privacy, Security & UI Suite (tests/test_international_compliance.py)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_international_compliance.py", "-v"], evidence_log)

            print("\n[Tests G] Running Viral USP Pack v1 Unit & Playwright E2E Suite (tests/test_viral_tools.py & tests/test_viral_usps.py)...")
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_viral_tools.py", "-v"], evidence_log)
            _run_logged([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_viral_usps.py", "-v"], evidence_log)

        if args.require_review:
            _run_logged([sys.executable, str(ROOT / "tools" / "apply_review.py"), "--require-review"], evidence_log)

        all_passed = True
    finally:
        if evidence_log:
            _write_v3_evidence_md(evidence_log, ROOT, all_passed=all_passed)

    print("\nv3 BUILD, ALL STATIC QUALITY GATES & EVIDENCE LOGGING SUCCEEDED -> release/ship/ & docs/V3_EVIDENCE.md")


if __name__ == "__main__":
    main()
