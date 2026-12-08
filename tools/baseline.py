#!/usr/bin/env python3
"""
Phase 0.2: Baseline Recorder (`python tools/baseline.py` / `make baseline`).
Records:
  - File list & SHA-256 hashes across dist/ and root deliverables
  - PDF page counts, mediabox dimensions, and extracted text
  - PNG dimensions
  - Structural JSON schema summary of master_16_seasons.json
  - Optional Playwright studio screenshots at 360, 390, and 1280 px for every tab and 3 seasons
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def record_baseline(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir or (ROOT / "internal_qa" / "baseline")
    dest_dir.mkdir(parents=True, exist_ok=True)
    manifest: Dict[str, Any] = {
        "files": {},
        "pdfs": {},
        "pngs": {},
        "seasons_schema_keys": [],
        "screenshots": [],
    }

    seasons = json.loads((ROOT / "master_16_seasons.json").read_text(encoding="utf-8"))
    if seasons:
        manifest["seasons_schema_keys"] = sorted(seasons[0].keys())
        manifest["season_count"] = len(seasons)

    scan_roots = [
        ROOT / "master_16_seasons.json",
        ROOT / "links.config.json",
        ROOT / "00_START_HERE_Master_Portal.html",
        ROOT / "dist",
    ]
    for sr in scan_roots:
        if not sr.exists():
            continue
        targets = [sr] if sr.is_file() else sorted(p for p in sr.rglob("*") if p.is_file())
        for fp in targets:
            rel = str(fp.relative_to(ROOT)).replace("\\", "/")
            manifest["files"][rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file(fp)}
            if fp.suffix.lower() == ".png":
                with Image.open(fp) as im:
                    manifest["pngs"][rel] = {"width": im.width, "height": im.height, "mode": im.mode}
            elif fp.suffix.lower() == ".pdf":
                reader = PdfReader(str(fp))
                box = reader.pages[0].mediabox if reader.pages else None
                txt = "\n---PAGE---\n".join((pg.extract_text() or "") for pg in reader.pages)
                manifest["pdfs"][rel] = {
                    "pages": len(reader.pages),
                    "width_pt": round(float(box.width), 2) if box else 0,
                    "height_pt": round(float(box.height), 2) if box else 0,
                    "text_chars": len(txt),
                }
                txt_out = dest_dir / "pdf_text" / (rel.replace("/", "__") + ".txt")
                txt_out.parent.mkdir(parents=True, exist_ok=True)
                txt_out.write_text(txt, encoding="utf-8")

    # Optional Playwright screenshots at 360, 390, and 1280 px for every tab & 3 seasons
    studio_html = ROOT / "dist" / "deploy_web" / "draping-studio" / "index.html"
    if studio_html.exists():
        try:
            from playwright.sync_api import sync_playwright
            shots_dir = dest_dir / "screenshots"
            shots_dir.mkdir(parents=True, exist_ok=True)
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                for vw, vh in [(360, 780), (390, 844), (1280, 800)]:
                    page = browser.new_page(viewport={"width": vw, "height": vh})
                    page.goto(studio_html.resolve().as_uri())
                    for tab in ["undertone", "inclusive", "seasons", "tiebreakers"]:
                        page.click(f"[data-tab='{tab}']")
                        shot_p = shots_dir / f"studio_{vw}x{vh}_{tab}.png"
                        page.screenshot(path=str(shot_p), full_page=False)
                        manifest["screenshots"].append(shot_p.name)
                        if tab == "seasons":
                            for s_idx in [0, 5, 11]:
                                page.click(f"[data-s='{s_idx}']")
                                s_shot = shots_dir / f"studio_{vw}x{vh}_season_{s_idx:02d}.png"
                                page.screenshot(path=str(s_shot), full_page=False)
                                manifest["screenshots"].append(s_shot.name)
                    page.close()
                browser.close()
        except Exception as exc:
            manifest["screenshots_note"] = f"Playwright screenshot capture skipped: {exc}"

    out_json = dest_dir / "baseline_manifest.json"
    out_json.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out_json


if __name__ == "__main__":
    out = record_baseline()
    print(f"Baseline manifest recorded at {out}")
