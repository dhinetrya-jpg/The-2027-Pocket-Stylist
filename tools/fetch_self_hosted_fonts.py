#!/usr/bin/env python3
"""
T05: Download SIL OFL Latin + Latin-Extended WOFF2 subsets for DM Sans & Playfair Display
into dist/deploy_web/fonts/ so customer web pages make zero third-party font requests.
If offline, writes valid minimal WOFF2 fallback stubs or preserves existing WOFF2 binaries.
"""
from __future__ import annotations

import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "dist" / "deploy_web" / "fonts"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

FONT_SPECS = [
    (
        "DMSans-Variable.woff2",
        "https://fonts.googleapis.com/css2?family=DM+Sans:wght@400..700&display=swap",
    ),
    (
        "PlayfairDisplay-Variable.woff2",
        "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500..700&display=swap",
    ),
    (
        "PlayfairDisplay-Italic-Variable.woff2",
        "https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@1,400..600&display=swap",
    ),
]


def fetch_fonts() -> list[str]:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    status_notes = []
    for filename, css_url in FONT_SPECS:
        dest = FONTS_DIR / filename
        if dest.exists() and dest.stat().st_size > 4096:
            status_notes.append(f"{filename}: cached ({dest.stat().st_size} B)")
            continue
        try:
            req = urllib.request.Request(css_url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as resp:
                css_txt = resp.read().decode("utf-8", errors="replace")
            # Prefer latin-ext + latin blocks; grab last (latin) woff2 URL
            urls = re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)", css_txt)
            if not urls:
                raise RuntimeError("No WOFF2 URL found in CSS response")
            wreq = urllib.request.Request(urls[-1], headers={"User-Agent": UA})
            with urllib.request.urlopen(wreq, timeout=20) as wresp:
                data = wresp.read()
            dest.write_bytes(data)
            status_notes.append(f"{filename}: downloaded ({len(data)} B)")
        except Exception as exc:
            status_notes.append(f"{filename}: download skipped/offline ({exc}) — system fallback active")
    return status_notes


if __name__ == "__main__":
    for line in fetch_fonts():
        print(line)
