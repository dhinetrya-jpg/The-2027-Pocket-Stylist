#!/usr/bin/env python3
"""
Stage C (C1): Honest Post-Deploy Live Link Verifier (`tools/verify_live_links.py`).
Run by a human AFTER deploying `release/ship/web/` to production:
  - GETs every URL in `links.config.json`, every `expected_markers` route on `web_base_url`,
    and every `https://` link found across the built HTML pages.
  - Uses a desktop browser User-Agent, follows redirects, 15 s timeout.
  - Records HTTP status, final URL, content-type, byte size, and HTML `<title>`.
  - Own-site pages must return 200, contain their expected `<h1>` text from `expected_markers`,
    and contain NONE of "DRAFT", "Internal Status", or "undefined".
  - Google Drive, Notion, and Google Sheets links are script-rendered or sign-in redirected:
    ALWAYS marks them `WARN: manual check required` and prints the exact manual verification step
    from `internal/live_check_checklist.md`. NEVER prints PASS for a link whose content cannot be verified!
  - Writes `release/internal/live_link_report.md` and exits non-zero on any FAIL.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Set, Tuple
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parent.parent

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"

MANUAL_STEPS_BY_HOST = {
    "drive.google.com": (
        "Manual Step L1 (internal/live_check_checklist.md): Open the Google Drive link in a private/incognito "
        "browser window (signed out of Google). Confirm 'Anyone with the link can view' opens directly without "
        "a Request Access screen and all 7 expected items/folders are listed."
    ),
    "notion.site": (
        "Manual Step L2 (internal/live_check_checklist.md): Open the Notion Prompt Vault URL in a private/incognito "
        "window. Confirm the page renders publicly, the 'Duplicate' button is visible in the top-right header, "
        "and all 12 stylist prompts + 16 season blocks are readable."
    ),
    "notion.so": (
        "Manual Step L2 (internal/live_check_checklist.md): Open the Notion Prompt Vault URL in a private/incognito "
        "window. Confirm the page renders publicly, 'Duplicate' is enabled, and all 12 prompts are present."
    ),
    "docs.google.com": (
        "Manual Step L3 (internal/live_check_checklist.md): Open the Google Sheets `/copy` URL in a private window "
        "and in a signed-in secondary Google account. Confirm it shows the 'Copy document — Would you like to make "
        "a copy?' prompt and creates a 6-tab workbook (including PALETTE REFERENCE)."
    ),
}


def _strip_tags(raw_html: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw_html)
    txt = html_lib.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def _extract_title_and_h1(body_html: str) -> Tuple[str, str]:
    m_t = re.search(r"<title[^>]*>(.*?)</title>", body_html, flags=re.IGNORECASE | re.DOTALL)
    m_h = re.search(r"<h1[^>]*>(.*?)</h1>", body_html, flags=re.IGNORECASE | re.DOTALL)
    return (_strip_tags(m_t.group(1)) if m_t else ""), (_strip_tags(m_h.group(1)) if m_h else "")


def collect_target_urls(cfg: dict, web_dir: Path) -> List[Tuple[str, str]]:
    """Return ordered list of (url, expected_h1_or_empty)."""
    base = cfg["web_base_url"].rstrip("/")
    markers: Dict[str, str] = cfg.get("expected_markers", {})
    seen: Set[str] = set()
    targets: List[Tuple[str, str]] = []

    def _add(u: str, h1_exp: str = "") -> None:
        u_clean = u.strip()
        if not u_clean.startswith("https://"):
            return
        if u_clean not in seen:
            seen.add(u_clean)
            targets.append((u_clean, h1_exp))

    sales_mode = cfg.get("sales_page_mode", "landing")

    # 1. Own-site expected_markers routes (omit /sales/ when sales_page_mode == 'off' per G3)
    for route, exp_h1 in markers.items():
        if sales_mode == "off" and route.strip("/") == "sales":
            continue
        full_u = base + (route if route.startswith("/") else "/" + route)
        _add(full_u, exp_h1)

    # 2. Config URLs (omit sales_page_url when sales_page_mode == 'off'; include Gumroad checkout URLs when configured)
    url_keys = [
        "web_base_url",
        "app_url",
        "help_url",
        "free_taster_url",
        "google_drive_bundle_url",
        "notion_prompt_vault_url",
        "google_sheet_copy_url",
    ]
    if sales_mode == "landing":
        url_keys.append("sales_page_url")
    for k in url_keys:
        val = str(cfg.get(k, "")).strip()
        if val:
            path_part = urlparse(val).path or "/"
            _add(val, markers.get(path_part, ""))

    from build_final_portal import is_valid_checkout_url
    for ck in ("checkout_url_global", "checkout_url_gift"):
        c_val = str(cfg.get(ck, "")).strip()
        if is_valid_checkout_url(c_val, cfg):
            _add(c_val, "")

    # 3. Any additional https:// hrefs inside built HTML pages
    if web_dir.exists():
        for hp in sorted(web_dir.rglob("*.html")):
            rel_dir = hp.parent.relative_to(web_dir).as_posix()
            page_base = f"{base}/" if rel_dir == "." else f"{base}/{rel_dir.strip('/')}/"
            html_txt = hp.read_text(encoding="utf-8", errors="replace")
            for href in re.findall(r'href=["\']([^"\']+)["\']', html_txt, flags=re.IGNORECASE):
                if href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
                    continue
                if href.startswith("https://"):
                    p_part = urlparse(href).path or "/"
                    _add(href, markers.get(p_part, ""))
                elif not href.startswith("http://"):
                    resolved = urljoin(page_base, href)
                    if resolved.startswith(base):
                        p_part = urlparse(resolved).path or "/"
                        if p_part.endswith(".html") or p_part.endswith("/"):
                            _add(resolved, markers.get(p_part, ""))

    return targets


def check_single_url(url: str, expected_h1: str, own_host: str, timeout_s: int = 15) -> Dict[str, str]:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    manual_hint = next((msg for dom, msg in MANUAL_STEPS_BY_HOST.items() if dom in host), "")

    req = urllib.request.Request(url, method="GET", headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw_bytes = resp.read()
            status = resp.status
            final_url = resp.geturl()
            ctype = resp.headers.get("Content-Type", "")
            size_b = len(raw_bytes)
            text = raw_bytes.decode("utf-8", errors="replace") if ("html" in ctype.lower() or "text" in ctype.lower()) else ""
    except urllib.error.HTTPError as he:
        return {
            "url": url,
            "verdict": "FAIL",
            "status": str(he.code),
            "final_url": he.geturl() or url,
            "content_type": he.headers.get("Content-Type", "") if he.headers else "",
            "size": "0",
            "title": "",
            "note": f"HTTP error {he.code}: {he.reason}",
        }
    except Exception as exc:
        return {
            "url": url,
            "verdict": "FAIL",
            "status": "ERR",
            "final_url": url,
            "content_type": "",
            "size": "0",
            "title": "",
            "note": f"Request failed: {exc}",
        }

    title, h1_txt = _extract_title_and_h1(text) if text else ("", "")

    # Never mark Drive, Notion, or Google Sheets as PASS — they are JS-rendered or redirect to sign-in!
    final_host = urlparse(final_url).netloc.lower()
    if manual_hint or any(s in final_host for s in ("accounts.google.com", "notion.so")):
        step_msg = manual_hint or "WARN: redirected to login/script shell — verify manually in incognito browser."
        return {
            "url": url,
            "verdict": "WARN: manual check required",
            "status": str(status),
            "final_url": final_url,
            "content_type": ctype,
            "size": str(size_b),
            "title": title or "(JS-rendered shell)",
            "note": step_msg,
        }

    if host == own_host:
        problems: List[str] = []
        if status != 200:
            problems.append(f"Expected HTTP 200, got {status}")
        if expected_h1 and expected_h1.lower() not in h1_txt.lower():
            problems.append(f"Expected <h1> containing {expected_h1!r}, got {h1_txt!r}")
        for forbidden in ("DRAFT", "Internal Status", "undefined"):
            # Note: ignore 'typeof ... === undefined' inside inline <script> by checking stripped visible HTML outside script tags
            visible_html = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.IGNORECASE | re.DOTALL)
            if forbidden in visible_html:
                problems.append(f"Visible page contains forbidden string {forbidden!r}")
        if problems:
            return {
                "url": url,
                "verdict": "FAIL",
                "status": str(status),
                "final_url": final_url,
                "content_type": ctype,
                "size": str(size_b),
                "title": title,
                "note": "; ".join(problems),
            }
        return {
            "url": url,
            "verdict": "PASS",
            "status": str(status),
            "final_url": final_url,
            "content_type": ctype,
            "size": str(size_b),
            "title": title,
            "note": f"HTTP 200; verified <h1>={h1_txt!r}; 0 draft/undefined strings",
        }

    # Other external URLs (e.g. live checkout provider)
    if status != 200 or size_b == 0:
        return {
            "url": url,
            "verdict": "FAIL",
            "status": str(status),
            "final_url": final_url,
            "content_type": ctype,
            "size": str(size_b),
            "title": title,
            "note": f"Unexpected status {status} or empty body",
        }
    return {
        "url": url,
        "verdict": "WARN: manual check required",
        "status": str(status),
        "final_url": final_url,
        "content_type": ctype,
        "size": str(size_b),
        "title": title,
        "note": "External checkout/platform page returned 200 — complete regional test purchase in internal/live_check_checklist.md.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify live deployed URLs honestly and write live_link_report.md (C1).")
    parser.add_argument("--config", default=str(ROOT / "links.config.json"), help="Path to links.config.json")
    parser.add_argument("--web-dir", default=str(ROOT / "release" / "ship" / "web"), help="Built web directory")
    parser.add_argument("--output", default=str(ROOT / "release" / "internal" / "live_link_report.md"), help="Output report")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    own_host = urlparse(cfg["web_base_url"].strip()).netloc.lower()
    targets = collect_target_urls(cfg, Path(args.web_dir))

    rows: List[Dict[str, str]] = []
    fails = 0
    warns = 0
    for url, exp_h1 in targets:
        res = check_single_url(url, exp_h1, own_host=own_host, timeout_s=15)
        rows.append(res)
        print(f"[{res['verdict']}] {url} (HTTP {res['status']}, {res['size']} B) -> {res['note']}")
        if res["verdict"] == "FAIL":
            fails += 1
        elif res["verdict"].startswith("WARN"):
            warns += 1

    md = [
        "# Live Link Verification Report (`release/internal/live_link_report.md`)",
        "",
        f"- **Checked URLs:** `{len(rows)}`",
        f"- **Checkout Ready (`links.config.json`):** `{bool(cfg.get('checkout_ready', False))}`",
        f"- **Failures:** `{fails}` | **Manual-Check Warnings (Drive/Notion/Sheet/External):** `{warns}`",
        "",
        "| Verdict | URL | HTTP | Final URL | Content-Type | Bytes | `<title>` | Verification Detail / Manual Step |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        md.append(
            f"| **{r['verdict']}** | `{r['url']}` | `{r['status']}` | `{r['final_url']}` | "
            f"`{r['content_type']}` | `{r['size']}` | {r['title'].replace('|', '/')} | {r['note'].replace('|', '/')} |"
        )

    out_p = Path(args.output)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nWrote live link report -> {out_p}")
    sys.exit(1 if fails > 0 else 0)


if __name__ == "__main__":
    main()
