#!/usr/bin/env python3
"""
Source-of-truth builder for Sales, Help, Legal & Consent-Gated Proof pages (v3 Stage B):
  - B1: Checkout wiring & safe disabled fallback when `checkout_ready` is false
  - B2: Customer legal pages (`privacy`, `terms`, `licence`) free of internal DRAFT notices
        (internal draft status preserved only in `dist/INTERNAL_CREATOR_ONLY/legal_drafts_internal.md`)
  - B5: Sales page factual specification table about this kit only (zero claims about other apps)
  - B7: Offline service-worker registration on `/help/`
  - B8: All reachable links/buttons >= 44 x 44 px hit area
"""
from __future__ import annotations

import html as html_lib
import json
import shutil
from pathlib import Path

from build_final_portal import is_valid_checkout_url, validate_links
from build_web_studios import get_product_counts, load_policy_tokens

ROOT = Path(__file__).resolve().parent.parent

SHARED_CSS = """
:root { --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }
* { box-sizing:border-box; }
:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
body { margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:15px; line-height:1.55; }
header { background:var(--white); border-bottom:1px solid var(--sand); padding:14px 18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }
.brand { font-family:'Playfair Display',Georgia,serif; font-size:18px; font-weight:600; text-decoration:none; color:var(--ink); display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; }
.wrap { max-width:880px; margin:0 auto; padding:24px 16px 56px; }
h1 { font-family:'Playfair Display',Georgia,serif; font-size:clamp(28px,5vw,42px); line-height:1.12; margin:8px 0 12px; font-weight:600; }
h2 { font-family:'Playfair Display',Georgia,serif; font-size:24px; margin:28px 0 10px; font-weight:600; }
h3 { font-size:17px; margin:16px 0 6px; }
.kicker { font-size:12px; text-transform:uppercase; letter-spacing:0.14em; color:var(--espresso); font-weight:700; }
.card { background:var(--white); border:1px solid var(--sand); border-radius:14px; padding:20px; margin-bottom:16px; }
.callout { background:var(--sand); border-left:4px solid var(--gold); border-radius:10px; padding:16px 18px; margin:16px 0; }
.btn { display:inline-flex; align-items:center; justify-content:center; min-height:48px; min-width:48px; padding:12px 22px; border-radius:999px; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-weight:600; font-size:15px; text-decoration:none; cursor:pointer; }
.btn:disabled, .btn[aria-disabled="true"] { opacity:0.62; cursor:not-allowed; }
.btn-gold { background:var(--gold); color:var(--ink); }
.btn-secondary { background:var(--sand); color:var(--ink); border-color:var(--gold); }
.grid-2 { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
table { width:100%; border-collapse:collapse; background:var(--white); border-radius:12px; overflow:hidden; margin:14px 0; font-size:14px; }
th, td { padding:12px 14px; border-bottom:1px solid var(--sand); text-align:left; vertical-align:top; }
th { background:var(--sand); font-weight:700; }
details.faq { background:var(--white); border:1px solid var(--sand); border-radius:12px; padding:8px 16px; margin-bottom:10px; }
details.faq summary { cursor:pointer; font-weight:600; min-height:44px; min-width:44px; display:flex; align-items:center; }
main a:not(.btn) { color:var(--ink); font-weight:600; display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; overflow-wrap:anywhere; word-break:break-word; }
code { overflow-wrap:anywhere; word-break:break-word; }
footer { border-top:1px solid var(--sand); padding:24px 16px; text-align:center; font-size:13px; color:var(--espresso); max-width:880px; margin:0 auto; }
footer nav { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; }
footer a { color:var(--ink); padding:10px 14px; display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; font-weight:600; }
@media (max-width:680px) { .grid-2 { grid-template-columns:1fr; } }
"""

SW_REGISTER_SNIPPET = """<script>
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
  navigator.serviceWorker.register('../sw.js', { scope: '../' }).catch(() => {});
}
</script>"""


def _render_buy_control(raw_url: str, cfg: dict, slot: str, css_classes: str, active_html_label: str) -> str:
    """
    Direct-Selling Checkout Control:
      - If raw_url is empty under 'direct_gateway', routes to our first-party country-gated `/checkout/` flow.
      - If raw_url is non-empty and matches `checkout_allowed_hosts`, links to that approved hosted gateway URL.
      - If raw_url is non-empty and fails host validation, renders disabled 'Opening soon' (no href).
    """
    clean_u = str(raw_url or "").strip()
    if not clean_u and str(cfg.get("checkout_provider", "")).strip().lower() != "gumroad":
        sku = "gift_2027" if "gift" in slot else "kit_2027"
        return f'<a class="{css_classes}" data-buy-slot="{slot}" href="../checkout/?sku={sku}">{active_html_label}</a>'
    if is_valid_checkout_url(clean_u, cfg):
        return f'<a class="{css_classes}" data-buy-slot="{slot}" href="{html_lib.escape(clean_u)}">{active_html_label}</a>'
    return f'<button type="button" class="{css_classes}" data-buy-slot="{slot}" disabled aria-disabled="true">Opening soon</button>'


QUERY_PASSTHROUGH_SNIPPET = """<script>
(function() {
  var qs = window.location.search;
  if (!qs || qs.length <= 1) return;
  var raw = qs.slice(1);
  document.querySelectorAll('a[data-buy-slot][href]').forEach(function(a) {
    var base = a.getAttribute('href');
    if (!base) return;
    a.setAttribute('href', base + (base.indexOf('?') === -1 ? '?' : '&') + raw);
  });
})();
</script>"""


