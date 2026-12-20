#!/usr/bin/env python3
"""
F10 + Module 8: Central Progress Dashboard, Personal Style Profile Editor, Unified Report Service,
Installable Offline App (`/app/`) & Versioned Service Worker Generator.
Creates:
  - `dist/deploy_web/app/index.html` (Central Guided Dashboard across all 8 Modules, Continue Where I
    Left Off, Editable Personal Style Profile, Unified Personal Report Print/Download, Full JSON
    Backup Export/Import, Two-Step Safe Reset, 16 Season Cards/Lookbooks/Guides, and 12 Prompts)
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
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from apply_360_hardening import load_font  # noqa: E402
from build_web_studios import get_product_counts, load_policy_tokens  # noqa: E402


def _draw_pwa_icon(size: int, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (size, size), "#1E1E1E")
    dr = ImageDraw.Draw(im)
    pad = max(8, size // 14)
    dr.rectangle([pad, pad, size - pad, size - pad], outline="#C8A97E", width=max(3, size // 64))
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
    arch_p = root / "data" / "passport_archetypes.json"
    if not arch_p.exists():
        arch_p = ROOT / "data" / "passport_archetypes.json"
    passport_archetypes = json.loads(arch_p.read_text(encoding="utf-8")) if arch_p.exists() else {}
    viral_app_needed = any(bool(features.get(k)) for k in ("drape_reveal", "consistency_check", "colour_passport"))
    viral_app_script = '<script src="../js/viral_tools.js"></script>' if viral_app_needed else ""
    cons_step_li = "<li>11. Run a Consistency Check (Optional)</li>" if features.get("consistency_check") else ""
    cons_stat_box = (
        '<div class="stat-box"><div class="k">Consistency Check</div><div class="v" id="snapConsistency"><a class="inline-link" href="../draping-studio/?tool=consistency" style="padding:0;min-height:44px;">Not checked yet &rarr;</a></div></div>'
        if features.get("consistency_check")
        else ""
    )
    cons_mod1_link = (
        '<a class="btn btn-secondary" href="../draping-studio/?tool=consistency">Consistency</a>'
        if features.get("consistency_check")
        else ""
    )
    app_passport_btn_html = (
        '<button type="button" class="btn btn-gold" id="openAppPassportBtn" style="margin-top:6px;width:100%;">&#129706; Create Colour Passport</button>'
        if features.get("colour_passport")
        else ""
    )
    app_passport_modal_html = """
<div id="appPassportModal" role="dialog" aria-modal="true" aria-labelledby="appPassTitle" style="position:fixed;inset:0;background:rgba(30,30,30,0.78);display:none;align-items:center;justify-content:center;padding:16px;z-index:100;">
  <div style="background:#FAF7F2;border:1.5px solid #C8A97E;border-radius:14px;max-width:460px;width:100%;max-height:92vh;overflow-y:auto;padding:16px;text-align:center;">
    <h2 id="appPassTitle" style="font-family:'Playfair Display',Georgia,serif;font-size:20px;margin:0 0 8px;">Your Colour Passport</h2>
    <div id="appPassportBody"></div>
  </div>
</div>""" if features.get("colour_passport") else ""

    snap_consistency_js = """
  const snapConsEl = document.getElementById('snapConsistency');
  if (snapConsEl) {
    if (consistency && typeof consistency.trustScore === 'number') {
      snapConsEl.textContent = `Trust Score: ${consistency.trustScore} · ${consistency.label}`;
    } else {
      snapConsEl.innerHTML = `<a class="inline-link" href="../draping-studio/?tool=consistency" style="padding:0;min-height:44px;">Not checked yet &rarr;</a>`;
    }
  }""" if features.get("consistency_check") else ""

    app_passport_js = """
