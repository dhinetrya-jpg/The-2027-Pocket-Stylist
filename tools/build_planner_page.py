#!/usr/bin/env python3
"""
Modules 4, 5, 6 & 7 Interactive Studio Generator (`tools/build_planner_page.py`)
Outputs `dist/deploy_web/planner/index.html`:
  - Tab 1 (`capsule`): Module 5 — Guided Capsule Wardrobe Builder
  - Tab 2 (`closet`):  Module 6A — Closet Audit Inventory, Duplicate Check, Gaps & Cost-Per-Wear
  - Tab 3 (`impulse`): Module 6B — Impulse Shield (7-Question Reflection & 24h/48h Pause Timer)
  - Tab 4 (`occasions`): Module 7 — Personal Style & Occasion Planner (13 Occasions, 3 Options Each)
  - Tab 5 (`prompts`): Module 4 — Enriched 12-Prompt AI Stylist Vault & Editable AI Style Profile Copier
100% On-Device · Connected via `js/shared_store.js` · Zero External Requests · >= 44x44px Targets.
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


def build_planner_page(root: Path = ROOT) -> Path:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides = json.loads((root / "data" / "season_guides.json").read_text(encoding="utf-8"))
    prompts = json.loads((root / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
    thresholds = json.loads((root / "config" / "thresholds.json").read_text(encoding="utf-8"))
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
    drive_url = html_lib.escape(cfg["google_drive_bundle_url"])
    sheet_url = html_lib.escape(cfg["google_sheet_copy_url"])
    notion_url = html_lib.escape(cfg["notion_prompt_vault_url"])
    licence_line = html_lib.escape(pol["LICENCE_LINE"])
    refund_sentence = html_lib.escape(pol["REFUND_SENTENCE"])

    out_dir = root / "dist" / "deploy_web" / "planner"
    out_dir.mkdir(parents=True, exist_ok=True)

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Capsule, Closet, Occasion &amp; AI Prompt Studio · {brand} ({edition})</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; --radius:14px; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:0.01ms !important; transition-duration:0.01ms !important; }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14.5px; line-height:1.5; padding-bottom:48px; overflow-x:hidden; }}
header.topbar {{ background:var(--white); border-bottom:1px solid var(--sand); padding:10px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; font-weight:600; color:var(--ink); text-decoration:none; display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; }}
.wrap {{ max-width:1040px; margin:0 auto; padding:16px 14px; }}
.kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.13em; color:var(--espresso); font-weight:700; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(23px,4.2vw,34px); margin:4px 0 6px; line-height:1.15; }}
h2 {{ font-family:'Playfair Display',Georgia,serif; font-size:21px; margin:16px 0 8px; border-bottom:1px solid var(--gold); padding-bottom:4px; }}
h3 {{ font-size:16px; margin:12px 0 6px; }}
.card {{ background:var(--white); border:1px solid var(--sand); border-radius:var(--radius); padding:16px; margin-bottom:14px; min-width:0; }}
.callout {{ background:var(--sand); border-left:4px solid var(--gold); border-radius:10px; padding:12px 15px; margin:10px 0; font-size:13.5px; }}
.tabs {{ display:flex; gap:6px; overflow-x:auto; padding-bottom:4px; margin-bottom:12px; }}
.tab-btn {{ flex:0 0 auto; border:1px solid var(--sand); background:var(--white); color:var(--espresso); font-family:inherit; font-size:13px; font-weight:600; padding:8px 14px; min-height:44px; min-width:44px; border-radius:10px; cursor:pointer; white-space:nowrap; }}
.tab-btn[aria-selected="true"] {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:13.5px; font-weight:600; padding:9px 15px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; gap:6px; text-align:center; }}
.btn:disabled {{ opacity:0.55; cursor:not-allowed; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.btn-secondary {{ background:var(--sand); color:var(--ink); border-color:var(--gold); }}
.ctrl {{ min-height:44px; width:100%; max-width:100%; padding:8px 11px; font-size:14px; border-radius:8px; border:1px solid var(--ink); background:var(--white); color:var(--ink); font-family:inherit; }}
textarea.ctrl {{ min-height:88px; resize:vertical; }}
input[type="checkbox"] {{ min-width:44px; min-height:44px; cursor:pointer; flex-shrink:0; }}
.form-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr)); gap:10px; margin:10px 0; }}
.field-lbl {{ font-weight:600; font-size:13px; display:flex; flex-direction:column; gap:4px; }}
.pill-row {{ display:flex; flex-wrap:wrap; gap:6px; margin:8px 0; }}
.pill {{ border:1px solid var(--gold); background:var(--bg); color:var(--ink); font-family:inherit; font-size:12.5px; font-weight:600; padding:8px 12px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; }}
.pill.active {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.item-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr)); gap:10px; margin-top:10px; }}
.item-box {{ background:var(--bg); border:1px solid var(--sand); border-radius:10px; padding:12px; display:flex; flex-direction:column; justify-content:space-between; gap:8px; min-width:0; overflow-wrap:anywhere; }}
.prompt-pre {{ white-space:pre-wrap; overflow-wrap:anywhere; word-break:break-word; background:var(--bg); padding:10px; border-left:3px solid var(--gold); border-radius:6px; font-size:12.5px; margin:8px 0; }}
details.sub-acc {{ background:var(--bg); border:1px solid var(--sand); border-radius:10px; padding:4px 12px; margin-top:8px; }}
details.sub-acc summary {{ cursor:pointer; font-weight:600; min-height:44px; min-width:44px; display:flex; align-items:center; font-size:13px; }}
.sr-only {{ position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); border:0; }}
footer.site-foot {{ max-width:1040px; margin:24px auto 0; padding:14px; font-size:12.5px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer.site-foot nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
footer.site-foot a {{ color:var(--ink); font-weight:600; padding:10px 14px; min-height:44px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; }}
@media print {{
  @page {{ size: A4 portrait; margin: 10mm; }}
  header.topbar, .tabs, .no-print, footer.site-foot {{ display:none !important; }}
  body, .wrap, .card {{ background:#FFFFFF !important; border:none !important; padding:0 !important; margin:0 !important; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="../app/">{brand} · Wardrobe, Occasion &amp; AI Studio</a>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <a class="btn btn-secondary" href="../draping-studio/">Draping &amp; Match</a>
    <a class="btn btn-secondary" href="../blueprint/">Colour Blueprint</a>
    <a class="btn btn-gold" href="../app/">Dashboard &amp; Report</a>
  </div>
</header>

<div id="plannerLive" class="sr-only" aria-live="polite" aria-atomic="true"></div>

<main class="wrap">
  <div class="no-print">
    <div class="kicker">Guided Self-Service Wardrobe &amp; Styling System · 100% On-Device</div>
    <h1>Plan your capsule, audit cost-per-wear, style occasions &amp; copy prompts</h1>
    <p style="margin:0 0 12px;color:var(--espresso);font-size:13.5px;">Connected to your saved colour direction and wardrobe on this device. Use any module in any order—nothing is locked behind mandatory forms.</p>
  </div>

  <div class="tabs" role="tablist" aria-label="Wardrobe and styling modules">
    <button type="button" class="tab-btn" role="tab" id="ptab-capsule" aria-selected="true" aria-controls="plannerPanel" tabindex="0" data-ptab="capsule">1. Capsule Builder</button>
    <button type="button" class="tab-btn" role="tab" id="ptab-closet" aria-selected="false" aria-controls="plannerPanel" tabindex="-1" data-ptab="closet">2. Closet Audit &amp; Cost-Per-Wear</button>
    <button type="button" class="tab-btn" role="tab" id="ptab-impulse" aria-selected="false" aria-controls="plannerPanel" tabindex="-1" data-ptab="impulse">3. Impulse Shield</button>
    <button type="button" class="tab-btn" role="tab" id="ptab-occasions" aria-selected="false" aria-controls="plannerPanel" tabindex="-1" data-ptab="occasions">4. Occasion Planner</button>
    <button type="button" class="tab-btn" role="tab" id="ptab-prompts" aria-selected="false" aria-controls="plannerPanel" tabindex="-1" data-ptab="prompts">5. AI Stylist &amp; Prompt Vault</button>
  </div>

  <div id="plannerPanel" role="tabpanel" aria-labelledby="ptab-capsule"></div>
</main>

<footer class="site-foot">
  <p>{licence_line}<br>{refund_sentence}</p>
  <nav aria-label="Footer navigation">
    <a href="../app/">App Hub</a>
    <a href="../draping-studio/">Draping Studio</a>
    <a href="../blueprint/">Colour Blueprint</a>
    <a href="../gift-studio/">Gift Studio</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<script src="../js/color_science.js"></script>
<script src="../js/shared_store.js"></script>
<script>
const SEASONS = {json.dumps(clean_seasons, ensure_ascii=False)};
const GUIDES = {json.dumps(guides, ensure_ascii=False)};
const PROMPTS = {json.dumps(prompts, ensure_ascii=False)};
const THRESHOLDS = {json.dumps(thresholds)};
const DRIVE_URL = {json.dumps(drive_url)};
const SHEET_URL = {json.dumps(sheet_url)};
const NOTION_URL = {json.dumps(notion_url)};

const store = window.GlowShared.createSharedStore();

function esc(s) {{
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}}
function announce(msg) {{
  const el = document.getElementById('plannerLive');
  if (el) el.textContent = msg;
}}

function resolveDefaultSeasonName() {{
  const prof = store.loadProfile();
  if (prof.status === 'ok' && prof.profile && prof.profile.colour && prof.profile.colour.primarySeason) return prof.profile.colour.primarySeason;
  const res = store.readColourResults();
  if (res.length > 0) return res[0].season;
  return 'True Spring';
}}

function getSeasonObj(name) {{
  return SEASONS.find(s => s.season_name === name) || SEASONS[0];
}}

const profInit = store.loadProfile();
const defaultCur = (profInit.status === 'ok' && profInit.profile && profInit.profile.budget && profInit.profile.budget.currency) ? profInit.profile.budget.currency : 'USD';
const defaultBud = (profInit.status === 'ok' && profInit.profile && profInit.profile.budget && profInit.profile.budget.amount !== null) ? String(profInit.profile.budget.amount) : '';

let pState = {{
  tab: 'capsule',
  seasonName: resolveDefaultSeasonName(),
  currency: defaultCur,
  // Capsule settings
  capLifestyle: 'Balanced work & casual',
  capWork: 'Smart-casual / flexible',
  capClimate: 'Four-season mild & layered',
  capStyle: 'Relaxed modern classics',
  capSizeTarget: 'flexible-18',
  capBudget: defaultBud,
  capCats: ['top', 'bottom', 'outerwear', 'dress', 'shoes', 'bag', 'accessory'],
  // Occasion settings
  occType: 'Work',
  occFormality: 'Smart-Casual',
  occClimate: 'Mild / Indoor',
  occStyle: 'Contemporary classics (culturally flexible)',
  occComfort: 'Walkable shoes & breathable layers',
  occBudgetMode: 'Closet-first ($0 priority)',
  occGenerated: null,
  // Prompts filter
  promptCat: 'All',
  aiProfileText: ''
}};

// Load persisted capsule settings if present
const existingCap = store.loadCapsule();
if (existingCap.status === 'ok' && existingCap.capsule && existingCap.capsule.settings) {{
  const cs = existingCap.capsule.settings;
  if (cs.seasonName) pState.seasonName = cs.seasonName;
  if (cs.lifestyle) pState.capLifestyle = cs.lifestyle;
  if (cs.work) pState.capWork = cs.work;
  if (cs.climate) pState.capClimate = cs.climate;
  if (cs.style) pState.capStyle = cs.style;
  if (cs.sizeTarget) pState.capSizeTarget = cs.sizeTarget;
  if (cs.budget !== undefined) pState.capBudget = String(cs.budget || '');
  if (Array.isArray(cs.cats) && cs.cats.length) pState.capCats = cs.cats;
}}

// Check URL query ?tab=
try {{
  const qp = new URLSearchParams(window.location.search);
  const qt = qp.get('tab');
  if (qt && ['capsule', 'closet', 'impulse', 'occasions', 'prompts'].includes(qt)) pState.tab = qt;
}} catch (_) {{}}

const tabBtns = Array.from(document.querySelectorAll('[data-ptab]'));
const panel = document.getElementById('plannerPanel');

function switchPlannerTab(tabId, focusBtn = false) {{
  pState.tab = tabId;
  const labels = {{
    capsule: 'Capsule Wardrobe Builder',
    closet: 'Closet Audit & Cost-Per-Wear',
    impulse: 'Impulse Shield',
    occasions: 'Personal Style & Occasion Planner',
    prompts: 'AI Stylist & Prompt Vault'
  }};
  store.recordProgress(tabId, labels[tabId] || 'Wardrobe Studio', `../planner/?tab=${{tabId}}`);
  tabBtns.forEach(b => {{
    const active = b.dataset.ptab === tabId;
    b.setAttribute('aria-selected', active ? 'true' : 'false');
    b.tabIndex = active ? 0 : -1;
    if (active) {{
      panel.setAttribute('aria-labelledby', b.id);
      if (focusBtn) b.focus();
    }}
  }});
  renderActiveTab();
}}

tabBtns.forEach((b, i) => {{
  b.addEventListener('click', () => switchPlannerTab(b.dataset.ptab, false));
  b.addEventListener('keydown', e => {{
    let ni = null;
    if (e.key === 'ArrowRight') ni = (i + 1) % tabBtns.length;
    else if (e.key === 'ArrowLeft') ni = (i - 1 + tabBtns.length) % tabBtns.length;
    if (ni !== null) {{ e.preventDefault(); switchPlannerTab(tabBtns[ni].dataset.ptab, true); }}
  }});
}});

function seasonOptionsHtml(selectedName) {{
  return SEASONS.map(s => `<option value="${{esc(s.season_name)}}" ${{s.season_name === selectedName ? 'selected' : ''}}>${{esc(s.season_name)}}</option>`).join('');
}}

// ============================================================================
// MODULE 5: GUIDED CAPSULE WARDROBE BUILDER
// ============================================================================
function generateCapsuleSuggestion() {{
  const s = getSeasonObj(pState.seasonName);
  const c = s.core_colors;
  const acc = s.accent_colors || c.slice(4, 10);
  const neu = s.power_neutrals;
  const ownedWardrobe = store.loadWardrobe().wardrobe.items.filter(x => x.owned);

  const sizeScale = pState.capSizeTarget === 'compact-12' ? 0.7 : (pState.capSizeTarget === 'extended-28' ? 1.3 : 1.0);
  const templates = [
    {{ cat: 'top', name: 'Everyday breathable base top / tee', qty: Math.max(1, Math.round(3 * sizeScale)), shade: neu[0] }},
    {{ cat: 'top', name: 'Face-framing signature blouse / shirt', qty: Math.max(1, Math.round(2 * sizeScale)), shade: c[0] }},
    {{ cat: 'top', name: 'Mid-weight knit or smart-casual top', qty: Math.max(1, Math.round(2 * sizeScale)), shade: c[1] }},
    {{ cat: 'bottom', name: 'Primary tailored trousers or dark skirt/denim', qty: Math.max(1, Math.round(2 * sizeScale)), shade: neu[5] }},
    {{ cat: 'bottom', name: 'Lighter or relaxed everyday bottom', qty: Math.max(1, Math.round(2 * sizeScale)), shade: neu[2] }},
    {{ cat: 'outerwear', name: 'Weather-ready coat, trench, or jacket', qty: 1, shade: neu[4] }},
    {{ cat: 'outerwear', name: 'Indoor blazer, cardigan, or overshirt', qty: Math.max(1, Math.round(2 * sizeScale)), shade: neu[1] }},
    {{ cat: 'dress', name: 'Versatile dress, jumpsuit, or cultural co-ord set', qty: Math.max(1, Math.round(2 * sizeScale)), shade: c[4] }},
    {{ cat: 'shoes', name: 'High-comfort daily walking shoe / loafer / boot', qty: 1, shade: neu[4] }},
    {{ cat: 'shoes', name: 'Smart or occasion footwear', qty: 1, shade: neu[2] }},
    {{ cat: 'bag', name: 'Everyday structured bag or backpack', qty: 1, shade: neu[3] }},
    {{ cat: 'accessory', name: 'Neckline scarf, belt, or signature eyewear/jewellery', qty: Math.max(1, Math.round(2 * sizeScale)), shade: acc[0] }}
  ].filter(t => pState.capCats.includes(t.cat));

  // Match against owned wardrobe so we celebrate existing clothes and never invent unnecessary buys
  const usedOwnedIds = new Set();
  const items = templates.map((t, idx) => {{
    const matchOwned = ownedWardrobe.find(w => w.category === t.cat && !usedOwnedIds.has(w.id));
    if (matchOwned) usedOwnedIds.add(matchOwned.id);
    return {{
      id: 'cap-' + (idx + 1) + '-' + Date.now().toString(36),
      category: t.cat,
      name: matchOwned ? `${{t.name}} (Owned: ${{matchOwned.name}})` : t.name,
      qty: t.qty,
      shadeName: t.shade.name,
      shadeHex: t.shade.hex.toUpperCase(),
      owned: Boolean(matchOwned),
      shoppingPriority: false
    }};
  }});

  const outfits = [
    `Work & Meetings: ${{neu[5].name}} bottom + ${{neu[0].name}} base top + ${{neu[4].name}} outer layer + ${{c[0].name}} collar accent`,
    `Smart Everyday: ${{c[0].name}} signature top + ${{neu[2].name}} bottom + ${{neu[4].name}} daily shoe + ${{neu[3].name}} bag`,
    `Relaxed Casual: ${{c[1].name}} knit + ${{neu[2].name}} relaxed bottom + ${{neu[1].name}} cardigan/overshirt`,
    `Travel & Layering: ${{neu[0].name}} breathable tee + ${{neu[5].name}} bottom + ${{neu[1].name}} mid-layer + ${{neu[4].name}} coat`,
    `Occasion & Dinner: ${{c[4].name}} dress/set + ${{neu[2].name}} smart shoe + ${{acc[0].name}} statement accent + ${{s.best_metals[0]}} jewellery`,
    `Festive & Cultural: ${{c[4].name}} primary silhouette + ${{acc[0].name}} scarf/border + ${{s.best_metals[0]}} finish`,
    `Minimalist Neutral Column: ${{neu[0].name}} top + ${{neu[2].name}} bottom + ${{neu[4].name}} coat + ${{acc[0].name}} accessory pop`,
    `Transitional Weather: ${{c[0].name}} shirt layered under ${{c[1].name}} knit + ${{neu[5].name}} trousers`
  ];

  const saved = store.saveCapsule({{
    settings: {{
      seasonName: pState.seasonName,
      lifestyle: pState.capLifestyle,
      work: pState.capWork,
      climate: pState.capClimate,
      style: pState.capStyle,
      sizeTarget: pState.capSizeTarget,
      budget: pState.capBudget,
      cats: pState.capCats
    }},
    items,
    outfits
  }});
  return saved.capsule;
}}

function renderCapsuleTab() {{
  const s = getSeasonObj(pState.seasonName);
  const capLoad = store.loadCapsule();
  const cap = (capLoad.status === 'ok' && capLoad.capsule) ? capLoad.capsule : null;
  const allCats = [
    ['top', 'Tops'], ['bottom', 'Bottoms'], ['outerwear', 'Layers & Outerwear'],
    ['dress', 'Dresses / Cultural Sets'], ['shoes', 'Shoes'], ['bag', 'Bags'], ['accessory', 'Accessories']
  ];

  const catChecks = allCats.map(([k, lbl]) => `
    <label style="display:inline-flex;align-items:center;gap:6px;background:var(--bg);padding:4px 10px;border-radius:8px;border:1px solid var(--sand);font-size:13px;font-weight:600;">
      <input type="checkbox" data-cap-cat="${{k}}" ${{pState.capCats.includes(k) ? 'checked' : ''}}> ${{lbl}}
    </label>`).join('');

  let planHtml = `<div class="callout"><strong>No capsule generated yet:</strong> Adjust any optional preferences above and click <em>Generate / Refresh Capsule Plan</em>. Owned items from your Closet Audit are matched automatically so you never add unnecessary purchases.</div>`;

  if (cap && Array.isArray(cap.items) && cap.items.length > 0) {{
    const totalPieces = cap.items.reduce((a, x) => a + (Number(x.qty) || 1), 0);
    const ownedPieces = cap.items.filter(x => x.owned).reduce((a, x) => a + (Number(x.qty) || 1), 0);
    const missingItems = cap.items.filter(x => !x.owned);
    const prioItems = cap.items.filter(x => !x.owned && x.shoppingPriority);

    const coreNeutrals = s.power_neutrals.slice(0, 5).map(n => `<span style="display:inline-flex;align-items:center;gap:5px;background:var(--white);padding:5px 9px;border-radius:999px;border:1px solid var(--sand);font-size:12.5px;"><span style="width:14px;height:14px;border-radius:50%;background:${{n.hex}};border:1px solid #1E1E1E;"></span>${{esc(n.name)}} <code>${{n.hex}}</code></span>`).join(' ');
    const accentShades = s.core_colors.slice(0, 4).concat((s.accent_colors || []).slice(0, 2)).map(n => `<span style="display:inline-flex;align-items:center;gap:5px;background:var(--white);padding:5px 9px;border-radius:999px;border:1px solid var(--sand);font-size:12.5px;"><span style="width:14px;height:14px;border-radius:50%;background:${{n.hex}};border:1px solid #1E1E1E;"></span>${{esc(n.name)}} <code>${{n.hex}}</code></span>`).join(' ');

    const allPalette40 = [].concat(s.power_neutrals, s.core_colors, s.extended_core_colors || [], s.accent_colors || []);

    planHtml = `
      <div class="callout" role="status">
        <strong>Capsule Completion Summary (${{esc(cap.settings.seasonName || pState.seasonName)}}):</strong>
        <strong>${{totalPieces}}</strong> flexible pieces across <strong>${{cap.items.length}}</strong> slots ·
        <strong>${{ownedPieces}}</strong> already owned ·
        <strong>${{missingItems.length}}</strong> unowned slots ·
        <strong>${{prioItems.length}}</strong> marked as actual shopping priorities.
        <br><span style="font-size:12.5px;color:var(--espresso);">You never need to hit a fixed number of items—only mark a slot as a shopping priority if its absence genuinely blocks weekly outfits.</span>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:10px;margin:10px 0;">
        <div class="item-box"><strong>Core Anchor Neutrals (Coats, Bottoms, Bags, Shoes):</strong><div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">${{coreNeutrals}}</div></div>
        <div class="item-box"><strong>Face-Framing Signature &amp; Accent Colours:</strong><div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">${{accentShades}}</div></div>
      </div>

      <h3>Editable Capsule Slots (Edit names, quantities, owned status, or add/remove freely)</h3>
      <div class="item-grid">
        ${{cap.items.map((it, idx) => `
          <div class="item-box" style="border-color:${{it.owned ? 'var(--gold)' : (it.shoppingPriority ? 'var(--ink)' : 'var(--sand)')}};">
            <div>
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                <span style="width:24px;height:24px;border-radius:6px;background:${{esc(it.shadeHex || '#EAE2D6')}};border:1px solid #1E1E1E;flex-shrink:0;"></span>
                <span class="kicker">${{esc(it.category)}}</span>
              </div>
              <input type="text" class="ctrl" data-cap-name="${{idx}}" value="${{esc(it.name)}}" aria-label="Capsule item name">
              <div style="display:grid;grid-template-columns:90px 1fr;gap:6px;margin-top:6px;">
                <label style="font-size:12px;font-weight:600;">Qty
                  <input type="number" min="1" max="20" class="ctrl" data-cap-qty="${{idx}}" value="${{Number(it.qty) || 1}}">
                </label>
                <label style="font-size:12px;font-weight:600;">Target Shade
                  <select class="ctrl" data-cap-shade="${{idx}}">
                    ${{allPalette40.map(sw => `<option value="${{esc(sw.name)}}|${{sw.hex.toUpperCase()}}" ${{sw.name === it.shadeName ? 'selected' : ''}}>${{esc(sw.name)}} (${{sw.hex.toUpperCase()}})</option>`).join('')}}
                  </select>
                </label>
              </div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:space-between;margin-top:4px;">
              <button type="button" class="btn ${{it.owned ? 'btn-gold' : 'btn-secondary'}}" data-cap-own="${{idx}}">${{it.owned ? '✓ Owned' : 'Mark Owned'}}</button>
              <button type="button" class="btn ${{it.shoppingPriority && !it.owned ? '' : 'btn-secondary'}}" data-cap-prio="${{idx}}" ${{it.owned ? 'disabled' : ''}}>${{it.shoppingPriority && !it.owned ? 'Priority Buy' : '+ Priority'}}</button>
              <button type="button" class="btn btn-secondary" data-cap-del="${{idx}}" aria-label="Remove slot">Remove</button>
            </div>
          </div>`).join('')}}
      </div>

      <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;align-items:center;">
        <button type="button" class="btn btn-secondary" id="addCapSlotBtn">+ Add Custom Capsule Item</button>
        <button type="button" class="btn btn-gold" id="syncCapPrioBtn">Sync Priorities to Shopping List</button>
        <button type="button" class="btn" id="downloadCapsuleTxtBtn">Download Capsule Plan (.txt)</button>
        <button type="button" class="btn btn-secondary" id="printCapsuleBtn">Print / Save A4 PDF</button>
      </div>

      <h3>Ready-to-Wear Capsule Outfit Combinations</h3>
      <ul style="margin:6px 0;padding-left:20px;font-size:13.5px;">
        ${{(cap.outfits || []).map(o => `<li style="margin-bottom:4px;">${{esc(o)}}</li>`).join('')}}
      </ul>
    `;
  }}

  panel.innerHTML = `
    <section class="card">
      <div class="kicker">Module 05 · Guided Capsule Wardrobe Builder</div>
      <h2 style="margin-top:2px;">Build a flexible capsule around your climate, lifestyle &amp; existing clothes</h2>
      <p style="font-size:13.5px;color:var(--espresso);margin:0 0 10px;">
        <strong>Purpose:</strong> Turn your colour palette into a realistic wardrobe structure without rigid item quotas or wasteful shopping.
        <strong>Instructions:</strong> Adjust any optional context below, generate a starting plan, mark items you already own, edit quantities freely, and export your plan.
      </p>
      <div class="form-grid no-print">
        <label class="field-lbl">Colour Direction
          <select id="capSeasonSel" class="ctrl">${{seasonOptionsHtml(pState.seasonName)}}</select>
        </label>
        <label class="field-lbl">Weekly Lifestyle
          <select id="capLifestyleSel" class="ctrl">
            ${{['Balanced work & casual', 'Mostly casual / work-from-home', 'Office / business smart', 'Active & on-the-go', 'Frequent events & social'].map(v => `<option value="${{esc(v)}}" ${{pState.capLifestyle===v?'selected':''}}>${{esc(v)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">Work Dress Requirements
          <select id="capWorkSel" class="ctrl">
            ${{['Smart-casual / flexible', 'No dress code / remote', 'Tailored business', 'Uniform + off-duty capsule'].map(v => `<option value="${{esc(v)}}" ${{pState.capWork===v?'selected':''}}>${{esc(v)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">Climate &amp; Weather
          <select id="capClimateSel" class="ctrl">
            ${{['Four-season mild & layered', 'Warm / tropical year-round', 'Cool, rainy & breezy', 'Cold winter / heated indoors', 'Dry sunny days & cool nights'].map(v => `<option value="${{esc(v)}}" ${{pState.capClimate===v?'selected':''}}>${{esc(v)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">Style &amp; Cultural Preference
          <select id="capStyleSel" class="ctrl">
            ${{['Relaxed modern classics', 'Minimalist clean lines', 'Soft & draped silhouettes', 'Creative & print-friendly', 'Dual Western & traditional cultural wear'].map(v => `<option value="${{esc(v)}}" ${{pState.capStyle===v?'selected':''}}>${{esc(v)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">Starting Capsule Size Guide
          <select id="capSizeSel" class="ctrl">
            <option value="compact-12" ${{pState.capSizeTarget==='compact-12'?'selected':''}}>Compact (~14–16 pieces)</option>
            <option value="flexible-18" ${{pState.capSizeTarget==='flexible-18'?'selected':''}}>Balanced (~18–22 pieces)</option>
            <option value="extended-28" ${{pState.capSizeTarget==='extended-28'?'selected':''}}>Extended (~24–28 pieces)</option>
          </select>
        </label>
      </div>
      <div class="no-print" style="margin:8px 0;">
        <div style="font-weight:600;font-size:13px;margin-bottom:6px;">Categories to Include:</div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">${{catChecks}}</div>
      </div>
      <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;">
        <button type="button" class="btn btn-gold" id="genCapsuleBtn">Generate / Refresh Capsule Plan</button>
        <a class="btn btn-secondary" href="../planner/?tab=closet" id="jumpClosetFromCap">Next: Audit Existing Closet &rarr;</a>
      </div>
      ${{planHtml}}
    </section>`;

  document.getElementById('capSeasonSel').addEventListener('change', e => {{ pState.seasonName = e.target.value; renderCapsuleTab(); }});
  document.getElementById('capLifestyleSel').addEventListener('change', e => {{ pState.capLifestyle = e.target.value; }});
  document.getElementById('capWorkSel').addEventListener('change', e => {{ pState.capWork = e.target.value; }});
  document.getElementById('capClimateSel').addEventListener('change', e => {{ pState.capClimate = e.target.value; }});
  document.getElementById('capStyleSel').addEventListener('change', e => {{ pState.capStyle = e.target.value; }});
  document.getElementById('capSizeSel').addEventListener('change', e => {{ pState.capSizeTarget = e.target.value; }});
  panel.querySelectorAll('[data-cap-cat]').forEach(cb => cb.addEventListener('change', () => {{
    const checked = Array.from(panel.querySelectorAll('[data-cap-cat]:checked')).map(x => x.dataset.capCat);
    pState.capCats = checked.length ? checked : ['top'];
  }}));
  document.getElementById('genCapsuleBtn').addEventListener('click', () => {{
    generateCapsuleSuggestion();
    renderCapsuleTab();
    announce('Generated interactive capsule wardrobe plan.');
  }});
  document.getElementById('jumpClosetFromCap').addEventListener('click', e => {{ e.preventDefault(); switchPlannerTab('closet', true); }});

  if (cap && Array.isArray(cap.items)) {{
    const persistCapMut = (mutFn) => {{
      const latest = store.loadCapsule().capsule;
      if (!latest) return;
      mutFn(latest);
      store.saveCapsule(latest);
      renderCapsuleTab();
    }};
    panel.querySelectorAll('[data-cap-name]').forEach(inp => inp.addEventListener('change', e => {{
      const i = +inp.dataset.capName;
      persistCapMut(c => {{ if (c.items[i]) c.items[i].name = e.target.value.trim().slice(0, 80) || 'Capsule item'; }});
    }}));
    panel.querySelectorAll('[data-cap-qty]').forEach(inp => inp.addEventListener('change', e => {{
      const i = +inp.dataset.capQty;
      persistCapMut(c => {{ if (c.items[i]) c.items[i].qty = Math.max(1, Math.min(20, parseInt(e.target.value, 10) || 1)); }});
    }}));
    panel.querySelectorAll('[data-cap-shade]').forEach(selEl => selEl.addEventListener('change', e => {{
      const i = +selEl.dataset.capShade;
      const [nm, hx] = e.target.value.split('|');
      persistCapMut(c => {{ if (c.items[i]) {{ c.items[i].shadeName = nm; c.items[i].shadeHex = hx; }} }});
    }}));
    panel.querySelectorAll('[data-cap-own]').forEach(btn => btn.addEventListener('click', () => {{
      const i = +btn.dataset.capOwn;
      persistCapMut(c => {{ if (c.items[i]) {{ c.items[i].owned = !c.items[i].owned; if (c.items[i].owned) c.items[i].shoppingPriority = false; }} }});
    }}));
    panel.querySelectorAll('[data-cap-prio]').forEach(btn => btn.addEventListener('click', () => {{
      const i = +btn.dataset.capPrio;
      persistCapMut(c => {{ if (c.items[i] && !c.items[i].owned) c.items[i].shoppingPriority = !c.items[i].shoppingPriority; }});
    }}));
    panel.querySelectorAll('[data-cap-del]').forEach(btn => btn.addEventListener('click', () => {{
      const i = +btn.dataset.capDel;
      persistCapMut(c => {{ c.items.splice(i, 1); }});
    }}));
    if (document.getElementById('addCapSlotBtn')) {{
      document.getElementById('addCapSlotBtn').addEventListener('click', () => {{
        const sw0 = s.core_colors[0];
        persistCapMut(c => {{
          c.items.push({{ id: 'cap-custom-' + Date.now(), category: 'top', name: 'Custom capsule piece', qty: 1, shadeName: sw0.name, shadeHex: sw0.hex.toUpperCase(), owned: false, shoppingPriority: false }});
        }});
      }});
    }}
    if (document.getElementById('syncCapPrioBtn')) {{
      document.getElementById('syncCapPrioBtn').addEventListener('click', () => {{
        const prios = cap.items.filter(x => !x.owned && x.shoppingPriority);
        const existingW = store.loadWardrobe().wardrobe.items;
        let added = 0;
        prios.forEach(pr => {{
          const exists = existingW.some(w => !w.owned && w.name.toLowerCase() === pr.name.toLowerCase());
          if (!exists) {{
            const r = store.addItem({{ name: pr.name.slice(0, 60), category: pr.category, colourHex: pr.shadeHex, colourName: pr.shadeName, owned: false, shoppingPriority: true, notes: 'From Capsule Builder' }});
            if (r.ok) added++;
          }}
        }});
        announce(`Synced ${{added}} new capsule priority item(s) to your shared Shopping Priorities.`);
        alert(`Synced ${{added}} new shopping priority item(s) to your shared Wardrobe & Report list.`);
      }});
    }}
    if (document.getElementById('downloadCapsuleTxtBtn')) {{
      document.getElementById('downloadCapsuleTxtBtn').addEventListener('click', () => {{
        const lines = [
          `PERSONAL CAPSULE WARDROBE PLAN (${{cap.settings.seasonName || pState.seasonName}})`,
          `Context: ${{cap.settings.climate}} | ${{cap.settings.lifestyle}} | ${{cap.settings.style}}`,
          '',
          'CAPSULE ITEMS:'
        ];
        cap.items.forEach(it => {{
          lines.push(`- [${{it.owned ? 'OWNED' : (it.shoppingPriority ? 'PRIORITY BUY' : 'OPTIONAL')}}] ${{it.qty}}x ${{it.name}} (${{it.category}} · ${{it.shadeName}} ${{it.shadeHex}})`);
        }});
        lines.push('', 'OUTFIT COMBINATIONS:');
        (cap.outfits || []).forEach(o => lines.push(`- ${{o}}`));
        const blob = new Blob([lines.join('\\n')], {{ type: 'text/plain;charset=utf-8' }});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url; a.download = 'my_capsule_wardrobe_plan.txt'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }});
    }}
    if (document.getElementById('printCapsuleBtn')) {{
      document.getElementById('printCapsuleBtn').addEventListener('click', () => window.print());
    }}
  }}
}}

// ============================================================================
// MODULE 6A: CLOSET AUDIT, DUPLICATE FINDER & COST-PER-WEAR
// ============================================================================
function renderClosetTab() {{
  const s = getSeasonObj(pState.seasonName);
  const wLoad = store.loadWardrobe();
  const allItems = wLoad.wardrobe.items;
  const ownedItems = allItems.filter(x => x.owned);

  // Compute Harmony, Cost-Per-Wear, Spending by Currency, Duplicates & Gaps
  const enriched = ownedItems.map(it => {{
    const cpw = GlowShared.costPerWear(it);
    const match = (it.colourHex && /^#[0-9A-Fa-f]{{6}}$/.test(it.colourHex))
      ? GlowColor.classifyColourMatch(GlowColor.hexToLab(it.colourHex), s, THRESHOLDS)
      : null;
    return {{ ...it, cpw, match }};
  }});

  const spendByCur = {{}};
  const cpwByCur = {{}};
  enriched.forEach(it => {{
    if (typeof it.price === 'number') {{
      const cur = it.currency || pState.currency || 'USD';
      spendByCur[cur] = (spendByCur[cur] || 0) + it.price;
      if (it.cpw.value !== null) (cpwByCur[cur] = cpwByCur[cur] || []).push(it.cpw.value);
    }}
  }});

  // Duplicate candidates (same category + colour ΔE00 <= 8.0 or very similar name, requiring customer confirmation)
  const dupPairs = [];
  for (let i = 0; i < enriched.length; i++) {{
    for (let j = i + 1; j < enriched.length; j++) {{
      const a = enriched[i], b = enriched[j];
      if (a.category !== b.category) continue;
      let reason = '';
      if (a.name.toLowerCase() === b.name.toLowerCase()) reason = 'identical name';
      else if (a.colourHex && b.colourHex) {{
        const d = GlowColor.deltaECiede2000(a.colourHex, b.colourHex);
        if (d <= 8.0) reason = `similar ${{a.category}} shade (ΔE00 ${{d.toFixed(1)}})`;
      }}
      if (reason) dupPairs.push({{ a, b, reason }});
    }}
  }}

  // Palette core gaps
  const ownedLabs = enriched.filter(x => x.colourHex).map(x => GlowColor.hexToLab(x.colourHex));
  const coreGaps = s.core_colors.filter(sw => {{
    if (!ownedLabs.length) return true;
    const swLab = GlowColor.hexToLab(sw.hex);
    return !ownedLabs.some(ol => GlowColor.ciede2000Lab(swLab, ol) <= 12.0);
  }});

  const spendSummaryHtml = Object.keys(spendByCur).length === 0
    ? 'Add optional purchase prices & wear counts below to see your Spending Overview and Cost-Per-Wear (`price / wears`).'
    : Object.keys(spendByCur).map(cur => {{
        const arr = cpwByCur[cur] || [];
        const avg = arr.length ? (arr.reduce((x, y) => x + y, 0) / arr.length).toFixed(2) : '0.00';
        return `<strong>${{esc(cur)}} Spend:</strong> ${{spendByCur[cur].toFixed(2)}} · <strong>Avg Cost-Per-Wear:</strong> ${{esc(cur)}} ${{avg}} <em>(0-wear items count at full purchase price)</em>`;
      }}).join(' &nbsp;|&nbsp; ');

  const dupHtml = dupPairs.length === 0
    ? ''
    : `<div class="callout">
        <strong>Potential Overlap Check (Customer Confirmation Required — Nothing Is Changed Automatically):</strong>
        <ul style="margin:6px 0 0;padding-left:18px;font-size:13px;">
          ${{dupPairs.slice(0, 6).map(dp => `<li><strong>${{esc(dp.a.name)}}</strong> &amp; <strong>${{esc(dp.b.name)}}</strong> (${{esc(dp.reason)}}) — confirm whether you enjoy rotating both or want to mark one to restyle, donate, or sell.</li>`).join('')}}
        </ul>
      </div>`;

  panel.innerHTML = `
    <section class="card">
      <div class="kicker">Module 06 · Closet Audit, Cost-Per-Wear &amp; 6-Tab Spreadsheet</div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;">
        <h2 style="margin:2px 0;border:none;">Audit your wardrobe &amp; track cost-per-wear</h2>
        <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;">
          <a class="btn btn-secondary" href="../draping-studio/?tool=closet">Batch Photo Scanner (10–30 Photos) &rarr;</a>
          <a class="btn btn-secondary" href="${{SHEET_URL}}" target="_blank" rel="noopener">6-Tab Google Sheet (/copy)</a>
          <a class="btn btn-secondary" href="${{DRIVE_URL}}" target="_blank" rel="noopener">Download 6-Tab Excel (.xlsx)</a>
        </div>
      </div>
      <p style="font-size:13.5px;color:var(--espresso);margin:4px 0 10px;">
        <strong>Formula:</strong> <code>Cost per wear = purchase price / number of wears</code>. Zero or blank wear counts are handled safely without dividing by zero (shown at full purchase price until worn). Choose any currency below.
      </p>

      <div class="callout" role="status">
        <strong>Recorded Closet (${{ownedItems.length}} owned items · Season: ${{esc(pState.seasonName)}}):</strong><br>
        ${{spendSummaryHtml}}
      </div>
      ${{dupHtml}}

      <form id="addClosetItemForm" class="no-print" style="background:var(--bg);padding:14px;border-radius:12px;border:1px solid var(--sand);margin:12px 0;">
        <h3 style="margin-top:0;">Add Clothing Item to Persistent Closet Inventory</h3>
        <div class="form-grid">
          <label class="field-lbl">Item Name *
            <input type="text" id="ciName" class="ctrl" required maxlength="60" placeholder="e.g., Camel wool coat">
          </label>
          <label class="field-lbl">Category
            <select id="ciCat" class="ctrl">
              <option value="top">Top</option><option value="bottom">Bottom</option><option value="dress">Dress / Set</option>
              <option value="outerwear">Outerwear</option><option value="shoes">Shoes</option><option value="bag">Bag</option>
              <option value="accessory">Accessory</option><option value="jewellery">Jewellery</option><option value="other">Other</option>
            </select>
          </label>
          <label class="field-lbl">Garment Colour
            <div style="display:flex;gap:6px;">
              <input type="color" id="ciHex" value="${{s.core_colors[0].hex}}" style="width:52px;height:44px;border:1px solid var(--ink);border-radius:8px;cursor:pointer;">
              <input type="text" id="ciColName" class="ctrl" maxlength="40" placeholder="Colour label (optional)">
            </div>
          </label>
          <label class="field-lbl">Currency
            <select id="ciCur" class="ctrl">
              ${{['USD', 'GBP', 'EUR', 'CHF', 'CAD', 'AUD', 'GEL'].map(c => `<option value="${{c}}" ${{pState.currency===c?'selected':''}}>${{c}}</option>`).join('')}}
            </select>
          </label>
          <label class="field-lbl">Purchase Price (optional)
            <input type="number" id="ciPrice" class="ctrl" min="0" step="0.01" placeholder="e.g., 85">
          </label>
          <label class="field-lbl">Number of Wears (0 or more)
            <input type="number" id="ciWears" class="ctrl" min="0" step="1" placeholder="e.g., 12">
          </label>
          <label class="field-lbl">Condition
            <select id="ciCond" class="ctrl">
              <option value="good">Good</option><option value="new">New / With tags</option>
              <option value="worn">Well-worn</option><option value="damaged">Needs repair</option><option value="unknown">Unspecified</option>
            </select>
          </label>
          <label class="field-lbl">Last Used (optional)
            <input type="date" id="ciLastWorn" class="ctrl">
          </label>
          <label class="field-lbl">Action Decision
            <select id="ciDecision" class="ctrl">
              <option value="keep">Keep</option><option value="restyle">Restyle / Buffer</option>
              <option value="repair">Repair / Alter</option><option value="donate">Donate</option>
              <option value="sell">Sell</option><option value="undecided">Undecided</option>
            </select>
          </label>
        </div>
        <div id="ciError" style="color:#9E1B32;font-weight:600;font-size:13px;display:none;margin-bottom:8px;"></div>
        <button type="submit" class="btn btn-gold">+ Save Item to Closet Audit</button>
      </form>

      <h3>Your Recorded Closet Items (${{enriched.length}})</h3>
      ${{enriched.length === 0 ? `<div class="item-box">Your closet table is empty. Add items above or import a batch from the <a href="../draping-studio/?tool=closet" style="color:var(--ink);font-weight:700;display:inline-flex;align-items:center;min-height:44px;padding:0 6px;">Multi-Photo Closet Scanner</a>.</div>` : `
        <div class="item-grid">
          ${{enriched.map(it => {{
            const cpwText = it.cpw.value === null ? 'No price set' : `${{esc(it.currency || '')}} ${{it.cpw.value.toFixed(2)}}${{it.cpw.basis === 'unworn-full-price' ? ' (0 wears — full price)' : '/wear'}}`;
            return `<div class="item-box">
              <div>
                <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                  <span style="width:28px;height:28px;border-radius:6px;background:${{esc(it.colourHex || '#EAE2D6')}};border:1px solid #1E1E1E;flex-shrink:0;"></span>
                  <div>
                    <strong>${{esc(it.name)}}</strong><br>
                    <span style="font-size:12px;color:var(--espresso);">${{esc(it.category)}} · ${{esc(it.condition)}}${{it.lastWorn ? ' · Last used ' + esc(it.lastWorn) : ''}}</span>
                  </div>
                </div>
                <div style="font-size:12.5px;">
                  ${{it.match ? `<strong>Palette Fit:</strong> ${{it.match.icon}} ${{esc(it.match.classification)}} (${{esc(it.match.nearest.name)}})<br>` : ''}}
                  <strong>Price &amp; Wears:</strong> ${{it.price !== null ? `${{esc(it.currency || '')}} ${{it.price.toFixed(2)}}` : '—'}} · ${{it.wears !== null ? `${{it.wears}} wears` : '0/blank wears'}}<br>
                  <strong>Cost-Per-Wear:</strong> ${{cpwText}}
                </div>
              </div>
              <div class="no-print" style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:4px;">
                <button type="button" class="btn btn-secondary" data-plus-wear="${{esc(it.id)}}">+1 Wear</button>
                <select class="ctrl" style="width:auto;flex:1;" data-chg-dec="${{esc(it.id)}}" aria-label="Decision for ${{esc(it.name)}}">
                  ${{['keep','restyle','repair','donate','sell','undecided'].map(d => `<option value="${{d}}" ${{it.decision===d?'selected':''}}>${{d.charAt(0).toUpperCase() + d.slice(1)}}</option>`).join('')}}
                </select>
                <button type="button" class="btn btn-secondary" data-rm-closet="${{esc(it.id)}}">Remove</button>
              </div>
            </div>`;
          }}).join('')}}
        </div>`}}

      <div class="callout" style="margin-top:14px;">
        <strong>Shopping Gap Analysis — Core ${{esc(s.season_name)}} Shades Not Yet in Your Closet (${{coreGaps.length}}):</strong>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">
          ${{coreGaps.map(g => `<span style="display:inline-flex;align-items:center;gap:5px;background:var(--white);padding:5px 10px;border-radius:999px;border:1px solid var(--gold);font-size:12.5px;"><span style="width:13px;height:13px;border-radius:50%;background:${{g.hex}};border:1px solid #1E1E1E;"></span>${{esc(g.name)}} <code>${{g.hex}}</code></span>`).join('') || '<span>All 12 signature core shades are covered in your closet!</span>'}}
        </div>
      </div>
    </section>`;

  document.getElementById('addClosetItemForm').addEventListener('submit', e => {{
    e.preventDefault();
    const curVal = document.getElementById('ciCur').value;
    pState.currency = curVal;
    const res = store.addItem({{
      name: document.getElementById('ciName').value,
      category: document.getElementById('ciCat').value,
      colourHex: document.getElementById('ciHex').value,
      colourName: document.getElementById('ciColName').value || null,
      currency: curVal,
      price: document.getElementById('ciPrice').value,
      wears: document.getElementById('ciWears').value,
      condition: document.getElementById('ciCond').value,
      lastWorn: document.getElementById('ciLastWorn').value || null,
      decision: document.getElementById('ciDecision').value,
      owned: true,
      shoppingPriority: false
    }});
    const errBox = document.getElementById('ciError');
    if (!res.ok) {{
      errBox.textContent = res.errors.join('; ');
      errBox.style.display = 'block';
      return;
    }}
    announce(`Added ${{res.item.name}} to Closet Audit.`);
    renderClosetTab();
  }});

  panel.querySelectorAll('[data-plus-wear]').forEach(btn => btn.addEventListener('click', () => {{
    const found = ownedItems.find(x => x.id === btn.dataset.plusWear);
    if (found) {{
      store.updateItem(found.id, {{ wears: (found.wears || 0) + 1 }});
      renderClosetTab();
    }}
  }}));
  panel.querySelectorAll('[data-chg-dec]').forEach(sel => sel.addEventListener('change', e => {{
    store.updateItem(sel.dataset.chgDec, {{ decision: e.target.value }});
    renderClosetTab();
  }}));
  panel.querySelectorAll('[data-rm-closet]').forEach(btn => btn.addEventListener('click', () => {{
    store.removeItem(btn.dataset.rmCloset);
    renderClosetTab();
  }}));
}}

// ============================================================================
// MODULE 6B: IMPULSE SHIELD (7-QUESTION REFLECTION + 24H / 48H PAUSE)
// ============================================================================
function renderImpulseTab() {{
  const shop = store.loadShopping().shopping;
  const list = shop.impulseItems || [];
  const nowMs = Date.now();

  panel.innerHTML = `
    <section class="card">
      <div class="kicker">Module 06 · Impulse Shield Reflection Workflow</div>
      <h2 style="margin-top:2px;">Pause, reflect &amp; shop with calm intention</h2>
      <p style="font-size:13.5px;color:var(--espresso);margin:0 0 10px;">
        Walk through seven honest styling questions before checking out, and optionally start a 24-hour or 48-hour reflection pause on this device.
        <em>Note: Reflection pauses are a practical personal habit tool, not a scientifically proven financial outcome.</em>
      </p>

      <form id="impulseForm" class="no-print" style="background:var(--bg);padding:14px;border-radius:12px;border:1px solid var(--sand);">
        <div class="form-grid">
          <label class="field-lbl">Item &amp; Store *
            <input type="text" id="impName" class="ctrl" required maxlength="70" placeholder="e.g., Satin midi skirt · online sale">
          </label>
          <label class="field-lbl">Price (optional)
            <input type="number" id="impPrice" class="ctrl" min="0" step="0.01" placeholder="e.g., 75">
          </label>
          <label class="field-lbl">1. Why do I want this right now?
            <select id="impWhy" class="ctrl">
              <option value="planned">Planned need I have looked for</option>
              <option value="discount">Flash sale / limited-stock urgency</option>
              <option value="mood">Boredom, stress, or social-media trend</option>
            </select>
          </label>
          <label class="field-lbl">2. Does it work with my palette?
            <select id="impPalette" class="ctrl">
              <option value="yes">Yes — in my palette or core neutrals</option>
              <option value="close">Close / worn away from my face</option>
              <option value="no">No — clashes near my face</option>
            </select>
          </label>
          <label class="field-lbl">3. Do I already own something similar?
            <select id="impSimilar" class="ctrl">
              <option value="no">No — distinct from what I own</option>
              <option value="yes">Yes — I own a very similar piece</option>
            </select>
          </label>
          <label class="field-lbl">4. Does it fit my real weekly lifestyle?
            <select id="impLife" class="ctrl">
              <option value="yes">Yes — fits my regular week</option>
              <option value="rare">Rarely — fantasy or one-off event</option>
            </select>
          </label>
          <label class="field-lbl">5. Can I make 3+ outfits with items I own?
            <select id="impOutfits" class="ctrl">
              <option value="yes">Yes — 3+ immediate outfits</option>
              <option value="no">No — requires extra purchases</option>
            </select>
          </label>
          <label class="field-lbl">6. Is it comfortably within budget?
            <select id="impBudget" class="ctrl">
              <option value="yes">Yes — comfortably budgeted</option>
              <option value="stretch">Stretches or exceeds budget</option>
            </select>
          </label>
          <label class="field-lbl">7. Does it fill a real wardrobe gap?
            <select id="impGap" class="ctrl">
              <option value="yes">Yes — fills an identified gap</option>
              <option value="no">No — nice-to-have duplicate</option>
            </select>
          </label>
          <label class="field-lbl">Optional Reflection Cooling-Off Period
            <select id="impHours" class="ctrl">
              <option value="48">48-Hour Reflection Pause</option>
              <option value="24">24-Hour Reflection Pause</option>
              <option value="0">Decide right now (no timer)</option>
            </select>
          </label>
        </div>
        <button type="submit" class="btn btn-gold">Start Reflection / Save Check</button>
      </form>

      <h3>Your Impulse Shield Reflection Log (${{list.length}})</h3>
      ${{list.length === 0 ? '<div class="item-box">No reflection items logged yet.</div>' : `
        <div class="item-grid">
          ${{list.map((it, idx) => {{
            const remHrs = it.reflectUntilMs && it.reflectUntilMs > nowMs ? Math.ceil((it.reflectUntilMs - nowMs) / 3600000) : 0;
            return `<div class="item-box">
              <div>
                <strong>${{esc(it.name)}}</strong> ${{it.price !== null ? `· <span>${{Number(it.price).toFixed(2)}}</span>` : ''}}<br>
                <span style="font-size:12.5px;color:var(--espresso);">${{esc(it.summary)}}</span><br>
                <div style="margin-top:6px;font-size:12.5px;font-weight:700;">
                  ${{remHrs > 0 ? `⏳ Reflection active: ~${{remHrs}}h remaining in your ${{it.pauseHours}}h pause` : '✓ Reflection window complete'}}
                  · Status: <span>${{esc(it.status)}}</span>
                </div>
              </div>
              <div class="no-print" style="display:flex;flex-wrap:wrap;gap:6px;">
                <button type="button" class="btn btn-gold" data-imp-status="${{idx}}" data-st="Skipped">Mark Skipped</button>
                <button type="button" class="btn btn-secondary" data-imp-status="${{idx}}" data-st="Purchased intentionally">Purchased</button>
                <button type="button" class="btn btn-secondary" data-imp-del="${{idx}}">Remove</button>
              </div>
            </div>`;
          }}).join('')}}
        </div>`}}
    </section>`;

  document.getElementById('impulseForm').addEventListener('submit', e => {{
    e.preventDefault();
    const pos = [
      document.getElementById('impWhy').value === 'planned',
      document.getElementById('impPalette').value !== 'no',
      document.getElementById('impSimilar').value === 'no',
      document.getElementById('impLife').value === 'yes',
      document.getElementById('impOutfits').value === 'yes',
      document.getElementById('impBudget').value === 'yes',
      document.getElementById('impGap').value === 'yes'
    ].filter(Boolean).length;
    const hrs = parseInt(document.getElementById('impHours').value, 10) || 0;
    const prRaw = document.getElementById('impPrice').value;
    const pr = prRaw !== '' && !isNaN(Number(prRaw)) ? Number(prRaw) : null;
    const hint = pos >= 6 ? 'Strong intentional alignment (6–7/7 checks)' : (pos >= 4 ? `Mixed signals (${{pos}}/7 checks) — reflection pause recommended` : `Low alignment (${{pos}}/7 checks) — likely an impulse buy`);

    const cur = store.loadShopping().shopping;
    cur.impulseItems.unshift({{
      id: 'imp-' + Date.now(),
      name: document.getElementById('impName').value.trim().slice(0, 70),
      price: pr,
      pauseHours: hrs,
      reflectUntilMs: hrs > 0 ? (Date.now() + hrs * 3600000) : 0,
      summary: hint,
      status: hrs > 0 ? `Reflecting (${{hrs}}h pause)` : 'Reviewed'
    }});
    store.saveShopping(cur);
    announce('Saved item to Impulse Shield reflection log.');
    renderImpulseTab();
  }});

  panel.querySelectorAll('[data-imp-status]').forEach(btn => btn.addEventListener('click', () => {{
    const cur = store.loadShopping().shopping;
    const i = +btn.dataset.impStatus;
    if (cur.impulseItems[i]) {{ cur.impulseItems[i].status = btn.dataset.st; store.saveShopping(cur); renderImpulseTab(); }}
  }}));
  panel.querySelectorAll('[data-imp-del]').forEach(btn => btn.addEventListener('click', () => {{
    const cur = store.loadShopping().shopping;
    cur.impulseItems.splice(+btn.dataset.impDel, 1);
    store.saveShopping(cur); renderImpulseTab();
  }}));
}}

// ============================================================================
// MODULE 7: PERSONAL STYLE & OCCASION PLANNER (13 OCCASIONS, MULTIPLE OPTIONS)
// ============================================================================
const OCCASIONS_13 = [
  'Everyday', 'Casual', 'Work', 'Meetings', 'Parties', 'Dinners',
  'Christmas', 'New Year', 'Weddings', 'Celebrations', 'Travel', 'Holidays', 'Seasonal transitions'
];

function buildOccasionOptions() {{
  const s = getSeasonObj(pState.seasonName);
  const g = GUIDES[s.season_name];
  const c = s.core_colors;
  const ext = s.extended_core_colors || c;
  const acc = s.accent_colors || c.slice(4);
  const neu = s.power_neutrals;
  const owned = store.loadWardrobe().wardrobe.items.filter(x => x.owned);
  const ownedNames = owned.slice(0, 4).map(x => `${{x.name}} (${{x.category}})`).join(', ');
  const isFestive = ['Parties', 'Dinners', 'Christmas', 'New Year', 'Weddings', 'Celebrations'].includes(pState.occType);

  const mkLip = isFestive ? g.makeup.lip[2].name : g.makeup.lip[0].name;
  const metal = g.gems_accessories.metal_finishes[0];
  const gem = g.gems_accessories.gems[0];

  return [
    {{
      title: `Option A · Closet-First Polished Harmony (${{pState.occFormality}})`,
      garments: isFestive
        ? `Fluid dress, tailored two-piece suit, or traditional festive drape/ensemble anchored in ${{c[4].name}} (${{c[4].hex}}) with a ${{neu[0].name}} (${{neu[0].hex}}) wrap or layer (${{pState.occClimate}}).`
        : `Breathable ${{neu[0].name}} (${{neu[0].hex}}) or ${{c[0].name}} (${{c[0].hex}}) top paired with ${{neu[5].name}} (${{neu[5].hex}}) bottoms and a ${{neu[2].name}} (${{neu[2].hex}}) outer layer.`,
      colours: [c[0], neu[0], neu[5], neu[2]],
      accessories: `Comfort-first footwear (${{pState.occComfort}}) in ${{neu[4].name}} + structured bag in ${{neu[2].name}}.`,
      jewellery: `${{metal}} earrings/watch paired with ${{gem}} accents.`,
      makeup: `Optional makeup harmony: ${{mkLip}} lip family + ${{g.makeup.blush[0].name}} cheek wash.`,
      ownedMatch: ownedNames ? `Owned pieces you can pull first: ${{ownedNames}}.` : 'Tip: Log 3–5 staple pieces in Closet Audit so future occasion plans highlight your own rail automatically.',
      gapNote: pState.occBudgetMode.includes('$0') ? 'Zero new purchase needed — substitute any closest neutral bottom/shoe you already own.' : `Optional gap only if missing: a versatile ${{neu[0].name}} layer or ${{metal}} accessory.`
    }},
    {{
      title: `Option B · Signature Colour-Led & Culturally Flexible (${{pState.occStyle}})`,
      garments: `Expressive silhouette (separates, midi dress, jumpsuit, kurta/sari, or relaxed tailoring) combining ${{ext[1].name}} (${{ext[1].hex}}) near the face with ${{acc[1].name}} (${{acc[1].hex}}) accent detailing.`,
      colours: [ext[1], acc[1], neu[1], neu[4]],
      accessories: ` Scarf, belt, or clutch in ${{acc[1].name}} (${{acc[1].hex}}) with walkable ${{neu[4].name}} shoes.`.trim(),
      jewellery: `${{g.gems_accessories.metal_finishes[1]}} finish with ${{g.gems_accessories.gems[1]}} stone/bead tone.`,
      makeup: `Optional makeup harmony: ${{g.makeup.lip[1].name}} lip + ${{g.makeup.eye[1].name}} lid definition.`,
      ownedMatch: owned.length ? `Pairs cleanly with any neutral coat or bag from your ${{owned.length}} recorded closet items.` : 'Works across Western, fusion, and cultural dress codes without rigid rules.',
      gapNote: 'Optional low-cost uplift: a scarf, pocket square, or hair accessory in your accent shade.'
    }},
    {{
      title: `Option C · Effortless Neutral Column + Single Statement Pop`,
      garments: `Calm head-to-toe neutral column in ${{neu[5].name}} (${{neu[5].hex}}) and ${{neu[1].name}} (${{neu[1].hex}}), lifted right below the jawline by one ${{acc[2].name}} (${{acc[2].hex}}) layer or collar piece.`,
      colours: [neu[5], neu[1], neu[3], acc[2]],
      accessories: `Weather-adapted outer layer (${{pState.occClimate}}) + hands-free bag in ${{neu[3].name}}.`,
      jewellery: `${{metal}} minimal chain or cuff + ${{g.gems_accessories.frames_scarves[0]}}.`,
      makeup: `Optional makeup harmony: ${{mkLip}} or clear hydrating balm.`,
      ownedMatch: 'Highest repeatability — re-wear the neutral base across work, travel, and dinners just by swapping the accent.',
      gapNote: 'No extra garment purchase required.'
    }}
  ];
}}

function renderOccasionsTab() {{
  const savedPlans = store.loadOccasions().occasions.plans;
  const options = pState.occGenerated || buildOccasionOptions();

  const optsHtml = options.map((opt, idx) => `
    <article class="item-box" style="border-color:var(--gold);background:var(--white);">
      <div>
        <h3 style="margin:0 0 6px;font-family:'Playfair Display',Georgia,serif;">${{esc(opt.title)}}</h3>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:8px 0;">
          ${{opt.colours.map(sw => `<div style="text-align:center;font-size:12px;background:var(--bg);padding:4px;border-radius:6px;border:1px solid var(--sand);"><div style="height:28px;border-radius:4px;background:${{sw.hex}};border:1px solid rgba(0,0,0,0.2);margin-bottom:3px;"></div><strong>${{esc(sw.name)}}</strong><br><code>${{sw.hex}}</code></div>`).join('')}}
        </div>
        <p style="margin:4px 0;font-size:13px;"><strong>Outfit Combination:</strong> ${{esc(opt.garments)}}</p>
        <p style="margin:4px 0;font-size:13px;"><strong>Accessories &amp; Shoes:</strong> ${{esc(opt.accessories)}}</p>
        <p style="margin:4px 0;font-size:13px;"><strong>Jewellery:</strong> ${{esc(opt.jewellery)}}</p>
        <p style="margin:4px 0;font-size:13px;"><strong>Makeup Direction:</strong> ${{esc(opt.makeup)}}</p>
        <p style="margin:4px 0;font-size:12.5px;color:var(--espresso);"><strong>Existing Wardrobe:</strong> ${{esc(opt.ownedMatch)}}<br><strong>Shopping Note:</strong> ${{esc(opt.gapNote)}}</p>
      </div>
      <div class="no-print">
        <button type="button" class="btn btn-gold" data-save-occ="${{idx}}">Save Option ${{idx + 1}} to My Occasion Plans</button>
      </div>
    </article>`).join('');

  panel.innerHTML = `
    <section class="card">
      <div class="kicker">Module 07 · Personal Style &amp; Occasion Planner</div>
      <h2 style="margin-top:2px;">Plan outfits across 13 everyday, work, travel &amp; celebration occasions</h2>
      <p style="font-size:13.5px;color:var(--espresso);margin:0 0 10px;">
        Generates three flexible outfit directions tailored to your colour palette, formality, climate, comfort preferences, and owned closet—adaptable to any cultural tradition or personal dress code.
      </p>

      <div class="form-grid no-print">
        <label class="field-lbl">1. Occasion
          <select id="occTypeSel" class="ctrl">
            ${{OCCASIONS_13.map(o => `<option value="${{esc(o)}}" ${{pState.occType===o?'selected':''}}>${{esc(o)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">2. Formality Level
          <select id="occFormSel" class="ctrl">
            ${{['Relaxed / Casual', 'Smart-Casual', 'Business / Tailored', 'Cocktail / Festive', 'Formal / Ceremonial'].map(f => `<option value="${{esc(f)}}" ${{pState.occFormality===f?'selected':''}}>${{esc(f)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">3. Climate / Venue
          <select id="occClimSel" class="ctrl">
            ${{['Mild / Indoor', 'Warm & Sunny', 'Cool & Layered', 'Cold Winter / Heated Venue', 'Humid / Rain Note'].map(c => `<option value="${{esc(c)}}" ${{pState.occClimate===c?'selected':''}}>${{esc(c)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">4. Colour Direction
          <select id="occSeasonSel" class="ctrl">${{seasonOptionsHtml(pState.seasonName)}}</select>
        </label>
        <label class="field-lbl">5. Budget Approach
          <select id="occBudSel" class="ctrl">
            ${{['Closet-first ($0 priority)', 'Modest accessory upgrade', 'Planned occasion piece'].map(b => `<option value="${{esc(b)}}" ${{pState.occBudgetMode===b?'selected':''}}>${{esc(b)}}</option>`).join('')}}
          </select>
        </label>
        <label class="field-lbl">6. Comfort &amp; Fit Priority
          <select id="occComfSel" class="ctrl">
            ${{['Walkable shoes & breathable layers', 'Unrestricted movement & soft waistbands', 'Modest / covered neckline & sleeves', 'Easy temperature layering'].map(c => `<option value="${{esc(c)}}" ${{pState.occComfort===c?'selected':''}}>${{esc(c)}}</option>`).join('')}}
          </select>
        </label>
      </div>
      <div class="no-print" style="margin-bottom:12px;">
        <button type="button" class="btn btn-gold" id="genOccBtn">Generate 3 Occasion Options</button>
      </div>

      <h3>3 Flexible Options for ${{esc(pState.occType)}} (${{esc(pState.seasonName)}})</h3>
      <div class="item-grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));">${{optsHtml}}</div>

      <h3 style="margin-top:18px;">Saved Occasion Plans (${{savedPlans.length}})</h3>
      ${{savedPlans.length === 0 ? '<div class="item-box">No saved occasion plans yet. Save any option above to include it in your Dashboard and Personal Report.</div>' : `
        <div class="item-grid">
          ${{savedPlans.map(sp => `
            <div class="item-box">
              <div>
                <div class="kicker">${{esc(sp.occasion)}} · ${{esc(sp.formality)}} · ${{esc(sp.season)}}</div>
                <strong>${{esc(sp.selectedOption)}}</strong>
                <p style="margin:4px 0 0;font-size:12.5px;color:var(--espresso);">${{esc(sp.summary)}}</p>
              </div>
              <div class="no-print">
                <button type="button" class="btn btn-secondary" data-del-occ="${{esc(sp.id)}}">Remove Plan</button>
              </div>
            </div>`).join('')}}
        </div>`}}
    </section>`;

  document.getElementById('occTypeSel').addEventListener('change', e => {{ pState.occType = e.target.value; pState.occGenerated = buildOccasionOptions(); renderOccasionsTab(); }});
  document.getElementById('occFormSel').addEventListener('change', e => {{ pState.occFormality = e.target.value; }});
  document.getElementById('occClimSel').addEventListener('change', e => {{ pState.occClimate = e.target.value; }});
  document.getElementById('occSeasonSel').addEventListener('change', e => {{ pState.seasonName = e.target.value; pState.occGenerated = buildOccasionOptions(); renderOccasionsTab(); }});
  document.getElementById('occBudSel').addEventListener('change', e => {{ pState.occBudgetMode = e.target.value; }});
  document.getElementById('occComfSel').addEventListener('change', e => {{ pState.occComfort = e.target.value; }});
  document.getElementById('genOccBtn').addEventListener('click', () => {{
    pState.occGenerated = buildOccasionOptions();
    renderOccasionsTab();
    announce(`Generated 3 outfit options for ${{pState.occType}}.`);
  }});

  panel.querySelectorAll('[data-save-occ]').forEach(btn => btn.addEventListener('click', () => {{
    const opt = options[+btn.dataset.saveOcc];
    if (!opt) return;
    store.saveOccasionPlan({{
      occasion: pState.occType,
      formality: pState.occFormality,
      climate: pState.occClimate,
      season: pState.seasonName,
      selectedOption: opt.title,
      summary: `${{opt.garments}} | Metals: ${{opt.jewellery}}`
    }});
    pState.occGenerated = options;
    renderOccasionsTab();
    announce(`Saved ${{pState.occType}} plan.`);
  }}));
  panel.querySelectorAll('[data-del-occ]').forEach(btn => btn.addEventListener('click', () => {{
    store.removeOccasionPlan(btn.dataset.delOcc);
    renderOccasionsTab();
  }}));
}}

// ============================================================================
// MODULE 4: ENRICHED AI PERSONAL STYLIST & PROMPT VAULT
// ============================================================================
function buildReusableAiProfileText() {{
  const s = getSeasonObj(pState.seasonName);
  const prof = store.loadProfile();
  const p = prof.status === 'ok' ? prof.profile : null;
  const owned = store.loadWardrobe().wardrobe.items.filter(x => x.owned).slice(0, 10).map(x => `${{x.name}} (${{x.category}}${{x.colourName ? ', ' + x.colourName : ''}})`).join(', ');
  const coreStr = s.core_colors.map(c => `${{c.name}} ${{c.hex}}`).join(', ');
  const neuStr = s.power_neutrals.map(c => `${{c.name}} ${{c.hex}}`).join(', ');
  const accStr = (s.accent_colors || []).slice(0, 6).map(c => `${{c.name}} ${{c.hex}}`).join(', ');

  return [
    'MY REUSABLE PERSONAL STYLE PROFILE (SELF-GUIDED · NO PHOTOS INCLUDED)',
    `- Primary Colour Direction: ${{s.season_name}} (Close sister: ${{s.runner_up}} | Confidence: ${{(p && p.colour && p.colour.confidence) || 'Shortlist'}})`,
    `- Visual Traits: Undertone ${{(p && p.colour && p.colour.undertone) || s.undertone}} | Value ${{(p && p.colour && p.colour.depth) || s.value}} | Chroma ${{(p && p.colour && p.colour.chroma) || s.chroma}}`,
    `- Signature Core Swatches (12): ${{coreStr}}`,
    `- Power Neutrals (8): ${{neuStr}}`,
    `- Statement Accents: ${{accStr}}`,
    `- Best Jewellery Metals: ${{s.best_metals.join(', ')}}`,
    `- Style & Lifestyle Preferences: ${{(p && p.style && p.style.preferredStyles.length) ? p.style.preferredStyles.join(', ') : pState.capStyle}} | Climate: ${{(p && p.style && p.style.climate) || pState.capClimate}}`,
    `- Budget Context: ${{(p && p.budget && p.budget.amount !== null) ? ((p.budget.currency || '') + ' ' + p.budget.amount) : 'Intentional low cost-per-wear'}}`,
    `- Owned Closet Staples to Prioritise First: ${{owned || 'Add your owned staples here'}}`,
    `Rules for AI Assistant: Treat this as subjective self-guided styling (not a clinical or consultant service); never invent cosmetic brand SKUs; prioritise clothes I already own before suggesting new buys.`
  ].join('\\n');
}}

function renderPromptsTab() {{
  if (!pState.aiProfileText) pState.aiProfileText = buildReusableAiProfileText();
  const categories = [
    'All', 'Colour analysis', 'Outfit creation', 'Shopping', 'Capsule wardrobe',
    'Closet organisation', 'Beauty', 'Occasion styling', 'Budget-conscious styling', 'Travel styling'
  ];
  const filtered = PROMPTS.filter(p => pState.promptCat === 'All' || p.category === pState.promptCat);

  const catPills = categories.map(cat => {{
    const cnt = cat === 'All' ? PROMPTS.length : PROMPTS.filter(p => p.category === cat).length;
    return `<button type="button" class="pill ${{pState.promptCat === cat ? 'active' : ''}}" data-pcat="${{esc(cat)}}">${{esc(cat)}} (${{cnt}})</button>`;
  }}).join('');

  panel.innerHTML = `
    <section class="card">
      <div class="kicker">Module 04 · AI Personal Stylist &amp; 12-Prompt Vault</div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;">
        <h2 style="margin:2px 0;border:none;">Copy-ready prompts &amp; editable AI Style Profile</h2>
        <a class="btn btn-secondary no-print" href="${{NOTION_URL}}" target="_blank" rel="noopener">Open Notion Template &rarr;</a>
      </div>
      <div class="callout">
        <strong>How external AI prompts work &amp; privacy notice:</strong> This product does <strong>not</strong> contain its own integrated cloud AI engine, requires <strong>no paid AI subscription</strong> (works with free ChatGPT, Gemini, Claude, or Copilot), and <strong>never transmits your data to external services automatically</strong>. Nothing leaves your device unless you choose to copy text below and paste it into an external assistant—share sampled HEX codes and text notes rather than face photos.
      </div>

      <div style="background:var(--bg);border:1.5px solid var(--gold);border-radius:12px;padding:14px;margin:12px 0;">
        <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <strong>Editable Reusable Personal Style Profile (Paste at the top of any AI chat)</strong>
          <div style="display:flex;flex-wrap:wrap;gap:8px;">
            <select id="promptSeasonSel" class="ctrl" style="width:auto;" aria-label="Switch season for AI profile">${{seasonOptionsHtml(pState.seasonName)}}</select>
            <button type="button" class="btn btn-secondary" id="refreshAiProfileBtn">Refresh From Saved Profile</button>
            <button type="button" class="btn btn-gold" id="copyAiProfileBtn">Copy My AI Style Profile</button>
          </div>
        </div>
        <textarea id="aiProfileArea" class="ctrl" rows="7" aria-label="Editable Personal Style Profile for external AI">${{esc(pState.aiProfileText)}}</textarea>
      </div>

      <div class="pill-row no-print" role="group" aria-label="Filter prompts by category">${{catPills}}</div>

      <div>
        ${{filtered.map((p, idx) => `
          <article class="card" style="background:var(--white);border:1px solid var(--gold);">
            <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:flex-start;">
              <div>
                <div class="kicker">${{esc(p.category || 'Styling')}}</div>
                <h3 style="margin:2px 0;">${{esc(p.title)}}</h3>
              </div>
              <div class="no-print" style="display:flex;flex-wrap:wrap;gap:6px;">
                <button type="button" class="btn btn-gold" data-copy-with-prof="${{p.number}}">Copy Prompt + My Profile</button>
                <button type="button" class="btn btn-secondary" data-copy-raw="${{p.number}}">Copy Template Only</button>
              </div>
            </div>
            <p style="margin:6px 0 4px;font-size:13.5px;"><strong>Purpose:</strong> ${{esc(p.purpose || p.when_to_use)}}</p>
            <p style="margin:4px 0;font-size:13px;color:var(--espresso);"><strong>Instructions:</strong> ${{esc(p.instructions || p.when_to_use)}}<br><strong>Required inputs:</strong> ${{esc(p.required_inputs || p.inputs)}}</p>
            <pre class="prompt-pre">${{esc(p.template)}}</pre>
            <details class="sub-acc">
              <summary>Example Input, Example Output, How to Use &amp; Limitations</summary>
              <div style="padding:8px 0;font-size:13px;display:grid;gap:6px;">
                <div><strong>Example input:</strong> ${{esc(p.example_input || '')}}</div>
                <div><strong>Example output:</strong> ${{esc(p.example_output || '')}}</div>
                <div><strong>How to use:</strong> ${{esc(p.how_to_use || '')}}</div>
                <div><strong>Limitations:</strong> ${{esc(p.limitations || '')}}</div>
                <div style="color:var(--espresso);"><strong>${{esc(p.privacy_reminder || '')}}</strong></div>
              </div>
            </details>
          </article>`).join('')}}
      </div>
    </section>`;

  document.getElementById('aiProfileArea').addEventListener('input', e => {{ pState.aiProfileText = e.target.value; }});
  document.getElementById('promptSeasonSel').addEventListener('change', e => {{
    pState.seasonName = e.target.value;
    pState.aiProfileText = buildReusableAiProfileText();
    renderPromptsTab();
  }});
  document.getElementById('refreshAiProfileBtn').addEventListener('click', () => {{
    pState.aiProfileText = buildReusableAiProfileText();
    renderPromptsTab();
    announce('Refreshed AI Style Profile text from your saved profile and closet.');
  }});
  document.getElementById('copyAiProfileBtn').addEventListener('click', (e) => {{
    const txt = document.getElementById('aiProfileArea').value;
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).catch(() => {{}});
    e.currentTarget.textContent = 'Copied Profile!';
    setTimeout(() => {{ e.currentTarget.textContent = 'Copy My AI Style Profile'; }}, 1400);
    announce('Copied reusable Personal Style Profile block.');
  }});
  panel.querySelectorAll('[data-pcat]').forEach(btn => btn.addEventListener('click', () => {{
    pState.promptCat = btn.dataset.pcat;
    renderPromptsTab();
  }}));
  panel.querySelectorAll('[data-copy-raw]').forEach(btn => btn.addEventListener('click', () => {{
    const pObj = PROMPTS.find(x => x.number === +btn.dataset.copyRaw);
    if (!pObj) return;
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(pObj.template).catch(() => {{}});
    btn.textContent = 'Copied!';
    setTimeout(() => {{ btn.textContent = 'Copy Template Only'; }}, 1400);
  }}));
  panel.querySelectorAll('[data-copy-with-prof]').forEach(btn => btn.addEventListener('click', () => {{
    const pObj = PROMPTS.find(x => x.number === +btn.dataset.copyWithProf);
    if (!pObj) return;
    const profBlock = document.getElementById('aiProfileArea').value;
    const combined = profBlock + '\\n\\n---\\n\\n' + pObj.template.replaceAll('[PASTE MY SEASON BLOCK]', profBlock).replaceAll('[PASTE MY 40-COLOUR SEASON BLOCK]', profBlock);
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(combined).catch(() => {{}});
    btn.textContent = 'Copied With Profile!';
    setTimeout(() => {{ btn.textContent = 'Copy Prompt + My Profile'; }}, 1500);
    announce(`Copied ${{pObj.title}} pre-filled with your Style Profile.`);
  }}));
}}

function renderActiveTab() {{
  if (pState.tab === 'capsule') renderCapsuleTab();
  else if (pState.tab === 'closet') renderClosetTab();
  else if (pState.tab === 'impulse') renderImpulseTab();
  else if (pState.tab === 'occasions') renderOccasionsTab();
  else renderPromptsTab();
}}

switchPlannerTab(pState.tab, false);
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
    p = build_planner_page()
    print(f"Built Modules 4–7 Planner Studio: {p}")