def render_sales_page_html(cfg: dict, pol: dict, counts: dict) -> str:
    """
    Pure renderer for `sales/index.html` (Amendment 1 G0–G2 & B5).
    - Gumroad handles checkout, tax as Merchant of Record, and file delivery.
    - Never renders #checkout, #gift-checkout, consent boxes, or on-site payment claims (G1).
    - Renders plain Gumroad links when URL host is in checkout_allowed_hosts; otherwise disabled 'Opening soon' (G2).
    - Passes any incoming query string through unchanged (G2).
    """
    validate_links(cfg)

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    prices = cfg["prices"]
    usd = prices["USD"]
    local_prices = f"US${usd} · {prices['EUR_display']} · {prices['GBP_display']} · {prices['CHF_display']} · {prices['CAD_display']} · {prices['AUD_display']}"

    sales_url = html_lib.escape(cfg["sales_page_url"])
    raw_global = str(cfg.get("checkout_url_global", "")).strip()
    raw_gift = str(cfg.get("checkout_url_gift", "")).strip()
    taster_url = html_lib.escape(cfg["free_taster_url"].strip())
    support_email = html_lib.escape(cfg["support_email"].strip())

    refund_sentence = html_lib.escape(pol["REFUND_SENTENCE"])
    one_payment = html_lib.escape(pol["ONE_PAYMENT_LINE"])
    sla_line = html_lib.escape(pol["SUPPORT_SLA_LINE"])
    aus_notice = html_lib.escape(pol["AUSTRALIA_NOTICE"])
    licence_line = html_lib.escape(pol["LICENCE_LINE"])
    privacy_line = html_lib.escape(pol["PRIVACY_LINE"])
    gift_footer = html_lib.escape(pol["GIFT_FOOTER_LINE"])

    global_live = is_valid_checkout_url(raw_global, cfg)
    gift_live = is_valid_checkout_url(raw_gift, cfg)

    header_buy_html = _render_buy_control(raw_global, cfg, "header-global", "btn btn-gold", f"Get the Kit · US${usd}")
    hero_taster_extra = "" if (global_live and gift_live) else f'\n      <a class="btn btn-secondary" href="{taster_url}">Try the Free 5-Question Taster &rarr;</a>'
    hero_buy_html = (
        _render_buy_control(raw_global, cfg, "hero-global", "btn btn-gold", f"Instant Digital Access · US${usd} &rarr;")
        + "\n      "
        + _render_buy_control(raw_gift, cfg, "hero-gift", "btn btn-secondary", f"Buy a Gift Copy · US${usd} &rarr;")
        + hero_taster_extra
    )
    pricing_taster_extra = "" if (global_live and gift_live) else f'\n        <a class="btn btn-secondary" href="{taster_url}">Try Free 5-Question Taster &rarr;</a>'
    pricing_buy_html = (
        _render_buy_control(raw_global, cfg, "pricing-global", "btn btn-gold", f"Buy For Yourself · US${usd} &rarr;")
        + "\n        "
        + _render_buy_control(raw_gift, cfg, "pricing-gift", "btn btn-secondary", f"Buy Separate Gift Copy · US${usd} &rarr;")
        + pricing_taster_extra
    )
    availability = "https://schema.org/InStock" if global_live else "https://schema.org/PreOrder"

    schema_json = json.dumps({
        "@context": "https://schema.org",
        "@type": "Product",
        "name": f"{cfg['brand_name']} {cfg['product_name']} ({cfg['edition_label']})",
        "description": "Self-guided 16-season personal colour styling and capsule wardrobe digital kit. One payment, no subscription.",
        "brand": {"@type": "Brand", "name": cfg["brand_name"]},
        "offers": {
            "@type": "Offer",
            "price": str(usd),
            "priceCurrency": "USD",
            "availability": availability,
            "url": cfg["sales_page_url"],
        },
    })

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{prod} ({edition}) · Self-Guided Styling Kit · One Payment, No Subscription</title>
<meta name="description" content="Find your seasonal palette shortlist in natural daylight, save pocket swatch cards to your phone, and plan a capsule wardrobe. US${usd} — one payment, no subscription.">
<link rel="canonical" href="{sales_url}">
<meta property="og:type" content="product">
<meta property="og:title" content="{prod} ({edition}) · One Payment, No Subscription">
<meta property="og:description" content="Self-guided 16-season draping studio, {counts['pocket_cards']} pocket swatch cards, {counts['lookbooks']} style lookbooks, 12 AI prompts, and wardrobe tracker.">
<meta property="og:url" content="{sales_url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{prod} ({edition})">
<meta name="twitter:description" content="Find colours that work for you in 10 minutes. US${usd} — one payment, no subscription.">
<link rel="stylesheet" href="../fonts/fonts.css">
<style>{SHARED_CSS}</style>
<script type="application/ld+json">{schema_json}</script>
</head>
<body>
<header>
  <a class="brand" href="./">{brand} · {edition}</a>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <a class="btn btn-secondary" href="{taster_url}">Try Free 5-Question Taster</a>
    {header_buy_html}
  </div>
</header>

