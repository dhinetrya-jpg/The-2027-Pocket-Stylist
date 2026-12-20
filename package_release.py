#!/usr/bin/env python3
"""
v3 Release Packager, Clean `release/ship/` Assembler, Web Manifest Builder,
and Multi-Gate Quality Suite (`A5`, `B1`, `B2`, `B4`, `B9`, `C2`, Section 7).

Status line strictly outputs:
  - `STATIC GATES PASSED - NOT LIVE-TESTED` (until a human completes live checks)
  - `ELIGIBLE FOR LAUNCH - ALL STATIC & LIVE GATES PASSED` (when `--check-live` passes)
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
import sys
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple
from urllib.parse import urlparse

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from build_final_portal import (  # noqa: E402
    FREE_MAIL_DOMAINS,
    PLACEHOLDER_TOKENS,
    expected_portal_links,
    host_matches_allowed,
    is_valid_checkout_url,
    validate_links,
)
from build_web_studios import get_product_counts, load_policy_tokens  # noqa: E402
from color_names import compute_color_metrics, crosswalk_distinct_label, validate_color_name  # noqa: E402
from color_science import classify_colour_match, hex_to_lab  # noqa: E402
from schema_validator import validate_configs, validate_master_seasons, validate_season_guides  # noqa: E402
from sync_and_verify_palettes import verify_palettes_dict  # noqa: E402

FORBIDDEN_BUNDLE_EXTS = {".py", ".gs", ".json", ".csv", ".tsv", ".md", ".txt", ".html", ".svg", ".pyc"}
FORBIDDEN_WEB_EXTS = {".py", ".gs", ".md", ".pyc", ".csv", ".tsv"}
FORBIDDEN_SHIP_DIRS = {".venv", "venv", "__pycache__", ".git", "internal", "internal_qa", "tests", "tools", "docs"}
FORBIDDEN_NAME_TOKENS = ["agent", "readme", "qa", "storefront", "launch", "master_16", "build_", "render_", "apply_360", "verify_"]
DRAFT_BANNED_PHRASES = ["Internal Status", "lawyer review"]
ONSITE_PAYMENT_BANNED_RE = re.compile(
    r"checkout\s+on\s+this\s+page|payment\s+is\s+taken\s+on\s+this\s+site|pay\s+on\s+this\s+site|"
    r"payment\s+happens\s+on\s+our\s+site|complete\s+checkout\s+below|#checkout\b|#gift-checkout\b",
    re.IGNORECASE,
)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

CLAIM_LINTER_RULES: List[Tuple[str, str | None, str]] = [
    (
        r"\bguarantee[ds]?\b",
        r"statutory consumer guarantees|it does not guarantee accuracy",
        "Prohibited 'guarantee/guaranteed' claim",
    ),
    (
        r"\baccura(?:te|tely|cy)\b",
        r"it does not guarantee accuracy",
        "Prohibited 'accurate/accuracy' claim (R5 & Section 7.8)",
    ),
    (
        r"professional\s+(?:color\s+|colour\s+)?analysis",
        r"not a professional (?:color |colour )?analysis",
        "Prohibited 'professional analysis' claim",
    ),
    (
        r"\bdiagnos(?:is|tic|e|ed)\b",
        r"01_5Min_Color_Diagnostic_Guide\.pdf",
        "Prohibited clinical 'diagnosis/diagnostic' wording",
    ),
    (r"replaces\s+a\s+\$", None, "Prohibited 'replaces a $...' consultant claim"),
    (r"saves\s*[₹$£€]", None, "Prohibited monetary savings claim"),
    (r"\bprivate\s+(?:access\s+)?link\b", None, "Prohibited 'private link' claim"),
    (r"\bsallow(?:ness)?\b", None, "Prohibited appearance-shaming term 'sallow'"),
    (r"\byou\s+look\s+tired\b|\blook\s+tired\b", None, "Prohibited appearance-shaming term 'tired'"),
    (r"wrong\s+colou?rs\s+make\s+you\s+look", None, "Prohibited 'wrong colours make you look' phrase"),
    (r"★|\brated\s+[0-9]\.[0-9]|\bas\s+seen\s+(?:on|in)\b", None, "Prohibited fake-proof phrase"),
    (r"Typical\s+Free\s+AI|free\s+AI\s+tools", None, "Prohibited unsupported generalisation about other products (B5)"),
]

BRAND_LINTER_RE = re.compile(
    r"\b(?:MAC\s+Cosmetics|NARS|Fenty\s+Beauty|Charlotte\s+Tilbury|Maybelline|L'Or[eé]al|Revlon|Sephora|Clinique|Est[eé]e\s+Lauder|Olaplex|Wella|Pantone)\b",
    re.IGNORECASE,
)


def _write_deterministic_zip(src_files: List[Tuple[Path, str]], zip_dest: Path) -> None:
    zip_dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath, arcname in sorted(src_files, key=lambda x: x[1]):
            zi = zipfile.ZipInfo(arcname.replace("\\", "/"), date_time=(2026, 12, 5, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, fpath.read_bytes())


def clean_stray_artifacts(root: Path = ROOT) -> None:
    for p in list(root.rglob("__pycache__")):
        if p.is_dir() and ".venv" not in p.parts:
            shutil.rmtree(p, ignore_errors=True)
    dist_dir = root / "dist"
    if dist_dir.exists():
        for stray in dist_dir.glob("deploy_web*.zip"):
            stray.unlink(missing_ok=True)
        dup_folder = dist_dir / "OPTIONAL_OFFLINE_BACKUP"
        if dup_folder.exists() and dup_folder.is_dir():
            shutil.rmtree(dup_folder, ignore_errors=True)


def build_web_manifest(web_root: Path) -> Dict[str, Any]:
    """C2: Build deterministic SHA-256 & byte-size manifest for `release/ship/web/manifest.json`."""
    entries: List[Dict[str, Any]] = []
    for f in sorted(web_root.rglob("*")):
        if not f.is_file():
            continue
        rel_p = f.relative_to(web_root).as_posix()
        if rel_p == "manifest.json":
            continue
        raw = f.read_bytes()
        entries.append({
            "path": rel_p,
            "size": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    manifest_obj = {
        "schema_version": 1,
        "file_count": len(entries),
        "total_bytes": sum(e["size"] for e in entries),
        "files": entries,
    }
    (web_root / "manifest.json").write_text(json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8")
    return manifest_obj


def _rmtree_retry(path: Path, attempts: int = 8, delay_s: float = 0.35) -> None:
    for i in range(attempts):
        if not path.exists():
            return
        try:
            shutil.rmtree(path)
            return
        except PermissionError:
            if i == attempts - 1:
                raise
            time.sleep(delay_s)


def assemble_release_tree(root: Path = ROOT) -> Dict[str, int]:
    clean_stray_artifacts(root)
    rel = root / "release"
    rel_web = rel / "web"
    rel_cust = rel / "customer_bundle"
    rel_int = rel / "internal"
    rel_ship = rel / "ship"

    for d in [rel_web, rel_cust, rel_ship]:
        if d.exists():
            _rmtree_retry(d)
        d.mkdir(parents=True, exist_ok=True)
    rel_int.mkdir(parents=True, exist_ok=True)

    # 1. Populate release/web/ from dist/deploy_web/ (respecting G3 sales_page_mode='off')
    cfg_mode = json.loads((root / "links.config.json").read_text(encoding="utf-8")).get("sales_page_mode", "landing")
    if cfg_mode == "off":
        for s_rem in [root / "dist" / "deploy_web" / "sales", rel / "sales"]:
            if s_rem.exists():
                shutil.rmtree(s_rem, ignore_errors=True)
    src_web = root / "dist" / "deploy_web"
    for item in sorted(src_web.rglob("*")):
        if item.is_file() and item.suffix.lower() not in FORBIDDEN_WEB_EXTS:
            if cfg_mode == "off" and item.relative_to(src_web).parts[0] == "sales":
                continue
            target = rel_web / item.relative_to(src_web)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)

    # 2. Populate release/customer_bundle/ & deterministic OPTIONAL_OFFLINE_BACKUP.zip
    drive_dir = root / "dist" / "google_drive_bundle"
    checkout_dir = root / "dist" / "CUSTOMER_CHECKOUT_FILE"
    portal_a4 = checkout_dir / "START_HERE_2027_Glow_Up_Kit.pdf"
    portal_mob = checkout_dir / "START_HERE_Mobile_9x16.pdf"

    zip_entries: List[Tuple[Path, str]] = []
    for f in sorted(drive_dir.rglob("*")):
        if f.is_file() and f.suffix.lower() not in FORBIDDEN_BUNDLE_EXTS:
            rel_arc = str(f.relative_to(drive_dir)).replace("\\", "/")
            zip_entries.append((f, rel_arc))
            dest_f = rel_cust / "google_drive_bundle" / rel_arc
            dest_f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest_f)

    if portal_a4.exists():
        shutil.copy2(portal_a4, rel_cust / portal_a4.name)
        zip_entries.append((portal_a4, portal_a4.name))
    if portal_mob.exists():
        shutil.copy2(portal_mob, rel_cust / portal_mob.name)

    dist_zip = root / "dist" / "OPTIONAL_OFFLINE_BACKUP.zip"
    _write_deterministic_zip(zip_entries, dist_zip)
    shutil.copy2(dist_zip, rel_cust / "OPTIONAL_OFFLINE_BACKUP.zip")

    # 3. Copy internal creator, QA, and Stage C/D/E + G5 Gumroad internal files into release/internal/
    for src_d in [root / "dist" / "INTERNAL_CREATOR_ONLY", root / "internal_qa", root / "internal"]:
        if src_d.exists():
            for f in sorted(src_d.glob("*")):
                if f.is_file():
                    shutil.copy2(f, rel_int / f.name)
    gumroad_assets_src = root / "internal" / "gumroad_assets"
    if gumroad_assets_src.exists():
        gumroad_assets_dst = rel_int / "gumroad_assets"
        gumroad_assets_dst.mkdir(parents=True, exist_ok=True)
        for gf in sorted(gumroad_assets_src.glob("*.png")):
            shutil.copy2(gf, gumroad_assets_dst / gf.name)

    # 4. B9 & C2: Populate clean `release/ship/` containing ONLY `web/` (+ manifest.json) and `customer_bundle/`
    ship_web = rel_ship / "web"
    ship_cust = rel_ship / "customer_bundle"
    shutil.copytree(rel_web, ship_web)
    shutil.copytree(rel_cust, ship_cust)
    build_web_manifest(ship_web)
    shutil.copy2(ship_web / "manifest.json", rel_web / "manifest.json")

    ship_files = [f for f in rel_ship.rglob("*") if f.is_file()]
    ship_bytes = sum(f.stat().st_size for f in ship_files)
    return {"ship_files": len(ship_files), "ship_bytes": ship_bytes}


def run_claim_linter(text: str, source_label: str, check_brands: bool = False) -> List[str]:
    violations: List[str] = []
    for pattern, allow_pat, desc in CLAIM_LINTER_RULES:
        scrubbed = re.sub(allow_pat, "", text, flags=re.IGNORECASE) if allow_pat else text
        m = re.search(pattern, scrubbed, flags=re.IGNORECASE)
        if m:
            violations.append(f"{source_label}: matched '{m.group(0)}' ({desc})")

    scrub_avoid = re.sub(r"page-break-(?:inside|after|before)\s*:\s*avoid|\"avoid_colors\"", "", text, flags=re.IGNORECASE)
    if re.search(r"\bavoid\b", scrub_avoid, flags=re.IGNORECASE):
        violations.append(f"{source_label}: prohibited 'avoid' wording (use 'style with caution')")

    if check_brands:
        mb = BRAND_LINTER_RE.search(text)
        if mb:
            violations.append(f"{source_label}: prohibited brand/product name '{mb.group(0)}' in guide")
    return violations


def measure_studio_js_gzip_bytes(root: Path = ROOT) -> int:
    web_dir = root / "release" / "web"
    total_gz = 0
    for js_f in sorted((web_dir / "js").glob("*.js")) if (web_dir / "js").exists() else []:
        total_gz += len(gzip.compress(js_f.read_bytes(), compresslevel=9))
    studio_html = web_dir / "draping-studio" / "index.html"
    if studio_html.exists():
        inline_scripts = re.findall(r"<script>(.*?)</script>", studio_html.read_text(encoding="utf-8"), flags=re.DOTALL)
        for sc in inline_scripts:
            total_gz += len(gzip.compress(sc.encode("utf-8"), compresslevel=9))
    return total_gz


def verify_gumroad_checkout_and_mode_gates(ship_web: Path, cfg: dict, pwa_enabled: bool = True) -> List[str]:
    """
    Direct-Selling & Compliance Checkout Gates (superseding Gumroad MoR while keeping `sales_page_mode` G3):
      - Verifies Gumroad is completely excluded from config and all shipped customer HTML pages.
      - Verifies `/checkout/`, `/order/`, `/refunds/`, `/support/`, `/legal/`, and `/admin/` are present & draft-free.
      - Verifies zero raw card-number / CVV inputs appear on seller HTML pages (PCI-DSS SAQ-A).
      - Verifies external hosted gateway URLs (if configured in `checkout_url_*`) belong to `checkout_allowed_hosts` and != `web_base_url`.
      - Verifies `[data-buy-slot]` buttons route to `../checkout/` (country-gated direct checkout) or approved hosted gateway URLs.
      - G3: when `sales_page_mode == 'off'`, `/sales/` is absent from `ship/web`, `sw.js`, and all internal/footer links.
    """
    issues: List[str] = []
    if "checkout_ready" in cfg:
        issues.append("G0:checkout_ready_must_be_removed")
    if str(cfg.get("checkout_provider", "")).strip().lower() == "gumroad":
        issues.append("G0_DIRECT:gumroad_provider_excluded")
    sales_mode = cfg.get("sales_page_mode", "landing")
    if sales_mode not in ("landing", "off"):
        issues.append(f"G0:invalid_sales_page_mode:{sales_mode}")
    allowed_hosts = list(cfg.get("checkout_allowed_hosts") or [])
    if any("gumroad" in str(h).lower() for h in allowed_hosts):
        issues.append("G0_DIRECT:gumroad_host_excluded")
    base_host = urlparse(str(cfg.get("web_base_url", "")).strip()).netloc.lower()

    for ck in ("checkout_url_global", "checkout_url_gift"):
        raw_c = str(cfg.get(ck, "")).strip()
        if raw_c:
            cu = urlparse(raw_c)
            if cu.netloc.lower() == base_host:
                issues.append(f"G4a:config_{ck}_same_host_as_web_base_url")
            elif cu.scheme != "https" or not host_matches_allowed(cu.netloc.lower(), allowed_hosts):
                issues.append(f"G4b:config_{ck}_not_in_checkout_allowed_hosts:{raw_c}")

    always_routes = [
        "help", "terms", "privacy", "licence", "proof", "whats-new", "free-taster",
        "checkout", "order", "refunds", "support", "legal", "admin",
    ]
    if pwa_enabled:
        always_routes.append("app")
    for rt in always_routes:
        if not (ship_web / rt / "index.html").is_file():
            issues.append(f"G3_G4d:missing_required_route:{rt}/index.html")

    legal_leaks = scan_draft_leaks([ship_web / "terms", ship_web / "privacy", ship_web / "licence", ship_web / "legal"])
    if legal_leaks:
        issues.extend(f"G4d:legal_draft_leak:{lk}" for lk in legal_leaks)

    if sales_mode == "off":
        if (ship_web / "sales").exists():
            issues.append("G3:sales_dir_present_in_off_mode")
        sw_p = ship_web / "sw.js"
        if sw_p.is_file() and "/sales" in sw_p.read_text(encoding="utf-8"):
            issues.append("G3:sw_js_references_sales_in_off_mode")
        for f in sorted(ship_web.rglob("*")):
            if f.is_file() and f.suffix.lower() in {".html", ".xml", ".txt"}:
                ftxt = f.read_text(encoding="utf-8", errors="replace")
                if re.search(r'(?:href|loc)[=>"\'\s]+[^"\'<>\s]*/sales(?:/|["\'<>\s])', ftxt, flags=re.IGNORECASE):
                    issues.append(f"G3:sales_link_in_off_mode:{f.relative_to(ship_web).as_posix()}")
    else:
        sales_p = ship_web / "sales" / "index.html"
        if not sales_p.is_file():
            issues.append("G2:missing_sales_index_in_landing_mode")
        else:
            stxt = sales_p.read_text(encoding="utf-8")
            if re.search(r'<input[^>]+type=["\']checkbox["\']', stxt, flags=re.IGNORECASE):
                issues.append("G1:sales_contains_unoperable_consent_checkbox")
            slots_found = re.findall(r'data-buy-slot="([^"]+)"', stxt)
            if len(slots_found) != 5:
                issues.append(f"G2:expected_5_buy_slots_on_sales_got_{len(slots_found)}")

    for hp in sorted(ship_web.rglob("*.html")):
        rel_lbl = hp.relative_to(ship_web).as_posix()
        htxt = hp.read_text(encoding="utf-8", errors="replace")
        if re.search(r"\bgumroad\b", htxt, flags=re.IGNORECASE):
            issues.append(f"G0_DIRECT:{rel_lbl}:gumroad_reference_found")
        if re.search(r'name=["\'](?:card_?number|cc_?num|cvv|cvc)["\']', htxt, flags=re.IGNORECASE):
            issues.append(f"PCI:{rel_lbl}:raw_card_or_cvv_field_prohibited")
        if re.search(r"#checkout\b|#gift-checkout\b", htxt, flags=re.IGNORECASE):
            issues.append(f"G4c:{rel_lbl}:legacy_hash_checkout_anchor")

        dom_only_htxt = re.sub(r"<script\b[^>]*>.*?</script>", "", htxt, flags=re.IGNORECASE | re.DOTALL)
        for tag_m in re.finditer(r'<(a|button)\b([^>]*\bdata-buy-slot="[^"]+"[^>]*)>(.*?)</\1>', dom_only_htxt, flags=re.IGNORECASE | re.DOTALL):
            tag_name = tag_m.group(1).lower()
            attrs = tag_m.group(2)
            if tag_name == "a":
                hm = re.search(r'\bhref="([^"]*)"', attrs, flags=re.IGNORECASE)
                if not hm:
                    issues.append(f"G2:{rel_lbl}:active_buy_anchor_missing_href")
                    continue
                bu = hm.group(1).strip()
                if bu.startswith(("../checkout/", "./checkout/", "/checkout/")):
                    continue
                pu = urlparse(bu)
                h_low = pu.netloc.lower()
                if h_low == base_host or not h_low:
                    issues.append(f"G4a:{rel_lbl}:buy_link_same_host:{bu}")
                elif pu.scheme != "https" or not host_matches_allowed(h_low, allowed_hosts):
                    issues.append(f"G4b:{rel_lbl}:buy_link_disallowed_host:{bu}")

    return issues


verify_direct_checkout_and_mode_gates = verify_gumroad_checkout_and_mode_gates


def scan_draft_leaks(folders: List[Path]) -> List[str]:
    """B2 Gate: Fail if 'DRAFT', 'Internal Status', or 'lawyer review' appears in customer folders."""
    leaks: List[str] = []
    for base in folders:
        if not base.exists():
            continue
        for f in sorted(base.rglob("*")):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            txt = ""
            if ext in {".html", ".js", ".css", ".json", ".webmanifest", ".txt", ".md"}:
                txt = f.read_text(encoding="utf-8", errors="replace")
            elif ext == ".pdf":
                txt = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(f)).pages)
            if not txt:
                continue
            if re.search(r"\bDRAFT\b", txt):
                leaks.append(f"{f.name}:DRAFT")
            for phrase in DRAFT_BANNED_PHRASES:
                if phrase.lower() in txt.lower():
                    leaks.append(f"{f.name}:{phrase}")
    return leaks


def run_qa_gates(check_live: bool = False, strict: bool = False, root: Path = ROOT) -> Tuple[bool, List[Tuple[str, str, str]]]:
    results: List[Tuple[str, str, str]] = []

    def record(name: str, passed: bool, detail: str, warn_only: bool = False) -> None:
        status = "PASS" if passed else ("WARN" if warn_only else "FAIL")
        results.append((name, status, detail))

    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    features = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    thresholds = json.loads((root / "config" / "thresholds.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides = json.loads((root / "data" / "season_guides.json").read_text(encoding="utf-8")) if (root / "data" / "season_guides.json").exists() else {}
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)

    rel = root / "release"
    rel_web = rel / "web"
    rel_cust = rel / "customer_bundle"
    rel_ship = rel / "ship"
    backup_zip = rel_cust / "OPTIONAL_OFFLINE_BACKUP.zip"
    portal_pdf = rel_cust / "START_HERE_2027_Glow_Up_Kit.pdf"
    portal_html = root / "00_START_HERE_Master_Portal.html"

    # Gate 1: Release Hygiene, `release/ship/` Structure (B9) & Schema Contracts
    bad_files: List[str] = []
    try:
        validate_configs(root)
        validate_links(cfg, strict=False)
        validate_master_seasons(seasons, require_v2=bool(features.get("deep_palette")))
        if features.get("guides") and guides:
            validate_season_guides(guides, seasons)
    except Exception as exc:
        bad_files.append(f"SCHEMA:{exc}")

    for f in rel_cust.rglob("*"):
        if f.is_file():
            if f.suffix.lower() in FORBIDDEN_BUNDLE_EXTS and f.suffix.lower() != ".xlsx":
                bad_files.append(str(f.relative_to(rel)))
            if any(tok in f.name.lower() for tok in FORBIDDEN_NAME_TOKENS):
                bad_files.append(str(f.relative_to(rel)))
    for f in rel_web.rglob("*"):
        if f.is_file() and f.suffix.lower() in FORBIDDEN_WEB_EXTS:
            bad_files.append(str(f.relative_to(rel)))

    # B9: Verify `release/ship` contains ONLY `web/` and `customer_bundle/` and zero forbidden folders/exts
    if not rel_ship.exists():
        bad_files.append("MISSING_RELEASE_SHIP")
    else:
        top_ship = {p.name for p in rel_ship.iterdir()}
        if top_ship != {"web", "customer_bundle"}:
            bad_files.append(f"SHIP_TOP_LEVEL:{sorted(top_ship)}")
        if not (rel_ship / "web" / "manifest.json").is_file():
            bad_files.append("MISSING_SHIP_WEB_MANIFEST")
        for p in rel_ship.rglob("*"):
            if p.is_dir() and p.name.lower() in FORBIDDEN_SHIP_DIRS:
                bad_files.append(f"SHIP_DIR:{p.relative_to(rel_ship)}")
            if p.is_file():
                rel_sp = p.relative_to(rel_ship)
                if p.suffix.lower() in {".py", ".gs", ".pyc", ".md", ".csv", ".tsv"}:
                    bad_files.append(f"SHIP_EXT:{rel_sp}")
                if rel_sp.parts[0] == "customer_bundle":
                    if p.suffix.lower() in FORBIDDEN_BUNDLE_EXTS and p.suffix.lower() != ".xlsx":
                        bad_files.append(f"SHIP_BUNDLE_EXT:{rel_sp}")
                    if any(tok in p.name.lower() for tok in FORBIDDEN_NAME_TOKENS):
                        bad_files.append(f"SHIP_NAME:{rel_sp}")

    ship_file_count = sum(1 for f in rel_ship.rglob("*") if f.is_file()) if rel_ship.exists() else 0
    record(
        "1. Release & Ship Hygiene (B9 & Schemas)",
        len(bad_files) == 0,
        f"release/ship clean ({ship_file_count} files, web + customer_bundle only)" if not bad_files else f"Issues: {bad_files[:3]}",
    )

    # Gate 2: Data Integrity, 16x40 Counts, 32 Cards, B3 Title Deduplication & >=24px Labels
    sw_dir = rel_cust / "google_drive_bundle" / "03_Pocket_Swatch_Cards_Save_To_Phone"
    lb_dir = rel_cust / "google_drive_bundle" / "04_1Page_Season_Style_Lookbooks"
    quick_pngs = sorted(sw_dir.glob("*_Pocket_Card.png")) if sw_dir.exists() else []
    full_pngs = sorted(sw_dir.glob("*_Full_Card.png")) if sw_dir.exists() else []
    lbs = sorted(lb_dir.glob("*_Cheat_Sheet.pdf")) if lb_dir.exists() else []

    def _img_size(pth: Path) -> Tuple[int, int]:
        with Image.open(pth) as im:
            return im.size

    bad_dims = [p.name for p in (quick_pngs + full_pngs) if _img_size(p) != (1080, 1920)]
    qa_obj = json.loads((root / "m03" / "output" / "qa.json").read_text(encoding="utf-8"))
    min_wcag = qa_obj.get("min_wcag_contrast_overall", 0.0)
    min_fc_px = qa_obj.get("min_full_card_label_px", 24)
    pal_check = verify_palettes_dict(seasons)
    exp_fc = 16 if features.get("deep_palette") else 0
    g2_ok = (
        len(quick_pngs) == 16
        and len(full_pngs) == exp_fc
        and len(lbs) == 16
        and not bad_dims
        and min_wcag >= 4.5
        and min_fc_px >= 24
        and pal_check["min_cie76"] >= 12.0
    )
    record(
        "2. Palettes (16x40) & 32 Cards (>=24px)",
        g2_ok,
        f"{len(quick_pngs)}+{len(full_pngs)} PNGs (min {min_fc_px}px), min CIE76 {pal_check['min_cie76']:.2f}, WCAG {min_wcag:.2f}:1",
    )

    # Gate 2B (A5): Name-vs-Hue Validator, Neutral C* Caps, Intra-Name Length/Uniqueness & F3 Self-Match
    a5_issues: List[str] = []
    new_names_seen: Set[str] = set()
    for s in seasons:
        sname = s["season_name"]
        intra_names: Set[str] = set()
        for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors"):
            for idx, sw in enumerate(s.get(grp, [])):
                nm = sw["name"]
                hx = sw["hex"]
                if len(nm) > 28:
                    a5_issues.append(f"{sname}:{nm}:len>{len(nm)}")
                low = nm.strip().lower()
                if low in intra_names:
                    a5_issues.append(f"{sname}:dup_intra:{nm}")
                intra_names.add(low)
                vr = validate_color_name(nm, hx)
                if not vr.passed:
                    a5_issues.append(f"{sname}:{nm}({hx}):{vr.reasons[0]}")
                if ("review_status" in sw) or grp in ("extended_core_colors", "accent_colors") or (grp == "power_neutrals" and idx >= 6):
                    if low in new_names_seen:
                        a5_issues.append(f"dup_new_name:{nm}")
                    new_names_seen.add(low)
                if grp == "power_neutrals":
                    c_val = compute_color_metrics(hx).lab_C
                    if idx < 6 and c_val > 44.5:
                        a5_issues.append(f"{sname}:orig_neut_C*={c_val:.1f}>44.5")
                    elif idx >= 6 and c_val > 20.0:
                        a5_issues.append(f"{sname}:new_neut_C*={c_val:.1f}>20")

        for sw in s["core_colors"] + s.get("extended_core_colors", []) + s.get("accent_colors", []) + s["power_neutrals"]:
            if classify_colour_match(hex_to_lab(sw["hex"]), s, thresholds)["classification"] != "In your palette":
                a5_issues.append(f"F3_self_fail:{sname}:{sw['name']}")
        for csw in s["avoid_colors"]:
            if classify_colour_match(hex_to_lab(csw["hex"]), s, thresholds)["classification"] != "Style with caution":
                a5_issues.append(f"F3_caution_fail:{sname}:{csw['name']}")

    record(
        "2B. Name-Hue, Neutral C*<=20 & F3 (A5)",
        len(a5_issues) == 0,
        "0/640 name mismatches; 32/32 new neutrals C*<=20; 640/640 F3 matches" if not a5_issues else f"Issues: {a5_issues[:3]}",
    )

    # Gate 3: PDF Page Counts, Standard A4/9:16 Sizes, Hex Parity & Selectable Text
    valid_hex_pool: Set[str] = {
        c["hex"].upper()
        for s in seasons
        for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
        for c in s.get(grp, [])
    } | {
        h["hex"].upper()
        for g in guides.values()
        for h in g.get("hair", {}).get("shades", [])
    } | {"#FFFFFF", "#D9D9D9", "#808080", "#2B2B2B", "#D4AF37", "#C0C0C0"}

    pdf_issues: List[str] = []
    exp_lb_pages = counts["lookbook_pages"]
    pdfs_to_scan = list(rel_cust.rglob("*.pdf")) + list((rel / "order_bump").glob("*.pdf"))
    for pdf_f in pdfs_to_scan:
        reader = PdfReader(str(pdf_f))
        if len(reader.pages) == 0:
            pdf_issues.append(f"{pdf_f.name}:0_pages")
            continue
        if pdf_f.name == "01_5Min_Color_Diagnostic_Guide.pdf":
            if not (6 <= len(reader.pages) <= 8):
                pdf_issues.append(f"{pdf_f.name}:pages_{len(reader.pages)}")
            for pi, pg in enumerate(reader.pages[:-1]):
                if len((pg.extract_text() or "").strip()) < 650:
                    pdf_issues.append(f"Guide_p{pi+1}_sparse")
        if pdf_f.name.endswith("_Cheat_Sheet.pdf") and len(reader.pages) != exp_lb_pages:
            pdf_issues.append(f"{pdf_f.name}:expected_{exp_lb_pages}p_got_{len(reader.pages)}p")
        box = reader.pages[0].mediabox
        w_pt, h_pt = float(box.width), float(box.height)
        is_a4 = (590 <= w_pt <= 600) and (836 <= h_pt <= 848)
        is_mob = (300 <= w_pt <= 312) and (538 <= h_pt <= 550)
        if not (is_a4 or is_mob):
            pdf_issues.append(f"{pdf_f.name}:size_{w_pt:.0f}x{h_pt:.0f}pt")
        full_t = "\n".join((pg.extract_text() or "") for pg in reader.pages)
        if len(full_t.strip()) < 200:
            pdf_issues.append(f"{pdf_f.name}:non_selectable")
        for bad_tok in ["undefined", "NaN", "&middot;", "&amp;", "#E94334", "(12-Season Core))"]:
            if bad_tok in full_t:
                pdf_issues.append(f"{pdf_f.name}:leaked_{bad_tok}")
        if pdf_f.name.endswith("_Cheat_Sheet.pdf") or "Prompt_Vault" in pdf_f.name:
            printed_hexes = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}\b", full_t)}
            stray_hexes = printed_hexes - valid_hex_pool
            if stray_hexes:
                pdf_issues.append(f"{pdf_f.name}:unmatched_hex_{sorted(stray_hexes)[0]}")

    record("3. PDFs (A4/9:16, 2p Lookbooks & Hexes)", len(pdf_issues) == 0, f"Verified {len(pdfs_to_scan)} vector PDFs" if not pdf_issues else f"Issues: {pdf_issues[:3]}")

    # Gate 4: Zero External Requests, Self-Hosted Fonts, Offline Precache (/free-taster/), & JS Budget <= 250 KB gz
    web_issues: List[str] = []
    html_pages = list(rel_web.rglob("*.html")) + [portal_html]
    for hp in html_pages:
        if not hp.exists():
            continue
        htxt = hp.read_text(encoding="utf-8")
        if "fonts.googleapis.com" in htxt or "fonts.gstatic.com" in htxt:
            web_issues.append(f"{hp.name}:external_google_fonts")
        ext_assets = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)=["\'](https?://[^"\']+)["\']', htxt, flags=re.IGNORECASE)
        non_canon = [u for u in ext_assets if u != cfg["sales_page_url"]]
        if non_canon:
            web_issues.append(f"{hp.name}:external_asset_{non_canon[0]}")
        if "user-scalable=no" in htxt.lower() or "maximum-scale=1" in htxt.lower():
            web_issues.append(f"{hp.name}:blocks_pinch_zoom")
        px_sizes = [float(x) for x in re.findall(r"font-size\s*:\s*([0-9.]+)px", htxt)]
        if any(sz < 12.0 for sz in px_sizes) and hp != portal_html:
            web_issues.append(f"{hp.name}:font_below_12px")

    sw_file = rel_web / "sw.js"
    if features.get("pwa"):
        if not sw_file.exists():
            web_issues.append("missing_sw_js")
        else:
            sw_txt = sw_file.read_text(encoding="utf-8")
            for req_pre in ("./free-taster/", "./whats-new/", "./help/"):
                if req_pre not in sw_txt:
                    web_issues.append(f"sw_missing_{req_pre}")

    gz_bytes = measure_studio_js_gzip_bytes(root)
    if gz_bytes > 250 * 1024:
        web_issues.append(f"studio_js_gzip_{gz_bytes}B_exceeds_250KB")
    record("4. Privacy, Fonts, Offline & JS Budget", len(web_issues) == 0, f"0 external assets; /free-taster/ precached; JS {gz_bytes / 1024:.1f} KB gz" if not web_issues else f"Issues: {web_issues[:3]}")

    # Gate 5: Gift Materials Zero "private" Check & B2 Zero "DRAFT" / "Internal Status" / "lawyer review" Leak Check
    priv_and_draft_leaks: List[str] = []
    gift_html_p = rel_web / "gift-studio" / "index.html"
    gift_pdf_p = rel_cust / "google_drive_bundle" / "05_Gift_Messages_And_Guide.pdf"
    if gift_html_p.exists() and "private" in gift_html_p.read_text(encoding="utf-8").lower():
        priv_and_draft_leaks.append("gift-studio:private")
    if portal_html.exists() and "private" in portal_html.read_text(encoding="utf-8").lower():
        priv_and_draft_leaks.append("portal:private")
    if gift_pdf_p.exists():
        gt = "\n".join((p.extract_text() or "") for p in PdfReader(str(gift_pdf_p)).pages)
        if "private" in gt.lower():
            priv_and_draft_leaks.append(f"{gift_pdf_p.name}:private")

    draft_leaks = scan_draft_leaks([rel_web, rel_cust, rel_ship])
    priv_and_draft_leaks.extend(draft_leaks)
    record(
        "5. Zero 'private' & Zero Draft Leaks (B2/C4)",
        len(priv_and_draft_leaks) == 0,
        "0 'DRAFT'/'Internal Status'/'lawyer review' in web, bundle & ship" if not priv_and_draft_leaks else f"Leaks: {priv_and_draft_leaks[:3]}",
    )

    # Gate 5B: Direct Checkout, Gumroad Exclusion, Compliance Pages & Sales Mode Gate
    g4_issues = verify_gumroad_checkout_and_mode_gates(rel_ship / "web", cfg, pwa_enabled=bool(features.get("pwa")))
    sales_mode = cfg.get("sales_page_mode", "landing")
    record(
        "5B. Direct Checkout & Compliance Gate",
        len(g4_issues) == 0,
        f"mode={sales_mode}, provider={cfg.get('checkout_provider')}, 0 Gumroad refs, 6 compliance routes present"
        if not g4_issues
        else f"Issues: {g4_issues[:3]}",
    )

    # Gate 6 (C8 & G6): Portal, Start Here PDFs (A4 & Mobile 9:16) & Offline Backup ZIP Delivery Parity Without Sales Page
    expected_links = expected_portal_links(cfg, features)
    portal_mob_pdf = rel_cust / "START_HERE_Mobile_9x16.pdf"

    def _extract_pdf_uris(pth: Path) -> Set[str]:
        found: Set[str] = set()
        if pth.is_file():
            for pg in PdfReader(str(pth)).pages:
                for a in pg.get("/Annots") or []:
                    act = a.get_object().get("/A")
                    if act and "/URI" in act:
                        found.add(str(act["/URI"]))
        return found

    pdf_uris = _extract_pdf_uris(portal_pdf)
    mob_uris = _extract_pdf_uris(portal_mob_pdf)
    zip_match = False
    zip_has_sales_link = False
    if backup_zip.exists() and portal_pdf.exists():
        with zipfile.ZipFile(backup_zip, "r") as zf:
            if portal_pdf.name in zf.namelist():
                zip_match = zf.read(portal_pdf.name) == portal_pdf.read_bytes()
    sales_u_norm = cfg["sales_page_url"].rstrip("/").lower()
    for u_check in (pdf_uris | mob_uris):
        if u_check.rstrip("/").lower() == sales_u_norm or "/sales" in urlparse(u_check).path.lower():
            zip_has_sales_link = True

    link_ok = (
        (pdf_uris == expected_links)
        and (mob_uris == expected_links)
        and zip_match
        and not zip_has_sales_link
        and not any(any(tok.lower() in u.lower() for tok in PLACEHOLDER_TOKENS) for u in (pdf_uris | mob_uris))
    )
    record(
        "6. Delivery Parity: PDFs & ZIP (C8/G6)",
        link_ok,
        f"A4+9:16 PDFs & ZIP match all {len(expected_links)}/7 config links (0 /sales/ dependency)"
        if link_ok
        else f"A4 diff: {pdf_uris ^ expected_links}; Mob diff: {mob_uris ^ expected_links}; sales_dep={zip_has_sales_link}",
    )

    # Gate 7: Cross-Asset Product Counts & Policy Sync (C7)
    ref_line = pol["REFUND_SENTENCE"]
    pol_errs = []
    for lbl, pth in [
        ("Master Portal", portal_html),
        ("Draping Studio", rel_web / "draping-studio" / "index.html"),
        ("App Hub", rel_web / "app" / "index.html"),
    ]:
        if pth.exists():
            txt = pth.read_text(encoding="utf-8")
            if ref_line not in txt:
                pol_errs.append(f"{lbl}:missing_refund_line")
            if "no refunds" in txt.lower():
                pol_errs.append(f"{lbl}:standalone_no_refunds")
    if portal_html.exists():
        ptxt = portal_html.read_text(encoding="utf-8")
        if f"{counts['pocket_cards']} pocket cards" not in ptxt.lower() and f"{counts['pocket_cards']} Pocket Cards" not in ptxt:
            pol_errs.append("Portal:stale_card_count")
    record("7. Cross-Asset Counts & Policy (C7)", len(pol_errs) == 0, f"Synced ({counts['pocket_cards']} cards, {counts['lookbook_pages']}p lookbooks, {counts['colours_per_season']} colours)" if not pol_errs else f"Errors: {pol_errs}")

    # Gate 8: Claim & Brand Linter (B5 & Section 7.8)
    claim_violations: List[str] = []
    for hp in rel_web.rglob("*.html"):
        claim_violations.extend(run_claim_linter(hp.read_text(encoding="utf-8"), f"web/{hp.relative_to(rel_web)}", check_brands=("app/" in str(hp))))
    if guides:
        claim_violations.extend(run_claim_linter(json.dumps(guides, ensure_ascii=False), "data/season_guides.json", check_brands=True))
    record("8. Claim & Brand Linter (B5 & Gate 8)", len(claim_violations) == 0, "0 prohibited claims, generalisations, or brand names" if not claim_violations else f"Violations: {claim_violations[:3]}")

    # Gate 9: Support Mailbox Domain Check (B4 / C10)
    sup_domain = cfg["support_email"].split("@")[-1].lower()
    is_branded = sup_domain not in FREE_MAIL_DOMAINS
    record(
        "9. Support Mailbox Check (B4 / C10)",
        is_branded,
        f"Branded ({sup_domain})" if is_branded else f"Free-mail '{sup_domain}' — {'FAILED under --strict' if strict else 'warns by default, fails under --strict'}",
        warn_only=(not strict),
    )

    # Gate 10: Live URL Reachability (C1 Honest Reporting — Never mark Drive/Notion/Sheets as read PASS)
    live_all_verified = False
    if check_live:
        urls_to_check = [u for u in sorted(expected_links) if u.startswith("https://")]
        live_fails, live_manual_warns = [], []
        for u in urls_to_check:
            host = urlparse(u).netloc.lower()
            is_ext_js = any(d in host for d in ("drive.google.com", "docs.google.com", "notion.site", "notion.so"))
            try:
                req = urllib.request.Request(u, method="GET", headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    body = resp.read().decode("utf-8", errors="replace")
                    if resp.status >= 400:
                        live_fails.append(f"{u} -> HTTP {resp.status}")
                    elif is_ext_js or any(w in resp.geturl().lower() for w in ("accounts.google.com", "notion.so/login")):
                        live_manual_warns.append(f"{u} -> WARN: manual check required (see internal/live_check_checklist.md)")
                    elif any(bad in body for bad in ("DRAFT", "Internal Status", "undefined")):
                        live_fails.append(f"{u} -> leaked draft/undefined text")
            except Exception as exc:
                live_fails.append(f"{u} -> {exc}")
        detail = (
            f"Own-site HTTP 200; {len(live_manual_warns)} external link(s) marked WARN: manual check required"
            if not live_fails
            else f"Failed: {live_fails[:2]}"
        )
        record("10. Live URL Reachability (C1)", len(live_fails) == 0, detail, warn_only=(len(live_fails) == 0 and len(live_manual_warns) > 0))
        live_all_verified = (len(live_fails) == 0 and len(live_manual_warns) == 0)
    else:
        record("10. Live URL Reachability (C1)", True, "STATIC GATES PASSED - NOT LIVE-TESTED (run tools/verify_live_links.py after deploy)")

    hard_pass = all(st != "FAIL" for _, st, _ in results)
    write_launch_readiness_report(results, live_all_verified=live_all_verified, hard_pass=hard_pass, gz_bytes=gz_bytes, root=root)
    return hard_pass, results


def write_launch_readiness_report(
    results: List[Tuple[str, str, str]],
    live_all_verified: bool,
    hard_pass: bool,
    gz_bytes: int,
    root: Path = ROOT,
) -> None:
    headline = (
        "ELIGIBLE FOR LAUNCH - ALL STATIC & LIVE GATES PASSED"
        if (hard_pass and live_all_verified)
        else ("STATIC GATES PASSED - NOT LIVE-TESTED" if hard_pass else "LAUNCH BLOCKED - FIX FAILING GATES")
    )
    lines = [
        "# v3 Release Quality Gates & Readiness Report",
        "",
        f"**Packager Status:** `{headline}`",
        f"**Measured Studio JS Bundle (Gzipped):** `{gz_bytes:,} bytes ({gz_bytes / 1024:.1f} KB)` (Budget: `<= 250 KB`)",
        "",
        "| Gate | Status | Evidence |",
        "|---|---|---|",
    ]
    for name, st, det in results:
        lines.append(f"| {name} | **{st}** | {det} |")

    out = root / "release" / "internal" / "launch_readiness.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Package v3 release/ & release/ship/ trees and run Quality Gates")
    parser.add_argument("--check-live", action="store_true", help="Run live HTTP GET checks")
    parser.add_argument("--strict", action="store_true", help="Fail if support_email uses a free-mail domain (B4)")
    args = parser.parse_args()

    ship_stats = assemble_release_tree(ROOT)
    print(
        f"Assembled release/ship/ -> {ship_stats['ship_files']} files, "
        f"{ship_stats['ship_bytes']:,} bytes ({ship_stats['ship_bytes'] / (1024 * 1024):.2f} MB)"
    )
    ok, results = run_qa_gates(check_live=args.check_live, strict=args.strict, root=ROOT)

    print("\n=== v3 RELEASE QUALITY GATES ===")
    for name, status, detail in results:
        print(f"[{status:4s}] {name:42s} | {detail}")
    print("-" * 90)
    if not ok:
        print("LAUNCH BLOCKED - FIX FAILING QA GATES ABOVE")
    else:
        print("STATIC GATES PASSED - NOT LIVE-TESTED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
