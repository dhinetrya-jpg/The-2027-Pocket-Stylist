#!/usr/bin/env python3
"""
C7, C8, C10: Build Master Portal HTML & Start Here PDFs (A4 + Mobile 9:16 variant).
- Exact links per C8: six v1 links + `/app/` link when `features.pwa` is enabled (= 7 links; 6 links when `pwa=false`).
- Dynamic product counts from `get_product_counts()` (32 pocket cards, 2-page lookbooks, 40 colours).
- Instagram & TikTok "Open in browser" callout.
- Strict schema validation (`validate_links` warns on free-mail domains, fails under `--strict`).
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from apply_360_hardening import render_html_to_pdf  # noqa: E402
from build_documents import _font_face_css, add_pdf_metadata_and_bookmarks  # noqa: E402
from build_web_studios import get_product_counts, load_policy_tokens  # noqa: E402

REQUIRED_STRING_KEYS = [
    "brand_name",
    "edition_label",
    "product_name",
    "web_base_url",
    "app_url",
    "help_url",
    "free_taster_url",
    "sales_page_url",
    "checkout_provider",
    "google_drive_bundle_url",
    "notion_prompt_vault_url",
    "google_sheet_copy_url",
    "support_email",
    "utm_default",
    "support_sla_text",
]

URL_KEYS = [
    "web_base_url",
    "app_url",
    "help_url",
    "free_taster_url",
    "sales_page_url",
    "google_drive_bundle_url",
    "notion_prompt_vault_url",
    "google_sheet_copy_url",
]
CHECKOUT_URL_KEYS = ["checkout_url_global", "checkout_url_gift"]

PLACEHOLDER_TOKENS = ["REPLACE", "INSERT_", "TODO", "example.com", "yourdomain.com", "localhost", "127.0.0.1", "file://"]
FREE_MAIL_DOMAINS = {
    "gmail.com",
    "googlemail.com",
    "outlook.com",
    "hotmail.com",
    "yahoo.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "aol.com",
}


def host_matches_allowed(host: str, allowed_hosts: list[str]) -> bool:
    """Match an exact hostname or `*.domain` proper subdomain against checkout_allowed_hosts (G0/G2/G4)."""
    h = (host or "").strip().lower()
    if not h or ":" in h:
        return False
    for raw_pat in allowed_hosts or []:
        pat = str(raw_pat or "").strip().lower()
        if not pat:
            continue
        if pat.startswith("*."):
            suffix = pat[2:]
            if suffix and h.endswith("." + suffix) and len(h) > len(suffix) + 1:
                return True
        elif h == pat:
            return True
    return False


def is_valid_checkout_url(raw_url: str, cfg: dict) -> bool:
    """
    G2/G4: Return True iff raw_url is a non-empty https:// URL with no fragment/placeholder,
    its host != web_base_url host, and its host is in cfg['checkout_allowed_hosts'].
    """
    val = str(raw_url or "").strip()
    if not val or any(ch.isspace() for ch in val):
        return False
    if any(tok.lower() in val.lower() for tok in PLACEHOLDER_TOKENS):
        return False
    pu = urlparse(val)
    if pu.scheme != "https" or not pu.netloc or "." not in pu.netloc or pu.fragment or pu.username or pu.password:
        return False
    base_host = urlparse(str(cfg.get("web_base_url", "")).strip()).netloc.lower()
    host = pu.netloc.lower()
    if host == base_host:
        return False
    return host_matches_allowed(host, list(cfg.get("checkout_allowed_hosts") or []))


def validate_links(cfg: dict, allow_placeholder: bool = False, strict: bool = False) -> list[str]:
    warnings: list[str] = []
    if "checkout_ready" in cfg:
        raise ValueError("'checkout_ready' must not be present in links.config.json (removed per Amendment 1 G0)")

    for k in REQUIRED_STRING_KEYS:
        if k not in cfg or not isinstance(cfg[k], str) or not cfg[k].strip():
            raise ValueError(f"Missing or empty required string key '{k}' in links.config.json")

    prov = cfg["checkout_provider"].strip().lower()
    if prov == "gumroad":
        raise ValueError("Gumroad is excluded; checkout_provider must be 'direct_gateway' (or an approved direct gateway ID)")
    if prov not in ("direct_gateway", "razorpay_direct", "stripe_direct", "cashfree_pacb", "payu_india"):
        raise ValueError(f"Unsupported direct checkout_provider: {cfg['checkout_provider']!r}")

    mode = cfg.get("sales_page_mode", "landing")
    if mode not in ("landing", "off"):
        raise ValueError(f"sales_page_mode must be 'landing' or 'off' (G0), got {mode!r}")

    allowed_hosts = cfg.get("checkout_allowed_hosts")
    if not isinstance(allowed_hosts, list) or not allowed_hosts or not all(isinstance(x, str) and x.strip() for x in allowed_hosts):
        raise ValueError("Missing or invalid non-empty list 'checkout_allowed_hosts' in links.config.json")
    if any("gumroad" in str(h).lower() for h in allowed_hosts):
        raise ValueError("Gumroad hosts are excluded from checkout_allowed_hosts under the direct-selling architecture")

    if "refund_days" not in cfg or not isinstance(cfg["refund_days"], int) or cfg["refund_days"] < 1:
        raise ValueError("Missing or invalid integer 'refund_days' in links.config.json")

    prices = cfg.get("prices")
    if not isinstance(prices, dict):
        raise ValueError("Missing 'prices' object in links.config.json")
    for pk in ["USD", "EUR_display", "GBP_display", "CHF_display", "CAD_display", "AUD_display"]:
        if pk not in prices or prices[pk] in ("", None):
            raise ValueError(f"Missing price field 'prices.{pk}' in links.config.json")

    if not allow_placeholder:
        for k in REQUIRED_STRING_KEYS:
            val = cfg[k].strip()
            for tok in PLACEHOLDER_TOKENS:
                if tok.lower() in val.lower():
                    raise ValueError(f"links.config.json['{k}'] contains placeholder/invalid value '{val}' (matched '{tok}')")

        for uk in URL_KEYS:
            u = urlparse(cfg[uk].strip())
            if u.scheme != "https" or not u.netloc or "." not in u.netloc:
                raise ValueError(f"links.config.json['{uk}'] must be a valid https:// URL, got '{cfg[uk]}'")

        base_host = urlparse(cfg["web_base_url"].strip()).netloc.lower()
        if host_matches_allowed(base_host, allowed_hosts):
            raise ValueError(f"web_base_url host '{base_host}' must never appear in checkout_allowed_hosts (G4a)")

        for ck in CHECKOUT_URL_KEYS:
            if ck not in cfg or not isinstance(cfg[ck], str):
                raise ValueError(f"Missing string key '{ck}' in links.config.json (G0)")
            raw_c = cfg[ck].strip()
            if raw_c:
                cu = urlparse(raw_c)
                if "gumroad" in cu.netloc.lower():
                    raise ValueError(
                        f"links.config.json['{ck}'] ('{raw_c}') uses excluded Gumroad host '{cu.netloc}'; configure an approved direct payment gateway."
                    )
                if cu.netloc.lower() == base_host:
                    raise ValueError(
                        f"links.config.json['{ck}'] ('{raw_c}') has the same host ('{cu.netloc}') as web_base_url (G4a)"
                    )
                if cu.fragment in ("checkout", "gift-checkout") or cu.fragment:
                    raise ValueError(f"links.config.json['{ck}'] ('{raw_c}') must not contain a '#{cu.fragment}' anchor (G1/G4)")

    email = cfg["support_email"].strip()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError(f"Malformed support_email '{email}' in links.config.json")
    domain = email.split("@")[-1].lower()
    if domain in FREE_MAIL_DOMAINS:
        msg = f"WARNING: support_email '{email}' uses free-mail domain '{domain}' — use a branded mailbox before scaling."
        warnings.append(msg)
        print(msg, file=sys.stderr)
        if strict:
            raise ValueError(msg)

    return warnings


def expected_portal_links(cfg: dict, features: dict) -> set[str]:
    web_base = cfg["web_base_url"].rstrip("/")
    links = {
        f"{web_base}/draping-studio/",
        cfg["google_drive_bundle_url"].strip(),
        cfg["notion_prompt_vault_url"].strip(),
        cfg["google_sheet_copy_url"].strip(),
        f"{web_base}/gift-studio/",
        f"mailto:{cfg['support_email'].strip()}",
    }
    if features.get("pwa", True):
        links.add(cfg["app_url"].strip())
    return links


def _build_portal_html(cfg: dict, pol: dict, features: dict, counts: dict, page_size_css: str, compact: bool = False) -> str:
    web_base = cfg["web_base_url"].rstrip("/")
    app_url = html_lib.escape(cfg["app_url"].strip())
    draping_url = html_lib.escape(f"{web_base}/draping-studio/")
    gift_url = html_lib.escape(f"{web_base}/gift-studio/")
    drive_url = html_lib.escape(cfg["google_drive_bundle_url"].strip())
    notion_url = html_lib.escape(cfg["notion_prompt_vault_url"].strip())
    sheet_url = html_lib.escape(cfg["google_sheet_copy_url"].strip())
    support_email = html_lib.escape(cfg["support_email"].strip())

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    refund = html_lib.escape(pol["REFUND_SENTENCE"])
    one_pay = html_lib.escape(pol["ONE_PAYMENT_LINE"])
    sla = html_lib.escape(pol["SUPPORT_SLA_LINE"])
    licence = html_lib.escape(pol["LICENCE_LINE"])
    ff_css = _font_face_css(ROOT)

    pad = "9mm 10mm" if compact else "13mm 15mm"
    h1_sz = "23pt" if compact else "27pt"
    btn_pad = "7px 11px" if compact else "10px 14px"

    pwa_btn = (
        f"""<a class="tap-btn" href="{app_url}">
      <span class="btn-title">Open One-Link Installable App Hub (/app/) &rarr;</span>
      <span class="btn-sub">Offline-ready Studio, Settle-It, Colour Match, Closet Audit, {counts['pocket_cards']} Cards &amp; Vault</span>
    </a>"""
        if features.get("pwa", True)
        else ""
    )
    link_total = 7 if features.get("pwa", True) else 6

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Start Here · {brand} {prod} ({edition})</title>
<style>
{ff_css}
@page {{ size: {page_size_css}; margin: 0; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
body {{ margin: 0; background: #FAF7F2; color: #1E1E1E; font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif; font-size: 12.5px; line-height: 1.4; }}
.page {{ width: 100%; height: 100vh; padding: {pad}; background: #FAF7F2; display: flex; flex-direction: column; page-break-after: always; }}
.page:last-child {{ page-break-after: auto; }}
.header {{ font-size: 8.8pt; text-transform: uppercase; letter-spacing: 0.13em; color: #4A423B; border-bottom: 1px solid #C8A97E; padding-bottom: 5px; margin-bottom: 10px; display:flex; justify-content:space-between; }}
.kicker {{ font-size: 9pt; text-transform: uppercase; letter-spacing: 0.14em; color: #4A423B; margin-bottom: 3px; font-weight: 700; }}
h1 {{ font-family: 'Playfair Display', Georgia, serif; font-weight: 600; font-size: {h1_sz}; line-height: 1.08; margin: 0 0 7px; color: #1E1E1E; }}
.subtitle {{ font-size: 12.5px; color: #4A423B; margin: 0 0 10px; }}
.callout {{ background: #EAE2D6; border-left: 3px solid #C8A97E; padding: 9px 12px; margin-bottom: 10px; border-radius: 4px; font-size: 12px; }}
.steps {{ list-style: none; padding: 0; margin: 0; }}
.steps li {{ background: #FFFFFF; border: 1px solid #EAE2D6; border-radius: 8px; padding: 8px 11px; margin-bottom: 7px; font-size: 12px; }}
.steps li strong {{ display: block; margin-bottom: 2px; font-size: 12.5px; }}
.btn-grid {{ display: flex; flex-direction: column; gap: 6.5px; margin-top: 3px; }}
.tap-btn {{ display: block; text-decoration: none; background: #1E1E1E; color: #FAF7F2; border: 1.5px solid #C8A97E; border-radius: 9px; padding: {btn_pad}; min-height: 44px; }}
.tap-btn.secondary {{ background: #EAE2D6; color: #1E1E1E; }}
.tap-btn .btn-title {{ display: block; font-family: 'Playfair Display', Georgia, serif; font-size: 13.5px; font-weight: 600; margin-bottom: 1px; }}
.tap-btn .btn-sub {{ display: block; font-size: 11px; opacity: 0.92; }}
.footer {{ margin-top: auto; padding-top: 7px; border-top: 1px solid #C8A97E; font-size: 9.5px; color: #4A423B; line-height: 1.35; }}
</style>
</head>
<body>

<section class="page">
  <div class="header"><span>{brand} · {edition}</span><span>{one_pay}</span></div>
  <div class="kicker">Welcome · Master Portal</div>
  <h1>Start here.</h1>
  <p class="subtitle">Self-guided {counts['seasons']}-season styling kit ({counts['colours_per_season']} colours per season · {counts['pocket_cards']} pocket cards · {counts['lookbooks']} {counts['lookbook_pages']}-page lookbooks). Photos stay on your device.</p>

  <div class="callout">
    <strong>Opening links from Instagram or TikTok? Tap the three dots and choose Open in browser</strong> (Safari or Chrome) so file downloads, offline install, and Google Sheets copies work smoothly.
  </div>

  <ol class="steps">
    <li><strong>1. Calibrate &amp; Drape in Natural Daylight</strong>Stand facing indirect window light with indoor bulbs off, lock camera exposure on your cheek, and open the Studio or <code>/app/</code> hub on Page 2.</li>
    <li><strong>2. Settle Close Sisters &amp; Save Your Palette</strong>Use Undertone, Inclusive Drapes, all 16 Seasons ({counts['colours_per_season']} shades each), and Settle-It split mode—then save to My Palette on your device.</li>
    <li><strong>3. Save Your {counts['pocket_cards']} Pocket Cards &amp; {counts['lookbook_pages']}-Page Lookbooks</strong>Download your Quick Card (22 shades), Full Card (40 shades), and {counts['lookbook_pages']}-page A4 Lookbook from Google Drive or inside <code>/app/</code>.</li>
    <li><strong>4. Shop Smarter With Colour Match, Closet Audit &amp; Tracker</strong>Check garments via CIEDE2000 Colour Match, scan 10–30 closet items, run the {counts['prompts']} AI prompts, and track cost-per-wear in Sheets or Excel (<code>.xlsx</code>).</li>
  </ol>

  <div class="footer">{licence} · Page 01 of 02</div>
</section>

<section class="page">
  <div class="header"><span>{brand} · Direct Access Hub</span><span>{link_total} Kit Links</span></div>
  <h1>Open your kit</h1>

  <div class="btn-grid">
    {pwa_btn}
    <a class="tap-btn {'secondary' if features.get('pwa', True) else ''}" href="{draping_url}">
      <span class="btn-title">1. Digital Draping Studio &rarr;</span>
      <span class="btn-sub">On-device 16-season draping ({counts['colours_per_season']} shades/season), Settle-It, Colour Match &amp; Closet Audit</span>
    </a>
    <a class="tap-btn secondary" href="{drive_url}">
      <span class="btn-title">2. {counts['pocket_cards']} Pocket Cards, {counts['lookbook_pages']}-Page Lookbooks &amp; .xlsx (Drive) &rarr;</span>
      <span class="btn-sub">Quick &amp; Full phone PNGs, {counts['lookbooks']} A4 lookbooks, 7-page Guide, Calibration Card &amp; Excel tracker</span>
    </a>
    <a class="tap-btn secondary" href="{notion_url}">
      <span class="btn-title">3. AI Personal Stylist Prompt Vault (Notion) &rarr;</span>
      <span class="btn-sub">{counts['prompts']} copy-ready styling prompts + {counts['colours_per_season']}-colour season reference blocks</span>
    </a>
    <a class="tap-btn secondary" href="{sheet_url}">
      <span class="btn-title">4. Wardrobe &amp; Cost-Per-Wear Tracker (Google Sheets /copy) &rarr;</span>
      <span class="btn-sub">1-click Google Sheet copy (standalone Excel .xlsx also in Drive)</span>
    </a>
    <a class="tap-btn secondary" href="{gift_url}">
      <span class="btn-title">5. Gift Voucher Studio &rarr;</span>
      <span class="btn-sub">Make a greeting card image or 5&times;7&quot; print (buy a separate gift copy per recipient)</span>
    </a>
    <a class="tap-btn secondary" href="mailto:{support_email}">
      <span class="btn-title">6. Email Customer Support &rarr;</span>
      <span class="btn-sub">{support_email} · {sla}</span>
    </a>
  </div>

  <div class="footer">{licence}<br>{refund} · Page 02 of 02</div>
</section>

</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Master Portal HTML & Start Here PDFs (A4 + 9:16)")
    parser.add_argument("--config", default=str(ROOT / "links.config.json"), help="Path to links.config.json")
    parser.add_argument("--allow-placeholder", action="store_true", help="Allow placeholder URLs for preview only")
    parser.add_argument("--strict", action="store_true", help="Fail if support_email uses a free-mail domain")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    try:
        validate_links(cfg, allow_placeholder=args.allow_placeholder, strict=args.strict)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    features = json.loads((ROOT / "config" / "features.json").read_text(encoding="utf-8"))
    counts = get_product_counts(ROOT)
    pol = load_policy_tokens(ROOT)
    checkout_dir = ROOT / "dist" / "CUSTOMER_CHECKOUT_FILE"
    checkout_dir.mkdir(parents=True, exist_ok=True)

    html_a4 = _build_portal_html(cfg, pol, features, counts, "A4 portrait", compact=False)
    html_mobile = _build_portal_html(cfg, pol, features, counts, "108mm 192mm", compact=True)

    html_out = ROOT / "00_START_HERE_Master_Portal.html"
    pdf_a4_out = checkout_dir / "START_HERE_2027_Glow_Up_Kit.pdf"
    pdf_mob_out = checkout_dir / "START_HERE_Mobile_9x16.pdf"

    html_out.write_text(html_a4, encoding="utf-8")
    render_html_to_pdf(html_a4, pdf_a4_out)
    add_pdf_metadata_and_bookmarks(pdf_a4_out, f"Start Here (A4) · {cfg['brand_name']}")

    render_html_to_pdf(html_mobile, pdf_mob_out)
    add_pdf_metadata_and_bookmarks(pdf_mob_out, f"Start Here (Mobile 9:16) · {cfg['brand_name']}")

    print(f"Built {pdf_a4_out.name} ({os.path.getsize(pdf_a4_out):,} B) and {pdf_mob_out.name} ({os.path.getsize(pdf_mob_out):,} B)")


if __name__ == "__main__":
    main()