<main class="wrap">
  <section>
    <div class="kicker">Self-Guided Styling Kit · {one_payment}</div>
    <h1>Find colours that work for you—and carry your pocket palette every time you shop</h1>
    <p style="font-size:17px;color:var(--espresso);max-width:720px;">
      Compare 16 seasonal drapes beside your own natural-light photo right in your browser, narrow down close sister seasons with side-by-side tie-breakers, and build a capsule wardrobe you actually enjoy wearing. <strong>{one_payment}</strong>
    </p>
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin:18px 0;">
      {hero_buy_html}
    </div>
    <p style="font-size:13px;color:var(--espresso);">{privacy_line} · Any skin depth can suit any season.</p>
  </section>

  <section aria-labelledby="insideHeading">
    <h2 id="insideHeading">What’s Inside Your Digital Kit</h2>
    <div class="grid-2">
      <div class="card"><h3>1. On-Device Digital Draping Studio</h3><p>Compare Warm Gold vs. Cool Silver, olive &amp; rich-skin calibration drapes, all 16 palettes ({counts['colours_per_season']} shades each), Settle-It split mode, Colour Match, and Closet Audit.</p></div>
      <div class="card"><h3>2. {counts['pocket_cards']} Phone Pocket Swatch Cards</h3><p>High-contrast 1080&times;1920 PNG Quick Cards (22 shades) and Full Cards ({counts['colours_per_season']} shades)—ready for your phone Favourites album.</p></div>
      <div class="card"><h3>3. {counts['lookbooks']} {counts['lookbook_pages']}-Page A4 Style Lookbooks</h3><p>Crisp printable lookbooks per season with {counts['colours_per_season']} swatches, hair &amp; makeup shade families, gemstones, and 4 outfit boards.</p></div>
      <div class="card"><h3>4. 12-Prompt AI Stylist Vault</h3><p>Copy-ready prompts for ChatGPT, Gemini, or Claude—check online carts, plan travel capsules, and pair outfits using sampled hex codes (no face upload needed).</p></div>
      <div class="card"><h3>5. Capsule &amp; Cost-Per-Wear Tracker</h3><p>Included as both a 1-click Google Sheets template and a standalone Microsoft Excel (<code>.xlsx</code>) workbook—no Google account required.</p></div>
      <div class="card"><h3>6. 7-Page Method Guide, Calibration Card &amp; Gift Studio</h3><p>Step-by-step A4 daylight method guide, printable grey/white lighting reference card, and a 30-second Greeting Voucher Maker.</p></div>
    </div>
  </section>

  <section aria-labelledby="factsHeading">
    <h2 id="factsHeading">Verifiable Kit Specifications &amp; Privacy Behaviour</h2>
    <p style="color:var(--espresso);">Want to preview the method first? Try the <a href="{taster_url}">free 5-question colour taster</a> (runs offline in your browser with zero sign-up). Here is what is built into the full {brand} kit:</p>
    <table>
      <thead>
        <tr><th>Kit Specification</th><th>Demonstrable Behaviour in This Kit (US${usd})</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Payment terms</strong></td><td><strong>{one_payment}</strong></td></tr>
        <tr><td><strong>On-device photo handling</strong></td><td><strong>Zero photo uploads:</strong> selfies and closet photos are processed locally on an HTML5 canvas via <code>FileReader</code> and never transmitted over the network.</td></tr>
        <tr><td><strong>Third-party trackers &amp; fonts</strong></td><td><strong>Self-hosted WOFF2 fonts &amp; zero ad pixels:</strong> studio pages make zero third-party requests and store only non-image shortlist metadata in local browser storage.</td></tr>
        <tr><td><strong>Skin-depth &amp; olive calibration</strong></td><td><strong>Inclusive calibration drapes:</strong> olive is tested independently of warm/cool direction, any skin depth can suit any season, and brown or deep skin is never defaulted to Deep palettes.</td></tr>
        <tr><td><strong>Palette &amp; tie-breaker depth</strong></td><td><strong>{counts['seasons']} seasons &times; {counts['colours_per_season']} harmonised shades ({counts['total_colours']} total)</strong>, 10 sister-season tie-breaker pairs, 3-pair Settle-It split mode, and a 16-to-12 season crosswalk.</td></tr>
        <tr><td><strong>Shopping &amp; offline access</strong></td><td><strong>Installable <code>/app/</code> PWA shell</strong>, CIEDE2000 Garment Colour Match, 10–30 photo Closet Audit, {counts['pocket_cards']} PNG cards, {counts['lookbooks']} lookbooks, 12 prompts, and Sheets + Excel (<code>.xlsx</code>) tracker.</td></tr>
      </tbody>
    </table>
  </section>

  <section aria-labelledby="howHeading">
    <h2 id="howHeading">How It Works in 10 Minutes</h2>
    <div class="card">
      <ol style="margin:0;padding-left:20px;">
        <li><strong>Minutes 0–2 · Calibrated Daylight Selfie:</strong> Stand near indirect window light, lock camera exposure, and open the browser Draping Studio (photos stay on your device).</li>
        <li><strong>Minutes 2–5 · Undertone, 16 Seasons &amp; Tie-Breakers:</strong> Compare metals, check olive/rich-skin drapes, and test your top two palettes side by side in Settle-It.</li>
        <li><strong>Minutes 5–8 · Save Your Pocket Cards:</strong> Save your Quick and Full PNG cards to your phone Favourites or install <code>/app/</code> for offline shopping.</li>
        <li><strong>Minutes 8–10 · Style Your Closet:</strong> Open your {counts['lookbook_pages']}-page lookbook, run a 10–30 item Closet Audit, or open the Sheets/Excel wardrobe tracker.</li>
      </ol>
    </div>
  </section>

  <section aria-labelledby="proofHeading">
    <h2 id="proofHeading">Inclusive-by-Design Examples</h2>
    <div class="callout">
      <strong>Real-Person Examples Slot (Consented Releases Only):</strong> We never use stock faces, AI-generated before/afters, or unverified reviews. Consented drape comparisons across fair, medium, olive, brown, and deep skin tones appear in <a href="../proof/">our verified gallery</a> only after signed release forms are recorded.
    </div>
  </section>

  <section id="pre-purchase-clarity" aria-labelledby="clarityHeading">
    <h2 id="clarityHeading">Pre-Purchase Clarity: Formats, Compatibility &amp; What Is Excluded</h2>
    <div class="grid-2">
      <div class="card">
        <h3>Included Formats &amp; Continued Access</h3>
        <ul style="margin:4px 0 0;padding-left:18px;font-size:14px;">
          <li><strong>Browser Studios:</strong> Draping Studio, Colour &amp; Beauty Blueprint, Colour Match &amp; Buy-or-Skip, Capsule Builder, Closet Audit, Impulse Shield, 13-Occasion Planner, and Central Hub (<code>/app/</code>).</li>
          <li><strong>Downloadable Files (Yours Permanently Once Saved):</strong> 32 PNG cards (<code>1080&times;1920</code>), 23 vector PDFs (A4 &amp; Mobile 9:16), standalone 6-tab Excel (<code>.xlsx</code>) tracker, optional Google Sheets template, and complete <code>OPTIONAL_OFFLINE_BACKUP.zip</code>.</li>
          <li><strong>One-Time Purchase:</strong> {one_payment}</li>
        </ul>
      </div>
      <div class="card">
        <h3>What Is Excluded &amp; Technical Requirements</h3>
        <ul style="margin:4px 0 0;padding-left:18px;font-size:14px;">
          <li><strong>Self-Guided System Only:</strong> Not an in-person or human consultant service and not a professional colour analysis; it does not guarantee accuracy on uncalibrated cameras or displays.</li>
          <li><strong>External Software &amp; Optional AI Tools:</strong> Modern Chrome, Safari (iOS 15.4+/macOS), Edge, or Firefox required (open outside Instagram/TikTok in-app webviews). Standalone <code>.xlsx</code> needs no Google account; Google Sheets <code>/copy</code> needs a free Google account. External AI chat assistants operate independently under their own privacy terms and may require a third-party account or paid subscription (not included).</li>
          <li><strong>Offline Scope:</strong> Core studios (<code>~1.19 MB</code>) work offline after opening <code>/app/</code> once online; checkout, order verification, Google Drive/Sheets, Notion, and external AI tools require internet access.</li>
        </ul>
      </div>
    </div>
  </section>

  <section id="pricing-summary" aria-labelledby="priceHeading">
    <h2 id="priceHeading">Simple One-Time Pricing</h2>
    <div class="card" style="border:2px solid var(--gold);">
      <div class="kicker">Complete Self-Guided Digital Bundle</div>
      <p style="font-family:'Playfair Display',Georgia,serif;font-size:36px;font-weight:600;margin:6px 0;">US${usd} <span style="font-size:16px;font-family:'DM Sans',sans-serif;font-weight:400;color:var(--espresso);">({local_prices} · applicable tax shown in country checkout)</span></p>
      <p style="margin:6px 0 14px;"><strong>{one_payment}</strong> Country-aware disclosures &amp; statutory consumer protections for US, UK, Germany, Italy, Switzerland, France, Norway, Canada, Australia, Georgia &amp; India.</p>
      <div style="display:flex;gap:12px;flex-wrap:wrap;">
        {pricing_buy_html}
      </div>
    </div>
  </section>

  <section aria-labelledby="faqHeading">
    <h2 id="faqHeading">Frequently Asked Questions</h2>
    <details class="faq"><summary>Is this an in-person consultant service?</summary><p>No—this is a <strong>self-guided styling kit</strong>. Camera white balance and screens vary, so the studio helps you build a visual shortlist to confirm in natural daylight, where your own preference counts too.</p></details>
    <details class="faq"><summary>Does it work for olive, warm brown, and deep skin tones?</summary><p>Yes. Olive is calibrated independently of warm/cool undertone, we never default brown or deep skin to Deep seasons, and any skin depth can suit any season.</p></details>
    <details class="faq"><summary>Is there any subscription or recurring charge?</summary><p>Never. {one_payment}</p></details>
    <details class="faq"><summary>Do my selfies get uploaded anywhere?</summary><p>No. {privacy_line}</p></details>
    <details class="faq"><summary>Do I need a Google account or paid apps?</summary><p>No paid apps are required for the kit tools or Excel workbook. Both studios run in your mobile or desktop browser, and the wardrobe tracker comes in both Google Sheets (free Google account) and standalone Microsoft Excel (<code>.xlsx</code>) formats. Optional external AI chat assistants may have their own account or paid-tier rules.</p></details>
    <details class="faq"><summary>How does gifting work?</summary><p>Order one separate gift copy per recipient via our direct Gift Checkout once your country gate is active. Your recipient receives their own verified Start Here PDF and kit access, and you can create a personalised greeting image or 5&times;7&quot; print in the Gift Voucher Studio. {gift_footer}</p></details>
  </section>

  <section class="callout" aria-labelledby="policyHeading">
    <h2 id="policyHeading" style="margin-top:0;font-size:20px;">Statutory Consumer Rights, 7-Day Promise &amp; Direct Terms</h2>
    <p style="margin:0 0 8px;"><strong>{refund_sentence}</strong> Mandatory statutory consumer rights (including 14-day distance withdrawal where unwaived and digital-content conformity remedies) always take priority.</p>
    <p style="margin:0 0 8px;font-size:13.5px;"><strong>{one_payment}</strong> Direct checkout uses country-confirmed legal disclosures and a PCI-DSS hosted payment gateway with server-verified delivery.</p>
    <p style="margin:0;font-size:13.5px;">{aus_notice} · Support &amp; Grievance Redressal: <a href="mailto:{support_email}">{support_email}</a> ({sla_line}).</p>
  </section>