if (FEATURES.colour_passport && document.getElementById('openAppPassportBtn') && document.getElementById('appPassportModal')) {
  let appPassUrl = null;
  let appPassTimer = null;
  let appPassSize = '1080x1350';
  const modal = document.getElementById('appPassportModal');
  const bodyEl = document.getElementById('appPassportBody');

  const revokeAppPass = () => {
    if (appPassTimer) { clearTimeout(appPassTimer); appPassTimer = null; }
    if (appPassUrl) { URL.revokeObjectURL(appPassUrl); appPassUrl = null; }
  };
  const closeAppPass = () => { modal.style.display = 'none'; revokeAppPass(); };

  const renderAppPass = async () => {
    const p = store ? store.loadProfile().profile : null;
    const v2 = store ? store.readColourResults() : [];
    const activeName = (p && p.colour && p.colour.primarySeason) || (v2[0] ? v2[0].season : '');
    if (!activeName || !window.GlowViral) {
      bodyEl.innerHTML = `
        <p style="font-size:13.5px;color:#4A423B;margin:8px 0 14px;">Save a season first (Tab 3 or Settle-It), then come back.</p>
        <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
          <a class="btn btn-gold" href="../draping-studio/">Open Draping Studio &rarr;</a>
          <button type="button" class="btn btn-secondary" id="closeAppPassEmptyBtn">Close</button>
        </div>`;
      document.getElementById('closeAppPassEmptyBtn').addEventListener('click', closeAppPass);
      return;
    }
    const sObj = SEASONS.find(s => s.season_name === activeName) || SEASONS[0];
    const runnerUp = (p && p.colour && p.colour.alternativeSeason) || (v2[0] ? v2[0].runnerUp : sObj.runner_up);
    const conf = (p && p.colour && p.colour.confidence) || (v2[0] ? v2[0].confidence : 'Leaning');
    const cons = store ? store.loadConsistency().consistency : null;
    const gObj = GUIDES[sObj.season_name];
    const metals = (gObj && gObj.gems_accessories && gObj.gems_accessories.metal_finishes) ? gObj.gems_accessories.metal_finishes : (sObj.best_metals || sObj.metals || ['Gold']);

    if (document.fonts && document.fonts.ready) { try { await document.fonts.ready; } catch (_) {} }
    const cv = document.createElement('canvas');
    GlowViral.renderColourPassportCanvas(cv, {
      size: appPassSize,
      seasonObj: sObj,
      runnerUp,
      confidence: conf,
      consistency: cons,
      archetypes: PASSPORT_ARCHETYPES,
      metals,
      brandUpper: BRAND_UPPER,
      editionUpper: EDITION_UPPER
    });
    const blob = await new Promise(res => cv.toBlob(res, 'image/png'));
    cv.width = 0; cv.height = 0;
    if (!blob) return;
    revokeAppPass();
    appPassUrl = URL.createObjectURL(blob);
    const tag = appPassSize === '1080x1920' ? '9x16' : '4x5';
    const fname = `capsule-glow-passport-${GlowViral.seasonSlug(sObj.season_name)}-${tag}.png`;
    let shareFile = null;
    try { shareFile = new File([blob], fname, { type: 'image/png' }); } catch (_) {}
    const canSh = Boolean(shareFile && navigator.canShare && navigator.share && navigator.canShare({ files: [shareFile] }));

    bodyEl.innerHTML = `
      <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-bottom:10px;" role="group" aria-label="Passport format size">
        <button type="button" class="btn ${appPassSize === '1080x1350' ? '' : 'btn-secondary'}" data-app-psize="1080x1350">1080&times;1350 (Feed 4:5)</button>
        <button type="button" class="btn ${appPassSize === '1080x1920' ? '' : 'btn-secondary'}" data-app-psize="1080x1920">1080&times;1920 (Story 9:16)</button>
      </div>
      <img src="${appPassUrl}" alt="Colour Passport preview" style="width:100%;max-height:46vh;object-fit:contain;border-radius:8px;border:1px solid #EAE2D6;margin-bottom:10px;">
      <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
        ${canSh ? '<button type="button" class="btn btn-gold" id="appSharePassBtn">Share Passport</button>' : ''}
        <a class="btn btn-gold" id="appDownloadPassLink" href="${appPassUrl}" download="${fname}">Download PNG</a>
        <button type="button" class="btn btn-secondary" id="closeAppPassModalBtn">Close</button>
      </div>`;
    bodyEl.querySelectorAll('[data-app-psize]').forEach(b => b.addEventListener('click', () => {
      appPassSize = b.dataset.appPsize;
      renderAppPass();
    }));
    if (canSh && document.getElementById('appSharePassBtn')) {
      document.getElementById('appSharePassBtn').addEventListener('click', async () => {
        try { await navigator.share({ files: [shareFile], title: 'My Colour Passport' }); } catch (_) {}
      });
    }
    document.getElementById('closeAppPassModalBtn').addEventListener('click', closeAppPass);
    appPassTimer = setTimeout(revokeAppPass, 60000);
  };

  document.getElementById('openAppPassportBtn').addEventListener('click', () => {
    modal.style.display = 'flex';
    renderAppPass();
  });
  modal.addEventListener('click', (e) => { if (e.target === modal) closeAppPass(); });
}""" if features.get("colour_passport") else ""
    prompts = json.loads((root / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)

    app_dir.mkdir(parents=True, exist_ok=True)
    icons_dir = app_dir / "icons"
    _draw_pwa_icon(192, icons_dir / "icon-192.png")
    _draw_pwa_icon(512, icons_dir / "icon-512.png")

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
        "name": f"{cfg['brand_name']} · {cfg['product_name']}",
        "short_name": "Glow Kit",
        "description": "Self-guided 16-season colour discovery, Blueprint, Colour Match, Buy-or-Skip, Capsule Builder, Closet Audit, Occasion Planner & Prompt Vault. 100% on-device.",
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

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    support_email = html_lib.escape(cfg["support_email"])
    drive_url = html_lib.escape(cfg["google_drive_bundle_url"])
    sheet_url = html_lib.escape(cfg["google_sheet_copy_url"])
    notion_url = html_lib.escape(cfg["notion_prompt_vault_url"])
    licence = html_lib.escape(pol["LICENCE_LINE"])
    refund = html_lib.escape(pol["REFUND_SENTENCE"])

    clean_seasons = []
    for s in seasons:
        clean_seasons.append({
            "season_name": s["season_name"],
            "crosswalk_12": s["crosswalk_12"],
            "undertone": s.get("undertone", ""),
            "metals": s.get("metals", []),
            "core_colors": s.get("core_colors", [])[:12],
            "neutrals": (s.get("power_neutrals") or s.get("neutrals") or [])[:6],
            "accents": (s.get("accent_colors") or [])[:4],
        })

    app_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#1E1E1E">
<title>{brand} · Central Styling Dashboard &amp; Offline App Hub</title>
<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" href="./icons/icon-192.png">
<link rel="apple-touch-icon" href="./icons/icon-192.png">
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; --ok:#1E5631; --warn:#7A4B00; --danger:#8B1E2D; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:0.01ms !important; transition-duration:0.01ms !important; }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14.5px; line-height:1.5; padding-bottom:48px; overflow-x:hidden; }}
header {{ background:var(--white); border-bottom:1px solid var(--sand); padding:12px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:18px; font-weight:600; }}
.wrap {{ max-width:1060px; margin:0 auto; padding:18px 14px; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(24px,4.5vw,36px); margin:4px 0 8px; line-height:1.15; }}
h2 {{ font-family:'Playfair Display',Georgia,serif; font-size:21px; margin:24px 0 10px; border-bottom:1px solid var(--gold); padding-bottom:4px; }}
h3 {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; margin:0 0 4px; }}
.hub-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr)); gap:12px; }}
.hub-card {{ background:var(--white); border:1px solid var(--gold); border-radius:12px; padding:14px; display:flex; flex-direction:column; justify-content:space-between; gap:10px; min-width:0; overflow-wrap:anywhere; }}
.hub-card p {{ margin:0; font-size:13px; color:var(--espresso); }}
.status-pill {{ display:inline-block; font-size:12px; font-weight:700; padding:3px 9px; border-radius:999px; background:var(--sand); color:var(--ink); margin-bottom:6px; }}
.status-pill.done {{ background:#E3F2E8; color:var(--ok); border:1px solid #9AC7A8; }}
.hub-panel {{ background:var(--white); border:1px solid var(--gold); border-radius:14px; padding:16px; margin:14px 0; min-width:0; }}
.hub-panel summary {{ font-family:'Playfair Display',Georgia,serif; font-size:19px; font-weight:600; cursor:pointer; min-height:44px; min-width:44px; display:flex; align-items:center; justify-content:space-between; gap:8px; }}
.form-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr)); gap:12px; margin-top:12px; }}
.field {{ display:flex; flex-direction:column; gap:4px; min-width:0; }}
.field label {{ font-size:12.5px; font-weight:700; color:var(--espresso); }}
.field input:not([type="checkbox"]):not([type="hidden"]), .field select, .field textarea {{ width:100%; min-height:44px; min-width:44px; padding:9px 11px; border:1px solid var(--ink); border-radius:8px; background:var(--bg); color:var(--ink); font-family:inherit; font-size:14px; }}
input[type="checkbox"] {{ min-width:44px; min-height:44px; cursor:pointer; flex-shrink:0; }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:13.5px; font-weight:600; padding:9px 14px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; text-align:center; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.btn-secondary {{ background:var(--sand); color:var(--ink); border-color:var(--gold); }}
.btn-danger {{ background:var(--danger); color:var(--white); border-color:var(--danger); }}
.banner {{ background:var(--sand); border-left:4px solid var(--gold); padding:12px 14px; border-radius:8px; font-size:13.5px; margin:12px 0; }}
.banner a, footer a, .inline-link {{ color:var(--ink); font-weight:700; display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; padding:6px 10px; }}
.resume-bar {{ background:var(--white); border:2px solid var(--gold); border-radius:12px; padding:12px 16px; margin:12px 0; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }}
.journey-steps {{ display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 4px; padding:0; list-style:none; font-size:12px; }}
.journey-steps li {{ background:var(--white); border:1px solid var(--sand); border-radius:999px; padding:4px 10px; color:var(--espresso); }}
.summary-strip {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,195px),1fr)); gap:10px; margin:12px 0; }}
.stat-box {{ background:var(--bg); border:1px solid var(--sand); border-radius:10px; padding:10px 12px; min-width:0; }}
.stat-box .k {{ font-size:12px; text-transform:uppercase; letter-spacing:0.08em; color:var(--espresso); font-weight:700; }}
.stat-box .v {{ font-size:15px; font-weight:700; margin-top:2px; overflow-wrap:anywhere; }}
.report-sec {{ border-top:1px solid var(--sand); padding:12px 0; page-break-inside:avoid; }}
.report-sec:first-child {{ border-top:none; padding-top:4px; }}
.report-sec h4 {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; margin:0 0 6px; }}
.report-sec ul {{ margin:4px 0 0; padding-left:18px; font-size:13.5px; }}
.toast {{ position:fixed; bottom:16px; right:16px; background:var(--ink); color:var(--bg); border:2px solid var(--gold); padding:12px 16px; border-radius:12px; display:none; align-items:center; gap:10px; z-index:99; }}
.toast.show {{ display:flex; }}
.prompt-card {{ background:var(--white); border:1px solid var(--sand); border-radius:10px; padding:12px; margin-bottom:10px; min-width:0; }}
.prompt-card pre {{ white-space:pre-wrap; overflow-wrap:anywhere; word-break:break-word; max-width:100%; background:var(--bg); padding:8px; border-left:3px solid var(--gold); font-size:12px; margin:8px 0; }}
.sr-status {{ font-size:13px; font-weight:600; color:var(--ok); min-height:20px; margin-top:6px; }}
footer {{ max-width:1060px; margin:24px auto 0; padding:12px 14px; font-size:12px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
@media print {{
  header, .no-print, footer, .toast {{ display:none !important; }}
  body {{ background:#FFFFFF; color:#000000; padding:0; font-size:12pt; }}
  .wrap {{ max-width:100%; padding:0; margin:0; }}
  #unifiedReportPrintArea {{ display:block !important; border:none !important; padding:0 !important; }}
}}
</style>
</head>
<body>
<header>
  <div class="brand">{brand} · Central Styling Hub ({edition})</div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <button type="button" class="btn btn-gold" id="installPwaBtn" style="display:none;">Install App to Phone</button>
    <a class="btn btn-secondary" href="../draping-studio/">Draping Studio</a>
    <a class="btn btn-secondary" href="../blueprint/">Blueprint</a>
    <a class="btn btn-secondary" href="../planner/">Capsule &amp; Planner</a>
    <a class="btn btn-secondary" href="../help/">Help</a>
  </div>
</header>

<main class="wrap">
  <section class="no-print" aria-labelledby="dashHeading">
    <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.13em;color:var(--espresso);font-weight:700;">Self-Guided Digital System · 100% On-Device · Zero Photo Uploads</div>
    <h1 id="dashHeading">{prod}</h1>
    <p style="margin:0 0 8px;color:var(--espresso);max-width:860px;">
      Welcome to your self-guided personal colour and capsule wardrobe workspace. Follow the progressive steps below in order, or jump straight into any module—your saved colour direction, style profile, and closet items connect automatically across every tool on this device.
    </p>
    <ol class="journey-steps" aria-label="Suggested progressive customer journey">
      <li>1. Start Here</li>
      <li>2. Personal Style Profile</li>
      <li>3. Colour Discovery</li>
      <li>4. Colour &amp; Beauty Blueprint</li>
      <li>5. Colour Match &amp; Buy-or-Skip</li>
      <li>6. Capsule Builder</li>
      <li>7. Closet Audit &amp; Impulse Shield</li>
      <li>8. AI Prompt Vault</li>
      <li>9. Occasion Planner</li>
      <li>10. Personal Report &amp; Backup</li>
      {cons_step_li}
    </ol>

    <div class="resume-bar" id="continueBanner" aria-live="polite">
      <div>
        <strong id="continueTitle">Start Your Guided Journey</strong>
        <div id="continueSub" style="font-size:13px;color:var(--espresso);">Begin by setting optional profile preferences below or testing daylight drapes in the Colour Discovery Studio.</div>
      </div>
      <a class="btn btn-gold" id="continueActionLink" href="../draping-studio/">Start Colour Discovery &rarr;</a>
    </div>

    <div class="summary-strip" id="quickSnapshotStrip">
      <div class="stat-box"><div class="k">Colour Direction</div><div class="v" id="snapSeason">Not saved yet</div>{app_passport_btn_html}</div>
      <div class="stat-box"><div class="k">Shopping Shortlist</div><div class="v" id="snapShopping">0 saved items</div></div>
      <div class="stat-box"><div class="k">Capsule Plan</div><div class="v" id="snapCapsule">Not created yet</div></div>
      <div class="stat-box"><div class="k">Closet &amp; Occasions</div><div class="v" id="snapClosetOcc">0 closet · 0 plans</div></div>
      {cons_stat_box}
    </div>

    <h2>1. Guided Modules &amp; Live Completion Status</h2>
    <div class="hub-grid" id="moduleStatusGrid">
      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus1">Not started yet</span>
          <h3>Module 1 · Colour Discovery Studio</h3>
          <p>Daylight photo prep, Lighting Fix, 4-dimension guided check (undertone, depth, chroma, contrast), 16 seasons &amp; Settle-It tie-breakers.</p>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <a class="btn" href="../draping-studio/">Open Studio &rarr;</a>
          <a class="btn btn-secondary" href="../draping-studio/?tool=settle">Settle-It</a>
          {cons_mod1_link}
        </div>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus2">16 seasons ready</span>
          <h3>Module 2 · Colour &amp; Beauty Blueprint</h3>
          <p>12 signature shades, power neutrals, caution shades, jewellery metals, makeup &amp; hair families, 12 outfit combinations, and printable swatch sheets.</p>
        </div>
        <a class="btn btn-gold" href="../blueprint/">Open Blueprint &rarr;</a>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus3">0 items saved</span>
          <h3>Module 3 · Shopping &amp; Buy-or-Skip</h3>
          <p>Check clothing photos by category with CIEDE2000 harmony, image-quality warnings, multi-factor Buy-or-Skip reflection, and a shopping shortlist.</p>
        </div>
        <a class="btn" href="../draping-studio/?tool=match">Open Colour Match &rarr;</a>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus4">12 prompts ready</span>
          <h3>Module 4 · AI Stylist &amp; Prompt Vault</h3>
          <p>12 structured prompts across 9 styling categories with examples, limitations, privacy notes, and an editable Personal Style Profile copier.</p>
        </div>
        <a class="btn btn-secondary" href="../planner/?tab=prompts">Open Prompt Vault &rarr;</a>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus5">Not created yet</span>
          <h3>Module 5 · Capsule Wardrobe Builder</h3>
          <p>Build an adaptable capsule by lifestyle, climate, and budget—match owned closet items, edit quantities, and export shopping priorities.</p>
        </div>
        <a class="btn" href="../planner/?tab=capsule">Open Capsule Builder &rarr;</a>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus6">0 closet items</span>
          <h3>Module 6 · Closet Audit &amp; Impulse Shield</h3>
          <p>Track clothing cost-per-wear in your chosen currency, spot overlaps, run 10–30 photo rail scans, or pause purchases with 24h/48h Impulse Shield.</p>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <a class="btn" href="../planner/?tab=closet">Closet Audit &rarr;</a>
          <a class="btn btn-secondary" href="../planner/?tab=impulse">Impulse Shield</a>
        </div>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus7">0 plans saved</span>
          <h3>Module 7 · Style &amp; Occasion Planner</h3>
          <p>Generate 3 flexible outfit, colour, accessory, jewellery, and makeup directions across 13 everyday, work, festive, wedding, and travel occasions.</p>
        </div>
        <a class="btn btn-gold" href="../planner/?tab=occasions">Open Occasion Planner &rarr;</a>
      </article>

      <article class="hub-card">
        <div>
          <span class="status-pill" id="modStatus8">Saved locally</span>
          <h3>Module 8 · Saved Shortlists &amp; Gift Studio</h3>
          <p>Review up to 20 saved draping shortlists in My Palette, or create a personalised 4:5 greeting image or 5&times;7&quot; print for a separate gift copy.</p>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <a class="btn btn-secondary" href="../draping-studio/?tool=mypalette">My Palette</a>
          <a class="btn btn-secondary" href="../gift-studio/">Gift Studio</a>
        </div>
      </article>
    </div>

    <h2>2. Personal Style Profile (Shared Across All Modules)</h2>
    <details class="hub-panel" id="profileEditorDetails">
      <summary>
        <span>Edit Your Personal Style Profile <span id="profileBadgeText" style="font-family:'DM Sans',sans-serif;font-size:13px;font-weight:600;color:var(--espresso);"></span></span>
        <span style="font-family:'DM Sans',sans-serif;font-size:13px;color:var(--espresso);">All fields optional</span>
      </summary>
      <p style="font-size:13px;color:var(--espresso);margin:8px 0 4px;">
        Update your colour direction or wardrobe preferences once here and every module (Blueprint, Buy-or-Skip, Capsule Builder, Closet Audit, Occasion Planner, and AI Prompt Vault) will reuse it automatically. Do not enter sensitive personal identifiers; everything stays in this browser.
      </p>
      <form id="profileForm">
        <div class="form-grid">
          <div class="field">
            <label for="pfPrimarySeason">Primary Colour Season / Direction</label>
            <select id="pfPrimarySeason"><option value="">Undecided / still exploring</option></select>
          </div>
          <div class="field">
            <label for="pfSecondarySeason">Alternative / Sister Direction</label>
            <select id="pfSecondarySeason"><option value="">None selected</option></select>
          </div>
          <div class="field">
            <label for="pfConfidence">Assessment Confidence</label>
            <select id="pfConfidence">
              <option value="">Undecided</option>
              <option value="Close call">Close call (testing two palettes)</option>
              <option value="Leaning">Leaning</option>
              <option value="Clear">Clear</option>
            </select>
          </div>
          <div class="field">
            <label for="pfUndertone">Undertone</label>
            <select id="pfUndertone">
              <option value="">Not set</option>
              <option value="warm">Warm</option>
              <option value="cool">Cool</option>
              <option value="neutral">Neutral</option>
              <option value="olive">Olive</option>
              <option value="unsure">Unsure</option>
            </select>
          </div>
          <div class="field">
            <label for="pfDepth">Depth / Value</label>
            <select id="pfDepth">
              <option value="">Not set</option>
              <option value="light">Light</option>
              <option value="medium">Medium</option>
              <option value="deep">Deep</option>
              <option value="unsure">Unsure</option>
            </select>
          </div>
          <div class="field">
            <label for="pfChroma">Chroma (Clarity vs. Softness)</label>
            <select id="pfChroma">
              <option value="">Not set</option>
              <option value="clear">Clear / Bright</option>
              <option value="medium">Medium / Balanced</option>
              <option value="soft">Soft / Muted</option>
              <option value="unsure">Unsure</option>
            </select>
          </div>
          <div class="field">
            <label for="pfContrast">Feature Contrast</label>
            <select id="pfContrast">
              <option value="">Not set</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="unsure">Unsure</option>
            </select>
          </div>
          <div class="field">
            <label for="pfClimate">Broad Climate Preference</label>
            <select id="pfClimate">
              <option value="">Unspecified</option>
              <option value="temperate">Temperate / Mild</option>
              <option value="four-season">Four-Season Mix</option>
              <option value="warm-humid">Warm &amp; Humid</option>
              <option value="hot-dry">Hot &amp; Dry</option>
              <option value="cool-continental">Cool / Continental</option>
              <option value="cold-winter">Cold / Winter-Heavy</option>
            </select>
          </div>
          <div class="field">
            <label for="pfCurrency">Preferred Currency</label>
            <select id="pfCurrency">
              <option value="">Not set</option>
              <option value="USD">USD ($)</option>
              <option value="GBP">GBP (£)</option>
              <option value="EUR">EUR (€)</option>
              <option value="CAD">CAD (CA$)</option>
              <option value="AUD">AUD (A$)</option>
              <option value="CHF">CHF</option>
              <option value="GEL">GEL (₾)</option>
            </select>
          </div>
          <div class="field">
            <label for="pfBudget">Optional Clothing Budget (Amount)</label>
            <input id="pfBudget" type="number" min="0" max="1000000" step="1" placeholder="e.g., 250">
          </div>
          <div class="field">
            <label for="pfStyles">Preferred Clothing Styles (comma-separated)</label>
            <input id="pfStyles" type="text" maxlength="180" placeholder="e.g., relaxed tailoring, smart casual">
          </div>
          <div class="field">
            <label for="pfLifestyle">Lifestyle Needs (comma-separated)</label>
            <input id="pfLifestyle" type="text" maxlength="180" placeholder="e.g., hybrid office, weekends, travel">
          </div>
        </div>
        <div class="form-grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));">
          <div class="field">
            <label for="pfFitNotes">Optional Fit &amp; Comfort Preferences</label>
            <input id="pfFitNotes" type="text" maxlength="240" placeholder="e.g., breathable natural fabrics, comfortable flats">
          </div>
          <div class="field">
            <label for="pfWardrobeNotes">Optional Existing Wardrobe Notes</label>
            <input id="pfWardrobeNotes" type="text" maxlength="300" placeholder="e.g., plenty of navy outerwear, missing light tops">
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:12px;">
          <button type="submit" class="btn btn-gold" id="saveProfileBtn">Save Personal Style Profile</button>
          <span id="profileMetaInfo" style="font-size:12px;color:var(--espresso);"></span>
        </div>
        <div class="sr-status" id="profileSaveStatus" role="status" aria-live="polite"></div>
      </form>
    </details>
  </section>

  <section id="unifiedReportPrintArea" class="hub-panel" aria-labelledby="reportHeading">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
      <div>
        <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.12em;color:var(--espresso);font-weight:700;">Unified Personal Export</div>
        <h2 id="reportHeading" style="margin:2px 0 0;border:none;padding:0;">3. Your Personal Colour &amp; Wardrobe Report</h2>
      </div>
      <div class="no-print" style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-gold" id="printUnifiedReportBtn">Print / Save Report (PDF)</button>
        <button type="button" class="btn btn-secondary" id="downloadUnifiedTxtBtn">Download Report (.txt)</button>
      </div>
    </div>
    <p class="no-print" style="font-size:13px;color:var(--espresso);margin:6px 0 10px;">
      Only sections you have actually filled in appear below—unfinished modules are omitted so your report stays clean and practical.
    </p>
    <div id="reportPreviewMount"></div>
  </section>

  <section class="no-print" aria-labelledby="dataControlsHeading">
    <h2 id="dataControlsHeading">4. Privacy, Device Storage, Downloads &amp; Safe Reset</h2>
    <div class="banner">
      <strong>How Device Storage Works (No Cloud Account Sync):</strong> Your photos are processed locally in memory and never uploaded or stored in <code>localStorage</code>. Your saved profile, palette shortlists, closet items, capsule plan, shopping checks, and occasion plans are saved only in this browser on this device. Clearing browser data or switching devices will not transfer them automatically—use <strong>Export Full Backup (.json)</strong> below to keep your own portable copy.
    </div>
    <div class="hub-panel" style="display:grid;gap:12px;">
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
        <button type="button" class="btn" id="exportAllDataBtn">Export Full Backup (.json)</button>
        <button type="button" class="btn btn-secondary" id="importAllDataBtn">Import Backup (.json)</button>
        <input type="file" id="importAllFileInput" accept="application/json,.json" hidden>
        <button type="button" class="btn btn-secondary" id="armResetBtn">Reset Local Data...</button>
      </div>
      <div id="confirmResetBox" style="display:none;background:var(--bg);border:1.5px solid var(--danger);border-radius:10px;padding:12px;">
        <strong>Confirm Safe Local Reset:</strong> This deletes your saved v3 profile, capsule plan, closet inventory, shopping shortlist, and occasion plans from this browser. Export a backup JSON first if you want to keep a copy.
        <label style="display:flex;align-items:center;gap:10px;margin:10px 0;font-weight:600;cursor:pointer;">
          <input type="checkbox" id="alsoClearV2Checkbox">
          <span>Also clear saved Draping Studio shortlist history (<code>glowup.v2.results</code>)</span>
        </label>
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button type="button" class="btn btn-danger" id="confirmResetBtn">Confirm Permanent Local Reset</button>
          <button type="button" class="btn btn-secondary" id="cancelResetBtn">Cancel</button>
        </div>
      </div>
      <div class="sr-status" id="dataControlStatus" role="status" aria-live="polite"></div>

      <div style="border-top:1px solid var(--sand);padding-top:10px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
        <strong style="font-size:13px;">Included Kit Bundles &amp; Worksheets:</strong>
        <a class="btn btn-secondary" href="{drive_url}" target="_blank" rel="noopener">Download Files &amp; Excel (.xlsx)</a>
        <a class="btn btn-secondary" href="{sheet_url}" target="_blank" rel="noopener">Copy 6-Tab Google Sheet</a>
        <a class="btn btn-secondary" href="{notion_url}" target="_blank" rel="noopener">Open Notion Prompt Vault</a>
        <a class="btn btn-secondary" href="../whats-new/">What’s New in v2</a>
        <a class="btn btn-secondary" href="mailto:{support_email}">Support ({support_email})</a>
      </div>
    </div>

    <h2>5. {counts['pocket_cards']} Quick &amp; Full Pocket Cards + {counts['lookbooks']} {counts['lookbook_pages']}-Page Lookbooks + Guides</h2>
    <div style="margin-bottom:10px;">
      <label style="font-weight:600;">Select season to view cards, lookbook &amp; hair/makeup/gem guides:
        <select id="hubSeasonSelect" style="min-height:44px;min-width:44px;max-width:100%;padding:8px 12px;font-size:14px;border-radius:8px;border:1px solid var(--ink);background:var(--white);"></select>
      </label>
    </div>
    <div id="hubSeasonMount" class="hub-card"></div>

    <h2>6. 12-Prompt AI Stylist Vault (1-Click Copy · Share Hex Codes, Not Your Face)</h2>
    <p style="font-size:13px;color:var(--espresso);margin:0 0 10px;">
      Quick-copy any of the 12 core prompts below, or open the <a class="inline-link" href="../planner/?tab=prompts">Full AI Prompt Vault &amp; Profile Copier &rarr;</a> for category filters, required inputs, example outputs, and limitations.
    </p>
    <div id="hubPromptsMount"></div>
  </section>
</main>

<div class="toast" id="swUpdateToast" role="status" aria-live="polite">
  <span>A new offline version of the kit is ready.</span>
  <button type="button" class="btn btn-gold" id="swReloadBtn" style="min-height:44px;padding:6px 14px;">Update Now</button>
</div>
{app_passport_modal_html}

<footer>
  <p>{licence}<br>{refund}</p>
  <nav aria-label="Footer navigation">
    <a href="../draping-studio/">Draping Studio</a>
    <a href="../blueprint/">Blueprint</a>
    <a href="../planner/">Capsule &amp; Planner</a>
    <a href="../gift-studio/">Gift Studio</a>
    <a href="../free-taster/">Free Taster</a>
    <a href="../refunds/#withdraw">Withdraw from contract here</a>
    <a href="../support/">Support &amp; Privacy</a>
    <a href="../legal/">Legal Pack</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<script src="../js/color_science.js"></script>
<script src="../js/shared_store.js"></script>
{viral_app_script}
<script>
const FEATURES = {json.dumps(features)};
const PASSPORT_ARCHETYPES = {json.dumps(passport_archetypes, ensure_ascii=False)};
const BRAND_UPPER = {json.dumps(cfg["brand_name"].upper())};
const EDITION_UPPER = {json.dumps(cfg["edition_label"].upper())};
const SEASONS = {json.dumps(clean_seasons, ensure_ascii=False)};
const GUIDES = {json.dumps(guides, ensure_ascii=False)};
const PROMPTS = {json.dumps(prompts, ensure_ascii=False)};

const store = window.GlowShared ? window.GlowShared.createSharedStore() : null;

function esc(s) {{
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}}

function crosswalkDistinct(seasonName, cw) {{
  const c = String(cw || '').replace(/\\s*\\(12-Season Core\\)\\s*$/i, '').trim();
  return (!c || c.toLowerCase() === String(seasonName || '').trim().toLowerCase()) ? '' : c;
}}

const sel = document.getElementById('hubSeasonSelect');
const sMount = document.getElementById('hubSeasonMount');
const pfPrimary = document.getElementById('pfPrimarySeason');
const pfSecondary = document.getElementById('pfSecondarySeason');

SEASONS.forEach((s, idx) => {{
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  const o = document.createElement('option');
  o.value = idx;
  o.textContent = `${{String(idx + 1).padStart(2, '0')}}. ${{s.season_name}}${{cw ? ' (' + cw + ')' : ''}}`;
  sel.appendChild(o);

  const p1 = document.createElement('option');
  p1.value = s.season_name;
  p1.textContent = s.season_name + (cw ? ` (${{cw}})` : '');
  pfPrimary.appendChild(p1);

  const p2 = document.createElement('option');
  p2.value = s.season_name;
  p2.textContent = s.season_name + (cw ? ` (${{cw}})` : '');
  pfSecondary.appendChild(p2);
}});

function renderSeasonHub() {{
  const idx = +sel.value;
  const s = SEASONS[idx] || SEASONS[0];
  const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
  const prefix = `${{String(idx + 1).padStart(2, '0')}}_${{s.season_name.replace(/ /g, '_')}}`;
  const g = GUIDES[s.season_name];
  const gHtml = g ? `<div style="margin-top:10px;font-size:13px;color:var(--espresso);border-top:1px solid var(--sand);padding-top:8px;">
    <strong>Gems:</strong> ${{esc(g.gems_accessories.gems.join(', '))}} &nbsp;|&nbsp; <strong>Metals:</strong> ${{esc(g.gems_accessories.metal_finishes.join(', '))}}<br>
    <strong>Ask your colourist for:</strong> ${{esc(g.hair.ask_your_colourist[0])}}<br>
    <strong>Outfit Board 1:</strong> ${{esc(g.outfit_boards[0].colour_names.join(' · '))}}
  </div>` : '';
  sMount.innerHTML = `
    <div>
      <h3>${{esc(s.season_name)}}${{cw ? ` <span style="font-size:14px;font-weight:400;color:var(--espresso);">(${{esc(cw)}})</span>` : ''}}</h3>
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;">
        <a class="btn btn-gold" href="../assets/cards/${{prefix}}_Pocket_Card.png" download>Quick Card (22 Shades PNG)</a>
        <a class="btn" href="../assets/cards/${{prefix}}_Full_Card.png" download>Full Card (40 Shades PNG)</a>
        <a class="btn btn-secondary" href="../assets/lookbooks/${{prefix}}_Cheat_Sheet.pdf" target="_blank" rel="noopener">Open {counts['lookbook_pages']}-Page A4 Lookbook (PDF)</a>
        <a class="btn btn-secondary" href="../blueprint/?season=${{encodeURIComponent(s.season_name)}}">Open Full Blueprint &rarr;</a>
      </div>
      ${{gHtml}}
    </div>`;
}}
sel.addEventListener('change', renderSeasonHub);

function buildBlueprintSummaryForSeason(seasonName) {{
  if (!seasonName) return null;
  const s = SEASONS.find(x => x.season_name === seasonName);
  if (!s) return null;
  const g = GUIDES[seasonName];
  const lines = [];
  const sig = (s.core_colors || []).slice(0, 8).map(c => `${{c.name}} (${{c.hex}})`).join(', ');
  const neu = (s.neutrals || []).slice(0, 6).map(c => `${{c.name}} (${{c.hex}})`).join(', ');
  const metals = g ? g.gems_accessories.metal_finishes.join(', ') : (s.metals || []).join(', ');
  if (sig) lines.push(`Signature colours: ${{sig}}`);
  if (neu) lines.push(`Power neutrals: ${{neu}}`);
  if (metals) lines.push(`Jewellery metals: ${{metals}}`);
  if (g) {{
    lines.push(`Lip families: ${{g.makeup.lip.map(m => m.name).join(', ')}}`);
    lines.push(`Blush & eye families: ${{g.makeup.blush.map(m => m.name).join(', ')}} · ${{g.makeup.eye.map(m => m.name).join(', ')}}`);
    if (g.hair.ask_your_colourist[0]) lines.push(`Hair note: ${{g.hair.ask_your_colourist[0]}}`);
    g.outfit_boards.slice(0, 3).forEach(b => lines.push(`Outfit combination (${{b.name}}): ${{b.colour_names.join(' + ')}}`));
  }}
  return {{ lines }};
}}

let latestReportObj = null;

function refreshDashboardAndProfile() {{
  if (!store) {{
    renderSeasonHub();
    return;
  }}
  const pRes = store.loadProfile();
  const profile = pRes.profile;
  const wardrobe = store.loadWardrobe().wardrobe;
  const shopping = store.loadShopping().shopping;
  const capRes = store.loadCapsule();
  const capsule = capRes.capsule || {{ items: [], outfits: [], settings: {{}} }};
  const occasions = store.loadOccasions().occasions;
  const consistency = store.loadConsistency().consistency;
  const progress = store.loadProgress();
  const v2List = store.readColourResults();

  const col = (profile && profile.colour) ? profile.colour : {{}};
  const sty = (profile && profile.style) ? profile.style : {{ preferredStyles: [], lifestyle: [], climate: null }};
  const bud = (profile && profile.budget) ? profile.budget : {{ currency: null, amount: null }};
  const fit = (profile && profile.fit) ? profile.fit : {{ notes: '' }};
  const wNotes = (profile && profile.wardrobe) ? profile.wardrobe : {{ notes: '' }};
  const activeSeason = col.primarySeason || (v2List[0] ? v2List[0].season : '');
  const activeConf = col.confidence || (v2List[0] ? v2List[0].confidence : '');

  // Populate Profile Form
  pfPrimary.value = col.primarySeason || '';
  pfSecondary.value = col.alternativeSeason || '';
  document.getElementById('pfConfidence').value = col.confidence || '';
  document.getElementById('pfUndertone').value = col.undertone || '';
  document.getElementById('pfDepth').value = col.depth || '';
  document.getElementById('pfChroma').value = col.chroma || '';
  document.getElementById('pfContrast').value = col.contrast || '';
  document.getElementById('pfClimate').value = sty.climate || '';
  document.getElementById('pfCurrency').value = bud.currency || '';
  document.getElementById('pfBudget').value = bud.amount != null ? bud.amount : '';
  document.getElementById('pfStyles').value = (sty.preferredStyles || []).join(', ');
  document.getElementById('pfLifestyle').value = (sty.lifestyle || []).join(', ');
  document.getElementById('pfFitNotes').value = fit.notes || '';
  document.getElementById('pfWardrobeNotes').value = wNotes.notes || '';
  document.getElementById('profileMetaInfo').textContent = profile
    ? `Profile ID: ${{profile.profileId}} · Updated: ${{(profile.updatedAt || '').slice(0, 10)}}`
    : 'No profile saved yet — fill in any optional field and click Save.';
  document.getElementById('profileBadgeText').textContent = activeSeason
    ? `· Active: ${{activeSeason}}${{activeConf ? ' (' + activeConf + ')' : ''}}`
    : '· Not set yet';

  if (activeSeason) {{
    const sIdx = SEASONS.findIndex(x => x.season_name === activeSeason);
    if (sIdx >= 0) sel.value = String(sIdx);
  }}
  renderSeasonHub();

  // Snapshot Strip
  document.getElementById('snapSeason').textContent = activeSeason
    ? `${{activeSeason}}${{activeConf ? ' (' + activeConf + ')' : ''}}`
    : 'Not saved yet';
  const matchItems = shopping.matchItems || [];
  const shortlistedCount = matchItems.filter(x => x.shortlisted).length;
  document.getElementById('snapShopping').textContent = `${{matchItems.length}} checked · ${{shortlistedCount}} shortlisted`;
  document.getElementById('snapCapsule').textContent = (capsule.items && capsule.items.length)
    ? `${{capsule.items.length}} capsule slots`
    : 'Not created yet';
  document.getElementById('snapClosetOcc').textContent = `${{(wardrobe.items || []).filter(x => x.owned).length}} closet · ${{(occasions.plans || []).length}} plans`;
{snap_consistency_js}

  // Continue Where I Left Off Banner
  const cTitle = document.getElementById('continueTitle');
  const cSub = document.getElementById('continueSub');
  const cLink = document.getElementById('continueActionLink');
  if (progress && progress.lastUrl && progress.lastLabel) {{
    cTitle.textContent = `Continue Where You Left Off: ${{progress.lastLabel}}`;
    cSub.textContent = `Last visited ${{(progress.updatedAt || '').slice(0, 10) || 'on this device'}}. Pick up right where you stopped.`;
    cLink.href = progress.lastUrl;
    cLink.textContent = `Resume ${{progress.lastLabel}} →`;
  }} else if (activeSeason) {{
    cTitle.textContent = `Next Recommended Step: Open Your ${{activeSeason}} Blueprint`;
    cSub.textContent = 'Review your 12 outfit colour combinations, beauty families, and printable personal swatches.';
    cLink.href = '../blueprint/';
    cLink.textContent = 'Open Personal Blueprint →';
  }} else {{
    cTitle.textContent = 'Start Your Guided Journey';
    cSub.textContent = 'Begin by testing daylight drapes in the Colour Discovery Studio or setting optional profile notes below.';
    cLink.href = '../draping-studio/';
    cLink.textContent = 'Start Colour Discovery →';
  }}

  // Honest Module Status Pills
  const setPill = (id, text, isDone) => {{
    const el = document.getElementById(id);
    if (!el) return;
    el.textContent = text;
    el.classList.toggle('done', Boolean(isDone));
  }};
  setPill('modStatus1', activeSeason ? `${{activeSeason}}${{activeConf ? ' (' + activeConf + ')' : ''}}` : (v2List.length ? `${{v2List.length}} shortlist saved` : 'Not started yet'), Boolean(activeSeason || v2List.length));
  setPill('modStatus2', activeSeason ? `Personalised: ${{activeSeason}}` : '16 palettes ready', Boolean(activeSeason));
  setPill('modStatus3', matchItems.length ? `${{matchItems.length}} saved · ${{shortlistedCount}} shortlist` : '0 items saved', matchItems.length > 0);
  const hasProfileContext = Boolean(activeSeason || (sty.preferredStyles && sty.preferredStyles.length) || (sty.lifestyle && sty.lifestyle.length));
  setPill('modStatus4', hasProfileContext ? 'AI Profile ready to copy' : '12 prompts ready', hasProfileContext);
  const capCount = (capsule.items || []).length;
  setPill('modStatus5', capCount ? `${{capCount}} slots planned` : 'Not created yet', capCount > 0);
  const wCount = (wardrobe.items || []).filter(x => x.owned).length;
  const impCount = (shopping.impulseItems || []).length;
  setPill('modStatus6', (wCount || impCount) ? `${{wCount}} closet · ${{impCount}} reflections` : '0 closet items', (wCount + impCount) > 0);
  const occCount = (occasions.plans || []).length;
  setPill('modStatus7', occCount ? `${{occCount}} occasion plan(s)` : '0 plans saved', occCount > 0);
  setPill('modStatus8', v2List.length ? `${{v2List.length}} saved in My Palette` : 'Ready anytime', v2List.length > 0);

  // Unified Report (completed sections only)
  const bpSummary = buildBlueprintSummaryForSeason(col.primarySeason || null);
  const rep = window.GlowShared.buildReport({{
    profile,
    wardrobe,
    shopping,
    capsule: capRes.capsule,
    occasions,
    consistency,
    blueprintSummary: bpSummary
  }});
  latestReportObj = rep;
  const repMount = document.getElementById('reportPreviewMount');
  if (!rep.sections || rep.sections.length === 0) {{
    repMount.innerHTML = `<div style="background:var(--bg);border:1px dashed var(--gold);border-radius:10px;padding:14px;font-size:13.5px;color:var(--espresso);">
      <strong>No completed sections yet:</strong> Save a colour direction in the <a class="inline-link" href="../draping-studio/">Draping Studio</a>, edit your Personal Style Profile above, or add items in the <a class="inline-link" href="../planner/">Capsule &amp; Closet Planner</a>—your completed sections will assemble here automatically for printing or download.
    </div>`;
  }} else {{
    repMount.innerHTML = `<div style="font-size:12px;color:var(--espresso);margin-bottom:8px;">${{esc(rep.disclaimer)}}</div>` +
      rep.sections.map(sec => `
        <div class="report-sec">
          <h4>${{esc(sec.title)}}</h4>
          <ul>${{(sec.lines || []).map(ln => `<li>${{esc(ln)}}</li>`).join('')}}</ul>
        </div>`).join('');
  }}
}}

document.getElementById('profileForm').addEventListener('submit', (e) => {{
  e.preventDefault();
  if (!store) return;
  const splitCsv = (val) => String(val || '').split(',').map(s => s.trim().slice(0, 40)).filter(Boolean).slice(0, 8);
  const rawBudget = document.getElementById('pfBudget').value.trim();
  const res = store.updateProfile({{
    colour: {{
      primarySeason: pfPrimary.value || null,
      alternativeSeason: pfSecondary.value || null,
      confidence: document.getElementById('pfConfidence').value || null,
      undertone: document.getElementById('pfUndertone').value || null,
      depth: document.getElementById('pfDepth').value || null,
      chroma: document.getElementById('pfChroma').value || null,
      contrast: document.getElementById('pfContrast').value || null
    }},
    style: {{
      preferredStyles: splitCsv(document.getElementById('pfStyles').value),
      lifestyle: splitCsv(document.getElementById('pfLifestyle').value),
      climate: document.getElementById('pfClimate').value || null
    }},
    budget: {{
      currency: document.getElementById('pfCurrency').value || null,
      amount: rawBudget === '' ? null : Number(rawBudget)
    }},
    fit: {{ notes: document.getElementById('pfFitNotes').value.trim().slice(0, 500) }},
    wardrobe: {{ notes: document.getElementById('pfWardrobeNotes').value.trim().slice(0, 500) }}
  }});
  if (!res.ok) {{
    document.getElementById('profileSaveStatus').textContent = 'Could not save profile: ' + (res.errors || []).join(', ');
    return;
  }}
  document.getElementById('profileSaveStatus').textContent = 'Personal Style Profile saved and synced across all modules on this device.';
  refreshDashboardAndProfile();
}});

document.getElementById('printUnifiedReportBtn').addEventListener('click', () => {{
  window.print();
}});

document.getElementById('downloadUnifiedTxtBtn').addEventListener('click', () => {{
  if (!latestReportObj || !latestReportObj.sections || latestReportObj.sections.length === 0) {{
    document.getElementById('dataControlStatus').textContent = 'Complete at least one profile or module section before downloading your report.';
    return;
  }}
  const txt = window.GlowShared.renderText(latestReportObj);
  const blob = new Blob([txt], {{ type: 'text/plain;charset=utf-8' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'Personal_Colour_And_Wardrobe_Report.txt';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}});

document.getElementById('exportAllDataBtn').addEventListener('click', () => {{
  if (!store) return;
  const jsonStr = store.exportAll();
  const blob = new Blob([jsonStr], {{ type: 'application/json;charset=utf-8' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `GlowUp_Kit_Backup_${{new Date().toISOString().slice(0, 10)}}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  document.getElementById('dataControlStatus').textContent = 'Full JSON backup downloaded to your device.';
}});

const importInput = document.getElementById('importAllFileInput');
document.getElementById('importAllDataBtn').addEventListener('click', () => importInput.click());
importInput.addEventListener('change', () => {{
  const file = importInput.files && importInput.files[0];
  if (!file || !store) return;
  if (file.size > 4 * 1024 * 1024) {{
    document.getElementById('dataControlStatus').textContent = 'Backup file exceeds 4 MB limit.';
    importInput.value = '';
    return;
  }}
  const reader = new FileReader();
  reader.onload = () => {{
    try {{
      const rawText = String(reader.result || '');
      JSON.parse(rawText);
      if (!window.confirm('Restore this backup JSON? Existing profile, capsule, closet, shopping, and occasion records on this browser will be replaced.')) {{
        importInput.value = '';
        return;
      }}
      const res = store.importAll(rawText, {{ replace: true }});
      if (!res.ok) throw new Error((res.errors || []).join('; '));
      document.getElementById('dataControlStatus').textContent = 'Backup restored cleanly (' + (res.imported || []).join(', ') + ').';
      refreshDashboardAndProfile();
    }} catch (err) {{
      document.getElementById('dataControlStatus').textContent = 'Invalid backup JSON: ' + (err && err.message ? err.message : 'could not parse file.');
    }}
    importInput.value = '';
  }};
  reader.readAsText(file);
}});

document.getElementById('armResetBtn').addEventListener('click', () => {{
  document.getElementById('confirmResetBox').style.display = 'block';
}});
document.getElementById('cancelResetBtn').addEventListener('click', () => {{
  document.getElementById('confirmResetBox').style.display = 'none';
}});
document.getElementById('confirmResetBtn').addEventListener('click', () => {{
  if (!store) return;
  const alsoV2 = document.getElementById('alsoClearV2Checkbox').checked;
  store.reset({{ includeColourResults: alsoV2 }});
  document.getElementById('confirmResetBox').style.display = 'none';
  document.getElementById('alsoClearV2Checkbox').checked = false;
  document.getElementById('dataControlStatus').textContent = alsoV2
    ? 'All local v3 data and v2 Draping Studio shortlists have been reset on this browser.'
    : 'All local v3 profile, capsule, closet, shopping, and occasion data reset (v2 Draping Studio shortlists kept).';
  refreshDashboardAndProfile();
}});

const pMount = document.getElementById('hubPromptsMount');
pMount.innerHTML = PROMPTS.map((p, i) => `
  <div class="prompt-card">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
      <strong>${{esc(p.title)}}${{p.category ? ` <span style="font-size:12px;font-weight:600;color:var(--espresso);">· ${{esc(p.category)}}</span>` : ''}}</strong>
      <button type="button" class="btn btn-secondary" data-copy-p="${{i}}">Copy Prompt</button>
    </div>
    <div style="font-size:12.5px;color:var(--espresso);margin-top:4px;">${{esc(p.when_to_use)}}</div>
    <pre>${{esc(p.template)}}</pre>
  </div>`).join('');
pMount.querySelectorAll('[data-copy-p]').forEach(btn => btn.addEventListener('click', () => {{
  const txt = PROMPTS[+btn.dataset.copyP].template;
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt);
  btn.textContent = 'Copied!';
  setTimeout(() => {{ btn.textContent = 'Copy Prompt'; }}, 1500);
}}));

refreshDashboardAndProfile();
{app_passport_js}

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

    # Compute deterministic cache version hash AFTER writing app/index.html so edits to /app/, /blueprint/, or /planner/ bump SW version!
    h = hashlib.sha256()
    for p in [
        web_dir / "index.html",
        web_dir / "app" / "index.html",
        web_dir / "draping-studio" / "index.html",
        web_dir / "blueprint" / "index.html",
        web_dir / "planner" / "index.html",
        web_dir / "gift-studio" / "index.html",
        web_dir / "free-taster" / "index.html",
        web_dir / "whats-new" / "index.html",
        web_dir / "help" / "index.html",
        web_dir / "js" / "color_science.js",
        web_dir / "js" / "studio_v2_tools.js",
        web_dir / "js" / "closet_worker.js",
        web_dir / "js" / "shared_store.js",
        web_dir / "js" / "viral_tools.js",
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
    if viral_app_needed and (web_dir / "js" / "viral_tools.js").is_file():
        precache_list.append("./js/viral_tools.js")
    if (web_dir / "blueprint" / "index.html").is_file():
        precache_list.extend(["./blueprint/", "./blueprint/index.html"])
    if (web_dir / "planner" / "index.html").is_file():
        precache_list.extend(["./planner/", "./planner/index.html"])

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
  if (url.origin !== self.location.origin) return;
  if (/\\/(api|checkout|order|refunds|support|admin)(\\/|$)/.test(url.pathname)) return;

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
