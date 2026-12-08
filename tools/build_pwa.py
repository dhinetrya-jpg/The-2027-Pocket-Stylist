#!/usr/bin/env python3
"""
F10: One-Link Installable Offline App (`/app/`) & Versioned Service Worker Generator.
Creates:
  - `dist/deploy_web/app/index.html` (Hub for Studio, Settle-It, Colour Match, Closet Audit,
    My Palette, 16 Season Guides, 32 Quick & Full Cards, 16 Lookbooks, 12 Copy-Button Prompts
    from `prompts/prompts_v2.json`, Gift Studio, Help, and What's New in v2)
  - `dist/deploy_web/app/manifest.webmanifest`
  - `dist/deploy_web/app/icons/icon-192.png` & `icon-512.png`
  - `dist/deploy_web/sw.js` (Versioned service worker precaching core shell <= 12 MB &
    lazy-caching cards/lookbooks, with update toast support & zero external requests)
"""
from __future__ import annotations

import hashlib
import html as html_lib
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

from apply_360_hardening import load_font
from build_web_studios import get_product_counts, load_policy_tokens

ROOT = Path(__file__).resolve().parent.parent


def _draw_pwa_icon(size: int, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (size, size), "#1E1E1E")
    dr = ImageDraw.Draw(im)
    pad = max(8, size // 14)
    dr.rectangle([pad, pad, size - pad, size - pad], outline="#C8A97E", width=max(3, size // 64))
    # 4 quadrant colour dots representing Spring/Summer/Autumn/Winter
    r = size // 7
    cx, cy = size // 2, int(size * 0.40)
    dots = [("#FF6F61", cx - r - 6, cy - r), ("#96BCE0", cx + 6, cy - r), ("#EBB82E", cx - r - 6, cy + 8), ("#0047AB", cx + 6, cy + 8)]
    for hx, x0, y0 in dots:
        dr.ellipse([x0, y0, x0 + r, y0 + r], fill=hx, outline="#FAF7F2", width=max(2, size // 128))
    f_lbl = load_font(max(18, size // 9), bold=True)
    dr.text((int(size * 0.23), int(size * 0.72)), "GLOW v2", fill="#FAF7F2", font=f_lbl)
    im.save(str(out_path), format="PNG", optimize=True)


def build_pwa(root: Path = ROOT) -> dict:
    features = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    web_dir = root / "dist" / "deploy_web"
    app_dir = web_dir / "app"

    if not features.get("pwa", True):
        if app_dir.exists():
            shutil.rmtree(app_dir, ignore_errors=True)
        (web_dir / "sw.js").unlink(missing_ok=True)
        return {"enabled": False}

    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides = json.loads((root / "data" / "season_guides.json").read_text(encoding="utf-8"))
    prompts = json.loads((root / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)

    app_dir.mkdir(parents=True, exist_ok=True)
    icons_dir = app_dir / "icons"
    _draw_pwa_icon(192, icons_dir / "icon-192.png")
    _draw_pwa_icon(512, icons_dir / "icon-512.png")

    # Copy cards & lookbooks into dist/deploy_web/assets/ so /app/ can lazy-cache & open them same-origin!
    cards_dest = web_dir / "assets" / "cards"
    lbs_dest = web_dir / "assets" / "lookbooks"
    cards_dest.mkdir(parents=True, exist_ok=True)
    lbs_dest.mkdir(parents=True, exist_ok=True)

    sw_src = root / "dist" / "google_drive_bundle" / "03_Pocket_Swatch_Cards_Save_To_Phone"
    lb_src = root / "dist" / "google_drive_bundle" / "04_1Page_Season_Style_Lookbooks"
    card_files = []
    if sw_src.exists():
        for p in sorted(sw_src.glob("*.png")):
            shutil.copy2(p, cards_dest / p.name)
            card_files.append(p.name)
    lb_files = []
    if lb_src.exists():
        for p in sorted(lb_src.glob("*_Cheat_Sheet.pdf")):
            shutil.copy2(p, lbs_dest / p.name)
            lb_files.append(p.name)

    manifest = {
        "name": f"{cfg['brand_name']} · {cfg['product_name']} (v2)",
        "short_name": "Glow Kit v2",
        "description": "Self-guided 16-season draping studio, Colour Match, Closet Audit, 32 Pocket Cards, Lookbooks & Stylist Vault. 100% on-device.",
        "start_url": "./",
        "scope": "../",
        "display": "standalone",
        "background_color": "#FAF7F2",
        "theme_color": "#1E1E1E",
        "icons": [
            {"src": "./icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (app_dir / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # Compute deterministic cache version hash from core shell inputs (including /free-taster/ and /help/ per B7)
    h = hashlib.sha256()
    for p in [
        web_dir / "index.html",
        web_dir / "draping-studio" / "index.html",
        web_dir / "free-taster" / "index.html",
        web_dir / "whats-new" / "index.html",
        web_dir / "help" / "index.html",
        web_dir / "js" / "color_science.js",
        web_dir / "js" / "studio_v2_tools.js",
        web_dir / "js" / "closet_worker.js",
        web_dir / "js" / "shared_store.js",
    ]:
        if p.exists():
            h.update(p.read_bytes())
    cache_ver = "glowup-v3-" + h.hexdigest()[:10]

    precache_list = [
        "./",
        "./index.html",
        "./app/",
        "./app/index.html",
        "./app/manifest.webmanifest",
        "./app/icons/icon-192.png",
        "./app/icons/icon-512.png",
        "./draping-studio/",
        "./draping-studio/index.html",
        "./gift-studio/",
        "./gift-studio/index.html",
        "./free-taster/",
        "./free-taster/index.html",
        "./whats-new/",
        "./whats-new/index.html",
        "./help/",
        "./help/index.html",
        "./fonts/fonts.css",
        "./fonts/DMSans-Variable.woff2",
        "./fonts/PlayfairDisplay-Variable.woff2",
        "./fonts/PlayfairDisplay-Italic-Variable.woff2",
        "./js/color_science.js",
        "./js/studio_v2_tools.js",
        "./js/closet_worker.js",
        "./js/shared_store.js",
    ]
    precache_bytes = sum((web_dir / rel.lstrip("./")).stat().st_size for rel in precache_list if (web_dir / rel.lstrip("./")).is_file())
    assert precache_bytes <= 12 * 1024 * 1024, f"PWA core shell exceeds 12 MB budget: {precache_bytes}"

    sw_js = f"""/* F10 Versioned Offline Service Worker — Same-Origin Only, <= 12 MB Core Shell */
'use strict';

const CACHE_VERSION = {json.dumps(cache_ver)};
const LAZY_CACHE = CACHE_VERSION + '-assets';
const PRECACHE_URLS = {json.dumps(precache_list, indent=2)};

self.addEventListener('install', (event) => {{
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) => cache.addAll(PRECACHE_URLS))
  );
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(
      keys.map((k) => (k !== CACHE_VERSION && k !== LAZY_CACHE) ? caches.delete(k) : Promise.resolve())
    )).then(() => self.clients.claim())
  );
}});

self.addEventListener('message', (event) => {{
  if (event.data && event.data.type === 'SKIP_WAITING') {{
    self.skipWaiting();
  }}
}});

self.addEventListener('fetch', (event) => {{
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // Strict same-origin guard: never cache or proxy cross-origin requests
  if (url.origin !== self.location.origin) return;

  const isLazyAsset = url.pathname.includes('/assets/cards/') || url.pathname.includes('/assets/lookbooks/');
  if (isLazyAsset) {{
    event.respondWith(
      caches.open(LAZY_CACHE).then((cache) =>
        cache.match(req).then((cached) => cached || fetch(req).then((resp) => {{
          if (resp && resp.status === 200) cache.put(req, resp.clone());
          return resp;
        }}))
      )
    );
    return;
  }}

  event.respondWith(
    caches.match(req, {{ ignoreSearch: true }}).then((cached) => {{
      const netFetch = fetch(req).then((resp) => {{
        if (resp && resp.status === 200) {{
          caches.open(CACHE_VERSION).then((c) => c.put(req, resp.clone()));
        }}
        return resp;
      }}).catch(() => cached);
      return cached || netFetch;
    }})
  );
}});
"""
    (web_dir / "sw.js").write_text(sw_js, encoding="utf-8")

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    licence = html_lib.escape(pol["LICENCE_LINE"])
    refund = html_lib.escape(pol["REFUND_SENTENCE"])

    app_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#1E1E1E">
<title>{brand} · All-in-One Offline App Hub</title>
<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" href="./icons/icon-192.png">
<link rel="apple-touch-icon" href="./icons/icon-192.png">
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:0.01ms !important; transition-duration:0.01ms !important; }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14.5px; line-height:1.5; padding-bottom:48px; overflow-x:hidden; }}
header {{ background:var(--white); border-bottom:1px solid var(--sand); padding:12px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:18px; font-weight:600; }}
.wrap {{ max-width:1020px; margin:0 auto; padding:18px 14px; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(24px,4.5vw,36px); margin:4px 0 8px; line-height:1.15; }}
h2 {{ font-family:'Playfair Display',Georgia,serif; font-size:21px; margin:20px 0 10px; border-bottom:1px solid var(--gold); padding-bottom:4px; }}
.hub-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr)); gap:12px; }}
.hub-card {{ background:var(--white); border:1px solid var(--gold); border-radius:12px; padding:14px; display:flex; flex-direction:column; justify-content:space-between; gap:10px; min-width:0; overflow-wrap:anywhere; }}
.hub-card h3 {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; margin:0 0 4px; }}
.hub-card p {{ margin:0; font-size:13px; color:var(--espresso); }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:13.5px; font-weight:600; padding:9px 14px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; text-align:center; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.btn-secondary {{ background:var(--sand); color:var(--ink); border-color:var(--gold); }}
.banner {{ background:var(--sand); border-left:3px solid var(--gold); padding:10px 14px; border-radius:6px; font-size:13px; margin:12px 0; }}
.banner a, footer a {{ color:var(--ink); font-weight:600; display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; padding:8px 12px; }}
.toast {{ position:fixed; bottom:16px; right:16px; background:var(--ink); color:var(--bg); border:2px solid var(--gold); padding:12px 16px; border-radius:12px; display:none; align-items:center; gap:10px; z-index:99; }}
.toast.show {{ display:flex; }}
.prompt-card {{ background:var(--white); border:1px solid var(--sand); border-radius:10px; padding:12px; margin-bottom:10px; min-width:0; }}
.prompt-card pre {{ white-space:pre-wrap; overflow-wrap:anywhere; word-break:break-word; max-width:100%; background:var(--bg); padding:8px; border-left:3px solid var(--gold); font-size:12px; margin:8px 0; }}
footer {{ max-width:1020px; margin:24px auto 0; padding:12px 14px; font-size:12px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
</style>
</head>
<body>
<header>
  <div class="brand">{brand} · Offline Kit App ({edition})</div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <button type="button" class="btn btn-gold" id="installPwaBtn" style="display:none;">Install App to Phone</button>
    <a class="btn btn-secondary" href="../whats-new/">What’s New in v2</a>
    <a class="btn btn-secondary" href="../help/">Help</a>
  </div>
</header>

<main class="wrap">
  <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.13em;color:var(--espresso);font-weight:700;">One-Link Offline Styling Hub · Zero Uploads</div>
  <h1>{prod}</h1>
  <div class="banner">
    <strong>Device Storage Note:</strong> All tools run locally on your device and photos never leave your browser. Mobile browsers can clear local storage after extended inactivity—use <strong>Export JSON</strong> inside <a href="../draping-studio/?tool=mypalette" style="color:var(--ink);font-weight:700;">My Palette</a> to keep a permanent backup file.
  </div>

  <h2>1. Interactive On-Device Tools</h2>
  <div class="hub-grid">
    <article class="hub-card"><div><h3>Digital Draping Studio</h3><p>Compare metals, inclusive calibration drapes, and all 16 palettes ({counts['colours_per_season']} colours each) with Lighting Fix &amp; Hex Sampler.</p></div><a class="btn" href="../draping-studio/">Open Studio &rarr;</a></article>
    <article class="hub-card"><div><h3>Settle-It Split Mode</h3><p>Split your selfie vertically down the middle to resolve close sister seasons across 3 drape pairs.</p></div><a class="btn btn-gold" href="../draping-studio/?tool=settle">Open Settle-It &rarr;</a></article>
    <article class="hub-card"><div><h3>Garment Colour Match</h3><p>Tap any clothing photo or enter a hex code for instant CIEDE2000 palette harmony &amp; top-3 season matches.</p></div><a class="btn" href="../draping-studio/?tool=match">Open Colour Match &rarr;</a></article>
    <article class="hub-card"><div><h3>Multi-Photo Closet Audit</h3><p>Batch-score 10–30 closet items on a local worker thread, export a score card, and find wardrobe gaps.</p></div><a class="btn" href="../draping-studio/?tool=closet">Open Closet Audit &rarr;</a></article>
    <article class="hub-card"><div><h3>My Palette &amp; Personal PDF</h3><p>Manage saved results (max 20), export/import JSON, and print a 2-page Personal Palette PDF.</p></div><a class="btn btn-secondary" href="../draping-studio/?tool=mypalette">Open My Palette &rarr;</a></article>
    <article class="hub-card"><div><h3>Gift Voucher Studio</h3><p>Create a personalised 4:5 greeting image or printable 5&times;7&quot; card for a separate gift copy.</p></div><a class="btn btn-secondary" href="../gift-studio/">Open Gift Studio &rarr;</a></article>
  </div>

  <h2>2. {counts['pocket_cards']} Quick &amp; Full Pocket Cards + {counts['lookbooks']} {counts['lookbook_pages']}-Page Lookbooks + Guides</h2>
  <div style="margin-bottom:10px;">
    <label style="font-weight:600;">Select season to view cards, lookbook &amp; hair/makeup/gem guides:
      <select id="hubSeasonSelect" style="min-height:44px;max-width:100%;padding:8px 12px;font-size:14px;border-radius:8px;border:1px solid var(--ink);background:var(--white);"></select>
    </label>
  </div>
  <div id="hubSeasonMount" class="hub-card"></div>

  <h2>3. 12-Prompt AI Stylist Vault (1-Click Copy · Share Hex Codes, Not Your Face)</h2>
  <div id="hubPromptsMount"></div>
</main>

<div class="toast" id="swUpdateToast" role="status" aria-live="polite">
  <span>A new offline version of the kit is ready.</span>
  <button type="button" class="btn btn-gold" id="swReloadBtn" style="min-height:44px;padding:6px 14px;">Update Now</button>
</div>

<footer>
  <p>{licence}<br>{refund}</p>
  <nav aria-label="Footer navigation">
    <a href="../free-taster/">Free Taster</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<script>
const SEASONS = {json.dumps([{"season_name": s["season_name"], "crosswalk_12": s["crosswalk_12"]} for s in seasons], ensure_ascii=False)};
const GUIDES = {json.dumps(guides, ensure_ascii=False)};
const PROMPTS = {json.dumps(prompts, ensure_ascii=False)};

function crosswalkDistinct(seasonName, cw) {{
  const c = String(cw || '').replace(/\\s*\\(12-Season Core\\)\\s*$/i, '').trim();
  return (!c || c.toLowerCase() === String(seasonName || '').trim().toLowerCase()) ? '' : c;
}}

const sel = document.getElementById('hubSeasonSelect');
const sMount = document.getElementById('hubSeasonMount');
SEASONS.forEach((s, idx) => {{
  const o = document.createElement('option');
  o.value = idx;
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  o.textContent = `${{String(idx + 1).padStart(2, '0')}}. ${{s.season_name}}${{cw ? ' (' + cw + ')' : ''}}`;
  sel.appendChild(o);
}});

function renderSeasonHub() {{
  const idx = +sel.value;
  const s = SEASONS[idx];
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  const prefix = `${{String(idx + 1).padStart(2, '0')}}_${{s.season_name.replace(/ /g, '_')}}`;
  const g = GUIDES[s.season_name];
  const gHtml = g ? `<div style="margin-top:10px;font-size:13px;color:var(--espresso);border-top:1px solid var(--sand);padding-top:8px;">
    <strong>Gems:</strong> ${{g.gems_accessories.gems.join(', ')}} &nbsp;|&nbsp; <strong>Metals:</strong> ${{g.gems_accessories.metal_finishes.join(', ')}}<br>
    <strong>Ask your colourist for:</strong> ${{g.hair.ask_your_colourist[0]}}<br>
    <strong>Outfit Board 1:</strong> ${{g.outfit_boards[0].colour_names.join(' · ')}}
  </div>` : '';
  sMount.innerHTML = `
    <div>
      <h3>${{s.season_name}}${{cw ? ` <span style="font-size:14px;font-weight:400;color:var(--espresso);">(${{cw}})</span>` : ''}}</h3>
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;">
        <a class="btn btn-gold" href="../assets/cards/${{prefix}}_Pocket_Card.png" download>Quick Card (22 Shades PNG)</a>
        <a class="btn" href="../assets/cards/${{prefix}}_Full_Card.png" download>Full Card (40 Shades PNG)</a>
        <a class="btn btn-secondary" href="../assets/lookbooks/${{prefix}}_Cheat_Sheet.pdf" target="_blank" rel="noopener">Open {counts['lookbook_pages']}-Page A4 Lookbook (PDF)</a>
      </div>
      ${{gHtml}}
    </div>`;
}}
sel.addEventListener('change', renderSeasonHub);
renderSeasonHub();

const pMount = document.getElementById('hubPromptsMount');
pMount.innerHTML = PROMPTS.map((p, i) => `
  <div class="prompt-card">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
      <strong>${{p.title}}</strong>
      <button type="button" class="btn btn-secondary" data-copy-p="${{i}}">Copy Prompt</button>
    </div>
    <div style="font-size:12.5px;color:var(--espresso);margin-top:4px;">${{p.when_to_use}}</div>
    <pre>${{p.template.replace(/&/g,'&amp;').replace(/</g,'&lt;')}}</pre>
  </div>`).join('');
pMount.querySelectorAll('[data-copy-p]').forEach(btn => btn.addEventListener('click', () => {{
  const txt = PROMPTS[+btn.dataset.copyP].template;
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt);
  btn.textContent = 'Copied!';
  setTimeout(() => {{ btn.textContent = 'Copy Prompt'; }}, 1500);
}}));

// PWA Install prompt + Versioned Service Worker registration (HTTPS or localhost)
let deferredPrompt = null;
window.addEventListener('beforeinstallprompt', (e) => {{
  e.preventDefault();
  deferredPrompt = e;
  const ib = document.getElementById('installPwaBtn');
  ib.style.display = 'inline-flex';
  ib.onclick = async () => {{ if (deferredPrompt) {{ deferredPrompt.prompt(); deferredPrompt = null; ib.style.display = 'none'; }} }};
}});

if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
  navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).then((reg) => {{
    if (reg.waiting) {{
      document.getElementById('swUpdateToast').classList.add('show');
    }}
    reg.addEventListener('updatefound', () => {{
      const nw = reg.installing;
      if (!nw) return;
      nw.addEventListener('statechange', () => {{
        if (nw.state === 'installed' && navigator.serviceWorker.controller) {{
          document.getElementById('swUpdateToast').classList.add('show');
        }}
      }});
    }});
    document.getElementById('swReloadBtn').addEventListener('click', () => {{
      if (reg.waiting) reg.waiting.postMessage({{ type: 'SKIP_WAITING' }});
      window.location.reload();
    }});
  }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
    (app_dir / "index.html").write_text(app_html, encoding="utf-8")
    return {
        "enabled": True,
        "cache_version": cache_ver,
        "precache_bytes": precache_bytes,
        "lazy_cards": len(card_files),
        "lazy_lookbooks": len(lb_files),
    }


if __name__ == "__main__":
    res = build_pwa()
    print(f"F10 PWA built: {res}")
