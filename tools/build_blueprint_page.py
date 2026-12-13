#!/usr/bin/env python3
"""
Module 2 Generator: Personal Colour & Beauty Blueprint (`tools/build_blueprint_page.py`)
Outputs `dist/deploy_web/blueprint/index.html`.
Connects to `js/shared_store.js` (`glowup.v3.profile` & `glowup.v2.results`), embeds all 16 seasons,
guides, and 12 outfit combinations per season (`data/blueprint_16_seasons.json`), supports One-Page
vs. Detailed report views, A4 printing, 1080x1620 Digital Swatch Sheet PNG download, and same-origin
Quick/Full Card + 2-Page Lookbook downloads.
Zero external requests; >= 44x44 px touch targets; 0 prohibited claims.
"""
from __future__ import annotations

import html as html_lib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from build_web_studios import RUNNER_UP_MAP, load_policy_tokens  # noqa: E402


def build_blueprint_page(root: Path = ROOT) -> Path:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides = json.loads((root / "data" / "season_guides.json").read_text(encoding="utf-8"))
    bp_path = root / "data" / "blueprint_16_seasons.json"
    if not bp_path.exists():
        from build_blueprint_data import build_blueprint_data
        build_blueprint_data(root)
    blueprint_data = json.loads(bp_path.read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)

    clean_seasons: List[Dict[str, Any]] = []
    for s in seasons:
        cs = dict(s)
        cs["caution_colors"] = cs.pop("avoid_colors", [])
        hd = dict(cs.get("hair_directions", {}))
        if "avoid" in hd:
            hd["caution"] = hd.pop("avoid")
        cs["hair_directions"] = hd
        cs["runner_up"] = RUNNER_UP_MAP.get(s["season_name"], "True Spring")
        clean_seasons.append(cs)

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    licence_line = html_lib.escape(pol["LICENCE_LINE"])
    refund_sentence = html_lib.escape(pol["REFUND_SENTENCE"])

    out_dir = root / "dist" / "deploy_web" / "blueprint"
    out_dir.mkdir(parents=True, exist_ok=True)

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Personal Colour &amp; Beauty Blueprint · {brand} ({edition})</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; --radius:14px; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:0.01ms !important; transition-duration:0.01ms !important; }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14.5px; line-height:1.5; padding-bottom:48px; overflow-x:hidden; }}
header.topbar {{ background:var(--white); border-bottom:1px solid var(--sand); padding:10px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; font-weight:600; color:var(--ink); text-decoration:none; display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; }}
.wrap {{ max-width:1020px; margin:0 auto; padding:18px 14px; }}
.kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.13em; color:var(--espresso); font-weight:700; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(24px,4.5vw,36px); margin:4px 0 8px; line-height:1.15; }}
h2 {{ font-family:'Playfair Display',Georgia,serif; font-size:21px; margin:20px 0 10px; border-bottom:1px solid var(--gold); padding-bottom:4px; }}
h3 {{ font-size:16px; margin:14px 0 6px; }}
.card {{ background:var(--white); border:1px solid var(--sand); border-radius:var(--radius); padding:16px; margin-bottom:14px; }}
.callout {{ background:var(--sand); border-left:4px solid var(--gold); border-radius:10px; padding:12px 15px; margin:12px 0; font-size:13.5px; }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:13.5px; font-weight:600; padding:9px 15px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; gap:6px; text-align:center; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.btn-secondary {{ background:var(--sand); color:var(--ink); border-color:var(--gold); }}
.select-ctrl {{ min-height:44px; min-width:44px; width:100%; max-width:100%; padding:8px 12px; font-size:14px; border-radius:8px; border:1px solid var(--ink); background:var(--white); color:var(--ink); font-family:inherit; }}
.pill-row {{ display:flex; flex-wrap:wrap; gap:6px; margin:10px 0; }}
.pill {{ border:1px solid var(--gold); background:var(--bg); color:var(--ink); font-family:inherit; font-size:13px; font-weight:600; padding:8px 13px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; }}
.pill.active {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.swatch-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,148px),1fr)); gap:8px; margin:8px 0 14px; }}
.sw-btn {{ appearance:none; border:1px solid var(--sand); background:var(--white); border-radius:10px; padding:8px; text-align:left; cursor:pointer; font-family:inherit; min-height:84px; min-width:44px; display:flex; flex-direction:column; justify-content:space-between; }}
.sw-bar {{ width:100%; height:42px; border-radius:6px; border:1px solid rgba(30,30,30,0.2); margin-bottom:6px; }}
.sw-name {{ font-size:12.5px; font-weight:700; color:var(--ink); display:block; }}
.sw-hex {{ font-size:12px; color:var(--espresso); font-family:monospace; }}
.combo-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr)); gap:12px; }}
.combo-card {{ background:var(--bg); border:1px solid var(--gold); border-radius:12px; padding:13px; display:flex; flex-direction:column; gap:8px; }}
.combo-strip {{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; }}
.combo-chip {{ background:var(--white); border:1px solid var(--sand); border-radius:8px; padding:6px; font-size:12px; text-align:center; }}
.combo-dot {{ width:100%; height:36px; border-radius:5px; border:1px solid rgba(30,30,30,0.2); margin-bottom:4px; }}
.grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
.sr-only {{ position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); border:0; }}
body.mode-onepage .detailed-only {{ display:none !important; }}
footer.site-foot {{ max-width:1020px; margin:24px auto 0; padding:14px; font-size:12.5px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer.site-foot nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
footer.site-foot a {{ color:var(--ink); font-weight:600; padding:10px 14px; min-height:44px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; }}
@media (max-width:700px) {{ .grid-2 {{ grid-template-columns:1fr; }} .combo-strip {{ grid-template-columns:repeat(2,1fr); }} }}
@media print {{
  @page {{ size: A4 portrait; margin: 10mm; }}
  header.topbar, .no-print, footer.site-foot {{ display:none !important; }}
  body, .wrap, .card {{ background:#FFFFFF !important; border:none !important; padding:0 !important; margin:0 !important; }}
  .sw-bar, .combo-dot {{ print-color-adjust:exact; -webkit-print-color-adjust:exact; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="../app/">{brand} · Colour &amp; Beauty Blueprint</a>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <a class="btn btn-secondary" href="../draping-studio/">Draping Studio</a>
    <a class="btn btn-secondary" href="../planner/">Wardrobe &amp; Planner</a>
    <a class="btn btn-secondary" href="../app/">Dashboard</a>
  </div>
</header>

<div id="bpLive" class="sr-only" aria-live="polite" aria-atomic="true"></div>

<main class="wrap">
  <section class="card no-print" aria-labelledby="bpIntroTitle">
    <div class="kicker">Module 02 · Personal Colour &amp; Beauty Blueprint</div>
    <h1 id="bpIntroTitle">Turn your colour direction into outfits, metals &amp; beauty</h1>
    <p style="margin:4px 0 10px;color:var(--espresso);">
      <strong>Purpose:</strong> Your practical personal reference connecting your saved colour direction to signature clothes, useful neutrals, jewellery metals, makeup &amp; hair colour families, and 12 ready-to-wear outfit combinations.
      <strong>Instructions:</strong> Confirm or switch your season below, tap any swatch to copy its HEX code, switch between the One-Page Reference and Detailed Guide, and download or print your personal sheets.
    </p>
    <div id="profileSyncBanner" class="callout" style="margin:8px 0;"></div>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;min-width:0;max-width:100%;">
      <label style="font-weight:700;display:flex;flex-wrap:wrap;align-items:center;gap:8px;min-width:0;max-width:100%;flex:1 1 240px;">
        <span>Active Blueprint Season:</span>
        <select id="bpSeasonSelect" class="select-ctrl" aria-label="Choose season for blueprint"></select>
      </label>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button type="button" class="btn btn-gold" id="saveSeasonToProfileBtn">Save as My Profile Direction</button>
        <button type="button" class="btn btn-secondary" id="modeOnePageBtn" aria-pressed="false">One-Page Reference View</button>
        <button type="button" class="btn btn-secondary" id="printBlueprintBtn">Print / Save PDF</button>
        <button type="button" class="btn" id="downloadSwatchesPngBtn">Download Digital Swatches (PNG)</button>
      </div>
    </div>
  </section>

  <div id="blueprintMount"></div>

  <section class="card no-print" aria-labelledby="nextStepTitle">
    <h2 id="nextStepTitle" style="margin-top:0;">Next Recommended Step &amp; Troubleshooting</h2>
    <div class="grid-2">
      <div>
        <p style="margin:0 0 10px;color:var(--espresso);">Ready to test an item in your closet or an online store screenshot against this 40-shade blueprint?</p>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">
          <a class="btn btn-gold" href="../draping-studio/?tool=match">Next: Colour Match &amp; Buy-or-Skip &rarr;</a>
          <a class="btn btn-secondary" href="../planner/?tab=capsule">Build My Capsule Wardrobe &rarr;</a>
        </div>
      </div>
      <div style="font-size:13px;color:var(--espresso);">
        <strong>Need help?</strong> If you are torn between your primary direction and close sister season, focus first on shared neutrals and core shades, or re-test in <a href="../draping-studio/?tool=settle" style="color:var(--ink);font-weight:700;display:inline-flex;align-items:center;min-height:44px;padding:0 6px;">Settle-It Split Mode</a> near a daylight window.
      </div>
    </div>
  </section>
</main>

<footer class="site-foot">
  <p>{licence_line}<br>{refund_sentence}</p>
  <nav aria-label="Footer navigation">
    <a href="../app/">App Hub</a>
    <a href="../draping-studio/">Draping Studio</a>
    <a href="../planner/">Wardrobe &amp; Occasions</a>
    <a href="../gift-studio/">Gift Studio</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<canvas id="bpSwatchCanvas" width="1080" height="1620" hidden></canvas>

<script src="../js/color_science.js"></script>
<script src="../js/shared_store.js"></script>
<script>
const SEASONS = {json.dumps(clean_seasons, ensure_ascii=False)};
const GUIDES = {json.dumps(guides, ensure_ascii=False)};
const BLUEPRINT = {json.dumps(blueprint_data, ensure_ascii=False)};
const BRAND_HEAD = {json.dumps(cfg["brand_name"].upper() + " · " + cfg["edition_label"].upper())};

const sharedStore = window.GlowShared ? window.GlowShared.createSharedStore() : null;
let state = {{
  seasonIdx: 0,
  comboFilter: 'All',
  onePageMode: false
}};

function crosswalkDistinct(seasonName, cw) {{
  const c = String(cw || '').replace(/\\s*\\(12-Season Core\\)\\s*$/i, '').trim();
  return (!c || c.toLowerCase() === String(seasonName || '').trim().toLowerCase()) ? '' : c;
}}

function announce(msg) {{
  const el = document.getElementById('bpLive');
  if (el) el.textContent = msg;
}}

// Resolve initial season from URL ?season=, Shared Style Profile, or latest glowup.v2.results
(function initSeasonSelection() {{
  const qp = new URLSearchParams(window.location.search);
  const qSeason = qp.get('season');
  if (qSeason) {{
    const qi = SEASONS.findIndex(s => s.season_name.toLowerCase() === qSeason.toLowerCase() || s.season_id === qSeason.toLowerCase());
    if (qi >= 0) {{ state.seasonIdx = qi; return; }}
  }}
  if (sharedStore) {{
    const prof = sharedStore.loadProfile();
    if (prof.status === 'ok' && prof.profile && prof.profile.colour && prof.profile.colour.primarySeason) {{
      const pi = SEASONS.findIndex(s => s.season_name === prof.profile.colour.primarySeason);
      if (pi >= 0) {{ state.seasonIdx = pi; return; }}
    }}
    const res = sharedStore.readColourResults();
    if (res.length > 0) {{
      const ri = SEASONS.findIndex(s => s.season_name === res[0].season);
      if (ri >= 0) {{ state.seasonIdx = ri; return; }}
    }}
  }}
}})();

const sel = document.getElementById('bpSeasonSelect');
SEASONS.forEach((s, i) => {{
  const opt = document.createElement('option');
  opt.value = i;
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  opt.textContent = `${{String(i + 1).padStart(2, '0')}}. ${{s.season_name}}${{cw ? ' (' + cw + ')' : ''}}`;
  sel.appendChild(opt);
}});
sel.value = state.seasonIdx;

function renderSwatchButtons(arr, roleHint) {{
  return `<div class="swatch-grid">${{(arr || []).map(c => `
    <button type="button" class="sw-btn" data-copy-hex="${{c.hex.toUpperCase()}}" data-copy-name="${{c.name.replace(/"/g, '&quot;')}}" aria-label="Copy ${{c.name}} ${{c.hex}}">
      <div class="sw-bar" style="background:${{c.hex}}"></div>
      <div>
        <span class="sw-name">${{c.name}}</span>
        <span class="sw-hex">${{c.hex.toUpperCase()}}${{roleHint ? ' · ' + roleHint : ''}}</span>
      </div>
    </button>`).join('')}}</div>`;
}}

function renderSyncBanner() {{
  const banner = document.getElementById('profileSyncBanner');
  if (!banner || !sharedStore) return;
  const curS = SEASONS[state.seasonIdx];
  const prof = sharedStore.loadProfile();
  const savedPrimary = (prof.status === 'ok' && prof.profile && prof.profile.colour) ? prof.profile.colour.primarySeason : null;
  const savedAlt = (prof.status === 'ok' && prof.profile && prof.profile.colour) ? prof.profile.colour.alternativeSeason : null;
  const savedConf = (prof.status === 'ok' && prof.profile && prof.profile.colour) ? prof.profile.colour.confidence : null;
  if (savedPrimary === curS.season_name) {{
    banner.innerHTML = `<strong>Connected to your saved Personal Style Profile:</strong> Viewing your active direction <strong>${{savedPrimary}}</strong>${{savedAlt ? ' (Alternative / close sister: ' + savedAlt + ')' : ''}}${{savedConf ? ' · Confidence: ' + savedConf : ''}}.`;
  }} else if (savedPrimary) {{
    banner.innerHTML = `<strong>Browsing preview:</strong> Viewing <strong>${{curS.season_name}}</strong> (your profile is currently set to <strong>${{savedPrimary}}</strong>). Click <em>Save as My Profile Direction</em> if you want to switch.`;
  }} else {{
    const v2 = sharedStore.readColourResults();
    if (v2.length > 0) {{
      banner.innerHTML = `<strong>Shortlist detected (${{v2[0].season}}):</strong> Click <em>Save as My Profile Direction</em> to link <strong>${{curS.season_name}}</strong> across Shopping Match, Capsule Builder, Closet Audit, and Occasion Planner.`;
    }} else {{
      banner.innerHTML = `<strong>No saved profile direction yet:</strong> Explore any of the 16 blueprints below or start in the <a href="../draping-studio/" style="color:var(--ink);font-weight:700;display:inline-flex;align-items:center;min-height:44px;padding:0 6px;">Colour Discovery Studio</a>.`;
    }}
  }}
}}

function renderBlueprint() {{
  renderSyncBanner();
  const idx = state.seasonIdx;
  const s = SEASONS[idx];
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  const g = GUIDES[s.season_name];
  const bp = BLUEPRINT.seasons[s.season_name];
  const pg = BLUEPRINT.practical_guidance;
  const prefix = `${{String(idx + 1).padStart(2, '0')}}_${{s.season_name.replace(/ /g, '_')}}`;

  const categories = ['All', 'Everyday', 'Work', 'Casual', 'Occasion', 'Festive', 'Neutral + Accent'];
  const filteredCombos = bp.combinations.filter(c => state.comboFilter === 'All' || c.category === state.comboFilter);

  const filterPills = categories.map(cat => {{
    const cnt = cat === 'All' ? bp.combinations.length : bp.combinations.filter(x => x.category === cat).length;
    return `<button type="button" class="pill ${{state.comboFilter === cat ? 'active' : ''}}" data-combo-cat="${{cat}}">${{cat}} (${{cnt}})</button>`;
  }}).join('');

  const combosHtml = filteredCombos.map(cb => `
    <article class="combo-card">
      <div>
        <div class="kicker">${{cb.category}}</div>
        <strong style="font-size:15px;">${{cb.title}}</strong>
      </div>
      <div class="combo-strip">
        ${{cb.swatches.map(sw => `
          <div class="combo-chip">
            <div class="combo-dot" style="background:${{sw.hex}}"></div>
            <strong>${{sw.role}}</strong><br>
            <span>${{sw.name}}</span><br>
            <code>${{sw.hex}}</code>
          </div>`).join('')}}
      </div>
      <p style="margin:0;font-size:12.5px;color:var(--espresso);">${{cb.tip}}</p>
    </article>`).join('');

  const hairHtml = g.hair.shades.map(h => `
    <button type="button" class="sw-btn" data-copy-hex="${{h.hex.toUpperCase()}}" data-copy-name="${{h.name}}" aria-label="Copy hair tone ${{h.name}} ${{h.hex}}">
      <div class="sw-bar" style="background:${{h.hex}}"></div>
      <div>
        <span class="sw-name">${{h.name}}</span>
        <span class="sw-hex">${{h.hex.toUpperCase()}}</span>
        <span style="display:block;font-size:12px;color:var(--espresso);margin-top:2px;">${{h.note}}</span>
      </div>
    </button>`).join('');

  const makeupGroupHtml = (title, items) => `
    <div style="background:var(--bg);border:1px solid var(--sand);border-radius:10px;padding:12px;">
      <h3 style="margin:0 0 8px;">${{title}}</h3>
      ${{items.map(m => `
        <div style="display:flex;align-items:flex-start;gap:8px;margin-bottom:8px;">
          <span style="width:24px;height:24px;border-radius:6px;background:${{m.hex_example}};border:1px solid #1E1E1E;flex-shrink:0;margin-top:2px;"></span>
          <div style="font-size:13px;">
            <strong>${{m.name}}</strong> <code style="font-size:12px;">${{m.hex_example}}</code><br>
            <span style="color:var(--espresso);">${{m.note}}</span>
          </div>
        </div>`).join('')}}
    </div>`;

  document.getElementById('blueprintMount').innerHTML = `
    <article class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;">
        <div>
          <div class="kicker">Personal Colour &amp; Beauty Blueprint · ${{state.onePageMode ? 'One-Page Reference' : 'Detailed Guide'}}</div>
          <h2 style="border:none;margin:2px 0;font-size:28px;">${{s.season_name}}${{cw ? ` <span style="font-size:16px;font-weight:400;color:var(--espresso);">(${{cw}})</span>` : ''}}</h2>
          <p style="margin:2px 0;color:var(--espresso);font-weight:600;">${{s.tagline}} · ${{bp.traits.dimension_summary}}</p>
          <p style="margin:4px 0 0;font-size:13.5px;color:var(--espresso);">${{bp.traits.why_it_works}} Close sister direction to compare if borderline: <strong>${{s.runner_up}}</strong>. Any skin depth can suit any season.</p>
        </div>
        <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;">
          <a class="btn btn-gold" href="../assets/cards/${{prefix}}_Pocket_Card.png" download>Quick Card (22 PNG)</a>
          <a class="btn" href="../assets/cards/${{prefix}}_Full_Card.png" download>Full Card (40 PNG)</a>
          <a class="btn btn-secondary" href="../assets/lookbooks/${{prefix}}_Cheat_Sheet.pdf" target="_blank" rel="noopener">2-Page A4 Lookbook (PDF)</a>
        </div>
      </div>

      <h2>A. Personal Palette (40 Harmonised Shades + Metals)</h2>
      <p style="font-size:13px;color:var(--espresso);margin:0 0 8px;">Tap any colour chip to copy its HEX reference. Use Core and Accent shades near your collarbone, Neutrals for coats/trousers/shoes/bags, and test Caution shades away from your face or with a palette collar buffer.</p>

      <h3>12 Suggested Signature Colours (Core Palette)</h3>
      ${{renderSwatchButtons(s.core_colors, 'Signature')}}

      <h3>6 Classic Useful Neutrals (+ 2 Extended Neutrals)</h3>
      ${{renderSwatchButtons(s.power_neutrals.slice(0, 6), 'Classic Neutral')}}
      <div class="detailed-only">
        <h3>2 Extended Low-Chroma Wardrobe Neutrals</h3>
        ${{renderSwatchButtons(s.power_neutrals.slice(6, 8), 'Ext Neutral')}}
        <h3>8 Extended Core Colours</h3>
        ${{renderSwatchButtons(s.extended_core_colors, 'Extended')}}
      </div>

      <h3>8 Suggested Statement &amp; Accent Colours</h3>
      ${{renderSwatchButtons(s.accent_colors, 'Accent')}}

      <h3>4 Colours to Test Carefully (Style With Caution — Buffer Near Face)</h3>
      ${{renderSwatchButtons(s.caution_colors, 'Test Carefully')}}

      <div class="callout">
        <strong>Metal, Jewellery &amp; Eyewear Direction:</strong><br>
        <strong>Best Metals:</strong> ${{g.gems_accessories.metal_finishes.join(' · ')}} (Core quick-check: ${{s.best_metals.join(' · ')}})<br>
        <strong>Gemstone &amp; Bead Families:</strong> ${{g.gems_accessories.gems.join(', ')}}<br>
        <strong>Eyewear Frames &amp; Neckwear:</strong> ${{g.gems_accessories.frames_scarves.join(' · ')}}
      </div>
    </article>

    <article class="card">
      <h2>B. Beauty &amp; Hair Guidance (Shade Families Only)</h2>
      <p style="font-size:13px;color:var(--espresso);margin:0 0 10px;">
        <strong>Base &amp; General Makeup Harmony:</strong> Foundation/concealer undertone should match your real neck and jawline in daylight (general season family: <em>${{s.makeup_guide.foundation}}</em>; everyday lip: <em>${{s.makeup_guide.lip.everyday}}</em>; bold lip: <em>${{s.makeup_guide.lip.bold}}</em>; cheek: <em>${{s.makeup_guide.blush}}</em>; eye: <em>${{s.makeup_guide.eyeshadow}}</em>). We never invent commercial product SKUs or claim an unseen cosmetic shade will match without testing on your skin.
      </p>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:12px;">
        ${{makeupGroupHtml('Lip Colour Families (4)', g.makeup.lip)}}
        ${{makeupGroupHtml('Blush Colour Families (3)', g.makeup.blush)}}
        ${{makeupGroupHtml('Eye Colour Guidance (3)', g.makeup.eye)}}
      </div>

      <div class="detailed-only">
        <h3>8 Hair-Colour Directions (Zero Chemical Formulas)</h3>
        <div class="swatch-grid">${{hairHtml}}</div>
        <div class="grid-2" style="margin-top:8px;font-size:13px;">
          <div class="callout" style="margin:0;">
            <strong>What to Discuss With Your Colourist:</strong>
            <ul style="margin:6px 0 0;padding-left:18px;">${{g.hair.ask_your_colourist.map(x => `<li>${{x}}</li>`).join('')}}</ul>
          </div>
          <div class="callout" style="margin:0;">
            <strong>Hair Tones to Test Carefully:</strong>
            <ul style="margin:6px 0 0;padding-left:18px;">${{g.hair.test_with_caution.map(x => `<li>${{x}}</li>`).join('')}}</ul>
          </div>
        </div>
      </div>

      <div class="callout" style="margin-top:12px;">
        <strong>How to Assess Makeup &amp; Beauty Shades in Person:</strong>
        <ul style="margin:6px 0 0;padding-left:18px;">
          ${{pg.beauty_testing_in_person.map(line => `<li>${{line}}</li>`).join('')}}
        </ul>
      </div>
    </article>

    <article class="card">
      <h2>C. 12 Usable Outfit Colour Combinations (${{s.season_name}})</h2>
      <div class="pill-row no-print" role="group" aria-label="Filter outfit combinations by occasion">
        ${{filterPills}}
      </div>
      <div class="combo-grid">${{combosHtml}}</div>
    </article>

    <article class="card detailed-only">
      <h2>D. Practical Shopping, Texture, Lighting &amp; HEX Guidance</h2>
      <div class="grid-2" style="font-size:13.5px;">
        <div style="background:var(--bg);padding:12px;border-radius:10px;border:1px solid var(--sand);">
          <h3 style="margin-top:0;">1. How to Use Your Palette When Shopping</h3>
          <ul style="margin:0;padding-left:18px;">${{pg.shopping_with_palette.map(x => `<li>${{x}}</li>`).join('')}}</ul>
        </div>
        <div style="background:var(--bg);padding:12px;border-radius:10px;border:1px solid var(--sand);">
          <h3 style="margin-top:0;">2. How Fabric Texture Shifts Colour</h3>
          <ul style="margin:0;padding-left:18px;">${{pg.fabric_texture_effects.map(x => `<li>${{x}}</li>`).join('')}}</ul>
        </div>
        <div style="background:var(--bg);padding:12px;border-radius:10px;border:1px solid var(--sand);">
          <h3 style="margin-top:0;">3. How Lighting Changes Perceived Colour</h3>
          <ul style="margin:0;padding-left:18px;">${{pg.lighting_effects.map(x => `<li>${{x}}</li>`).join('')}}</ul>
        </div>
        <div style="background:var(--bg);padding:12px;border-radius:10px;border:1px solid var(--sand);">
          <h3 style="margin-top:0;">4. Why HEX Codes Cannot Promise a Fabric Match</h3>
          <ul style="margin:0;padding-left:18px;">${{pg.hex_limitations.map(x => `<li>${{x}}</li>`).join('')}}</ul>
        </div>
      </div>
    </article>
  `;

  document.querySelectorAll('[data-copy-hex]').forEach(btn => btn.addEventListener('click', () => {{
    const hx = btn.dataset.copyHex;
    const nm = btn.dataset.copyName;
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(`${{nm}} ${{hx}}`).catch(() => {{}});
    }}
    announce(`Copied ${{nm}} ${{hx}}`);
    const hexSpan = btn.querySelector('.sw-hex');
    if (hexSpan) {{
      const prev = hexSpan.textContent;
      hexSpan.textContent = 'Copied ' + hx + '!';
      setTimeout(() => {{ hexSpan.textContent = prev; }}, 1200);
    }}
  }}));

  document.querySelectorAll('[data-combo-cat]').forEach(btn => btn.addEventListener('click', () => {{
    state.comboFilter = btn.dataset.comboCat;
    renderBlueprint();
  }}));
}}

sel.addEventListener('change', () => {{
  state.seasonIdx = +sel.value;
  renderBlueprint();
}});

document.getElementById('saveSeasonToProfileBtn').addEventListener('click', () => {{
  if (!sharedStore) return;
  const s = SEASONS[state.seasonIdx];
  const bp = BLUEPRINT.seasons[s.season_name];
  const r = sharedStore.updateProfile({{
    colour: {{
      primarySeason: s.season_name,
      alternativeSeason: s.runner_up,
      undertone: bp.traits.undertone_key,
      depth: bp.traits.depth_key,
      chroma: bp.traits.chroma_key,
      contrast: bp.traits.contrast_key,
      confidence: 'Leaning'
    }}
  }});
  if (r.ok) {{
    renderSyncBanner();
    announce(`Saved ${{s.season_name}} to your Personal Style Profile.`);
  }}
}});

document.getElementById('modeOnePageBtn').addEventListener('click', (e) => {{
  state.onePageMode = !state.onePageMode;
  document.body.classList.toggle('mode-onepage', state.onePageMode);
  e.currentTarget.setAttribute('aria-pressed', state.onePageMode ? 'true' : 'false');
  e.currentTarget.textContent = state.onePageMode ? 'Show Detailed Guide View' : 'One-Page Reference View';
  renderBlueprint();
}});

document.getElementById('printBlueprintBtn').addEventListener('click', () => {{ window.print(); }});

document.getElementById('downloadSwatchesPngBtn').addEventListener('click', () => {{
  const s = SEASONS[state.seasonIdx];
  const cv = document.getElementById('bpSwatchCanvas');
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#FAF7F2'; ctx.fillRect(0, 0, 1080, 1620);
  ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 4; ctx.strokeRect(32, 32, 1016, 1556);
  ctx.fillStyle = '#4A423B'; ctx.font = '700 20px "DM Sans", sans-serif';
  ctx.fillText(BRAND_HEAD + ' · PERSONAL COLOUR & BEAUTY BLUEPRINT', 68, 86);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 50px "Playfair Display", Georgia, serif';
  ctx.fillText(s.season_name, 68, 142);
  ctx.fillStyle = '#4A423B'; ctx.font = '400 21px "DM Sans", sans-serif';
  ctx.fillText(`${{s.tagline}} · Metals: ${{s.best_metals.join(' / ')}} · Close sister: ${{s.runner_up}}`, 68, 178, 944);

  const all40 = [].concat(s.core_colors, s.extended_core_colors || [], s.accent_colors || [], s.power_neutrals, s.caution_colors || []);
  all40.forEach((c, idx) => {{
    const col = idx % 4, row = Math.floor(idx / 4);
    const x = 68 + col * 240, y = 212 + row * 126;
    ctx.fillStyle = c.hex; ctx.fillRect(x, y, 224, 74);
    ctx.strokeStyle = 'rgba(30,30,30,0.22)'; ctx.lineWidth = 1; ctx.strokeRect(x, y, 224, 74);
    ctx.fillStyle = '#1E1E1E'; ctx.font = '600 17px "DM Sans", sans-serif';
    ctx.fillText(c.name, x, y + 95, 224);
    ctx.fillStyle = '#4A423B'; ctx.font = '400 15px "DM Sans", sans-serif';
    ctx.fillText(c.hex.toUpperCase(), x, y + 114);
  }});
  ctx.fillStyle = '#4A423B'; ctx.font = '500 18px "DM Sans", sans-serif';
  ctx.fillText('Self-guided digital swatch reference — verify textiles & cosmetics in natural daylight.', 68, 1545, 944);

  const a = document.createElement('a');
  a.download = `${{s.season_id}}_digital_blueprint_swatches.png`;
  a.href = cv.toDataURL('image/png');
  a.click();
}});

renderBlueprint();
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
  navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
    out_file = out_dir / "index.html"
    out_file.write_text(html, encoding="utf-8")
    return out_file


if __name__ == "__main__":
    p = build_blueprint_page()
    print(f"Built Module 2 Blueprint page: {p}")