</main>

<footer>
  <p>{licence_line}</p>
  <nav aria-label="Footer navigation">
    <a href="../free-taster/">Free Taster</a>
    <a href="../refunds/#withdraw">Withdraw from contract here</a>
    <a href="../support/">Support &amp; Privacy</a>
    <a href="../legal/">Legal Pack</a>
    <a href="../help/">Help Centre</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>
{QUERY_PASSTHROUGH_SNIPPET}
</body>
</html>
"""


def build_pages(root: Path = ROOT, cfg_override: dict | None = None) -> None:
    cfg = cfg_override or json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)
    web_dir = root / "dist" / "deploy_web"

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    prices = cfg["prices"]
    usd = prices["USD"]
    local_prices = f"US${usd} · {prices['EUR_display']} · {prices['GBP_display']} · {prices['CHF_display']} · {prices['CAD_display']} · {prices['AUD_display']}"
    support_email = html_lib.escape(cfg["support_email"])

    refund_sentence = html_lib.escape(pol["REFUND_SENTENCE"])
    one_payment = html_lib.escape(pol["ONE_PAYMENT_LINE"])
    sla_line = html_lib.escape(pol["SUPPORT_SLA_LINE"])
    uk_eu_notice = html_lib.escape(pol["UK_EU_NOTICE"])
    aus_notice = html_lib.escape(pol["AUSTRALIA_NOTICE"])
    licence_line = html_lib.escape(pol["LICENCE_LINE"])
    privacy_line = html_lib.escape(pol["PRIVACY_LINE"])
    gift_footer = html_lib.escape(pol["GIFT_FOOTER_LINE"])

    sales_mode = cfg.get("sales_page_mode", "landing")

    # 1. Sales Page -> built in 'landing' mode; completely removed in 'off' mode (G2/G3)
    if sales_mode == "landing":
        sales_html = render_sales_page_html(cfg, pol, counts)
        for s_dir in [web_dir / "sales", root / "release" / "sales"]:
            s_dir.mkdir(parents=True, exist_ok=True)
            (s_dir / "index.html").write_text(sales_html, encoding="utf-8")
    else:
        for s_dir in [web_dir / "sales", root / "release" / "sales"]:
            if s_dir.exists():
                shutil.rmtree(s_dir, ignore_errors=True)

    # 2. Help Centre -> dist/deploy_web/help/index.html (precached for offline access in B7)
    help_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Help Centre &amp; Quick Fixes · {brand}</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>{SHARED_CSS}</style>
</head>
<body>
<header>
  <a class="brand" href="../">{brand} · Help Centre</a>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <a class="btn btn-secondary" href="../support/">Submit Ticket</a>
    <a class="btn btn-secondary" href="../refunds/">Refunds &amp; Withdrawal</a>
  </div>
</header>
<main class="wrap">
  <div class="kicker">Customer Onboarding &amp; Self-Service Help · {sla_line}</div>
  <h1>Quick Troubleshooting &amp; Guide</h1>
  <div class="callout"><strong>Opening from Instagram or TikTok?</strong> In-app browsers often block file downloads and Google Sheets copies. Tap the <strong>three dots (&bull;&bull;&bull;)</strong> at the top corner and choose <strong>Open in Browser</strong> (Safari or Chrome).</div>

  <section class="card" aria-labelledby="onboardHeading">
    <h2 id="onboardHeading" style="margin-top:0;">9-Step Guided Customer Onboarding</h2>
    <ol style="margin:0;padding-left:20px;font-size:14px;">
      <li><strong>Welcome:</strong> Your kit is a 100% self-guided, on-device styling system—use any module in any order without pressure.</li>
      <li><strong>How to access the app:</strong> Open <a href="../app/">/app/</a> in Safari or Chrome and optionally tap <em>Install App to Phone</em>.</li>
      <li><strong>How to use the colour studio:</strong> Take an unfiltered indirect-window selfie against a neutral wall, lock exposure on your cheek, and test Undertone, Inclusive Drapes, 16 Seasons, and Settle-It in <a href="../draping-studio/">/draping-studio/</a>.</li>
      <li><strong>How to understand your colour results:</strong> Screen draping creates a practical 1–2 season shortlist (<code>Clear</code>, <code>Leaning</code>, or <code>Close call</code>). Confirm in natural daylight with real fabrics, then open <a href="../blueprint/">/blueprint/</a>.</li>
      <li><strong>How to download included content:</strong> Save Quick &amp; Full PNG cards and 2-page PDF lookbooks from <a href="../app/">/app/</a>, your verified <a href="../order/">/order/</a> receipt, or the offline backup ZIP.</li>
      <li><strong>How to use the spreadsheet:</strong> Open <code>07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx</code> in Excel/Numbers/LibreOffice (no Google account needed) or use the 1-click Google Sheets <code>/copy</code> link.</li>
      <li><strong>How to use AI prompts:</strong> Copy prompts and your editable Style Profile from <a href="../planner/?tab=prompts">/planner/?tab=prompts</a> into any external AI chat assistant (share HEX codes and text, never identifiable face photos).</li>
      <li><strong>How to resolve common technical problems:</strong> Check the 12 self-service help topics below or request an instant replacement download on <a href="../refunds/">/refunds/</a>.</li>
      <li><strong>How to contact support or exercise legal rights:</strong> Open <a href="../support/">/support/</a> (ticket ID &amp; country SLA deadline), <a href="../refunds/#withdraw">/refunds/#withdraw</a> (statutory withdrawal &amp; refund portal), or email <a href="mailto:{support_email}">{support_email}</a>.</li>
    </ol>
  </section>

  <h2>15-Topic Self-Service Help Centre</h2>
  <details class="faq" open><summary>1. Download instructions &amp; missing confirmation</summary><p>Verify your Order ID and Delivery Token on <a href="../order/">/order/</a> or check Spam/Promotions. Still stuck? Submit a ticket on <a href="../support/">/support/</a> or <a href="../refunds/">/refunds/</a> for an immediate replacement link under our 7-Day Fix-or-Refund Promise.</p></details>
  <details class="faq"><summary>2. Browser support &amp; social in-app browsers</summary><p>Use current Chrome, Safari (iOS 15.4+ / macOS), Edge, or Firefox with JavaScript and localStorage enabled. Always choose <em>Open in Browser</em> when starting from Instagram, TikTok, or email previewers.</p></details>
  <details class="faq"><summary>3. Mobile usage &amp; saving PNG swatch cards on iPhone</summary><p>When the preview modal opens after tapping Download PNG Card, <strong>tap and hold the card image</strong> and choose <strong>Save to Photos</strong>, then add it to your phone Favourites album.</p></details>
  <details class="faq"><summary>4. PWA installation (Add to Home Screen)</summary><p>Open <a href="../app/">/app/</a> in Chrome/Edge (tap <em>Install App to Phone</em>) or iOS Safari (tap <em>Share &rarr; Add to Home Screen</em>).</p></details>
  <details class="faq"><summary>5. Offline usage &amp; boundaries</summary><p>Visiting <a href="../app/">/app/</a> once online precaches the core studios (<code>~1.22 MB</code>), and swatch cards/lookbooks cache as you open them. Checkout, order verification, support/refund forms, Google Drive/Sheets, Notion, and external AI tools require internet connectivity.</p></details>
  <details class="faq"><summary>6. Colour exploration &amp; close sister seasons</summary><p>Use the 4-Dimension Guide, Tab 4 (Sister Tie-Breakers), and Tab 5 (Settle It) in <a href="../draping-studio/">/draping-studio/</a>, then hold two real tops near an open window. Photo tools are a visual aid and not a professional colour analysis; it does not guarantee accuracy.</p></details>
  <details class="faq"><summary>7. Local image processing &amp; lighting casts</summary><p>{privacy_line} If indoor bulbs shifted your photo yellow or blue, retake 2–3 feet from an open window with room bulbs off, or tap a white/grey collar in the Linear-RGB Lighting Fix tool.</p></details>
  <details class="faq"><summary>8. Local data storage &amp; JSON backups</summary><p>Your shortlist (<code>glowup.v2.results</code>) and v3 workspace (<code>glowup.v3.*</code>) live only in your browser’s <code>localStorage</code> on that device (no cloud sync). Use <strong>Export Full Backup (.json)</strong> in <a href="../app/">/app/</a> Section 4 to keep a portable copy.</p></details>
  <details class="faq"><summary>9. Spreadsheet copying (Excel .xlsx vs. Google Sheets)</summary><p>Open <code>/copy</code> in a browser signed into a free Google account, or open <code>07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx</code> offline in Microsoft Excel, Apple Numbers, or LibreOffice without any Google login.</p></details>
  <details class="faq"><summary>10. PDF viewing &amp; printing</summary><p>All 23 PDFs use selectable vector text at A4 (plus 9:16 mobile Start Here). Every lookbook, palette, and prompt is also readable directly in accessible HTML views inside <a href="../app/">/app/</a>, <a href="../blueprint/">/blueprint/</a>, and <a href="../planner/">/planner/</a>.</p></details>
  <details class="faq"><summary>11. External AI prompt usage &amp; subscriptions</summary><p>Prompts are manually copied by you into independent external AI services (ChatGPT, Gemini, Claude). External providers apply their own privacy policies and may require an account or paid subscription (not included in this purchase).</p></details>
  <details class="faq"><summary>12. Data deletion, refunds &amp; statutory withdrawal</summary><p>Clear on-device browser storage anytime via <strong>Safe Reset</strong> in <a href="../app/">/app/</a>. For server-side privacy erasure, unsubscribe, refunds, or two-step statutory withdrawal, use <a href="../support/">/support/</a> or <a href="../refunds/#withdraw">/refunds/#withdraw</a>. {refund_sentence}</p></details>
  <details class="faq"><summary>13. How does the Consistency Check (Trust Score) work?</summary><p>Open the <strong>Consistency Check</strong> tab in <a href="../draping-studio/?tool=consistency">/draping-studio/?tool=consistency</a> and compare 2 or 3 photos taken in different lighting (indirect window daylight, indoor room light, and shaded outdoor light). Tap your cheek on each photo—and optionally tap a plain white paper edge for linear-RGB cast balancing—to compute a repeatability Trust Score (<code>0–100</code>: <code>Stable</code>, <code>Mostly stable</code>, or <code>Unstable — retake in daylight</code>) stored locally under <code>glowup.v3.consistency</code> with zero photo data saved. A Trust Score measures repeatability across your photos; it does not guarantee accuracy.</p></details>
  <details class="faq"><summary>14. Why didn’t my Drape Reveal Video download as MP4 on my iPhone or in-app browser?</summary><p>First, if you opened the studio inside Instagram or TikTok, tap the top-right <strong>&bull;&bull;&bull;</strong> menu and choose <strong>Open in Browser</strong> (Safari or Chrome). Video recording uses your browser’s built-in <code>MediaRecorder</code> API (exporting <code>.mp4</code> on Safari where supported or <code>.webm</code> on Chrome/Edge/Firefox). When a mobile browser does not support canvas video recording, the studio automatically generates a <code>1080&times;1920</code> split-screen PNG plus 4 story-frame PNGs so you can still save and share your reveal right away.</p></details>
  <details class="faq"><summary>15. Is my photo uploaded when I create or share a Reveal Video or Colour Passport?</summary><p>No. Both the 9:16 Drape Reveal Video and the Colour Passport (<code>1080&times;1350</code> or <code>1080&times;1920</code>) are rendered 100% locally on an HTML5 canvas inside your browser. Your Colour Passport leaves out your photo by default unless you explicitly tick <em>Include my photo</em>, and files leave your device only if you download and post them yourself or pick an app in your phone’s native Share sheet.</p></details>
</main>
<footer>
  <p>{licence_line}</p>
  <nav aria-label="Footer navigation">
    <a href="../free-taster/">Free Taster</a>
    <a href="../refunds/#withdraw">Withdraw from contract here</a>
    <a href="../support/">Support &amp; Privacy</a>
    <a href="../legal/">Legal Pack</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>
{SW_REGISTER_SNIPPET}
</body>
</html>
"""
    (web_dir / "help").mkdir(parents=True, exist_ok=True)
    (web_dir / "help" / "index.html").write_text(help_html, encoding="utf-8")

    # 3. Clean Customer Legal Pages (B2: zero 'DRAFT', 'Internal Status', or 'lawyer review' in release/web!)
    legal_pages = [
        (
            "privacy",
            "Privacy Notice",
            f"""<div class="card"><h2>1. On-Device Photo Processing</h2><p>{privacy_line} When you select a selfie or clothing photo in the Digital Draping Studio, it is read locally via your browser’s <code>FileReader</code> API and rendered onto an HTML5 canvas on your device. No image bytes are ever transmitted to our servers.</p>
            <h2>2. Fonts, Local Storage &amp; Analytics</h2><p>All stylesheets and fonts are self-hosted on the same origin. Your browser’s <code>localStorage</code> stores only non-image text records on your own device: saved palette shortlists (<code>glowup.v2.results</code>), your optional Personal Style Profile (<code>glowup.v3.profile</code>), wardrobe inventory (<code>glowup.v3.wardrobe</code>), shopping &amp; reflection notes (<code>glowup.v3.shopping</code>), capsule plan (<code>glowup.v3.capsule</code>), occasion plans (<code>glowup.v3.occasions</code>), multi-lighting consistency scores (<code>glowup.v3.consistency</code>), and last-visited module progress (<code>glowup.v3.progress</code>). Because there is no server database or cloud account sync, clearing browser site data removes local records unless you export a backup JSON file in <code>/app/</code>. You can delete all local records at any time using the confirmed <strong>Safe Reset</strong> control in <code>/app/</code>. We set zero advertising cookies and load zero third-party tracking pixels on customer studio pages.</p>
            <h2>3. Direct Checkout, Payment Processing &amp; Optional Email Updates</h2><p>Direct checkout orders are processed by our India-based seller entity using a configurable PCI-DSS Level 1 payment gateway (card numbers and CVV are never entered or stored on our servers), collecting your email, billing country, and habitual-residence confirmation solely for contract delivery, statutory consumer-rights compliance, and tax/export accounting. Optional marketing updates require separate unticked opt-in consent and include immediate one-click unsubscribe on <a href="../support/">/support/</a>.</p>
            <h2>4. External AI Chat Services</h2><p>This product does not embed an external AI API or transmit your profile automatically. If you choose to copy prompts from the AI Prompt Vault into independent external services (ChatGPT, Gemini, Claude), their own terms, privacy notices, and account or paid-subscription requirements (not included in this purchase) apply—share sampled hex codes or text descriptions rather than identifiable face photos.</p>
            <h2>5. Data Rights, Country Supplements &amp; Contact</h2><p>Version 3.1.0 (Effective 2026-12-14 · Status: <code>pending_qualified_legal_signoff</code>). Read your country-specific privacy supplement in our <a href="../legal/">Complete Legal Pack (/legal/)</a> or submit an access, correction, deletion, or unsubscribe request on <a href="../support/">/support/</a> or <a href="mailto:{support_email}">{support_email}</a> ({sla_line}).</p></div>""",
        ),
        (
            "terms",
            "Terms of Supply & Refund Policy",
            f"""<div class="card"><p style="font-size:12.5px;color:var(--espresso);margin-top:0;">Version 3.1.0 · Effective 2026-12-14 · Status: <code>pending_qualified_legal_signoff</code> · <a href="../legal/">View All 10 Global Documents &amp; 9 Country Supplements (/legal/)</a></p>
            <h2>1. Nature of the Product &amp; Direct Seller</h2><p>{brand}’s {prod} ({edition}) is a <strong>self-guided styling kit</strong> sold directly from India for personal wardrobe planning across US, UK, Germany, Italy, Switzerland, France, Norway, Canada, Australia, Georgia, and India. It is not an in-person consultant service, certification, or colour measurement instrument, and is not a professional colour analysis.</p>
            <h2>2. Pricing, Taxes &amp; One-Time Payment</h2><p>{one_payment} Applicable indirect taxes are calculated strictly from verified country registrations and shown transparently in <a href="../checkout/">/checkout/</a>.</p>
            <h2>3. Mandatory Statutory Rights, Withdrawal &amp; 7-Day Promise</h2><p>Mandatory statutory consumer rights always override voluntary refund rules.<strong> {refund_sentence}</strong></p><p>{uk_eu_notice} Where your statutory 14-day withdrawal right applies and remains unwaived, exercise it directly in two clicks on <a href="../refunds/#withdraw">/refunds/#withdraw</a>.</p><p>{aus_notice}</p>
            <h2>4. Support &amp; Grievance Redressal</h2><p>Submit requests via <a href="../support/">/support/</a>, <a href="../refunds/">/refunds/</a>, or <a href="mailto:{support_email}">{support_email}</a>. {sla_line} (India E-Commerce Rules 2020 Grievance Officer SLA: 48-hour acknowledgement, 1-month resolution).</p></div>""",
        ),
        (
            "licence",
            "Personal-Use Licence",
            f"""<div class="card"><h2>Single-Buyer / Single-Recipient Personal Licence</h2><p><strong>{licence_line}</strong></p>
            <ul><li>You may download, print, and save the swatch cards, lookbooks, prompts, and tracker for your own personal use.</li>
            <li>For gifts: {gift_footer}</li>
            <li>You may not resell, redistribute, upload to public shared drives, bundle into commercial styling services, or use the assets to train AI models.</li></ul></div>""",
        ),
    ]
    for slug, title, body_html in legal_pages:
        p_dir = web_dir / slug
        p_dir.mkdir(parents=True, exist_ok=True)
        (p_dir / "index.html").write_text(
            f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>{title} · {brand}</title><link rel="stylesheet" href="../fonts/fonts.css"><style>{SHARED_CSS}</style></head><body><header><a class="brand" href="../">{brand}</a><a class="btn btn-secondary" href="../help/">Help</a></header><main class="wrap"><div class="kicker">Legal &amp; Trust</div><h1>{title}</h1>{body_html}</main><footer><p>{licence_line}</p><nav aria-label="Footer navigation"><a href="../help/">Help</a><a href="../privacy/">Privacy</a><a href="../terms/">Terms</a><a href="../licence/">Licence</a></nav></footer></body></html>\n""",
            encoding="utf-8",
        )

    # Preserve Internal Status: DRAFT copies strictly in dist/INTERNAL_CREATOR_ONLY/ (-> release/internal/)
    internal_dir = root / "dist" / "INTERNAL_CREATOR_ONLY"
    internal_dir.mkdir(parents=True, exist_ok=True)
    internal_draft_lines = [
        "# Internal Legal Copy Working Drafts (Creator & Counsel Copy Only)",
        "",
        "> **Internal Status: DRAFT — lawyer review required for US, UK, EU/Italy, Canada (including Quebec), Australia, Switzerland & Georgia before scaling paid traffic.**",
        "> Customer-facing HTML pages in `release/web/` omit this internal status banner per B2; see `internal/legal_review_pack.md` for counsel review questions.",
        "",
    ]
    for slug, title, body_html in legal_pages:
        internal_draft_lines.extend([f"## {title} (`/{slug}/`)", "", body_html, ""])
    (internal_dir / "legal_drafts_internal.md").write_text("\n".join(internal_draft_lines), encoding="utf-8")

    # 4. Consent-Gated Proof Gallery (E3: renders nothing until consent === true; G3: no /sales/ link when sales_page_mode='off')
    proof_brand_href = "../sales/" if sales_mode == "landing" else "../"
    proof_sales_foot = '<a href="../sales/">Kit Overview</a>\n    ' if sales_mode == "landing" else '<a href="../free-taster/">Free Taster</a>\n    '
    proof_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Verified Real-Person Drape Examples · {brand}</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>{SHARED_CSS}</style>
</head>
<body>
<header><a class="brand" href="{proof_brand_href}">{brand} · Verified Examples</a><a class="btn btn-secondary" href="../help/">Help</a></header>
<main class="wrap">
  <div class="kicker">Inclusive Proof Pipeline</div>
  <h1>Consented Real-Person Shortlist Gallery</h1>
  <p style="color:var(--espresso);">Every example below requires a signed release (<code>consent: true</code> and verified ISO date). Any unconsented entry is automatically suppressed in code.</p>
  <div id="proofMount"></div>
</main>
<footer>
  <p>{licence_line}</p>
  <nav aria-label="Footer navigation">
    {proof_sales_foot}<a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>
<script>
// E3: Empty until real consented participants sign internal/consent_form.md.
window.PROOF_ITEMS = window.PROOF_ITEMS || [];
window.renderProofGallery = function(items) {{
  const list = Array.isArray(items) ? items : [];
  const valid = list.filter(item => item && item.consent === true && typeof item.consent_date === 'string' && /^\\d{{4}}-\\d{{2}}-\\d{{2}}$/.test(item.consent_date.trim()));
  const mount = document.getElementById('proofMount');
  if (!mount) return 0;
  if (valid.length === 0) {{
    mount.innerHTML = '<div class="callout" data-empty-proof="true"><strong>No public examples published yet:</strong> Real-person drape comparisons across fair, medium, olive, brown, and deep skin tones will appear here only after signed consent forms are logged.</div>';
    return 0;
  }}
  const esc = s => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  mount.innerHTML = '<div class="grid-2">' + valid.map(v => `<article class="card proof-entry-card"><h3>${{esc(v.season)}}</h3><p>${{esc(v.note)}}</p><small>Consent logged: ${{esc(v.consent_date)}}</small></article>`).join('') + '</div>';
  return valid.length;
}};
window.renderProofGallery(window.PROOF_ITEMS);
</script>
</body>
</html>
"""
    (web_dir / "proof").mkdir(parents=True, exist_ok=True)
    (web_dir / "proof" / "index.html").write_text(proof_html, encoding="utf-8")

    # 5. Update storefront-copy.md
    sf_md = f"""# Storefront Copy (Global Launch · US, UK, Canada, Australia, Italy, Switzerland & Georgia)

## Headline & Core Offer · US${usd} ({local_prices} · tax shown at checkout)

**{cfg['brand_name']} — {cfg['product_name']} ({cfg['edition_label']}) | One Payment, No Subscription**

Find colours that work for you in natural daylight, save your {counts['pocket_cards']} phone swatch cards, and build a capsule wardrobe you enjoy wearing. **{pol['ONE_PAYMENT_LINE']}**

- **On-Device Digital Draping Studio:** Upload a natural-light selfie and compare undertones, metals, olive & rich-skin calibration drapes, all 16 palettes ({counts['colours_per_season']} shades each), Settle-It split mode, Colour Match, and Closet Audit. {pol['PRIVACY_LINE']}
- **Inclusive Across Every Skin Depth:** Dedicated guidance across fair, medium, olive, warm brown, and deep skin tones, plus a 16-to-12 season crosswalk. Any skin depth can suit any season.
- **{counts['pocket_cards']} Phone Pocket Swatch Cards & {counts['lookbooks']} {counts['lookbook_pages']}-Page A4 Lookbooks:** Keep your core colours, extended shades, power neutrals, and style-with-caution buffers on your phone when shopping.
- **12 Copy-Paste AI Stylist Prompts:** Use with free ChatGPT, Gemini, or Claude—share sampled hex codes or item descriptions rather than your face.
- **Capsule & Cost-Per-Wear Tracker (Google Sheets + Excel `.xlsx`):** Works with a 1-click Google Sheets `/copy` link or offline in Microsoft Excel—no Google account required.
- **7-Page Method Guide, Printable Calibration Card & Gift Voucher Studio:** {pol['GIFT_FOOTER_LINE']}

## Refund Promise & Checkout Compliance (Synced from `policy.md`)

{pol['REFUND_SENTENCE']}

- **Payment Terms:** {pol['ONE_PAYMENT_LINE']}
- **UK & EU (including Italy):** {pol['UK_EU_NOTICE']}
  - *Unticked Checkout Checkbox (configured in payment provider):* `{pol['UK_EU_CONSENT_CHECKBOX']}`
- **Australia:** {pol['AUSTRALIA_NOTICE']}
- **Support:** `{cfg['support_email']}` — {pol['SUPPORT_SLA_LINE']}
- **Licence:** {pol['LICENCE_LINE']}
"""
    (internal_dir / "storefront-copy.md").write_text(sf_md, encoding="utf-8")

    india_md = """# Archived India Storefront Copy (Out of Scope for Global Launch)

> Moved out of `storefront-copy.md` because Wave 1 launch scope targets US, UK, Canada, Australia, Italy, Switzerland, and Georgia at US$19. Retain here only if an INR rupee-first gateway is launched separately later.
"""
    (root / "internal_qa").mkdir(parents=True, exist_ok=True)
    (root / "internal_qa" / "india_not_in_scope.md").write_text(india_md, encoding="utf-8")

    # 6. Build International Direct-Checkout, Withdrawal/Refunds, Support/DSR, Versioned Legal Pack & Admin Dashboard
    from build_compliance_pages import build_compliance_pages
    build_compliance_pages(root, cfg_override=cfg)


if __name__ == "__main__":
    build_pages()
    print("Built sales, help, privacy, terms, licence, proof, and synced storefront-copy.md.")
