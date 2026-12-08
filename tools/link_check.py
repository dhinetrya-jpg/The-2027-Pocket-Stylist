#!/usr/bin/env python3
"""C8 & T11 Link-Equality & Optional Live HTTP Reachability Verifier (`tools/link_check.py`)."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build_final_portal import PLACEHOLDER_TOKENS, expected_portal_links  # noqa: E402

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def extract_pdf_uris(pdf_path: Path) -> set[str]:
    reader = PdfReader(str(pdf_path))
    uris: set[str] = set()
    for page in reader.pages:
        for annot in page.get("/Annots") or []:
            obj = annot.get_object()
            act = obj.get("/A")
            if act and "/URI" in act:
                uris.add(str(act["/URI"]))
    return uris


def verify_portal_links(live: bool = False) -> tuple[bool, list[str]]:
    notes: list[str] = []
    cfg = json.loads((ROOT / "links.config.json").read_text(encoding="utf-8"))
    features = json.loads((ROOT / "config" / "features.json").read_text(encoding="utf-8"))
    expected = expected_portal_links(cfg, features)

    portal_html = ROOT / "00_START_HERE_Master_Portal.html"
    pdf_a4 = ROOT / "dist" / "CUSTOMER_CHECKOUT_FILE" / "START_HERE_2027_Glow_Up_Kit.pdf"
    backup_zip = ROOT / "dist" / "OPTIONAL_OFFLINE_BACKUP.zip"

    html_hrefs = {html.unescape(u) for u in re.findall(r'href=["\']([^"\']+)["\']', portal_html.read_text(encoding="utf-8"))}
    if html_hrefs != expected:
        return False, [f"FAIL: Master Portal HTML links mismatch: diff={html_hrefs ^ expected}"]
    notes.append(f"PASS: Master Portal HTML matches all {len(expected)} expected links.")

    pdf_uris = extract_pdf_uris(pdf_a4)
    if pdf_uris != expected:
        return False, notes + [f"FAIL: Start Here A4 PDF /URI links mismatch: diff={pdf_uris ^ expected}"]
    notes.append(f"PASS: Start Here A4 PDF /URI links match all {len(expected)} expected links.")

    for u in pdf_uris:
        for tok in PLACEHOLDER_TOKENS:
            if tok.lower() in u.lower():
                return False, notes + [f"FAIL: Placeholder '{tok}' leaked in {u}"]

    with zipfile.ZipFile(backup_zip, "r") as zf:
        if zf.read("START_HERE_2027_Glow_Up_Kit.pdf") != pdf_a4.read_bytes():
            return False, notes + ["FAIL: Backup ZIP Start Here PDF differs from checkout Start Here PDF"]
    notes.append("PASS: OPTIONAL_OFFLINE_BACKUP.zip Start Here PDF is byte-identical.")

    if live:
        for url in sorted(u for u in expected if u.startswith("https://")):
            try:
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    final_u = resp.geturl()
                    if resp.status >= 400:
                        return False, notes + [f"FAIL LIVE: {url} returned HTTP {resp.status}"]
                    if any(s in final_u.lower() for s in ["accounts.google.com/signin", "notion.so/login"]):
                        notes.append(f"WARN LIVE: {url} redirected to sign-in page ({final_u})")
                    else:
                        notes.append(f"PASS LIVE: {url} -> HTTP {resp.status}")
            except Exception as exc:
                return False, notes + [f"FAIL LIVE: {url} -> {exc}"]
    else:
        notes.append("INFO: Live network check not run (pass --live to test HTTPS reachability).")

    return True, notes


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    args = ap.parse_args()
    ok, log = verify_portal_links(live=args.live)
    for line in log:
        print(line)
    sys.exit(0 if ok else 1)
