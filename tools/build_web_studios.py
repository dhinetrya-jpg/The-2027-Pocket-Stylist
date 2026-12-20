#!/usr/bin/env python3
"""
Source-of-truth builder for v1 + v2 Interactive Web Studios (`tools/build_web_studios.py`):
  - dist/deploy_web/index.html
  - dist/deploy_web/draping-studio/index.html (v1 core + feature-flagged F1–F9 v2 tools!)
  - dist/deploy_web/gift-studio/index.html (C4 clean, max-length stress-tested)
  - dist/deploy_web/free-taster/index.html
  - dist/deploy_web/whats-new/index.html (Buyer-facing "What is new in v2" page)

Strictly respects `config/features.json`: when every new flag is `false`, behaves identically
to v1 (plus logged C1–C10 fixes). Zero external requests; self-hosted WOFF2 fonts; WCAG 2.2 AA.
"""
from __future__ import annotations

import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TIE_BREAKERS_10 = [
    ["True Spring", "Warm Spring", "Fresh clear coral & bright aqua vs. rich spiced pumpkin & olive-lime"],
    ["True Summer", "Cool Summer", "Powdery dusty rose & misty sky vs. crisp sea-teal & cornflower"],
    ["True Autumn", "Warm Autumn", "Earthy classic rust & forest moss vs. sunlit honey-gold & saffron wheat"],
    ["True Winter", "Cool Winter", "Pure primary blue-red & cobalt vs. royal amethyst & glacial lilac"],
    ["Deep Autumn", "Deep Winter", "Warm espresso oxblood & mustard-bronze vs. cool obsidian sapphire & plum"],
    ["Soft Autumn", "Soft Summer", "Warm-neutral clay rose & sage vs. cool-smoky mauve & stormy slate"],
    ["Warm Spring", "Warm Autumn", "Deep marigold & warm turquoise vs. sunlit honey-gold & harvest chartreuse"],
    ["True Summer", "True Winter", "Soft powdery rose & misty blue vs. high-contrast pure blue-red & cobalt"],
    ["Light Spring", "Light Summer", "Airy pastel peach & cream jonquil vs. delicate chiffon rose & baby sky"],
    ["Bright Spring", "Bright Winter", "Warm clear coral & daffodil vs. cool neon rose-pink & electric cyan"],
]

RUNNER_UP_MAP = {
    "True Spring": "Warm Spring",
    "Warm Spring": "True Spring",
    "Light Spring": "Light Summer",
    "Bright Spring": "Bright Winter",
    "True Summer": "Cool Summer",
    "Cool Summer": "True Summer",
    "Light Summer": "True Summer",
    "Soft Summer": "Soft Autumn",
    "True Autumn": "Warm Autumn",
    "Warm Autumn": "True Autumn",
    "Soft Autumn": "Soft Summer",
    "Deep Autumn": "True Autumn",
    "True Winter": "Cool Winter",
    "Cool Winter": "True Winter",
    "Bright Winter": "True Winter",
    "Deep Winter": "Cool Winter",
}


def load_policy_tokens(root: Path = ROOT) -> Dict[str, str]:
    txt = (root / "policy.md").read_text(encoding="utf-8")
    tokens: Dict[str, str] = {}
    for line in txt.splitlines():
        m = re.match(r"-\s*`([A-Z0-9_]+)`:\s*(.+)", line.strip())
        if m:
            tokens[m.group(1)] = m.group(2).strip()
    return tokens


def get_product_counts(root: Path = ROOT) -> Dict[str, int]:
    """Compute product counts dynamically from config/features.json & data (Decision #4 & C7)."""
    feat_path = root / "config" / "features.json"
    feat = json.loads(feat_path.read_text(encoding="utf-8")) if feat_path.exists() else {}
    deep = bool(feat.get("deep_palette", False))
    guides = bool(feat.get("guides", False))
    return {
        "seasons": 16,
        "colours_per_season": 40 if deep else 22,
        "total_colours": 640 if deep else 352,
        "pocket_cards": 32 if deep else 16,
        "quick_cards": 16,
        "full_cards": 16 if deep else 0,
        "lookbook_pages": 2 if (deep or guides) else 1,
        "lookbooks": 16,
        "prompts": 12,
    }


def build_studios(root: Path = ROOT) -> None:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    features = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    thresholds = json.loads((root / "config" / "thresholds.json").read_text(encoding="utf-8"))
    guides_path = root / "data" / "season_guides.json"
    season_guides = json.loads(guides_path.read_text(encoding="utf-8")) if guides_path.exists() else {}
    arch_path = root / "data" / "passport_archetypes.json"
    if not arch_path.exists():
        arch_path = ROOT / "data" / "passport_archetypes.json"
    passport_archetypes = json.loads(arch_path.read_text(encoding="utf-8")) if arch_path.exists() else {}
    viral_js_needed = any(bool(features.get(k)) for k in ("drape_reveal", "consistency_check", "colour_passport"))
    viral_script_tag = '<script src="../js/viral_tools.js"></script>' if viral_js_needed else ""
    passport_modal_html = """
<div class="save-modal-backdrop" id="passportModal" role="dialog" aria-modal="true" aria-labelledby="passportModalTitle">
  <div class="save-modal" style="max-width:460px;max-height:92vh;overflow-y:auto;">
    <h2 id="passportModalTitle" style="font-family:'Playfair Display',Georgia,serif;font-size:19px;margin:0 0 8px;">Your Colour Passport</h2>
    <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-bottom:8px;" role="group" aria-label="Choose Colour Passport size">
      <button type="button" class="pill active" id="passSize4x5Btn" data-pass-size="1080x1350">1080&times;1350 (Feed 4:5)</button>
      <button type="button" class="pill" id="passSize9x16Btn" data-pass-size="1080x1920">1080&times;1920 (Story 9:16)</button>
    </div>
    <label style="display:inline-flex;align-items:center;gap:8px;min-height:44px;font-size:12.5px;font-weight:600;margin-bottom:8px;">
      <input type="checkbox" id="passIncludePhotoChk"> Include my photo
    </label>
    <img id="passportPreviewImg" alt="Colour Passport preview" style="width:100%;max-height:46vh;object-fit:contain;border-radius:8px;border:1px solid #EAE2D6;margin-bottom:10px;">
    <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
      <button type="button" class="btn btn-gold" id="sharePassportBtn" style="display:none;">Share Passport</button>
      <a class="btn btn-gold" id="downloadPassportLink" href="#" download="capsule-glow-passport.png">Download PNG</a>
      <button type="button" class="btn btn-secondary" id="closePassportModalBtn">Close</button>
    </div>
  </div>
</div>""" if features.get("colour_passport") else ""

    reveal_modal_html = """
<div class="save-modal-backdrop" id="revealModal" role="dialog" aria-modal="true" aria-labelledby="revealModalTitle">
  <div class="save-modal" style="max-width:490px;max-height:92vh;overflow-y:auto;text-align:left;">
    <h2 id="revealModalTitle" style="font-family:'Playfair Display',Georgia,serif;font-size:19px;margin:0 0 6px;text-align:center;">9:16 Drape Reveal Video</h2>
    <div style="display:grid;gap:6px;margin-bottom:8px;">
      <label style="font-size:12.5px;font-weight:600;display:flex;flex-direction:column;gap:4px;">Compare season:
        <select id="revealCompareSelect" class="export-select"></select>
      </label>
      <label style="display:flex;align-items:center;gap:8px;min-height:44px;font-size:12.5px;"><input type="checkbox" id="revealShowNameChk" checked> Show season name</label>
      <label style="display:flex;align-items:center;gap:8px;min-height:44px;font-size:12.5px;"><input type="checkbox" id="revealPrivacyCropChk"> Privacy crop (lower face &amp; neck only)</label>
      <label style="display:flex;align-items:center;gap:8px;min-height:44px;font-size:12.5px;"><input type="checkbox" id="revealShowSwatchesChk"> Add my 6 signature colours at the end</label>
    </div>
    <div id="revealProgressWrap" style="display:none;margin:8px 0;">
      <div role="progressbar" id="revealProgressBar" aria-label="Drape Reveal encoding progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" style="height:14px;background:#EAE2D6;border-radius:999px;overflow:hidden;">
        <div id="revealProgressFill" style="width:0%;height:100%;background:#C8A97E;"></div>
      </div>
      <div id="revealProgressText" style="font-size:12px;color:#4A423B;margin-top:4px;text-align:center;">Rendering 9:16 reveal on your device...</div>
    </div>
    <div id="revealOutputMount" style="text-align:center;"></div>
    <p style="font-size:12px;color:#4A423B;margin:8px 0;text-align:center;">This video contains your photo. Nothing is uploaded &mdash; you choose where to share it.</p>
    <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
      <button type="button" class="btn btn-secondary btn-sm" id="regenRevealBtn">Regenerate</button>
      <button type="button" class="btn btn-secondary btn-sm" id="cancelRevealBtn" disabled>Cancel</button>
      <button type="button" class="btn btn-secondary btn-sm" id="closeRevealModalBtn">Close</button>
    </div>
  </div>
</div>""" if features.get("drape_reveal") else ""

    reveal_seasons_btn_js = (
        '`<button type="button" class="btn btn-gold btn-sm" id="createRevealSeasonsBtn" ${(state.imgSrc && state.imgSrc !== DEMO_SVG && getActiveSavedSeasonRecord()) ? \'\' : \'disabled title="Upload a selfie and save a season first to create your Reveal Video"\'}>&#127916; Create Reveal Video</button>`'
        if features.get("drape_reveal")
        else "''"
    )
    reveal_seasons_bind_js = (
        "if (document.getElementById('createRevealSeasonsBtn')) { document.getElementById('createRevealSeasonsBtn').addEventListener('click', () => openRevealModal()); }"
        if features.get("drape_reveal")
        else ""
    )
    passport_palette_btn_js = (
        '`<button type="button" class="btn btn-gold btn-sm" id="createPassportStudioBtn" ${getActiveSavedSeasonRecord() ? \'\' : \'disabled title="Save a season first (Tab 3 or Settle-It), then come back."\'}>&#129706; Create Colour Passport</button>`'
        if features.get("colour_passport")
        else "''"
    )
    passport_palette_bind_js = (
        "if (document.getElementById('createPassportStudioBtn')) { document.getElementById('createPassportStudioBtn').addEventListener('click', () => openPassportModal()); }"
        if features.get("colour_passport")
        else ""
    )
    reveal_palette_btn_js = (
        '`<button type="button" class="btn btn-gold btn-sm" id="createRevealPaletteBtn" ${(state.imgSrc && state.imgSrc !== DEMO_SVG && getActiveSavedSeasonRecord()) ? \'\' : \'disabled title="Upload a selfie and save a season first to create your Reveal Video"\'}>&#127916; Create Reveal Video</button>`'
        if features.get("drape_reveal")
        else "''"
    )
    reveal_palette_bind_js = (
        "if (document.getElementById('createRevealPaletteBtn')) { document.getElementById('createRevealPaletteBtn').addEventListener('click', () => openRevealModal()); }"
        if features.get("drape_reveal")
        else ""
    )

    passport_runtime_js = """
let activePassportUrl = null;
let activePassportTimer = null;
let activePassportFile = null;

function revokePassportUrl() {
  if (activePassportTimer) { clearTimeout(activePassportTimer); activePassportTimer = null; }
  if (activePassportUrl) { URL.revokeObjectURL(activePassportUrl); activePassportUrl = null; }
  activePassportFile = null;
}

async function renderPassportIntoModal() {
  if (!FEATURES.colour_passport || !window.GlowViral) return;
  const rec = getActiveSavedSeasonRecord();
  if (!rec) return;
  const sObj = SEASONS.find(s => s.season_name === rec.season) || SEASONS[0];
  const gObj = SEASON_GUIDES[sObj.season_name];
  const metals = (gObj && gObj.gems_accessories && gObj.gems_accessories.metal_finishes) ? gObj.gems_accessories.metal_finishes : sObj.best_metals;
  const cons = sharedStore ? sharedStore.loadConsistency().consistency : null;

  if (document.fonts && document.fonts.ready) {
    try { await document.fonts.ready; } catch (_) {}
  }

  let photoImg = null;
  if (state.passportIncludePhoto && state.imgSrc && state.imgSrc !== DEMO_SVG) {
    photoImg = await new Promise((resolve) => {
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = () => resolve(null);
      im.src = state.imgSrc;
    });
  }

  const cv = document.createElement('canvas');
  GlowViral.renderColourPassportCanvas(cv, {
    size: state.passportSize,
    seasonObj: sObj,
    runnerUp: rec.runnerUp,
    confidence: rec.confidence,
    consistency: cons,
    archetypes: PASSPORT_ARCHETYPES,
    metals,
    brandUpper: BRAND_UPPER,
    editionUpper: EDITION_UPPER,
    photoImage: photoImg
  });

  const blob = await new Promise((resolve) => cv.toBlob(resolve, 'image/png'));
  cv.width = 0; cv.height = 0;
  if (!blob) return;

  revokePassportUrl();
  activePassportUrl = URL.createObjectURL(blob);
  const tag = state.passportSize === '1080x1920' ? '9x16' : '4x5';
  const fname = `capsule-glow-passport-${GlowViral.seasonSlug(sObj.season_name)}-${tag}.png`;
  try {
    activePassportFile = new File([blob], fname, { type: 'image/png' });
  } catch (_) {
    activePassportFile = null;
  }

  const imgEl = document.getElementById('passportPreviewImg');
  const dlEl = document.getElementById('downloadPassportLink');
  const shEl = document.getElementById('sharePassportBtn');
  if (imgEl) imgEl.src = activePassportUrl;
  if (dlEl) { dlEl.href = activePassportUrl; dlEl.download = fname; }
  if (shEl) {
    const canSh = Boolean(activePassportFile && navigator.canShare && navigator.share && navigator.canShare({ files: [activePassportFile] }));
    shEl.style.display = canSh ? 'inline-flex' : 'none';
  }
  activePassportTimer = setTimeout(revokePassportUrl, 60000);
}

function openPassportModal() {
  const modal = document.getElementById('passportModal');
  if (!modal || !getActiveSavedSeasonRecord()) return;
  lastFocusedBeforeModal = document.activeElement;
  modal.classList.add('open');
  renderPassportIntoModal();
  announce('Colour Passport ready.');
}

function closePassportModal() {
  const modal = document.getElementById('passportModal');
  if (!modal) return;
  modal.classList.remove('open');
  revokePassportUrl();
  if (lastFocusedBeforeModal && typeof lastFocusedBeforeModal.focus === 'function') lastFocusedBeforeModal.focus();
}

if (FEATURES.colour_passport && document.getElementById('passportModal')) {
  document.querySelectorAll('[data-pass-size]').forEach(btn => btn.addEventListener('click', () => {
    state.passportSize = btn.dataset.passSize;
    document.querySelectorAll('[data-pass-size]').forEach(x => x.classList.toggle('active', x === btn));
    renderPassportIntoModal();
  }));
  document.getElementById('passIncludePhotoChk').addEventListener('change', (e) => {
    state.passportIncludePhoto = e.target.checked;
    renderPassportIntoModal();
  });
  document.getElementById('sharePassportBtn').addEventListener('click', async () => {
    if (activePassportFile && navigator.share) {
      try { await navigator.share({ files: [activePassportFile], title: 'My Colour Passport' }); } catch (_) {}
    }
  });
  document.getElementById('closePassportModalBtn').addEventListener('click', closePassportModal);
  document.getElementById('passportModal').addEventListener('click', (e) => { if (e.target.id === 'passportModal') closePassportModal(); });
}""" if features.get("colour_passport") else ""

    reveal_runtime_js = """
let activeRevealUrls = [];
let activeRevealTimer = null;
let activeRevealCancelFn = null;

function revokeRevealUrls() {
  if (activeRevealTimer) { clearTimeout(activeRevealTimer); activeRevealTimer = null; }
  activeRevealUrls.forEach(u => { try { URL.revokeObjectURL(u); } catch (_) {} });
  activeRevealUrls = [];
}

async function loadScaledRevealBitmap(srcUrl) {
  const im = await new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = srcUrl;
  });
  const nw = im.naturalWidth || im.width || 480;
  const nh = im.naturalHeight || im.height || 480;
  const sc = Math.min(1, 1080 / Math.max(1, nw));
  const tw = Math.max(32, Math.round(nw * sc));
  const th = Math.max(32, Math.round(nh * sc));
  if (typeof createImageBitmap === 'function') {
    try {
      const bmp = await createImageBitmap(im, { resizeWidth: tw, resizeHeight: th });
      return { source: bmp, close: () => { try { bmp.close(); } catch (_) {} } };
    } catch (_) {}
  }
  const tmp = document.createElement('canvas');
  tmp.width = tw; tmp.height = th;
  tmp.getContext('2d').drawImage(im, 0, 0, tw, th);
  return { source: tmp, close: () => { tmp.width = 0; tmp.height = 0; } };
}

async function runRevealGeneration() {
  if (!FEATURES.drape_reveal || !window.GlowViral) return;
  if (activeRevealCancelFn) activeRevealCancelFn();
  revokeRevealUrls();

  const rec = getActiveSavedSeasonRecord();
  if (!rec || !state.imgSrc || state.imgSrc === DEMO_SVG) return;
  const yourS = SEASONS.find(s => s.season_name === rec.season) || SEASONS[0];
  const compSel = document.getElementById('revealCompareSelect');
  const compName = (compSel && compSel.value) || GlowViral.pickCompareSeason(SEASONS, yourS.season_name);
  const compS = SEASONS.find(s => s.season_name === compName) || SEASONS.find(s => s.season_name !== yourS.season_name);

  const showName = document.getElementById('revealShowNameChk').checked;
  const privCrop = document.getElementById('revealPrivacyCropChk').checked;
  const showSw = document.getElementById('revealShowSwatchesChk').checked;

  const progWrap = document.getElementById('revealProgressWrap');
  const progBar = document.getElementById('revealProgressBar');
  const progFill = document.getElementById('revealProgressFill');
  const progTxt = document.getElementById('revealProgressText');
  const outMount = document.getElementById('revealOutputMount');
  const cancelBtn = document.getElementById('cancelRevealBtn');
  outMount.innerHTML = '';

  if (document.fonts && document.fonts.ready) {
    try { await document.fonts.ready; } catch (_) {}
  }

  const bmpWrap = await loadScaledRevealBitmap(state.imgSrc);
  const timeline = GlowViral.buildRevealTimeline({ durationMs: 8000, fps: 30 });
  const slug = GlowViral.seasonSlug(yourS.season_name);
  const frameOpts = {
    yourSeason: yourS,
    compareSeason: compS,
    photoSource: bmpWrap.source,
    showSeasonName: showName,
    privacyCrop: privCrop,
    showSwatches: showSw,
    brandName: BRAND_NAME,
    brandUpper: BRAND_UPPER
  };

  const supportedMime = (typeof window.MediaRecorder !== 'undefined' && typeof window.MediaRecorder.isTypeSupported === 'function')
    ? GlowViral.pickRecorderMime((m) => window.MediaRecorder.isTypeSupported(m))
    : null;
  const cv = document.createElement('canvas');
  cv.width = 1080; cv.height = 1920;
  const ctx = cv.getContext('2d');
  const canRecordVideo = Boolean(supportedMime && typeof cv.captureStream === 'function');

  if (!canRecordVideo) {
    const frameSpecs = [
      { label: 'Split-Screen Reveal (1080x1920)', ms: 4800, fn: `capsule-glow-reveal-${slug}.png` },
      { label: '1. Title Card', ms: 400, fn: `capsule-glow-reveal-${slug}-1-title.png` },
      { label: '2. Compare Colour', ms: 1400, fn: `capsule-glow-reveal-${slug}-2-compare.png` },
      { label: '3. Your Colour', ms: 6300, fn: `capsule-glow-reveal-${slug}-3-yours.png` },
      { label: '4. Outro', ms: 7500, fn: `capsule-glow-reveal-${slug}-4-outro.png` }
    ];
    const items = [];
    for (const fs of frameSpecs) {
      GlowViral.renderRevealFrame(ctx, fs.ms, timeline, frameOpts);
      const b = await new Promise(res => cv.toBlob(res, 'image/png'));
      if (b) {
        const u = URL.createObjectURL(b);
        activeRevealUrls.push(u);
        items.push({ ...fs, url: u });
      }
    }
    cv.width = 0; cv.height = 0;
    bmpWrap.close();
    progWrap.style.display = 'none';
    if (items.length > 0) {
      outMount.innerHTML = `
        <div class="shortlist-box" id="revealFallbackNotice" style="background:#FFF8F6;text-align:left;margin:6px 0;">
          Video isn't supported on this browser — here are share-ready images instead.
        </div>
        <img id="revealFallbackImg" src="${items[0].url}" alt="1080x1920 split-screen drape reveal" style="width:100%;max-height:40vh;object-fit:contain;border-radius:8px;border:1px solid #EAE2D6;margin-bottom:8px;">
        <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;">
          <a class="btn btn-gold btn-sm" id="downloadRevealBtn" href="${items[0].url}" download="${items[0].fn}">Download Split Reveal PNG</a>
          ${items.slice(1).map((it, idx) => `<a class="btn btn-secondary btn-sm" href="${it.url}" download="${it.fn}">Frame ${idx + 1}</a>`).join('')}
        </div>`;
      activeRevealTimer = setTimeout(revokeRevealUrls, 60000);
    }
    announce('Share-ready reveal images generated.');
    return;
  }

  progWrap.style.display = 'block';
  cancelBtn.disabled = false;
  let cancelled = false;
  let rafId = null;
  let tickTimer = null;
  let safetyTimer = null;
  const stream = cv.captureStream(30);
  const chunks = [];
  let recorder;
  try {
    recorder = new MediaRecorder(stream, { mimeType: supportedMime, videoBitsPerSecond: 4000000 });
  } catch (_) {
    recorder = new MediaRecorder(stream);
  }

  const cleanupRecording = () => {
    if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
    if (tickTimer) { clearInterval(tickTimer); tickTimer = null; }
    if (safetyTimer) { clearTimeout(safetyTimer); safetyTimer = null; }
    stream.getTracks().forEach(t => { try { t.stop(); } catch (_) {} });
    cv.width = 0; cv.height = 0;
    bmpWrap.close();
    cancelBtn.disabled = true;
    activeRevealCancelFn = null;
  };

  activeRevealCancelFn = () => {
    cancelled = true;
    try { if (recorder.state !== 'inactive') recorder.stop(); } catch (_) {}
    cleanupRecording();
    progWrap.style.display = 'none';
    outMount.innerHTML = '<div style="font-size:12.5px;color:#4A423B;padding:8px;">Reveal generation cancelled and memory released.</div>';
    announce('Reveal generation cancelled.');
  };

  recorder.ondataavailable = (ev) => {
    if (ev.data && ev.data.size > 0) chunks.push(ev.data);
  };

  recorder.onstop = () => {
    if (cancelled) return;
    cleanupRecording();
    progWrap.style.display = 'none';
    const finalMime = recorder.mimeType || supportedMime;
    const ext = finalMime.includes('mp4') ? 'mp4' : 'webm';
    const blob = new Blob(chunks, { type: finalMime });
    const url = URL.createObjectURL(blob);
    activeRevealUrls.push(url);
    const fname = `capsule-glow-reveal-${slug}.${ext}`;
    let shareFile = null;
    try { shareFile = new File([blob], fname, { type: finalMime }); } catch (_) {}
    const canSh = Boolean(shareFile && navigator.canShare && navigator.share && navigator.canShare({ files: [shareFile] }));
    const reducedMotion = Boolean(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

    outMount.innerHTML = `
      <video id="revealPreviewVideo" src="${url}" data-mime="${finalMime}" data-bytes="${blob.size}" controls playsinline muted ${reducedMotion ? '' : 'autoplay'} style="width:100%;max-height:42vh;border-radius:8px;border:1px solid #EAE2D6;background:#1E1E1E;margin-bottom:8px;"></video>
      <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
        ${canSh ? '<button type="button" class="btn btn-gold" id="shareRevealVideoBtn">Share Video</button>' : ''}
        <a class="btn btn-gold" id="downloadRevealBtn" href="${url}" download="${fname}">Download Video (.${ext})</a>
      </div>`;
    if (canSh && document.getElementById('shareRevealVideoBtn')) {
      document.getElementById('shareRevealVideoBtn').addEventListener('click', async () => {
        try { await navigator.share({ files: [shareFile], title: 'My Drape Reveal' }); } catch (_) {}
      });
    }
    activeRevealTimer = setTimeout(revokeRevealUrls, 60000);
    announce('Drape Reveal video ready.');
  };

  GlowViral.renderRevealFrame(ctx, 0, timeline, frameOpts);
  recorder.start(250);
  const t0 = performance.now();

  const paintStep = () => {
    if (cancelled) return;
    const elapsed = performance.now() - t0;
    const pct = Math.min(100, Math.round((elapsed / timeline.durationMs) * 100));
    progBar.setAttribute('aria-valuenow', String(pct));
    progFill.style.width = pct + '%';
    progTxt.textContent = `Encoding 9:16 reveal on device... ${pct}%`;
    if (elapsed >= timeline.durationMs) {
      GlowViral.renderRevealFrame(ctx, timeline.durationMs - 1, timeline, frameOpts);
      try { if (recorder.state !== 'inactive') recorder.stop(); } catch (_) {}
      return;
    }
    GlowViral.renderRevealFrame(ctx, elapsed, timeline, frameOpts);
    const vt = stream.getVideoTracks()[0];
    if (vt && typeof vt.requestFrame === 'function') { try { vt.requestFrame(); } catch (_) {} }
  };

  const rafLoop = () => {
    if (cancelled || recorder.state === 'inactive') return;
    paintStep();
    rafId = requestAnimationFrame(rafLoop);
  };
  tickTimer = setInterval(paintStep, 33);
  rafId = requestAnimationFrame(rafLoop);

  safetyTimer = setTimeout(() => {
    if (!cancelled && recorder.state !== 'inactive') {
      cancelled = true;
      try { recorder.stop(); } catch (_) {}
      cleanupRecording();
      progWrap.style.display = 'none';
      outMount.innerHTML = '<div class="shortlist-box" style="border-color:#9E1B32;">Video generation took longer than 30 seconds on this device — please try again with fewer background tabs open.</div>';
    }
  }, 30000);
}

function openRevealModal() {
  const modal = document.getElementById('revealModal');
  const rec = getActiveSavedSeasonRecord();
  if (!modal || !rec || !state.imgSrc || state.imgSrc === DEMO_SVG) return;
  lastFocusedBeforeModal = document.activeElement;
  const sel = document.getElementById('revealCompareSelect');
  const defComp = GlowViral.pickCompareSeason(SEASONS, rec.season);
  sel.innerHTML = SEASONS.filter(s => s.season_name !== rec.season)
    .map(s => `<option value="${s.season_name}" ${s.season_name === defComp ? 'selected' : ''}>${s.season_name}</option>`).join('');
  modal.classList.add('open');
  runRevealGeneration();
}

function closeRevealModal() {
  const modal = document.getElementById('revealModal');
  if (!modal) return;
  if (activeRevealCancelFn) activeRevealCancelFn();
  revokeRevealUrls();
  modal.classList.remove('open');
  if (lastFocusedBeforeModal && typeof lastFocusedBeforeModal.focus === 'function') lastFocusedBeforeModal.focus();
}

if (FEATURES.drape_reveal && document.getElementById('revealModal')) {
  document.getElementById('regenRevealBtn').addEventListener('click', () => runRevealGeneration());
  document.getElementById('cancelRevealBtn').addEventListener('click', () => { if (activeRevealCancelFn) activeRevealCancelFn(); });
  document.getElementById('closeRevealModalBtn').addEventListener('click', closeRevealModal);
  document.getElementById('revealModal').addEventListener('click', (e) => { if (e.target.id === 'revealModal') closeRevealModal(); });
}""" if features.get("drape_reveal") else ""
    prompts_data = json.loads((root / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))
    prompt_01_tpl = prompts_data["prompts"][0]["template"]
    i18n = json.loads((root / "i18n" / "en.json").read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)

    web_dir = root / "dist" / "deploy_web"
    for sub in ("draping-studio", "gift-studio", "free-taster", "whats-new"):
        (web_dir / sub).mkdir(parents=True, exist_ok=True)

    from build_final_portal import is_valid_checkout_url

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    drive_url = html_lib.escape(cfg["google_drive_bundle_url"])
    sales_mode = cfg.get("sales_page_mode", "landing")
    raw_gift_url = str(cfg.get("checkout_url_gift", "")).strip()
    raw_global_url = str(cfg.get("checkout_url_global", "")).strip()
    direct_mode = str(cfg.get("checkout_provider", "")).strip().lower() != "gumroad"
    gift_valid = is_valid_checkout_url(raw_gift_url, cfg)
    global_valid = is_valid_checkout_url(raw_global_url, cfg)
    gift_checkout = html_lib.escape(raw_gift_url) if gift_valid else ("../checkout/?sku=gift_2027" if (direct_mode and not raw_gift_url) else "")
    global_checkout = html_lib.escape(raw_global_url) if global_valid else ("../checkout/?sku=kit_2027" if (direct_mode and not raw_global_url) else "")
    gift_active = bool(gift_checkout)
    global_active = bool(global_checkout)
    studio_gift_cta_tpl = (
        f'<a class="btn btn-secondary btn-sm" data-buy-slot="studio-gift" href="{gift_checkout}">Send a Gift Copy &rarr;</a>'
        if gift_active
        else '<button type="button" class="btn btn-secondary btn-sm" data-buy-slot="studio-gift" disabled aria-disabled="true">Opening soon</button>'
    )
    refund_sentence = html_lib.escape(pol["REFUND_SENTENCE"])
    licence_line = html_lib.escape(pol["LICENCE_LINE"])
    gift_footer = html_lib.escape(pol["GIFT_FOOTER_LINE"])
    one_payment = html_lib.escape(pol["ONE_PAYMENT_LINE"])

    # Sanitize client season payload so zero raw 'avoid' key appears in HTML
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

    app_btn_html = (
        '<a class="btn primary" href="./app/">Open All-in-One Offline App Hub (/app/) &rarr;</a>'
        if features.get("pwa")
        else ""
    )

    # 1. Root Switcher (dist/deploy_web/index.html)
    root_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{brand} · {prod} ({edition})</title>
<link rel="stylesheet" href="./fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
body {{ margin:0; min-height:100vh; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:15px; line-height:1.5; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:24px; }}
.card {{ max-width:560px; width:100%; background:var(--white); border:1.5px solid var(--gold); border-radius:16px; padding:30px 24px; text-align:center; }}
.kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.14em; color:var(--espresso); margin-bottom:8px; font-weight:600; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(24px,5vw,32px); font-weight:600; margin:0 0 10px; line-height:1.15; }}
p {{ font-size:14px; color:var(--espresso); margin:0 0 20px; }}
.links {{ display:grid; gap:12px; }}
a.btn {{ display:flex; align-items:center; justify-content:center; min-height:48px; min-width:48px; text-decoration:none; padding:12px 18px; border-radius:12px; font-weight:600; font-size:15px; }}
.primary {{ background:var(--ink); color:var(--bg); border:1.5px solid var(--gold); }}
.secondary {{ background:var(--sand); color:var(--ink); border:1.5px solid var(--gold); }}
.nav-foot {{ margin-top:20px; font-size:12.5px; color:var(--espresso); display:flex; flex-wrap:wrap; gap:8px; justify-content:center; }}
.nav-foot a {{ color:var(--ink); padding:10px 14px; min-height:44px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; font-weight:600; }}
footer {{ max-width:560px; margin-top:16px; font-size:12px; color:var(--espresso); text-align:center; }}
</style>
</head>
<body>
  <main class="card">
    <div class="kicker">{brand} · {edition}</div>
    <h1>Interactive Styling Hub</h1>
    <p>Photos stay on your device (never uploaded) · {counts['colours_per_season']} colours per season · {counts['pocket_cards']} pocket cards</p>
    <div class="links">
      {app_btn_html}
      <a class="btn {'secondary' if features.get('pwa') else 'primary'}" href="./draping-studio/">Open Digital Draping Studio &rarr;</a>
      <a class="btn secondary" href="./blueprint/">Open Colour &amp; Beauty Blueprint &rarr;</a>
      <a class="btn secondary" href="./planner/">Open Capsule, Closet &amp; Occasion Planner &rarr;</a>
      <a class="btn secondary" href="./gift-studio/">Open Gift Voucher Studio &rarr;</a>
      <a class="btn secondary" href="./whats-new/">What’s New in v2 &rarr;</a>
      <a class="btn secondary" href="./help/">Help &amp; Quick Troubleshooting &rarr;</a>
    </div>
    <nav class="nav-foot" aria-label="Legal and support links">
      <a href="./privacy/">Privacy</a>
      <a href="./terms/">Terms</a>
      <a href="./licence/">Licence</a>
    </nav>
  </main>
  <footer>
    <p>{licence_line}<br>{refund_sentence}</p>
  </footer>
</body>
</html>
"""
    (web_dir / "index.html").write_text(root_html, encoding="utf-8")

    # 2. Buyer-Facing "What is new in v2" Page (dist/deploy_web/whats-new/index.html)
    whats_new_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>What’s New in v2 · {brand}</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:15px; line-height:1.55; padding-bottom:48px; }}
header {{ background:var(--white); border-bottom:1px solid var(--sand); padding:12px 18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.wrap {{ max-width:860px; margin:0 auto; padding:24px 16px; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(26px,4.5vw,38px); margin:6px 0 12px; }}
h2 {{ font-family:'Playfair Display',Georgia,serif; font-size:21px; margin:0 0 6px; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:18px; }}
.card {{ background:var(--white); border:1px solid var(--gold); border-radius:12px; padding:16px; }}
.btn {{ display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; padding:10px 18px; border-radius:999px; background:var(--ink); color:var(--bg); text-decoration:none; font-weight:600; font-size:14px; border:1.5px solid var(--gold); }}
footer {{ max-width:860px; margin:24px auto 0; padding:14px 16px; border-top:1px solid var(--sand); text-align:center; font-size:12.5px; color:var(--espresso); }}
footer nav {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin-top:6px; }}
footer a {{ color:var(--ink); font-weight:600; display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; padding:10px 14px; }}
@media (max-width:640px) {{ .grid {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<header>
  <strong style="font-family:'Playfair Display',Georgia,serif;font-size:18px;">{brand} · v2 Feature Upgrade</strong>
  <a class="btn" href="../app/">Open App Hub &rarr;</a>
</header>
<main class="wrap">
  <p style="font-size:12px;text-transform:uppercase;letter-spacing:0.14em;color:var(--espresso);font-weight:700;margin:0;">Included Free With Your Kit · 100% On-Device</p>
  <h1>What Is New in v2</h1>
  <p style="color:var(--espresso);">Every original v1 tool, card, lookbook, prompt, and tracker remains right where you expect it—and v2 adds interactive decision and shopping tools that run privately in your browser without uploading a single photo.</p>
  <div class="grid">
    <div class="card"><h2>1. Deep 40-Colour Palettes &amp; 32 Pocket Cards</h2><p>Every season expands from 22 to 40 harmonised swatches (12 Core, 8 Extended Core, 8 Accents, 8 Power Neutrals, 4 Style with Caution), with both 16 Quick Cards and 16 Full 40-Shade Phone Cards.</p></div>
    <div class="card"><h2>2. Settle-It Mode (Split-Face Drape Tie-Breaker)</h2><p>Compare any two seasons split vertically down the middle of your photo across three drape sets and three neutral visual questions to see whether your result is Clear, Leaning, or a Close call.</p></div>
    <div class="card"><h2>3. Linear-RGB Lighting Fix &amp; Stability Check</h2><p>Tap a neutral white/grey shirt or paper patch to reduce warm room-bulb cast in linear RGB with Before/After &amp; Undo, and check skin-patch stability across up to 3 lighting setups.</p></div>
    <div class="card"><h2>4. Four-Point Hex Sampler &amp; 1-Tap Prompt Builder</h2><p>Sample cheek, hair, iris, and lip hex codes with a magnifier loupe and arrow-key nudge buttons, then copy a ready-to-paste Prompt #1 with zero face upload.</p></div>
    <div class="card"><h2>5. Instant Garment Colour Match</h2><p>Tap any online store screenshot or clothing photo to check CIEDE2000 harmony against all 40 shades in your season (In your palette, Close, Outside, or Style with caution) and see top matching seasons.</p></div>
    <div class="card"><h2>6. Multi-Photo Closet Audit &amp; Gap Finder</h2><p>Drop 10–30 clothing photos into a local Web Worker to score your rail, export a photo-free Closet Score Card PNG, and list core palette shades missing from your closet.</p></div>
    <div class="card"><h2>7. Hair, Makeup, Gems &amp; 2-Page Lookbooks</h2><p>All 16 lookbooks now include a second A4 page with extended swatches, 8 hair tones + salon notes, makeup shade families, gemstones, eyewear frames, and 4 outfit boards.</p></div>
    <div class="card"><h2>8. My Palette Personal PDF &amp; Installable /app/ Hub</h2><p>Save up to 20 shortlist results on your device, export/import backup JSON, print a 2-page Personal Palette PDF, and install <code>/app/</code> for offline shopping access.</p></div>
  </div>
</main>
<footer>
  <p>{licence_line}</p>
  <nav aria-label="Footer navigation"><a href="../free-taster/">Free Taster</a><a href="../help/">Help</a><a href="../privacy/">Privacy</a><a href="../terms/">Terms</a><a href="../licence/">Licence</a></nav>
</footer>
<script>
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
  navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
    (web_dir / "whats-new" / "index.html").write_text(whats_new_html, encoding="utf-8")

    # 3. Feature-Flagged Studio v2 (dist/deploy_web/draping-studio/index.html)
    # Build optional tab buttons based on config/features.json
    extra_tabs_html = []
    if features.get("settle_it"):
        extra_tabs_html.append('<button type="button" class="tab-btn" role="tab" id="tabBtn-settle" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="settle">5. Settle It</button>')
    if features.get("consistency_check"):
        extra_tabs_html.append('<button type="button" class="tab-btn" role="tab" id="tabBtn-consistency" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="consistency">&#10003; Consistency Check</button>')
    if features.get("colour_match"):
        extra_tabs_html.append('<button type="button" class="tab-btn" role="tab" id="tabBtn-match" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="match">6. Colour Match</button>')
    if features.get("saved_results"):
        extra_tabs_html.append('<button type="button" class="tab-btn" role="tab" id="tabBtn-mypalette" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="mypalette">7. My Palette</button>')
    if features.get("closet_audit"):
        extra_tabs_html.append('<button type="button" class="tab-btn" role="tab" id="tabBtn-closet" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="closet">8. Closet Audit</button>')

    cast_tool_html = """
    <details class="photo-tool" id="castFixPanel">
      <summary>Fix photo lighting</summary>
      <div class="tool-inner">
        <p style="margin:0 0 8px;">Tap or use arrow keys + Enter on a neutral white/grey area (paper, white collar, neutral wall) below to average a 9&times;9 linear-RGB patch.</p>
        <div class="mini-canvas-row">
          <canvas id="castCanvas" width="220" height="220" tabindex="0" aria-label="Lighting reference canvas. Click or use arrow keys to move crosshair and press Enter to sample white or grey patch."></canvas>
          <div style="flex:1;min-width:210px;">
            <div class="nudge-row" role="group" aria-label="Reference crosshair controls">
              <button type="button" class="btn btn-secondary btn-sm" data-cast-move="0,-6">&uarr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-cast-move="0,6">&darr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-cast-move="-6,0">&larr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-cast-move="6,0">&rarr;</button>
              <button type="button" class="btn btn-gold btn-sm" id="applyCastSampleBtn">Sample Neutral Patch</button>
              <button type="button" class="btn btn-secondary btn-sm" id="undoCastBtn" disabled>Undo</button>
            </div>
            <label style="display:flex;align-items:center;gap:8px;min-height:44px;font-size:12.5px;font-weight:600;margin-top:6px;">
              Before / After Blend <input type="range" id="castBlendSlider" min="0" max="100" value="100" disabled>
            </label>
            <div id="castStatusBox" class="status-pill">Cast: unmeasured — tap a white or neutral grey area to check.</div>
            <p style="font-size:12px;color:var(--espresso);margin:6px 0 0;">This reduces colour cast from room lighting; it does not guarantee accuracy.</p>
          </div>
        </div>
        <div style="margin-top:10px;border-top:1px solid var(--sand);padding-top:8px;">
          <strong style="font-size:12.5px;">Lighting Compare (up to 3 slots — tap cheek on canvas above, then store slot):</strong>
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">
            <input type="text" id="slotLabel0" value="Window" aria-label="Slot 1 lighting label" style="width:95px;min-height:44px;padding:6px;font-size:12.5px;border:1px solid var(--ink);border-radius:6px;">
            <button type="button" class="btn btn-secondary btn-sm" data-store-slot="0">Store Slot 1 Cheek</button>
            <input type="text" id="slotLabel1" value="Warm bulb" aria-label="Slot 2 lighting label" style="width:95px;min-height:44px;padding:6px;font-size:12.5px;border:1px solid var(--ink);border-radius:6px;">
            <button type="button" class="btn btn-secondary btn-sm" data-store-slot="1">Store Slot 2 Cheek</button>
            <input type="text" id="slotLabel2" value="White LED" aria-label="Slot 3 lighting label" style="width:95px;min-height:44px;padding:6px;font-size:12.5px;border:1px solid var(--ink);border-radius:6px;">
            <button type="button" class="btn btn-secondary btn-sm" data-store-slot="2">Store Slot 3 Cheek</button>
          </div>
          <div id="lightingSpreadStatus" style="font-size:12.5px;color:var(--espresso);margin-top:6px;">Store at least 2 cheek samples across lighting setups to check CIEDE2000 stability.</div>
        </div>
      </div>
    </details>""" if features.get("cast_fix") else ""

    sampler_tool_html = """
    <details class="photo-tool" id="hexSamplerPanel">
      <summary>Hex sampler &amp; prompt</summary>
      <div class="tool-inner">
        <div class="pill-row" role="group" aria-label="Choose feature target to sample">
          <button type="button" class="pill active" data-sample-target="skin">1. Skin (Cheek)</button>
          <button type="button" class="pill" data-sample-target="hair">2. Hair</button>
          <button type="button" class="pill" data-sample-target="eye">3. Eye (Iris)</button>
          <button type="button" class="pill" data-sample-target="lip">4. Lip</button>
        </div>
        <div class="mini-canvas-row">
          <canvas id="samplerCanvas" width="220" height="220" tabindex="0" aria-label="Hex sampler photo canvas. Click or nudge with arrow keys and press Enter to sample."></canvas>
          <canvas id="loupeCanvas" width="110" height="110" aria-label="5x magnifier loupe preview" style="border-radius:50%;border:2px solid var(--gold);background:#FAF7F2;"></canvas>
          <div style="flex:1;min-width:210px;">
            <div class="nudge-row" role="group" aria-label="Sampler nudge buttons">
              <button type="button" class="btn btn-secondary btn-sm" data-samp-move="0,-3">&uarr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-samp-move="0,3">&darr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-samp-move="-3,0">&larr;</button>
              <button type="button" class="btn btn-secondary btn-sm" data-samp-move="3,0">&rarr;</button>
              <button type="button" class="btn btn-gold btn-sm" id="confirmSampleBtn">Sample Target</button>
            </div>
            <div id="sampledChipsOut" style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0;font-size:12px;"></div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
              <label style="font-size:12px;font-weight:600;">Lighting:
                <input type="text" id="promptLightingInput" value="Indirect window daylight" style="min-height:44px;padding:6px 8px;font-size:12.5px;border:1px solid var(--ink);border-radius:6px;">
              </label>
              <button type="button" class="btn btn-sm" id="copyPromptOneBtn">Copy Prompt #1</button>
            </div>
            <textarea id="promptFallbackArea" rows="3" readonly aria-label="Generated Prompt #1 text" style="width:100%;margin-top:8px;font-size:12px;padding:8px;border-radius:6px;border:1px solid var(--gold);display:none;"></textarea>
          </div>
        </div>
      </div>
    </details>""" if features.get("sampler") else ""

    save_bar_html = """
    <div id="persistentSaveBar" class="shortlist-box" style="display:none;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">
      <div><strong>Selected Season:</strong> <span id="persistSeasonName">True Spring</span> · <span style="font-size:12px;color:var(--espresso);">Saved on this device only.</span></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-gold btn-sm" id="persistentSaveResultBtn">Save Result to My Palette</button>
      </div>
    </div>""" if features.get("saved_results") else ""

    human_review_btn_html = (
        '<button type="button" class="btn btn-secondary btn-sm" id="humanReviewSpecBtn" disabled aria-disabled="true" title="Assisted review by a person using this kit\'s method; not a professional analysis (currently offline)">Request Assisted Second-Opinion (Offline)</button>'
        if features.get("human_review")
        else ""
    )

    drape_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Digital Draping Studio · {brand} ({edition})</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; --radius:14px; }}
* {{ box-sizing:border-box; -webkit-tap-highlight-color:transparent; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:0.01ms !important; transition-duration:0.01ms !important; scroll-behavior:auto !important; }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14px; line-height:1.45; padding-bottom:40px; overflow-x:hidden; }}
.topbar {{ background:var(--white); border-bottom:1px solid var(--sand); padding:8px 12px; display:flex; align-items:center; justify-content:space-between; gap:6px; flex-wrap:wrap; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:15px; font-weight:600; white-space:nowrap; }}
.privacy-badge {{ font-size:12px; color:var(--ink); background:var(--sand); padding:4px 8px; border-radius:999px; font-weight:500; line-height:1.2; }}
.wrap {{ max-width:960px; margin:0 auto; padding:6px 12px; }}
.hero {{ text-align:center; margin-bottom:6px; }}
.hero .kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.12em; color:var(--espresso); margin-bottom:2px; font-weight:600; }}
.hero h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(19px,4.5vw,28px); font-weight:600; margin:0 0 2px; line-height:1.12; }}
.hero p {{ margin:0; font-size:12.5px; color:var(--espresso); }}
.upload-bar {{ background:var(--white); border:1px solid var(--sand); border-radius:var(--radius); padding:8px 10px; margin-bottom:6px; }}
.upload-actions {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; justify-content:center; }}
.photo-tools-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:6px; }}
.photo-tools-grid details.photo-tool, .photo-tools-grid details.golden-rule {{ margin-top:0; }}
.photo-tools-grid details.photo-tool[open], .photo-tools-grid details.golden-rule[open] {{ grid-column:1 / -1; }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:13px; font-weight:600; padding:8px 13px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; gap:6px; text-decoration:none; }}
.btn:disabled {{ opacity:0.5; cursor:not-allowed; }}
.btn-secondary {{ background:var(--sand); color:var(--ink); border-color:var(--gold); }}
.btn-gold {{ background:var(--gold); color:var(--ink); border-color:var(--ink); }}
.btn-sm {{ padding:8px 12px; min-height:44px; font-size:12.5px; }}
details.golden-rule, details.photo-tool {{ margin-top:6px; font-size:12.5px; color:var(--espresso); background:var(--bg); border-radius:10px; padding:0 10px; border:1px solid var(--sand); }}
details.golden-rule summary, details.photo-tool summary {{ cursor:pointer; font-weight:600; color:var(--ink); min-height:44px; min-width:44px; display:flex; align-items:center; font-size:12.5px; }}
details.golden-rule a {{ display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; }}
input[type="checkbox"] {{ min-width:44px; min-height:44px; cursor:pointer; }}
.tool-inner {{ padding:8px 0 6px; }}
.mini-canvas-row {{ display:flex; flex-wrap:wrap; gap:12px; align-items:flex-start; }}
.mini-canvas-row canvas {{ border:1.5px solid var(--gold); border-radius:10px; cursor:crosshair; touch-action:none; background:#EAE2D6; }}
.nudge-row {{ display:flex; flex-wrap:wrap; gap:6px; }}
.status-pill {{ margin-top:6px; padding:8px 10px; border-radius:8px; background:var(--white); border:1px solid var(--gold); font-size:12.5px; color:var(--ink); font-weight:600; }}
.steps-strip {{ text-align:center; font-size:12px; font-weight:600; color:var(--espresso); margin:0 0 6px; }}
.tabs {{ display:flex; gap:6px; overflow-x:auto; padding-bottom:3px; margin-bottom:8px; scrollbar-width:thin; -webkit-overflow-scrolling:touch; }}
.tab-btn {{ flex:0 0 auto; border:1px solid var(--sand); background:var(--white); color:var(--espresso); font-family:inherit; font-size:12.5px; font-weight:600; padding:7px 11px; min-height:44px; min-width:44px; border-radius:10px; cursor:pointer; text-align:center; white-space:nowrap; }}
.tab-btn[aria-selected="true"] {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.studio-card {{ background:var(--white); border:1px solid var(--sand); border-radius:var(--radius); padding:10px; margin-bottom:14px; }}
.controls-row {{ display:flex; flex-wrap:nowrap; align-items:center; justify-content:space-between; gap:8px; margin-bottom:8px; padding-bottom:6px; border-bottom:1px solid var(--sand); font-size:12px; }}
.controls-row label {{ display:flex; align-items:center; gap:6px; font-weight:600; min-height:44px; white-space:nowrap; }}
input[type="range"] {{ accent-color:var(--ink); width:105px; min-width:44px; height:44px; cursor:pointer; }}
.pill-row {{ display:flex; flex-wrap:nowrap; gap:6px; overflow-x:auto; justify-content:flex-start; padding-bottom:4px; margin-bottom:8px; scrollbar-width:thin; -webkit-overflow-scrolling:touch; }}
.pill {{ flex:0 0 auto; white-space:nowrap; border:1px solid var(--gold); background:var(--bg); color:var(--ink); font-family:inherit; font-size:12.5px; font-weight:600; padding:8px 12px; min-height:44px; min-width:44px; border-radius:999px; cursor:pointer; }}
.pill.active {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.drape-stage-wrap {{ display:flex; flex-direction:column; align-items:center; }}
.drape-stage {{ position:relative; width:min(100%,340px); aspect-ratio:1/1; border-radius:16px; overflow:hidden; background:var(--sand); border:1.5px solid var(--gold); touch-action:none; user-select:none; cursor:grab; }}
.drape-bg {{ position:absolute; inset:0; display:flex; width:100%; height:100%; }}
.drape-band {{ flex:1; position:relative; display:flex; align-items:flex-end; justify-content:center; padding:8px 4px; }}
.drape-band span {{ font-size:12px; font-weight:700; padding:4px 8px; border-radius:999px; background:rgba(250,247,242,0.95); color:#1E1E1E; text-align:center; z-index:4; }}
.radial-wheel {{ position:absolute; inset:0; z-index:1; }}
.face-window {{ position:absolute; top:50%; left:50%; width:58%; height:58%; transform:translate(-50%,-50%); border-radius:50%; overflow:hidden; border:3px solid var(--gold); box-shadow:0 8px 24px rgba(0,0,0,0.18); background:#F3ECE2; z-index:3; }}
.face-img-layer {{ width:100%; height:100%; display:flex; align-items:center; justify-content:center; transform-origin:center center; }}
.face-img-layer img {{ width:100%; height:100%; object-fit:cover; pointer-events:none; }}
.split-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; width:100%; max-width:680px; margin:0 auto; }}
.split-card {{ border:1px solid var(--gold); border-radius:12px; overflow:hidden; background:var(--bg); }}
.split-stage {{ position:relative; width:100%; aspect-ratio:1/1; overflow:hidden; touch-action:none; cursor:grab; }}
.split-swatches {{ position:absolute; inset:0; display:grid; grid-template-columns:repeat(3,1fr); grid-template-rows:repeat(2,1fr); }}
.split-face {{ position:absolute; top:50%; left:50%; width:58%; height:58%; transform:translate(-50%,-50%); border-radius:50%; overflow:hidden; border:2.5px solid var(--gold); background:#F3ECE2; z-index:3; }}
.split-meta {{ padding:10px; text-align:center; }}
.split-meta h3 {{ font-family:'Playfair Display',Georgia,serif; margin:0 0 2px; font-size:16px; }}
.split-meta p {{ margin:0 0 6px; font-size:12.5px; color:var(--espresso); }}
.season-nav-row {{ display:flex; gap:8px; justify-content:center; flex-wrap:wrap; margin-top:10px; }}
.season-info {{ margin-top:14px; background:var(--bg); border:1px solid var(--sand); border-radius:12px; padding:14px; width:100%; max-width:740px; }}
.season-info h2 {{ font-family:'Playfair Display',Georgia,serif; margin:0 0 6px; font-size:22px; }}
.shortlist-box {{ background:var(--white); border:1.5px solid var(--gold); border-radius:10px; padding:12px; margin:10px 0; font-size:13px; }}
.swatch-strip {{ display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin:10px 0; }}
.swatch-chip {{ display:flex; flex-direction:column; align-items:center; font-size:12px; text-align:center; background:var(--white); padding:6px; border-radius:8px; border:1px solid var(--sand); }}
.swatch-dot {{ width:100%; height:44px; border-radius:6px; border:1px solid rgba(0,0,0,0.18); margin-bottom:4px; }}
.export-box {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between; background:var(--bg); border:1.5px solid var(--gold); border-radius:12px; padding:12px 14px; margin-top:14px; }}
.export-select {{ padding:10px 12px; min-height:44px; font-size:13.5px; border-radius:8px; border:1px solid var(--ink); font-family:inherit; background:var(--white); color:var(--ink); }}
.save-modal-backdrop {{ position:fixed; inset:0; background:rgba(30,30,30,0.78); display:none; align-items:center; justify-content:center; padding:16px; z-index:100; }}
.save-modal-backdrop.open {{ display:flex; }}
.save-modal {{ background:#FAF7F2; border:1.5px solid #C8A97E; border-radius:14px; max-width:420px; width:100%; padding:16px; text-align:center; }}
.save-modal img {{ width:100%; max-height:58vh; object-fit:contain; border-radius:8px; border:1px solid #EAE2D6; margin-bottom:10px; }}
.sr-only {{ position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); border:0; }}
footer.site-foot {{ max-width:960px; margin:16px auto 0; padding:12px 14px; font-size:12px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer.site-foot nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
footer.site-foot a {{ color:var(--ink); font-weight:600; padding:10px 14px; min-height:44px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; }}
@media (max-width:560px) {{
  .swatch-strip {{ grid-template-columns:repeat(2,1fr); }}
  .split-meta h3 {{ font-size:14px; }}
}}
@media print {{
  @page {{ size: A4 portrait; margin: 10mm; }}
  .topbar, .hero, .upload-bar, .steps-strip, .tabs, .controls-row, .export-box, #persistentSaveBar, .no-print, footer.site-foot {{ display:none !important; }}
  body, .wrap, .studio-card {{ background:#FFFFFF !important; border:none !important; padding:0 !important; margin:0 !important; }}
  .swatch-dot {{ print-color-adjust:exact; -webkit-print-color-adjust:exact; height:24px !important; }}
  .swatch-strip {{ grid-template-columns:repeat(5,1fr) !important; gap:4px !important; }}
}}
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">Digital Draping Studio · {edition}</div>
  <div class="privacy-badge">Photos stay on your device (never uploaded)</div>
</header>

<div id="studioLiveRegion" class="sr-only" aria-live="polite" aria-atomic="true"></div>

<main class="wrap">
  <section class="hero">
    <div class="kicker">Module 01 · Color Calibration</div>
    <h1>Find the colors that work for you</h1>
    <p>Upload a daylight selfie to compare {counts['colours_per_season']} shades per season.</p>
  </section>

  <section class="upload-bar" aria-label="Selfie upload and photo tools">
    <div class="upload-actions">
      <label class="btn" for="selfieInput" tabindex="0" id="uploadLabel">Upload Selfie</label>
      <input id="selfieInput" type="file" accept="image/*" hidden>
      <button type="button" class="btn btn-secondary" id="resetPhotoBtn">Reset</button>
      {human_review_btn_html}
    </div>
    {f'<div class="photo-tools-grid">{cast_tool_html}{sampler_tool_html}</div>' if (cast_tool_html or sampler_tool_html) else ''}
    <div class="photo-tools-grid">
    <details class="golden-rule">
      <summary>Photo Prep &amp; Limits</summary>
      <ul style="margin:6px 0 4px;padding-left:18px;">
        <li><strong>Natural daylight &amp; neutral background:</strong> Stand 2–3 feet facing indirect window light with indoor bulbs off against a plain neutral wall (white, grey, or beige) so coloured walls do not bounce colour onto your neck.</li>
        <li><strong>No filters &amp; minimal makeup:</strong> Turn off beauty filters, portrait colour grading, and heavy lip/cheek makeup where practical; tap and hold your cheek on your phone camera to lock exposure.</li>
        <li><strong>Camera &amp; screen limitations:</strong> Phone cameras auto-adjust white balance and uncalibrated screens vary—turn off True Tone, Night Shift, or Eye Comfort Shield and set screen brightness near 70%. Optional: <a href="{drive_url}" target="_blank" rel="noopener" style="color:var(--ink);font-weight:600;">open the printable grey/white reference card</a>.</li>
        <li><strong>Important scope disclaimer:</strong> Photo-based colour assessment is a self-guided visual aid and is not a professional colour analysis; it does not guarantee accuracy. Confirm your shortlist in natural daylight—any skin depth can suit any season.</li>
      </ul>
    </details>
    <details class="golden-rule" id="guidedAssessmentDetails">
      <summary>4-Dimension Guide</summary>
      <div class="tool-inner">
        <p style="margin:0 0 8px;">Not sure which two palettes to compare first? Record what you observe in Tabs 1–3 below. Leave any trait on <em>Unsure / Mixed</em> if it looks ambiguous—we never force a single season when evidence is close.</p>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,195px),1fr));gap:8px;">
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">1. Undertone
            <select id="assessUndertone" class="export-select">
              <option value="unsure">Unsure / Mixed</option>
              <option value="warm">Warm (gold / cream glow)</option>
              <option value="cool">Cool (silver / optic white)</option>
              <option value="neutral">Balanced Warm-Cool Neutral</option>
              <option value="olive">Olive Overtone (warm or cool)</option>
            </select>
          </label>
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">2. Depth / Value
            <select id="assessDepth" class="export-select">
              <option value="unsure">Unsure / Mixed</option>
              <option value="light">Light &amp; Airy</option>
              <option value="medium">Medium / Balanced</option>
              <option value="deep">Rich &amp; Deep</option>
            </select>
          </label>
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">3. Chroma / Clarity
            <select id="assessChroma" class="export-select">
              <option value="unsure">Unsure / Mixed</option>
              <option value="clear">Clear, Bright &amp; Vivid</option>
              <option value="medium">Balanced Medium Saturation</option>
              <option value="soft">Soft, Muted &amp; Velvety</option>
            </select>
          </label>
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">4. Feature Contrast
            <select id="assessContrast" class="export-select">
              <option value="unsure">Unsure / Mixed</option>
              <option value="low">Low / Softly Blended</option>
              <option value="medium">Medium Contrast</option>
              <option value="high">High / Crisp Definition</option>
            </select>
          </label>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;">
          <button type="button" class="btn btn-gold btn-sm" id="runGuidedAssessBtn">Evaluate My Colour Direction</button>
          <button type="button" class="btn btn-secondary btn-sm" id="resetGuidedAssessBtn">Retake / Reset</button>
        </div>
        <div id="guidedAssessOut" style="margin-top:10px;display:none;" class="shortlist-box" role="status" aria-live="polite"></div>
      </div>
    </details>
    </div>
  </section>

  <div class="steps-strip">1. Upload &nbsp;&middot;&nbsp; 2. Compare drapes &nbsp;&middot;&nbsp; 3. Save</div>

  <div class="tabs" role="tablist" aria-label="Draping studio steps and tools">
    <button type="button" class="tab-btn" role="tab" id="tabBtn-undertone" aria-selected="true" aria-controls="tabContent" tabindex="0" data-tab="undertone">1. Undertone &amp; Metals</button>
    <button type="button" class="tab-btn" role="tab" id="tabBtn-inclusive" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="inclusive">2. Inclusive Calibration</button>
    <button type="button" class="tab-btn" role="tab" id="tabBtn-seasons" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="seasons">3. All 16 Seasons</button>
    <button type="button" class="tab-btn" role="tab" id="tabBtn-tiebreakers" aria-selected="false" aria-controls="tabContent" tabindex="-1" data-tab="tiebreakers">4. Sister Tie-Breakers</button>
    {"".join(extra_tabs_html)}
  </div>

  <section class="studio-card" id="studioMain">
    <div class="controls-row" id="stageControlsRow">
      <label for="zoomSlider">Zoom <input type="range" id="zoomSlider" min="0.6" max="2.8" step="0.05" value="1" aria-label="Selfie zoom"></label>
      <span id="dragHint" style="color:var(--espresso);font-size:12px;">Drag / arrows · +/-</span>
    </div>

    {save_bar_html}

    <div id="tabContent" role="tabpanel" aria-labelledby="tabBtn-undertone"></div>

    <div class="export-box">
      <div>
        <strong style="font-size:14px;">Save My Shortlist Season Card</strong>
        <div style="font-size:12.5px;color:var(--espresso);">Exports a 1080px PNG card for <span id="exportSeasonLabel">True Spring</span></div>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <label for="exportSeasonSelect" style="font-size:12.5px;font-weight:600;">Season:</label>
        <select id="exportSeasonSelect" class="export-select" aria-label="Select season to export"></select>
        <button type="button" class="btn btn-gold" id="downloadCardBtn">Download PNG Card</button>
      </div>
    </div>
  </section>
</main>

<footer class="site-foot">
  <p>{licence_line}<br>{refund_sentence}</p>
  <nav aria-label="Footer navigation">
    <a href="../app/">App Hub</a>
    <a href="../blueprint/">Colour Blueprint</a>
    <a href="../planner/">Wardrobe &amp; Occasions</a>
    <a href="../free-taster/">Free Taster</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<div class="save-modal-backdrop" id="saveModal" role="dialog" aria-modal="true" aria-labelledby="saveModalTitle">
  <div class="save-modal">
    <h2 id="saveModalTitle" style="font-family:'Playfair Display',Georgia,serif;font-size:18px;margin:0 0 8px;">Your Exported Card</h2>
    <img id="saveModalImg" alt="Exported card preview">
    <p style="font-size:13px;color:#4A423B;margin:0 0 12px;">Tap &amp; hold the image to Save to Photos if your mobile browser blocks direct downloads.</p>
    <button type="button" class="btn" id="closeSaveModalBtn">Close</button>
  </div>
</div>
<canvas id="exportCanvas" width="1080" height="1350" hidden></canvas>
{passport_modal_html}
{reveal_modal_html}

<script src="../js/color_science.js"></script>
<script src="../js/studio_v2_tools.js"></script>
<script src="../js/shared_store.js"></script>
{viral_script_tag}
<script>
const FEATURES = {json.dumps(features)};
const THRESHOLDS = {json.dumps(thresholds)};
const PASSPORT_ARCHETYPES = {json.dumps(passport_archetypes, ensure_ascii=False)};
const BRAND_NAME = {json.dumps(cfg["brand_name"])};
const BRAND_UPPER = {json.dumps(cfg["brand_name"].upper())};
const EDITION_UPPER = {json.dumps(cfg["edition_label"].upper())};
const I18N = {json.dumps(i18n["studio"], ensure_ascii=False)};
const SEASONS = {json.dumps(clean_seasons, ensure_ascii=False)};
const TIE_BREAKERS = {json.dumps(TIE_BREAKERS_10, ensure_ascii=False)};
const SEASON_GUIDES = {json.dumps(season_guides, ensure_ascii=False)};
const PROMPT_01_TPL = {json.dumps(prompt_01_tpl, ensure_ascii=False)};
const DRIVE_URL = {json.dumps(cfg["google_drive_bundle_url"])};
const GIFT_CHECKOUT_URL = {json.dumps(raw_gift_url)};
const GIFT_CHECKOUT_VALID = {json.dumps(gift_valid)};

function crosswalkDistinct(seasonName, cw) {{
  const c = String(cw || '').replace(/\\s*\\(12-Season Core\\)\\s*$/i, '').trim();
  return (!c || c.toLowerCase() === String(seasonName || '').trim().toLowerCase()) ? '' : c;
}}

const UNDERTONE_TESTS = [
  {{ id: 'gold-silver', label: 'Warm Gold vs. Cool Silver', bands: [{{ name: 'Warm Gold', hex: '#D4AF37' }}, {{ name: 'Cool Silver', hex: '#C0C0C0' }}] }},
  {{ id: 'rose-brass', label: 'Champagne / Rose Gold vs. Antique Brass', bands: [{{ name: 'Champagne Gold', hex: '#E0BFB8' }}, {{ name: 'Antique Brass', hex: '#9A7B3E' }}] }},
  {{ id: 'white-cream', label: 'Optic White vs. Warm Cream', bands: [{{ name: 'Optic White', hex: '#FFFFFF' }}, {{ name: 'Warm Cream', hex: '#F5EBD6' }}] }},
  {{ id: 'black-espresso-charcoal', label: 'Jet Black vs. Espresso vs. Charcoal', bands: [{{ name: 'Jet Black', hex: '#141414' }}, {{ name: 'Espresso', hex: '#3D2B22' }}, {{ name: 'Charcoal', hex: '#4A4D52' }}] }}
];

const INCLUSIVE_TESTS = [
  {{ id: 'olive', label: 'Olive Undertone Calibration', desc: 'Test olive independently of warm or cool direction: compare which drape keeps your jawline and lip tone balanced and clear.', bands: [{{ name: 'Muted Sage', hex: '#9CAF88' }}, {{ name: 'Warm Ochre', hex: '#D4A017' }}, {{ name: 'Cool Berry', hex: '#8E3A59' }}] }},
  {{ id: 'deep', label: 'Rich & Deep Tone Calibration', desc: 'Compare jewel saturation, soft pastel, and warm terracotta at locked exposure to see which brings effortless focus to your eyes and lips. Any skin depth can suit any season.', bands: [{{ name: 'Rich Emerald', hex: '#0F5E4D' }}, {{ name: 'Soft Lilac', hex: '#D8BFD8' }}, {{ name: 'Warm Terracotta', hex: '#C85A32' }}] }}
];

const DEMO_SVG = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300"><rect width="300" height="300" fill="#EAE2D6"/><circle cx="150" cy="112" r="52" fill="#C8A97E" opacity="0.55"/><path d="M55 290c10-65 55-96 95-96s85 31 95 96" fill="#C8A97E" opacity="0.45"/><text x="150" y="272" text-anchor="middle" font-family="sans-serif" font-size="15" fill="#4A423B">Upload Selfie</text></svg>');

const SEASON_NAMES = SEASONS.map(s => s.season_name);
const resultsStore = window.GlowStudioV2 ? window.GlowStudioV2.createResultsStore(SEASON_NAMES, THRESHOLDS.saved_results_max || 20) : null;
const sharedStore = window.GlowShared ? window.GlowShared.createSharedStore() : null;
if (sharedStore) {{ sharedStore.recordProgress('discovery', 'Colour Discovery Studio', '../draping-studio/'); }}

let state = {{
  tab: 'undertone',
  undertoneIdx: 0,
  inclusiveIdx: 0,
  seasonIdx: 0,
  tieIdx: 0,
  imgSrc: DEMO_SVG,
  rawImgSrc: DEMO_SVG,
  fixedImgSrc: null,
  castFixApplied: false,
  castGains: [1, 1, 1],
  castCross: {{ x: 110, y: 180 }},
  slotLabsRaw: [null, null, null],
  slotLabsFixed: [null, null, null],
  sampleTarget: 'skin',
  sampleCross: {{ x: 110, y: 110 }},
  sampledHex: {{ skin: null, hair: null, eye: null, lip: null }},
  sampledLab: {{ skin: null, hair: null, eye: null, lip: null }},
  settleA: 'True Spring',
  settleB: 'Warm Spring',
  settleSwapped: false,
  settleMirrored: false,
  settlePairIdx: 0,
  settleVotes: ['tie', 'tie', 'tie'],
  matchHex: '#FF6F61',
  matchCross: {{ x: 110, y: 110 }},
  matchImgSrc: null,
  matchQuality: null,
  matchItemName: '',
  matchCategory: 'top',
  matchPrice: '',
  matchOutfits: '3plus',
  matchLifestyle: 'high',
  matchOverride: '',
  matchCompareOnlyShortlist: false,
  activeSavedId: null,
  includeThumbOnce: false,
  closetItems: [],
  closetPendingFiles: null,
  closetRunning: false,
  closetCancel: false,
  consistencySlots: [
    {{ label: '1. Window daylight', w: 0, h: 0, rgba: null, previewCv: null, target: 'cheek', cheekPt: null, refPt: null, castLevel: 'unmeasured', castFixApplied: false, gains: [1, 1, 1], skinLab: null, season: null, family: null }},
    {{ label: '2. Different room or time of day', w: 0, h: 0, rgba: null, previewCv: null, target: 'cheek', cheekPt: null, refPt: null, castLevel: 'unmeasured', castFixApplied: false, gains: [1, 1, 1], skinLab: null, season: null, family: null }},
    {{ label: '3. Outdoor shade (or any third light)', w: 0, h: 0, rgba: null, previewCv: null, target: 'cheek', cheekPt: null, refPt: null, castLevel: 'unmeasured', castFixApplied: false, gains: [1, 1, 1], skinLab: null, season: null, family: null }}
  ],
  consistencyKeepNote: '',
  passportSize: '1080x1350',
  passportIncludePhoto: false,
  revealCompareSeason: '',
  revealShowName: true,
  revealPrivacyCrop: false,
  revealShowSwatches: false,
  seasonChosenOnce: false,
  zoom: 1, panX: 0, panY: 0
}};

// Pre-select default season from latest saved result if present
if (resultsStore) {{
  const savedInit = resultsStore.loadAll();
  if (savedInit.length > 0) {{
    const foundIdx = SEASONS.findIndex(x => x.season_name === savedInit[0].season);
    if (foundIdx >= 0) state.seasonIdx = foundIdx;
  }}
}}

// Check URL hash/query for deep link from /app/ (e.g. ?tool=settle, ?tool=match, ?tool=closet, ?tool=mypalette)
try {{
  const qp = new URLSearchParams(window.location.search);
  const reqTool = qp.get('tool');
  if (reqTool && ['undertone', 'inclusive', 'seasons', 'tiebreakers', 'settle', 'consistency', 'match', 'mypalette', 'closet'].includes(reqTool)) {{
    state.tab = reqTool;
  }}
}} catch (_) {{}}

let lastFocusedBeforeModal = null;
const tabContent = document.getElementById('tabContent');
const zoomSlider = document.getElementById('zoomSlider');
const exportSelect = document.getElementById('exportSeasonSelect');
const exportLabel = document.getElementById('exportSeasonLabel');
const tabButtons = Array.from(document.querySelectorAll('.tab-btn'));

function announce(msg) {{
  const el = document.getElementById('studioLiveRegion');
  if (el) el.textContent = msg;
}}

SEASONS.forEach((s, idx) => {{
  const opt = document.createElement('option');
  opt.value = idx;
  opt.textContent = s.season_name;
  exportSelect.appendChild(opt);
}});
exportSelect.value = state.seasonIdx;
exportLabel.textContent = SEASONS[state.seasonIdx].season_name;

function updatePersistentBar() {{
  const bar = document.getElementById('persistentSaveBar');
  if (!bar) return;
  bar.style.display = state.seasonChosenOnce ? 'flex' : 'none';
  const nm = document.getElementById('persistSeasonName');
  if (nm) nm.textContent = SEASONS[state.seasonIdx].season_name;
}}

exportSelect.addEventListener('change', () => {{
  state.seasonIdx = parseInt(exportSelect.value, 10);
  state.seasonChosenOnce = true;
  exportLabel.textContent = SEASONS[state.seasonIdx].season_name;
  updatePersistentBar();
  render();
}});

function activateTab(tabName, focusBtn = false) {{
  const exists = tabButtons.some(b => b.dataset.tab === tabName);
  state.tab = exists ? tabName : 'undertone';
  if (state.tab === 'seasons') state.seasonChosenOnce = true;
  updatePersistentBar();
  const stageCtrl = document.getElementById('stageControlsRow');
  if (stageCtrl) stageCtrl.style.display = ['undertone', 'inclusive', 'seasons', 'tiebreakers', 'settle'].includes(state.tab) ? 'flex' : 'none';
  tabButtons.forEach(b => {{
    const active = b.dataset.tab === state.tab;
    b.setAttribute('aria-selected', active ? 'true' : 'false');
    b.tabIndex = active ? 0 : -1;
    if (active) {{
      tabContent.setAttribute('aria-labelledby', b.id);
      if (focusBtn) b.focus();
    }}
  }});
  render();
}}

tabButtons.forEach((btn, i) => {{
  btn.addEventListener('click', () => activateTab(btn.dataset.tab, false));
  btn.addEventListener('keydown', e => {{
    let nextIdx = null;
    if (e.key === 'ArrowRight') nextIdx = (i + 1) % tabButtons.length;
    else if (e.key === 'ArrowLeft') nextIdx = (i - 1 + tabButtons.length) % tabButtons.length;
    else if (e.key === 'Home') nextIdx = 0;
    else if (e.key === 'End') nextIdx = tabButtons.length - 1;
    if (nextIdx !== null) {{
      e.preventDefault();
      activateTab(tabButtons[nextIdx].dataset.tab, true);
    }}
  }});
}});

document.getElementById('uploadLabel').addEventListener('keydown', e => {{
  if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); document.getElementById('selfieInput').click(); }}
}});

document.getElementById('selfieInput').addEventListener('change', e => {{
  const file = e.target.files[0];
  if (!file) return;
  if (/\\.heic$|\\.heif$/i.test(file.name)) {{
    announce('HEIC photo detected. Please choose a JPEG or PNG image.');
    alert('HEIC format is not supported directly by all browsers. Please choose a JPEG or PNG photo.');
    return;
  }}
  const reader = new FileReader();
  reader.onload = ev => {{
    state.rawImgSrc = ev.target.result;
    state.imgSrc = ev.target.result;
    state.fixedImgSrc = null;
    state.castFixApplied = false;
    state.zoom = 1; state.panX = 0; state.panY = 0; zoomSlider.value = 1;
    drawPhotoToolsCanvases();
    render();
    announce('Selfie loaded on device.');
  }};
  reader.readAsDataURL(file);
}});

document.getElementById('resetPhotoBtn').addEventListener('click', () => {{
  state.zoom = 1; state.panX = 0; state.panY = 0; zoomSlider.value = 1; applyTransform();
}});

zoomSlider.addEventListener('input', () => {{
  state.zoom = parseFloat(zoomSlider.value); applyTransform();
}});

function applyTransform() {{
  const mir = state.tab === 'settle' && state.settleMirrored ? -1 : 1;
  document.querySelectorAll('.face-img-layer').forEach(el => {{
    el.style.transform = `translate(${{state.panX}}px, ${{state.panY}}px) scale(${{state.zoom * mir}}, ${{state.zoom}})`;
  }});
}}

function attachStageInteractions(el) {{
  if (!el) return;
  let dragging = false, startX = 0, startY = 0, origX = 0, origY = 0;
  el.addEventListener('pointerdown', e => {{
    dragging = true; startX = e.clientX; startY = e.clientY; origX = state.panX; origY = state.panY;
    if (el.setPointerCapture) el.setPointerCapture(e.pointerId);
  }});
  el.addEventListener('pointermove', e => {{
    if (!dragging) return;
    state.panX = Math.max(-160, Math.min(160, origX + (e.clientX - startX)));
    state.panY = Math.max(-160, Math.min(160, origY + (e.clientY - startY)));
    applyTransform();
  }});
  el.addEventListener('pointerup', () => {{ dragging = false; }});
  el.addEventListener('pointercancel', () => {{ dragging = false; }});
  el.addEventListener('keydown', e => {{
    const step = 10;
    if (e.key === 'ArrowLeft') {{ e.preventDefault(); state.panX = Math.max(-160, state.panX - step); applyTransform(); }}
    else if (e.key === 'ArrowRight') {{ e.preventDefault(); state.panX = Math.min(160, state.panX + step); applyTransform(); }}
    else if (e.key === 'ArrowUp') {{ e.preventDefault(); state.panY = Math.max(-160, state.panY - step); applyTransform(); }}
    else if (e.key === 'ArrowDown') {{ e.preventDefault(); state.panY = Math.min(160, state.panY + step); applyTransform(); }}
    else if (e.key === '+' || e.key === '=') {{ e.preventDefault(); state.zoom = Math.min(2.8, +(state.zoom + 0.1).toFixed(2)); zoomSlider.value = state.zoom; applyTransform(); }}
    else if (e.key === '-' || e.key === '_') {{ e.preventDefault(); state.zoom = Math.max(0.6, +(state.zoom - 0.1).toFixed(2)); zoomSlider.value = state.zoom; applyTransform(); }}
  }});
}}

// ---------------------------------------------------------------------------
// F4 & F5 Photo Tool Canvases (Cast Fix & Hex Sampler with Loupe)
// ---------------------------------------------------------------------------
let loadedToolImage = null;
function drawPhotoToolsCanvases() {{
  const img = new Image();
  img.onload = () => {{
    loadedToolImage = img;
    paintCastCanvas();
    paintSamplerCanvas();
  }};
  img.src = state.imgSrc;
}}

function paintCastCanvas() {{
  const cv = document.getElementById('castCanvas');
  if (!cv || !loadedToolImage) return;
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, cv.width, cv.height);
  ctx.drawImage(loadedToolImage, 0, 0, cv.width, cv.height);
  ctx.strokeStyle = '#1E1E1E'; ctx.lineWidth = 2;
  ctx.strokeRect(state.castCross.x - 5, state.castCross.y - 5, 10, 10);
  ctx.strokeStyle = '#FFFFFF'; ctx.strokeRect(state.castCross.x - 6, state.castCross.y - 6, 12, 12);
}}

function paintSamplerCanvas() {{
  const cv = document.getElementById('samplerCanvas');
  const lv = document.getElementById('loupeCanvas');
  if (!cv || !loadedToolImage) return;
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, cv.width, cv.height);
  ctx.drawImage(loadedToolImage, 0, 0, cv.width, cv.height);
  if (lv) {{
    const lctx = lv.getContext('2d');
    lctx.imageSmoothingEnabled = false;
    lctx.clearRect(0, 0, lv.width, lv.height);
    lctx.drawImage(cv, state.sampleCross.x - 11, state.sampleCross.y - 11, 22, 22, 0, 0, lv.width, lv.height);
    lctx.strokeStyle = '#C8A97E'; lctx.lineWidth = 2;
    lctx.strokeRect(lv.width / 2 - 5, lv.height / 2 - 5, 10, 10);
  }}
  ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(state.sampleCross.x, state.sampleCross.y, 7, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = '#1E1E1E';
  ctx.beginPath(); ctx.arc(state.sampleCross.x, state.sampleCross.y, 5, 0, Math.PI * 2); ctx.stroke();
  renderSampledChips();
}}

function renderSampledChips() {{
  const box = document.getElementById('sampledChipsOut');
  if (!box) return;
  box.innerHTML = ['skin', 'hair', 'eye', 'lip'].map(k => {{
    const hx = state.sampledHex[k];
    const lb = state.sampledLab[k];
    const sub = hx && lb ? `${{hx}} · Lab(${{lb[0].toFixed(0)}},${{lb[1].toFixed(0)}},${{lb[2].toFixed(0)}})` : 'Not sampled';
    return `<div style="display:flex;align-items:center;gap:6px;background:var(--white);padding:5px 7px;border-radius:6px;border:1px solid var(--sand);">
      <span style="width:20px;height:20px;border-radius:4px;background:${{hx || '#EAE2D6'}};border:1px solid #1E1E1E;flex-shrink:0;"></span>
      <span><strong>${{k.toUpperCase()}}:</strong> ${{sub}}</span>
    </div>`;
  }}).join('');
}}

if (FEATURES.cast_fix) {{
  const castCv = document.getElementById('castCanvas');
  const runCastSample = () => {{
    if (!loadedToolImage) return;
    const off = document.createElement('canvas');
    off.width = 220; off.height = 220;
    const octx = off.getContext('2d');
    const rawIm = new Image();
    rawIm.onload = () => {{
      octx.drawImage(rawIm, 0, 0, 220, 220);
      const imgData = octx.getImageData(0, 0, 220, 220);
      const linMean = GlowStudioV2.computePatchLinearMean(imgData.data, 220, 220, state.castCross.x, state.castCross.y, THRESHOLDS.cast_patch_px || 9);
      const res = GlowStudioV2.evaluateReferencePatch(linMean, THRESHOLDS);
      const statusBox = document.getElementById('castStatusBox');
      if (!res.valid) {{
        statusBox.textContent = `${{res.warning}} (L*=${{res.lab[0].toFixed(1)}}, C*=${{res.chroma}}) — tap a cleaner white or grey spot.`;
        announce(res.warning);
        return;
      }}
      if (res.noFixNeeded) {{
        statusBox.textContent = `Cast: low · ${{res.message}} (chroma ${{res.chroma}} < ${{THRESHOLDS.cast_skip_below_chroma}}).`;
        announce(res.message);
        return;
      }}
      state.castGains = res.gains;
      // Apply linear gains to full resolution image
      const fullCv = document.createElement('canvas');
      fullCv.width = rawIm.naturalWidth || 300;
      fullCv.height = rawIm.naturalHeight || 300;
      const fctx = fullCv.getContext('2d');
      fctx.drawImage(rawIm, 0, 0, fullCv.width, fullCv.height);
      const fData = fctx.getImageData(0, 0, fullCv.width, fullCv.height);
      const fixedArr = GlowStudioV2.applyLinearGainsToRgba(fData.data, res.gains);
      fctx.putImageData(new ImageData(fixedArr, fullCv.width, fullCv.height), 0, 0);
      state.fixedImgSrc = fullCv.toDataURL('image/png');
      state.imgSrc = state.fixedImgSrc;
      state.castFixApplied = true;
      document.getElementById('undoCastBtn').disabled = false;
      const slider = document.getElementById('castBlendSlider');
      slider.disabled = false; slider.value = 100;
      statusBox.textContent = `Cast: ${{res.castLevel}} (chroma ${{res.chroma}}) — linear-RGB colour-cast fix applied.`;
      drawPhotoToolsCanvases();
      render();
      announce(`Cast ${{res.castLevel}}, lighting fix applied.`);
    }};
    rawIm.src = state.rawImgSrc;
  }};

  castCv.addEventListener('click', e => {{
    const r = castCv.getBoundingClientRect();
    state.castCross.x = Math.max(4, Math.min(215, Math.round((e.clientX - r.left) * (220 / r.width))));
    state.castCross.y = Math.max(4, Math.min(215, Math.round((e.clientY - r.top) * (220 / r.height))));
    paintCastCanvas();
    runCastSample();
  }});
  castCv.addEventListener('keydown', e => {{
    if (e.key === 'ArrowUp') {{ e.preventDefault(); state.castCross.y = Math.max(4, state.castCross.y - 6); paintCastCanvas(); }}
    else if (e.key === 'ArrowDown') {{ e.preventDefault(); state.castCross.y = Math.min(215, state.castCross.y + 6); paintCastCanvas(); }}
    else if (e.key === 'ArrowLeft') {{ e.preventDefault(); state.castCross.x = Math.max(4, state.castCross.x - 6); paintCastCanvas(); }}
    else if (e.key === 'ArrowRight') {{ e.preventDefault(); state.castCross.x = Math.min(215, state.castCross.x + 6); paintCastCanvas(); }}
    else if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); runCastSample(); }}
  }});
  document.querySelectorAll('[data-cast-move]').forEach(btn => btn.addEventListener('click', () => {{
    const [dx, dy] = btn.dataset.castMove.split(',').map(Number);
    state.castCross.x = Math.max(4, Math.min(215, state.castCross.x + dx));
    state.castCross.y = Math.max(4, Math.min(215, state.castCross.y + dy));
    paintCastCanvas();
  }}));
  document.getElementById('applyCastSampleBtn').addEventListener('click', runCastSample);
  document.getElementById('undoCastBtn').addEventListener('click', () => {{
    state.imgSrc = state.rawImgSrc;
    state.castFixApplied = false;
    document.getElementById('undoCastBtn').disabled = true;
    document.getElementById('castBlendSlider').disabled = true;
    document.getElementById('castStatusBox').textContent = 'Cast fix undone — showing original photo.';
    drawPhotoToolsCanvases();
    render();
    announce('Lighting fix undone.');
  }});
  document.getElementById('castBlendSlider').addEventListener('input', e => {{
    if (!state.fixedImgSrc) return;
    const pct = Number(e.target.value) / 100.0;
    if (pct <= 0.02) {{ state.imgSrc = state.rawImgSrc; render(); return; }}
    if (pct >= 0.98) {{ state.imgSrc = state.fixedImgSrc; render(); return; }}
    const imA = new Image(), imB = new Image();
    imA.onload = () => {{
      imB.onload = () => {{
        const bcv = document.createElement('canvas');
        bcv.width = imA.naturalWidth || 300; bcv.height = imA.naturalHeight || 300;
        const bctx = bcv.getContext('2d');
        bctx.drawImage(imA, 0, 0);
        bctx.globalAlpha = pct;
        bctx.drawImage(imB, 0, 0);
        state.imgSrc = bcv.toDataURL('image/png');
        render();
      }};
      imB.src = state.fixedImgSrc;
    }};
    imA.src = state.rawImgSrc;
  }});

  document.querySelectorAll('[data-store-slot]').forEach(btn => btn.addEventListener('click', () => {{
    const idx = Number(btn.dataset.storeSlot);
    const cv = document.getElementById('castCanvas');
    const ctx = cv.getContext('2d');
    const lin = GlowStudioV2.computePatchLinearMean(ctx.getImageData(0, 0, 220, 220).data, 220, 220, state.castCross.x, state.castCross.y, 9);
    const lab = GlowColor.xyzToLab(GlowColor.linearRgbToXyz(lin));
    if (state.castFixApplied) state.slotLabsFixed[idx] = lab;
    else state.slotLabsRaw[idx] = lab;
    if (!state.slotLabsFixed[idx]) state.slotLabsFixed[idx] = lab;
    if (!state.slotLabsRaw[idx]) state.slotLabsRaw[idx] = lab;
    const spBefore = GlowStudioV2.evaluateLightingSpread(state.slotLabsRaw, THRESHOLDS);
    const spAfter = GlowStudioV2.evaluateLightingSpread(state.slotLabsFixed, THRESHOLDS);
    const note = spAfter.label === 'Unstable' ? ' — Unstable (> 4.0 ΔE00): retake in clean indirect window daylight.' : ' — Stable lighting across shots.';
    document.getElementById('lightingSpreadStatus').textContent =
      `Before fix spread: ${{spBefore.maxSpread}} ΔE00 (${{spBefore.label}}) · After fix: ${{spAfter.maxSpread}} ΔE00 (${{spAfter.label}})${{note}}`;
    announce(`Lighting slot ${{idx + 1}} stored. Spread is ${{spAfter.label}}.`);
  }}));
}}

if (FEATURES.sampler) {{
  const sampCv = document.getElementById('samplerCanvas');
  document.querySelectorAll('[data-sample-target]').forEach(b => b.addEventListener('click', () => {{
    document.querySelectorAll('[data-sample-target]').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    state.sampleTarget = b.dataset.sampleTarget;
  }}));
  const doSamplePoint = () => {{
    const ctx = sampCv.getContext('2d');
    const lin = GlowStudioV2.computePatchLinearMean(ctx.getImageData(0, 0, 220, 220).data, 220, 220, state.sampleCross.x, state.sampleCross.y, THRESHOLDS.sampler_match_patch_px || 7);
    const rgb = GlowColor.linearRgbToSrgb(lin);
    const hx = GlowColor.rgbToHex(rgb);
    const lab = GlowColor.rgbToLab(rgb);
    state.sampledHex[state.sampleTarget] = hx;
    state.sampledLab[state.sampleTarget] = lab;
    paintSamplerCanvas();
    announce(`Sampled ${{state.sampleTarget}} ${{hx}}`);
  }};
  sampCv.addEventListener('click', e => {{
    const r = sampCv.getBoundingClientRect();
    state.sampleCross.x = Math.max(4, Math.min(215, Math.round((e.clientX - r.left) * (220 / r.width))));
    state.sampleCross.y = Math.max(4, Math.min(215, Math.round((e.clientY - r.top) * (220 / r.height))));
    doSamplePoint();
  }});
  sampCv.addEventListener('keydown', e => {{
    if (e.key === 'ArrowUp') {{ e.preventDefault(); state.sampleCross.y = Math.max(4, state.sampleCross.y - 3); paintSamplerCanvas(); }}
    else if (e.key === 'ArrowDown') {{ e.preventDefault(); state.sampleCross.y = Math.min(215, state.sampleCross.y + 3); paintSamplerCanvas(); }}
    else if (e.key === 'ArrowLeft') {{ e.preventDefault(); state.sampleCross.x = Math.max(4, state.sampleCross.x - 3); paintSamplerCanvas(); }}
    else if (e.key === 'ArrowRight') {{ e.preventDefault(); state.sampleCross.x = Math.min(215, state.sampleCross.x + 3); paintSamplerCanvas(); }}
    else if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); doSamplePoint(); }}
  }});
  document.querySelectorAll('[data-samp-move]').forEach(btn => btn.addEventListener('click', () => {{
    const [dx, dy] = btn.dataset.sampMove.split(',').map(Number);
    state.sampleCross.x = Math.max(4, Math.min(215, state.sampleCross.x + dx));
    state.sampleCross.y = Math.max(4, Math.min(215, state.sampleCross.y + dy));
    paintSamplerCanvas();
  }}));
  document.getElementById('confirmSampleBtn').addEventListener('click', doSamplePoint);
  document.getElementById('copyPromptOneBtn').addEventListener('click', () => {{
    const lightLbl = document.getElementById('promptLightingInput').value;
    const built = GlowStudioV2.buildPromptOne(PROMPT_01_TPL, state.sampledHex, lightLbl, state.castFixApplied);
    const fb = document.getElementById('promptFallbackArea');
    fb.value = built;
    fb.style.display = 'block';
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(built).catch(() => {{ fb.focus(); fb.select(); }});
    }} else {{
      fb.focus(); fb.select();
    }}
    announce('Prompt #1 copied with sampled hex codes and zero image data.');
  }});
}}

if (FEATURES.saved_results && document.getElementById('persistentSaveResultBtn')) {{
  document.getElementById('persistentSaveResultBtn').addEventListener('click', () => {{
    const s = SEASONS[state.seasonIdx];
    saveResultRecord({{
      season: s.season_name,
      runnerUp: s.runner_up,
      confidence: 'Leaning',
      method: 'manual',
      candidates: [s.season_name, s.runner_up],
      votes: {{ A: 1, B: 0, tie: 0 }},
      note: 'Saved from season explorer'
    }});
  }});
}}

function saveResultRecord(partial) {{
  if (!resultsStore) return;
  const hasAnySample = Object.values(state.sampledHex).some(Boolean);
  const rec = {{
    schemaVersion: 2,
    id: 'res-' + Date.now(),
    createdAt: new Date().toISOString(),
    appVersion: GlowStudioV2.APP_VERSION,
    season: partial.season,
    runnerUp: partial.runnerUp,
    confidence: partial.confidence || 'Leaning',
    method: partial.method || 'manual',
    candidates: partial.candidates || [partial.season, partial.runnerUp],
    votes: partial.votes || {{ A: 1, B: 0, tie: 0 }},
    lighting: (document.getElementById('promptLightingInput') ? document.getElementById('promptLightingInput').value : 'Window daylight'),
    castFixApplied: Boolean(state.castFixApplied),
    sampledHex: hasAnySample ? {{ ...state.sampledHex }} : null,
    note: partial.note || ''
  }};
  const list = resultsStore.addEntry(rec);
  state.activeSavedId = rec.id;
  if (sharedStore) {{
    sharedStore.linkColourResult(rec.id);
  }}
  announce(`Saved ${{rec.season}} (${{rec.confidence}}) to My Palette and synced to Personal Style Profile.`);
  if (FEATURES.saved_results) activateTab('mypalette', false);
  return list;
}}

function faceMarkup() {{
  return `<div class="face-window"><div class="face-img-layer"><img src="${{state.imgSrc}}" alt="Selfie preview"></div></div>`;
}}

function buildRadialSVG(colors) {{
  const cx = 180, cy = 180, r = 260, n = 8;
  let paths = '';
  for (let i = 0; i < n; i++) {{
    const a1 = (i * 2 * Math.PI / n) - Math.PI / 2;
    const a2 = ((i + 1) * 2 * Math.PI / n) - Math.PI / 2;
    const x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
    const x2 = cx + r * Math.cos(a2), y2 = cy + r * Math.sin(a2);
    paths += `<path d="M${{cx}},${{cy}} L${{x1.toFixed(1)}},${{y1.toFixed(1)}} A${{r}},${{r}} 0 0,1 ${{x2.toFixed(1)}},${{y2.toFixed(1)}} Z" fill="${{colors[i % colors.length].hex}}" />`;
  }}
  return `<svg class="radial-wheel" viewBox="0 0 360 360" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${{paths}}</svg>`;
}}

function swatchGridHTML(arr) {{
  return `<div class="swatch-strip">${{(arr || []).map(c => `<div class="swatch-chip"><div class="swatch-dot" style="background:${{c.hex}}"></div><strong>${{c.name}}</strong><span>${{c.hex.toUpperCase()}}</span></div>`).join('')}}</div>`;
}}

function guidesAccordionHTML(seasonName) {{
  if (!FEATURES.guides || !SEASON_GUIDES[seasonName]) return '';
  const g = SEASON_GUIDES[seasonName];
  const hairSw = g.hair.shades.map(h => `<div class="swatch-chip"><div class="swatch-dot" style="background:${{h.hex}}"></div><strong>${{h.name}}</strong><span>${{h.hex}} · ${{h.note}}</span></div>`).join('');
  const mkRows = ['lip', 'blush', 'eye'].map(k => `<div><strong>${{k.toUpperCase()}}:</strong> ` + g.makeup[k].map(m => `<span style="display:inline-flex;align-items:center;gap:4px;margin-right:8px;"><span style="width:12px;height:12px;border-radius:3px;background:${{m.hex_example}};border:1px solid #1E1E1E;"></span>${{m.name}} (${{m.hex_example}})</span>`).join(' ') + `</div>`).join('');
  const boards = g.outfit_boards.map(b => `<li><strong>${{b.name}}:</strong> ${{b.colour_names.join(' · ')}}</li>`).join('');
  return `
    <details class="golden-rule" style="margin-top:12px;">
      <summary>Hair, Makeup, Gems &amp; Outfit Boards (${{seasonName}})</summary>
      <div style="padding:8px 0;">
        <h4 style="margin:4px 0;">8 Hair Shade Directions</h4>
        <div class="swatch-strip">${{hairSw}}</div>
        <p style="margin:4px 0;"><strong>Ask your colourist for:</strong> ${{g.hair.ask_your_colourist.join(' ')}}</p>
        <p style="margin:4px 0;"><strong>Test with caution:</strong> ${{g.hair.test_with_caution.join(' · ')}}</p>
        <h4 style="margin:8px 0 4px;">Makeup Shade Families (Shade Families Only — Verify in Daylight)</h4>
        <div style="display:grid;gap:4px;font-size:12.5px;">${{mkRows}}</div>
        <h4 style="margin:8px 0 4px;">Gemstones, Metals &amp; Eyewear</h4>
        <p style="margin:0;font-size:12.5px;"><strong>Gems:</strong> ${{g.gems_accessories.gems.join(', ')}} &nbsp;|&nbsp; <strong>Metals:</strong> ${{g.gems_accessories.metal_finishes.join(', ')}}<br><strong>Frames &amp; Scarves:</strong> ${{g.gems_accessories.frames_scarves.join(' · ')}}</p>
        <h4 style="margin:8px 0 4px;">4 Capsule &amp; Occasion Outfit Boards</h4>
        <ul style="margin:0;padding-left:18px;font-size:12.5px;">${{boards}}</ul>
      </div>
    </details>`;
}}

function render() {{
  if (state.tab === 'undertone') {{
    const t = UNDERTONE_TESTS[state.undertoneIdx];
    const pills = UNDERTONE_TESTS.map((x, i) => `<button type="button" class="pill ${{i===state.undertoneIdx?'active':''}}" data-u="${{i}}">${{x.label}}</button>`).join('');
    const bands = t.bands.map(b => `<div class="drape-band" style="background:${{b.hex}}"><span>${{b.name}} · ${{b.hex}}</span></div>`).join('');
    tabContent.innerHTML = `
      <div class="pill-row">${{pills}}</div>
      <div class="drape-stage-wrap">
        <div class="drape-stage" id="mainStage" tabindex="0" role="region" aria-label="Interactive drape frame. Use arrow keys to pan selfie and plus or minus to zoom.">
          <div class="drape-bg">${{bands}}</div>
          ${{faceMarkup()}}
        </div>
        <p style="font-size:13px;color:var(--espresso);text-align:center;margin:10px 0 0;max-width:480px;">
          Compare your jawline and lip definition on each side: colours that work for you bring natural focus and evenness to your features.
        </p>
      </div>`;
    tabContent.querySelectorAll('[data-u]').forEach(b => b.addEventListener('click', () => {{ state.undertoneIdx = +b.dataset.u; render(); }}));
    attachStageInteractions(document.getElementById('mainStage'));
    if (GIFT_CHECKOUT_VALID && window.location.search && window.location.search.length > 1) {{
      const rawQs = window.location.search.slice(1);
      tabContent.querySelectorAll('a[data-buy-slot][href]').forEach(a => {{
        const base = a.getAttribute('href');
        if (base) a.setAttribute('href', base + (base.includes('?') ? '&' : '?') + rawQs);
      }});
    }}
  }} else if (state.tab === 'inclusive') {{
    const t = INCLUSIVE_TESTS[state.inclusiveIdx];
    const pills = INCLUSIVE_TESTS.map((x, i) => `<button type="button" class="pill ${{i===state.inclusiveIdx?'active':''}}" data-inc="${{i}}">${{x.label}}</button>`).join('');
    const bands = t.bands.map(b => `<div class="drape-band" style="background:${{b.hex}}"><span>${{b.name}} · ${{b.hex}}</span></div>`).join('');
    tabContent.innerHTML = `
      <div class="pill-row">${{pills}}</div>
      <div class="drape-stage-wrap">
        <div class="drape-stage" id="mainStage" tabindex="0" role="region" aria-label="Inclusive calibration drape frame">
          <div class="drape-bg">${{bands}}</div>
          ${{faceMarkup()}}
        </div>
        <p style="font-size:13px;color:var(--espresso);text-align:center;margin:10px 0 0;max-width:490px;">${{t.desc}}</p>
      </div>`;
    tabContent.querySelectorAll('[data-inc]').forEach(b => b.addEventListener('click', () => {{ state.inclusiveIdx = +b.dataset.inc; render(); }}));
    attachStageInteractions(document.getElementById('mainStage'));
    if (GIFT_CHECKOUT_VALID && window.location.search && window.location.search.length > 1) {{
      const rawQs = window.location.search.slice(1);
      tabContent.querySelectorAll('a[data-buy-slot][href]').forEach(a => {{
        const base = a.getAttribute('href');
        if (base) a.setAttribute('href', base + (base.includes('?') ? '&' : '?') + rawQs);
      }});
    }}
  }} else if (state.tab === 'seasons') {{
    const s = SEASONS[state.seasonIdx];
    const cw = crosswalkDistinct(s.season_name, s.crosswalk_12);
    exportSelect.value = state.seasonIdx;
    exportLabel.textContent = s.season_name;
    const pills = SEASONS.map((x, i) => `<button type="button" class="pill ${{i===state.seasonIdx?'active':''}}" data-s="${{i}}">${{x.season_name}}</button>`).join('');
    const cueBullets = s.inclusive_skin_note.split(/\\.\\s+/).filter(Boolean).map(line => `<li>${{line.endsWith('.') ? line : line + '.'}}</li>`).join('');
    const deepHTML = FEATURES.deep_palette && s.extended_core_colors ? `
      <h3 style="font-size:15px;margin:12px 0 4px;">Extended Core Shades (8)</h3>
      ${{swatchGridHTML(s.extended_core_colors)}}
      <h3 style="font-size:15px;margin:12px 0 4px;">Statement &amp; Accent Shades (8)</h3>
      ${{swatchGridHTML(s.accent_colors)}}
      <h3 style="font-size:15px;margin:12px 0 4px;">Power Neutrals (${{s.power_neutrals.length}})</h3>
      ${{swatchGridHTML(s.power_neutrals)}}
      <h3 style="font-size:15px;margin:12px 0 4px;">Style With Caution (4 — Buffer Near Face)</h3>
      ${{swatchGridHTML(s.caution_colors)}}
    ` : '';
    tabContent.innerHTML = `
      <div class="pill-row">${{pills}}</div>
      <div class="drape-stage-wrap">
        <div class="drape-stage" id="mainStage" tabindex="0" role="region" aria-label="${{s.season_name}} 8-color radial drape frame">
          ${{buildRadialSVG(s.core_colors)}}
          ${{faceMarkup()}}
        </div>
        <div class="season-nav-row">
          <button type="button" class="btn btn-secondary btn-sm" id="prevSeasonBtn">&larr; Prev</button>
          <button type="button" class="btn btn-gold btn-sm" id="inlineSaveCardBtn">Save ${{s.season_name}} Card (PNG)</button>
          ${{{reveal_seasons_btn_js}}}
          <button type="button" class="btn btn-secondary btn-sm" id="nextSeasonBtn">Next &rarr;</button>
        </div>
        <div class="season-info">
          <h2>${{s.season_name}} — <span style="font-weight:400;font-style:italic;font-size:18px;">${{s.tagline}}</span></h2>
          <div style="font-size:12.5px;color:var(--espresso);margin-bottom:8px;">${{cw ? `<strong>12-Season Match:</strong> ${{cw}} &nbsp;|&nbsp; ` : ''}}<strong>Any skin depth can suit any season.</strong></div>
          <div class="shortlist-box">
            <strong>Your Shortlist:</strong> Top candidate <strong>${{s.season_name}}</strong> · Close sister / runner-up: <button type="button" class="btn btn-secondary btn-sm" id="jumpTieBtn">Compare with ${{s.runner_up}}</button>
            ${{FEATURES.settle_it ? `<button type="button" class="btn btn-gold btn-sm" id="jumpSettleSeasonBtn">Settle It Split-Drape &rarr;</button>` : ''}}<br>
            <span style="color:var(--espresso);">Confirm in daylight; your preference counts too.</span>
            <div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:8px;">
              <a class="btn btn-gold btn-sm" href="../blueprint/?season=${{encodeURIComponent(s.season_name)}}">Open Colour &amp; Beauty Blueprint &rarr;</a>
              <a class="btn btn-secondary btn-sm" href="${{DRIVE_URL}}" target="_blank" rel="noopener">Open Pocket Cards &amp; Lookbooks (Drive) &rarr;</a>
              {studio_gift_cta_tpl}
            </div>
          </div>
          <div style="font-size:13px;color:var(--espresso);margin-bottom:8px;"><strong>What to compare (All Skin Depths):</strong><ul style="margin:4px 0 0;padding-left:18px;">${{cueBullets}}</ul></div>
          <h3 style="font-size:15px;margin:10px 0 4px;">Core Palette Shades (12)</h3>
          ${{swatchGridHTML(s.core_colors)}}
          ${{deepHTML}}
          <div style="font-size:12.5px;color:var(--espresso);margin-top:8px;"><strong>Best Metals:</strong> ${{s.best_metals.join(' · ')}} &nbsp;|&nbsp; <strong>Lip:</strong> ${{s.makeup_guide.lip.everyday}} / ${{s.makeup_guide.lip.bold}}</div>
          ${{guidesAccordionHTML(s.season_name)}}
        </div>
      </div>`;
    tabContent.querySelectorAll('[data-s]').forEach(b => b.addEventListener('click', () => {{
      state.seasonIdx = +b.dataset.s; state.seasonChosenOnce = true; updatePersistentBar(); render();
    }}));
    document.getElementById('prevSeasonBtn').addEventListener('click', () => {{
      state.seasonIdx = (state.seasonIdx - 1 + SEASONS.length) % SEASONS.length; state.seasonChosenOnce = true; updatePersistentBar(); render();
    }});
    document.getElementById('nextSeasonBtn').addEventListener('click', () => {{
      state.seasonIdx = (state.seasonIdx + 1) % SEASONS.length; state.seasonChosenOnce = true; updatePersistentBar(); render();
    }});
    document.getElementById('inlineSaveCardBtn').addEventListener('click', () => {{ document.getElementById('downloadCardBtn').click(); }});
    {reveal_seasons_bind_js}
    document.getElementById('jumpTieBtn').addEventListener('click', () => {{
      const idx = TIE_BREAKERS.findIndex(p => (p[0] === s.season_name && p[1] === s.runner_up) || (p[1] === s.season_name && p[0] === s.runner_up));
      if (idx >= 0) state.tieIdx = idx;
      activateTab('tiebreakers', true);
    }});
    if (document.getElementById('jumpSettleSeasonBtn')) {{
      document.getElementById('jumpSettleSeasonBtn').addEventListener('click', () => {{
        state.settleA = s.season_name; state.settleB = s.runner_up; state.settleVotes = ['tie', 'tie', 'tie'];
        activateTab('settle', true);
      }});
    }}
    attachStageInteractions(document.getElementById('mainStage'));
    if (GIFT_CHECKOUT_VALID && window.location.search && window.location.search.length > 1) {{
      const rawQs = window.location.search.slice(1);
      tabContent.querySelectorAll('a[data-buy-slot][href]').forEach(a => {{
        const base = a.getAttribute('href');
        if (base) a.setAttribute('href', base + (base.includes('?') ? '&' : '?') + rawQs);
      }});
    }}
  }} else if (state.tab === 'tiebreakers') {{
    const pair = TIE_BREAKERS[state.tieIdx];
    const sA = SEASONS.find(s => s.season_name === pair[0]);
    const sB = SEASONS.find(s => s.season_name === pair[1]);
    const pills = TIE_BREAKERS.map((p, i) => `<button type="button" class="pill ${{i===state.tieIdx?'active':''}}" data-t="${{i}}">${{p[0]}} vs. ${{p[1]}}</button>`).join('');
    const settleBtn = FEATURES.settle_it
      ? `<div style="text-align:center;margin-bottom:10px;"><button type="button" class="btn btn-gold btn-sm" id="openSettleFromTieBtn">Open in Settle-It Split Mode (${{pair[0]}} vs. ${{pair[1]}}) &rarr;</button></div>`
      : '';
    const cardHTML = (s, sideId) => `
      <div class="split-card">
        <div class="split-stage" id="${{sideId}}" tabindex="0" role="region" aria-label="Drape comparison for ${{s.season_name}}">
          <div class="split-swatches">${{s.core_colors.slice(0,6).map(c => `<div style="background:${{c.hex}}" title="${{c.name}} ${{c.hex}}"></div>`).join('')}}</div>
          <div class="split-face"><div class="face-img-layer"><img src="${{state.imgSrc}}" alt="${{s.season_name}} selfie preview"></div></div>
        </div>
        <div class="split-meta">
          <h3>${{s.season_name}}</h3>
          <p>${{s.undertone}} · ${{s.chroma}}</p>
          <button type="button" class="btn btn-secondary btn-sm" data-choose="${{s.season_name}}">Choose ${{s.season_name}}</button>
        </div>
      </div>`;
    tabContent.innerHTML = `
      <div id="mainStage">
        <div class="pill-row">${{pills}}</div>
        <p style="font-size:13px;color:var(--espresso);text-align:center;margin:0 0 8px;"><strong>Compare side by side:</strong> ${{pair[2]}}</p>
        ${{settleBtn}}
        <div class="split-grid">
          ${{cardHTML(sA, 'splitA')}}
          ${{cardHTML(sB, 'splitB')}}
        </div>
      </div>`;
    tabContent.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => {{ state.tieIdx = +b.dataset.t; render(); }}));
    tabContent.querySelectorAll('[data-choose]').forEach(b => b.addEventListener('click', () => selectWinner(b.dataset.choose)));
    if (document.getElementById('openSettleFromTieBtn')) {{
      document.getElementById('openSettleFromTieBtn').addEventListener('click', () => {{
        state.settleA = pair[0]; state.settleB = pair[1]; state.settleVotes = ['tie', 'tie', 'tie'];
        activateTab('settle', true);
      }});
    }}
    attachStageInteractions(document.getElementById('splitA'));
    attachStageInteractions(document.getElementById('splitB'));
  }} else if (state.tab === 'settle' && FEATURES.settle_it) {{
    renderSettleIt();
  }} else if (state.tab === 'consistency' && FEATURES.consistency_check) {{
    renderConsistencyCheck();
  }} else if (state.tab === 'match' && FEATURES.colour_match) {{
    renderColourMatch();
  }} else if (state.tab === 'mypalette' && FEATURES.saved_results) {{
    renderMyPalette();
  }} else if (state.tab === 'closet' && FEATURES.closet_audit) {{
    renderClosetAudit();
  }}
  applyTransform();
}}

// ---------------------------------------------------------------------------
// F2: Settle-It Split-Face Mode
// ---------------------------------------------------------------------------
function renderSettleIt() {{
  const sA = SEASONS.find(s => s.season_name === state.settleA) || SEASONS[0];
  const sB = SEASONS.find(s => s.season_name === state.settleB) || SEASONS[1];
  const leftS = state.settleSwapped ? sB : sA;
  const rightS = state.settleSwapped ? sA : sB;
  const cLeft = leftS.core_colors[state.settlePairIdx % 3];
  const cRight = rightS.core_colors[state.settlePairIdx % 3];

  const optsA = SEASONS.map(s => `<option value="${{s.season_name}}" ${{s.season_name===state.settleA?'selected':''}}>${{s.season_name}}</option>`).join('');
  const optsB = SEASONS.map(s => `<option value="${{s.season_name}}" ${{s.season_name===state.settleB?'selected':''}}>${{s.season_name}}</option>`).join('');

  const qTexts = [
    '1. Which side makes your eyes look brighter?',
    '2. Which side makes your skin look more even?',
    '3. Which side feels more like you?'
  ];
  const qHTML = qTexts.map((qt, qi) => {{
    const cur = state.settleVotes[qi];
    const leftVal = state.settleSwapped ? 'B' : 'A';
    const rightVal = state.settleSwapped ? 'A' : 'B';
    return `<div style="background:var(--bg);padding:10px;border-radius:10px;border:1px solid var(--sand);margin-bottom:8px;">
      <div style="font-weight:600;margin-bottom:6px;">${{qt}}</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;" role="radiogroup" aria-label="${{qt}}">
        <button type="button" class="pill ${{cur===leftVal?'active':''}}" data-sq="${{qi}}" data-sv="${{leftVal}}">Left (${{leftS.season_name}})</button>
        <button type="button" class="pill ${{cur===rightVal?'active':''}}" data-sq="${{qi}}" data-sv="${{rightVal}}">Right (${{rightS.season_name}})</button>
        <button type="button" class="pill ${{cur==='tie'?'active':''}}" data-sq="${{qi}}" data-sv="tie">No difference</button>
      </div>
    </div>`;
  }}).join('');

  const sc = GlowColor.scoreSettleIt(state.settleVotes);
  const winnerName = sc.leader === 'B' ? sB.season_name : sA.season_name;
  const runnerName = sc.leader === 'B' ? sA.season_name : sB.season_name;
  const tieRow = TIE_BREAKERS.find(p => (p[0] === sA.season_name && p[1] === sB.season_name) || (p[1] === sA.season_name && p[0] === sB.season_name));
  const cueLine = tieRow ? tieRow[2] : `${{sA.season_name}} (${{sA.undertone}} · ${{sA.chroma}}) vs. ${{sB.season_name}} (${{sB.undertone}} · ${{sB.chroma}})`;
  const closeExtra = sc.confidence === 'Close call'
    ? '<p style="margin:6px 0 0;color:var(--ink);font-weight:600;">Close call tip: Try the lighting fix, take a second photo in window light, or compare your next-closest pair.</p>'
    : '';

  tabContent.innerHTML = `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:8px;">
      <select id="settleSelA" class="export-select" aria-label="Season A">${{optsA}}</select>
      <select id="settleSelB" class="export-select" aria-label="Season B">${{optsB}}</select>
    </div>
    <div class="drape-stage-wrap">
      <div class="drape-stage" id="mainStage" tabindex="0" role="region" aria-label="Vertically split drape comparison canvas">
        <div class="drape-bg">
          <div class="drape-band" style="background:${{cLeft.hex}}"><span>L: ${{leftS.season_name}}<br>${{cLeft.name}} · ${{cLeft.hex}}</span></div>
          <div class="drape-band" style="background:${{cRight.hex}}"><span>R: ${{rightS.season_name}}<br>${{cRight.name}} · ${{cRight.hex}}</span></div>
        </div>
        ${{faceMarkup()}}
      </div>
      <div class="season-nav-row">
        <button type="button" class="btn btn-secondary btn-sm" id="settleSwapBtn">Swap Sides</button>
        <button type="button" class="btn btn-secondary btn-sm" id="settleMirrorBtn">Mirror Photo</button>
        <button type="button" class="btn btn-secondary btn-sm" id="settleNextPairBtn">Next Drape Pair (${{(state.settlePairIdx % 3) + 1}}/3)</button>
      </div>
    </div>
    <div style="max-width:640px;margin:14px auto 0;">
      ${{qHTML}}
      <div class="shortlist-box" role="status" aria-live="polite">
        <div style="font-size:15px;"><strong>Outcome (${{sc.confidence}}):</strong> ${{sc.confidence === 'Close call' ? `Equal tie between <strong>${{sA.season_name}}</strong> &amp; <strong>${{sB.season_name}}</strong>` : `Leader <strong>${{winnerName}}</strong> · Runner-up <strong>${{runnerName}}</strong>`}}</div>
        <div style="font-size:12.5px;color:var(--espresso);margin-top:4px;">Votes: ${{sA.season_name}} (${{sc.votes.A}}) · ${{sB.season_name}} (${{sc.votes.B}}) · No difference (${{sc.votes.tie}})<br><strong>Tie-breaker cue:</strong> ${{cueLine}}<br>Confirm in daylight; your preference counts too.</div>
        ${{closeExtra}}
        ${{FEATURES.saved_results ? `<div style="margin-top:10px;"><button type="button" class="btn btn-gold btn-sm" id="saveSettleBtn">Save to My Palette</button></div>` : ''}}
      </div>
    </div>`;

  document.getElementById('settleSelA').addEventListener('change', e => {{ state.settleA = e.target.value; render(); }});
  document.getElementById('settleSelB').addEventListener('change', e => {{ state.settleB = e.target.value; render(); }});
  document.getElementById('settleSwapBtn').addEventListener('click', () => {{ state.settleSwapped = !state.settleSwapped; render(); }});
  document.getElementById('settleMirrorBtn').addEventListener('click', () => {{ state.settleMirrored = !state.settleMirrored; applyTransform(); }});
  document.getElementById('settleNextPairBtn').addEventListener('click', () => {{ state.settlePairIdx = (state.settlePairIdx + 1) % 3; render(); }});
  tabContent.querySelectorAll('[data-sq]').forEach(b => b.addEventListener('click', () => {{
    state.settleVotes[+b.dataset.sq] = b.dataset.sv;
    render();
    const updated = GlowColor.scoreSettleIt(state.settleVotes);
    announce(`Settle it updated: ${{updated.confidence}}`);
  }}));
  if (document.getElementById('saveSettleBtn')) {{
    document.getElementById('saveSettleBtn').addEventListener('click', () => {{
      const idx = SEASONS.findIndex(x => x.season_name === winnerName);
      if (idx >= 0) {{ state.seasonIdx = idx; state.seasonChosenOnce = true; }}
      saveResultRecord({{
        season: winnerName,
        runnerUp: runnerName,
        confidence: sc.confidence,
        method: 'settle-it',
        candidates: [sA.season_name, sB.season_name],
        votes: sc.votes,
        note: `Settle-it (${{sA.season_name}} vs ${{sB.season_name}})`
      }});
    }});
  }}
  attachStageInteractions(document.getElementById('mainStage'));
}}

// ---------------------------------------------------------------------------
// F3 & Module 3: Personal Shopping, Colour Match & Buy-or-Skip Assistant
// ---------------------------------------------------------------------------
const MATCH_CATEGORIES = [
  ['top', 'Tops & Knitwear'],
  ['bottom', 'Bottoms (Trousers / Skirts)'],
  ['dress', 'Dresses & Jumpsuits'],
  ['outerwear', 'Outerwear & Blazers'],
  ['shoes', 'Shoes & Boots'],
  ['bag', 'Bags & Totes'],
  ['accessory', 'Accessories & Scarves'],
  ['jewellery', 'Jewellery & Eyewear']
];

function renderColourMatch() {{
  const s = SEASONS[state.seasonIdx];
  const hexClean = /^#[0-9A-Fa-f]{{6}}$/.test(state.matchHex) ? state.matchHex.toUpperCase() : '#FF6F61';
  const sampleLab = GlowColor.hexToLab(hexClean);
  const res = GlowColor.classifyColourMatch(sampleLab, s, THRESHOLDS);
  const top3 = GlowStudioV2.rankSeasonsForColour(sampleLab, SEASONS);
  const catAdvice = GlowStudioV2.getCategoryStylingAdvice(res.classification, state.matchCategory, s);
  const sOpts = SEASONS.map((x, idx) => `<option value="${{idx}}" ${{idx===state.seasonIdx?'selected':''}}>${{x.season_name}}</option>`).join('');
  const catOpts = MATCH_CATEGORIES.map(([val, lbl]) => `<option value="${{val}}" ${{val===state.matchCategory?'selected':''}}>${{lbl}}</option>`).join('');

  const prof = sharedStore ? sharedStore.loadProfile() : null;
  const profBudget = (prof && prof.status === 'ok' && prof.profile && prof.profile.budget) ? prof.profile.budget.amount : null;
  const profCur = (prof && prof.status === 'ok' && prof.profile && prof.profile.budget && prof.profile.budget.currency) ? prof.profile.budget.currency : '';
  const wardItems = sharedStore ? sharedStore.loadWardrobe().wardrobe.items : [];
  const numPrice = state.matchPrice !== '' && !isNaN(Number(state.matchPrice)) ? Number(state.matchPrice) : null;

  const bos = GlowStudioV2.evaluateBuyOrSkip({{
    classification: res.classification,
    category: state.matchCategory,
    price: numPrice,
    budget: profBudget,
    outfits: state.matchOutfits,
    lifestyle: state.matchLifestyle,
    hex: hexClean,
    wardrobeItems: wardItems
  }});
  const effectiveRec = state.matchOverride || bos.recommendation;

  const qualHtml = state.matchQuality && state.matchQuality.warnings && state.matchQuality.warnings.length > 0
    ? `<div class="status-pill" style="border-color:#9E1B32;background:#FFF8F6;margin-top:8px;">
        <strong>Image Quality Check (L*=${{state.matchQuality.meanL}}, patch spread ΔE00=${{state.matchQuality.spreadDe}}):</strong>
        <ul style="margin:4px 0 0;padding-left:18px;font-weight:500;">${{state.matchQuality.warnings.map(w => `<li>${{w}}</li>`).join('')}}</ul>
      </div>`
    : (state.matchImgSrc ? `<div style="font-size:12px;color:var(--espresso);margin-top:6px;">Sampled patch quality OK (L*=${{state.matchQuality ? state.matchQuality.meanL : '—'}}, patch spread ΔE00=${{state.matchQuality ? state.matchQuality.spreadDe : '—'}}).</div>` : '');

  const savedShop = sharedStore ? sharedStore.loadShopping().shopping.matchItems : [];
  const visibleShop = state.matchCompareOnlyShortlist ? savedShop.filter(x => x.shortlisted) : savedShop;

  const savedGridHtml = visibleShop.length === 0
    ? `<div style="font-size:13px;color:var(--espresso);">No saved shopping items${{state.matchCompareOnlyShortlist ? ' in your shortlist' : ''}} yet. Test an item above and click <strong>Save Item to Compare</strong>.</div>`
    : `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:10px;margin-top:8px;">
        ${{visibleShop.map(it => `
          <div style="background:var(--white);border:1.5px solid ${{it.shortlisted ? 'var(--ink)' : 'var(--sand)'}};border-radius:10px;padding:10px;font-size:12.5px;display:flex;flex-direction:column;justify-content:space-between;gap:8px;">
            <div>
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                <span style="width:32px;height:32px;border-radius:6px;background:${{it.hex}};border:1px solid #1E1E1E;flex-shrink:0;"></span>
                <div>
                  <strong>${{it.name.replace(/</g,'&lt;')}}</strong><br>
                  <span style="color:var(--espresso);">${{it.category}} · <code>${{it.hex}}</code></span>
                </div>
              </div>
              <div><strong>Fit (${{it.season}}):</strong> ${{it.classification}} (ΔE00 ${{it.distance}} to ${{it.nearestName}})</div>
              ${{it.price !== null ? `<div><strong>Price:</strong> ${{profCur ? profCur + ' ' : ''}}${{Number(it.price).toFixed(2)}}</div>` : ''}}
              <div><strong>Verdict:</strong> ${{it.customerOverride ? `${{it.customerOverride}} <em>(Your override)</em>` : (it.recommendation || '—')}}</div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;">
              <button type="button" class="btn ${{it.shortlisted ? 'btn-gold' : 'btn-secondary'}} btn-sm" data-shortlist-match="${{it.id}}">${{it.shortlisted ? 'Shortlisted' : '+ Shortlist'}}</button>
              <button type="button" class="btn btn-secondary btn-sm" data-del-match="${{it.id}}">Remove</button>
            </div>
          </div>`).join('')}}
      </div>`;

  tabContent.innerHTML = `
    <div id="mainStage" style="max-width:740px;margin:0 auto;">
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:10px;">
        <label style="font-weight:600;">Checking against season: <select id="matchSeasonSel" class="export-select">${{sOpts}}</select></label>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <label style="font-weight:600;display:flex;align-items:center;gap:6px;">Picker <input type="color" id="matchColorPicker" value="${{hexClean}}" style="width:48px;height:44px;border:1px solid var(--ink);border-radius:6px;cursor:pointer;"></label>
          <label style="font-weight:600;">Hex <input type="text" id="matchHexInput" value="${{hexClean}}" maxlength="7" style="width:98px;min-height:44px;padding:8px;border:1px solid var(--ink);border-radius:6px;font-family:monospace;"></label>
          <button type="button" class="btn btn-sm" id="applyMatchHexBtn">Check</button>
        </div>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:8px;margin-bottom:10px;">
        <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Item Name (optional)
          <input type="text" id="matchItemNameInput" value="${{state.matchItemName.replace(/"/g,'&quot;')}}" maxlength="60" placeholder="e.g., Merino cardigan" class="export-select">
        </label>
        <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Item Category
          <select id="matchCategorySel" class="export-select">${{catOpts}}</select>
        </label>
        <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Price${{profCur ? ' (' + profCur + ')' : ''}} (optional)
          <input type="number" id="matchPriceInput" min="0" step="0.01" value="${{state.matchPrice}}" placeholder="e.g., 65" class="export-select">
        </label>
      </div>

      <div style="background:var(--bg);padding:12px;border-radius:12px;border:1px solid var(--sand);margin-bottom:12px;">
        <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:8px;">
          <label class="btn btn-secondary btn-sm" for="matchPhotoInput" tabindex="0">Tap From Garment Photo</label>
          <input type="file" id="matchPhotoInput" accept="image/*" hidden>
          <div class="nudge-row" role="group" aria-label="Garment sample nudge">
            <button type="button" class="btn btn-secondary btn-sm" data-mmove="0,-5">&uarr;</button>
            <button type="button" class="btn btn-secondary btn-sm" data-mmove="0,5">&darr;</button>
            <button type="button" class="btn btn-secondary btn-sm" data-mmove="-5,0">&larr;</button>
            <button type="button" class="btn btn-secondary btn-sm" data-mmove="5,0">&rarr;</button>
            <button type="button" class="btn btn-gold btn-sm" id="sampleGarmentBtn">Sample 7&times;7 Patch</button>
          </div>
        </div>
        <canvas id="matchCanvas" width="240" height="180" tabindex="0" aria-label="Garment colour sampling canvas" style="border:1.5px solid var(--gold);border-radius:8px;cursor:crosshair;background:#EAE2D6;display:${{state.matchImgSrc ? 'block' : 'none'}};"></canvas>
        ${{qualHtml}}
        <details class="golden-rule" style="margin-top:8px;background:var(--white);">
          <summary>Why garment photos can mislead (Lighting, Shadows, Patterns &amp; Screens)</summary>
          <ul style="margin:6px 0 6px;padding-left:18px;font-size:12.5px;">
            <li><strong>Store lighting &amp; camera processing:</strong> Retailer studio strobes, warm shop bulbs, and phone HDR filters frequently shift cool navy, olive, taupe, and coral.</li>
            <li><strong>Shadows, background colours &amp; patterns:</strong> Sample a flat mid-tone fabric area away from dark folds, bright coloured backgrounds, or multi-colour print borders.</li>
            <li><strong>Screen differences:</strong> Digital matches are a helpful shortlist guide, not a promise of an identical in-person dye match.</li>
          </ul>
        </details>
      </div>

      <div class="shortlist-box" role="status" aria-live="polite">
        <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;">
          <div style="display:flex;gap:8px;align-items:center;">
            <div style="width:56px;height:56px;border-radius:10px;background:${{hexClean}};border:1.5px solid #1E1E1E;" title="Sampled ${{hexClean}}"></div>
            <span style="font-size:18px;">&rarr;</span>
            <div style="width:56px;height:56px;border-radius:10px;background:${{res.nearest.hex}};border:1.5px solid #1E1E1E;" title="Nearest ${{res.nearest.hex}}"></div>
          </div>
          <div style="flex:1;min-width:220px;">
            <div style="font-size:16px;font-weight:700;"><span>${{res.icon}}</span> ${{res.classification}} <span style="font-weight:400;font-size:13px;color:var(--espresso);">(Sample ${{hexClean}} · ΔE00 ${{res.distance}})</span></div>
            <div style="font-size:13.5px;margin-top:3px;"><strong>Nearest swatch in ${{s.season_name}}:</strong> ${{res.nearest.name}} (<code>${{res.nearest.hex}}</code>)</div>
            <div style="font-size:13px;color:var(--espresso);margin-top:4px;"><strong>Category styling (${{state.matchCategory}}):</strong> ${{catAdvice}}</div>
          </div>
        </div>
        <div style="margin-top:10px;border-top:1px solid var(--sand);padding-top:8px;font-size:12.5px;">
          <strong>Which seasons contain this colour? (Top 3 closest):</strong>
          <ol style="margin:4px 0 0;padding-left:20px;">
            ${{top3.map(r => `<li><strong>${{r.season_name}}</strong> — nearest swatch ${{r.nearest_swatch.name}} (${{r.nearest_swatch.hex}}), ΔE00 ${{r.nearest_de2000}}</li>`).join('')}}
          </ol>
        </div>
      </div>

      <div class="shortlist-box" style="background:var(--bg);">
        <h3 style="margin:0 0 8px;font-size:16px;font-family:'Playfair Display',Georgia,serif;">Buy-or-Skip Decision Assistant</h3>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:8px;margin-bottom:10px;">
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Outfits with items I own
            <select id="bosOutfitsSel" class="export-select">
              <option value="3plus" ${{state.matchOutfits==='3plus'?'selected':''}}>3+ complete outfits</option>
              <option value="1to2" ${{state.matchOutfits==='1to2'?'selected':''}}>1–2 outfits right now</option>
              <option value="0" ${{state.matchOutfits==='0'?'selected':''}}>0 (needs extra purchases)</option>
            </select>
          </label>
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Lifestyle suitability
            <select id="bosLifestyleSel" class="export-select">
              <option value="high" ${{state.matchLifestyle==='high'?'selected':''}}>Regular weekly routine</option>
              <option value="occasional" ${{state.matchLifestyle==='occasional'?'selected':''}}>Occasional / seasonal</option>
              <option value="rare" ${{state.matchLifestyle==='rare'?'selected':''}}>Rare / single event</option>
            </select>
          </label>
          <label style="font-weight:600;display:flex;flex-direction:column;gap:4px;">Your Override (optional)
            <select id="bosOverrideSel" class="export-select">
              <option value="" ${{state.matchOverride===''?'selected':''}}>Use suggested verdict</option>
              <option value="Good potential purchase" ${{state.matchOverride==='Good potential purchase'?'selected':''}}>Override: Good potential purchase</option>
              <option value="Consider before purchasing" ${{state.matchOverride==='Consider before purchasing'?'selected':''}}>Override: Consider before purchasing</option>
              <option value="Probably unnecessary right now" ${{state.matchOverride==='Probably unnecessary right now'?'selected':''}}>Override: Probably unnecessary right now</option>
            </select>
          </label>
        </div>
        <div style="background:var(--white);border:1.5px solid var(--gold);border-radius:10px;padding:10px;">
          <div style="font-size:15px;"><strong>Recommendation:</strong> <span style="text-decoration:underline;">${{effectiveRec}}</span>${{state.matchOverride ? ` <span style="font-size:12px;color:var(--espresso);">(Customer override; suggested was ${{bos.recommendation}})</span>` : ''}}</div>
          <ul style="margin:6px 0;padding-left:18px;font-size:12.5px;color:var(--espresso);">
            ${{bos.factors.map(f => `<li>${{f}}</li>`).join('')}}
          </ul>
          <div style="font-size:12px;color:var(--espresso);">${{bos.disclaimer}}</div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;">
            <button type="button" class="btn btn-gold btn-sm" id="saveMatchItemBtn">Save Item to Compare</button>
            <button type="button" class="btn btn-sm" id="shortlistMatchItemBtn">Save Directly to Shopping Shortlist</button>
          </div>
        </div>
      </div>

      <div class="shortlist-box">
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;">
          <strong>Saved Items &amp; Shopping Shortlist (${{savedShop.length}} saved · ${{savedShop.filter(x => x.shortlisted).length}} shortlisted)</strong>
          <button type="button" class="btn btn-secondary btn-sm" id="toggleShortlistFilterBtn">${{state.matchCompareOnlyShortlist ? 'Show All Saved Items' : 'Show Shortlist Only'}}</button>
        </div>
        ${{savedGridHtml}}
      </div>
    </div>`;

  document.getElementById('matchSeasonSel').addEventListener('change', e => {{
    state.seasonIdx = +e.target.value; state.seasonChosenOnce = true; exportSelect.value = state.seasonIdx; updatePersistentBar(); render();
  }});
  document.getElementById('matchColorPicker').addEventListener('input', e => {{
    state.matchHex = e.target.value.toUpperCase(); state.matchQuality = null; render();
  }});
  document.getElementById('applyMatchHexBtn').addEventListener('click', () => {{
    let v = document.getElementById('matchHexInput').value.trim();
    if (!v.startsWith('#')) v = '#' + v;
    if (/^#[0-9A-Fa-f]{{6}}$/.test(v)) {{
      state.matchHex = v.toUpperCase(); state.matchQuality = null; render();
      announce(`Colour ${{state.matchHex}} classified as ${{GlowColor.classifyColourMatch(GlowColor.hexToLab(state.matchHex), SEASONS[state.seasonIdx], THRESHOLDS).classification}}`);
    }}
  }});
  document.getElementById('matchItemNameInput').addEventListener('input', e => {{ state.matchItemName = e.target.value; }});
  document.getElementById('matchCategorySel').addEventListener('change', e => {{ state.matchCategory = e.target.value; render(); }});
  document.getElementById('matchPriceInput').addEventListener('change', e => {{ state.matchPrice = e.target.value; render(); }});
  document.getElementById('bosOutfitsSel').addEventListener('change', e => {{ state.matchOutfits = e.target.value; render(); }});
  document.getElementById('bosLifestyleSel').addEventListener('change', e => {{ state.matchLifestyle = e.target.value; render(); }});
  document.getElementById('bosOverrideSel').addEventListener('change', e => {{ state.matchOverride = e.target.value; render(); }});

  const doSaveMatchItem = (shortlistFlag) => {{
    if (!sharedStore) return;
    const nm = (document.getElementById('matchItemNameInput').value || '').trim() || `${{state.matchCategory.charAt(0).toUpperCase() + state.matchCategory.slice(1)}} (${{hexClean}})`;
    const prRaw = document.getElementById('matchPriceInput').value;
    const prVal = prRaw !== '' && !isNaN(Number(prRaw)) ? Number(prRaw) : null;
    const saved = sharedStore.addShoppingMatch({{
      name: nm,
      category: state.matchCategory,
      hex: hexClean,
      season: s.season_name,
      classification: res.classification,
      nearestName: res.nearest.name,
      nearestHex: res.nearest.hex,
      distance: res.distance,
      shortlisted: shortlistFlag,
      price: prVal,
      recommendation: bos.recommendation,
      customerOverride: state.matchOverride
    }});
    if (saved.ok) {{
      state.matchItemName = '';
      render();
      announce(`Saved ${{nm}} ${{shortlistFlag ? 'to your shopping shortlist' : 'for comparison'}}.`);
    }}
  }};
  document.getElementById('saveMatchItemBtn').addEventListener('click', () => doSaveMatchItem(false));
  document.getElementById('shortlistMatchItemBtn').addEventListener('click', () => doSaveMatchItem(true));
  document.getElementById('toggleShortlistFilterBtn').addEventListener('click', () => {{
    state.matchCompareOnlyShortlist = !state.matchCompareOnlyShortlist; render();
  }});
  tabContent.querySelectorAll('[data-shortlist-match]').forEach(btn => btn.addEventListener('click', () => {{
    if (!sharedStore) return;
    const list = sharedStore.loadShopping().shopping.matchItems;
    const found = list.find(x => x.id === btn.dataset.shortlistMatch);
    if (found) {{ sharedStore.updateShoppingMatch(found.id, {{ shortlisted: !found.shortlisted }}); render(); }}
  }}));
  tabContent.querySelectorAll('[data-del-match]').forEach(btn => btn.addEventListener('click', () => {{
    if (!sharedStore) return;
    sharedStore.removeShoppingMatch(btn.dataset.delMatch); render();
  }}));

  const mCv = document.getElementById('matchCanvas');
  const paintMatchCv = (cbAfter) => {{
    if (!state.matchImgSrc || !mCv) return;
    const im = new Image();
    im.onload = () => {{
      const ctx = mCv.getContext('2d');
      ctx.clearRect(0, 0, mCv.width, mCv.height);
      ctx.drawImage(im, 0, 0, mCv.width, mCv.height);
      if (cbAfter) cbAfter(ctx);
      ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 2; ctx.strokeRect(state.matchCross.x - 4, state.matchCross.y - 4, 8, 8);
      ctx.strokeStyle = '#1E1E1E'; ctx.strokeRect(state.matchCross.x - 5, state.matchCross.y - 5, 10, 10);
    }};
    im.src = state.matchImgSrc;
  }};
  paintMatchCv();

  const sampleFromMatchCv = () => {{
    if (!state.matchImgSrc) return;
    paintMatchCv(ctx => {{
      const imgData = ctx.getImageData(0, 0, mCv.width, mCv.height).data;
      const patchPx = THRESHOLDS.sampler_match_patch_px || 7;
      const lin = GlowStudioV2.computePatchLinearMean(imgData, mCv.width, mCv.height, state.matchCross.x, state.matchCross.y, patchPx);
      state.matchQuality = GlowStudioV2.analyzeImagePatchQuality(imgData, mCv.width, mCv.height, state.matchCross.x, state.matchCross.y, patchPx);
      state.matchHex = GlowColor.rgbToHex(GlowColor.linearRgbToSrgb(lin));
      render();
    }});
  }};

  document.getElementById('matchPhotoInput').addEventListener('change', e => {{
    const f = e.target.files[0];
    if (!f) return;
    if (/\\.heic$|\\.heif$/i.test(f.name)) {{
      announce('HEIC photo detected. Please choose a JPEG or PNG image.');
      alert('HEIC format is not supported directly by all browsers. Please choose a JPEG or PNG photo.');
      return;
    }}
    const r = new FileReader();
    r.onload = ev => {{ state.matchImgSrc = ev.target.result; state.matchCross = {{ x: 120, y: 90 }}; sampleFromMatchCv(); }};
    r.readAsDataURL(f);
  }});
  mCv.addEventListener('click', e => {{
    const rect = mCv.getBoundingClientRect();
    state.matchCross.x = Math.max(4, Math.min(235, Math.round((e.clientX - rect.left) * (240 / rect.width))));
    state.matchCross.y = Math.max(4, Math.min(175, Math.round((e.clientY - rect.top) * (180 / rect.height))));
    sampleFromMatchCv();
  }});
  document.querySelectorAll('[data-mmove]').forEach(b => b.addEventListener('click', () => {{
    const [dx, dy] = b.dataset.mmove.split(',').map(Number);
    state.matchCross.x = Math.max(4, Math.min(235, state.matchCross.x + dx));
    state.matchCross.y = Math.max(4, Math.min(175, state.matchCross.y + dy));
    paintMatchCv();
  }}));
  document.getElementById('sampleGarmentBtn').addEventListener('click', sampleFromMatchCv);
}}

// ---------------------------------------------------------------------------
// Feature B: Consistency Check ("Trust Score" across 2–3 lighting setups)
// ---------------------------------------------------------------------------
function getActiveSavedSeasonRecord() {{
  const all = resultsStore ? resultsStore.loadAll() : [];
  if (all.length > 0) {{
    return all.find(r => r.id === state.activeSavedId) || all[0];
  }}
  if (sharedStore) {{
    const p = sharedStore.loadProfile().profile;
    if (p && p.colour && p.colour.primarySeason) {{
      const sObj = SEASONS.find(x => x.season_name === p.colour.primarySeason);
      if (sObj) {{
        return {{
          id: p.colour.resultId || 'profile-active',
          season: sObj.season_name,
          runnerUp: p.colour.alternativeSeason || sObj.runner_up,
          confidence: p.colour.confidence || 'Leaning',
          createdAt: p.updatedAt || new Date().toISOString()
        }};
      }}
    }}
  }}
  return null;
}}

function resetSingleConsistencySlot(idx) {{
  const labels = [
    '1. Window daylight',
    '2. Different room or time of day',
    '3. Outdoor shade (or any third light)'
  ];
  const prev = state.consistencySlots[idx];
  if (prev && prev.previewCv) {{ prev.previewCv.width = 0; prev.previewCv.height = 0; }}
  state.consistencySlots[idx] = {{
    label: labels[idx] || ('Slot ' + (idx + 1)),
    w: 0, h: 0, rgba: null, previewCv: null, target: 'cheek',
    cheekPt: null, refPt: null, castLevel: 'unmeasured',
    castFixApplied: false, gains: [1, 1, 1], skinLab: null, season: null, family: null
  }};
}}

function recomputeConsistencySlot(idx) {{
  const sl = state.consistencySlots[idx];
  if (!sl || !sl.rgba || !sl.w || !sl.h) return;
  sl.gains = [1, 1, 1];
  sl.castLevel = 'unmeasured';
  sl.castFixApplied = false;
  if (sl.refPt) {{
    const refLin = GlowStudioV2.computePatchLinearMean(sl.rgba, sl.w, sl.h, sl.refPt.x, sl.refPt.y, 9);
    const ev = GlowStudioV2.evaluateReferencePatch(refLin, THRESHOLDS);
    if (ev.valid && !ev.noFixNeeded) {{
      sl.gains = ev.gains;
      sl.castLevel = ev.castLevel;
      sl.castFixApplied = true;
    }} else if (ev.valid && ev.noFixNeeded) {{
      sl.castLevel = 'low';
    }} else {{
      sl.castLevel = 'invalid';
    }}
  }}
  if (sl.cheekPt) {{
    const rawLin = GlowStudioV2.computePatchLinearMean(sl.rgba, sl.w, sl.h, sl.cheekPt.x, sl.cheekPt.y, 9);
    const adjLin = [
      Math.max(0, Math.min(1, rawLin[0] * sl.gains[0])),
      Math.max(0, Math.min(1, rawLin[1] * sl.gains[1])),
      Math.max(0, Math.min(1, rawLin[2] * sl.gains[2]))
    ];
    const skinLab = GlowColor.xyzToLab(GlowColor.linearRgbToXyz(adjLin));
    const ranked = GlowStudioV2.rankSeasonsForColour(skinLab, SEASONS);
    sl.skinLab = skinLab;
    sl.season = ranked[0].season_name;
    sl.family = GlowViral.seasonFamily(sl.season);
  }} else {{
    sl.skinLab = null; sl.season = null; sl.family = null;
  }}
}}

function paintConsistencySlotCanvas(idx) {{
  const cv = document.getElementById('consCanvas_' + idx);
  const sl = state.consistencySlots[idx];
  if (!cv || !sl) return;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#EAE2D6';
  ctx.fillRect(0, 0, cv.width, cv.height);
  if (sl.previewCv && sl.w > 0 && sl.h > 0) {{
    ctx.drawImage(sl.previewCv, 0, 0, cv.width, cv.height);
    if (sl.cheekPt) {{
      const cx = (sl.cheekPt.x / sl.w) * cv.width;
      const cy = (sl.cheekPt.y / sl.h) * cv.height;
      ctx.strokeStyle = '#1E1E1E'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(cx, cy, 7, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.stroke();
    }}
    if (sl.refPt) {{
      const rx = (sl.refPt.x / sl.w) * cv.width;
      const ry = (sl.refPt.y / sl.h) * cv.height;
      ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 2.5;
      ctx.strokeRect(rx - 6, ry - 6, 12, 12);
    }}
  }} else {{
    ctx.fillStyle = '#4A423B';
    ctx.font = '600 13px "DM Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Upload photo ' + (idx + 1), cv.width / 2, cv.height / 2);
    ctx.textAlign = 'start';
  }}
}}

function renderConsistencyCheck() {{
  if (!window.GlowViral) return;
  const activeRec = getActiveSavedSeasonRecord();
  if (!activeRec) {{
    tabContent.innerHTML = `
      <div id="mainStage" style="max-width:680px;margin:0 auto;">
        <div class="shortlist-box" style="text-align:center;padding:20px;">
          <h2 style="font-family:'Playfair Display',Georgia,serif;margin:0 0 8px;font-size:20px;">Consistency Check (Trust Score)</h2>
          <p style="margin:0 0 12px;color:var(--espresso);">Save a season first (Tab 3 or Settle-It), then come back.</p>
          <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
            <button type="button" class="btn btn-gold" id="consGoTab3Btn">Go to Tab 3: All 16 Seasons &rarr;</button>
            ${{FEATURES.settle_it ? `<button type="button" class="btn btn-secondary" id="consGoSettleBtn">Go to Settle-It &rarr;</button>` : ''}}
          </div>
        </div>
      </div>`;
    document.getElementById('consGoTab3Btn').addEventListener('click', () => activateTab('seasons', true));
    if (document.getElementById('consGoSettleBtn')) {{
      document.getElementById('consGoSettleBtn').addEventListener('click', () => activateTab('settle', true));
    }}
    return;
  }}

  const savedCheck = sharedStore ? sharedStore.loadConsistency().consistency : null;
  const readySlots = state.consistencySlots.filter(s => s.season && s.skinLab);

  const slotsHtml = state.consistencySlots.map((sl, idx) => `
    <div style="background:var(--bg);border:1px solid var(--sand);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px;">
      <strong style="font-size:13px;">${{sl.label}}</strong>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <label class="btn btn-secondary btn-sm" for="consFile_${{idx}}" tabindex="0">Upload Photo ${{idx + 1}}</label>
        <input type="file" id="consFile_${{idx}}" data-cons-file="${{idx}}" accept="image/*" capture="user" hidden>
        <button type="button" class="btn btn-secondary btn-sm" id="consRetake_${{idx}}" data-cons-retake="${{idx}}" ${{sl.rgba ? '' : 'disabled'}}>Retake slot</button>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;" role="group" aria-label="Sampling target for slot ${{idx + 1}}">
        <button type="button" class="pill ${{sl.target === 'cheek' ? 'active' : ''}}" id="consModeCheek_${{idx}}" data-cons-mode="${{idx}}:cheek">1. Cheek Skin</button>
        <button type="button" class="pill ${{sl.target === 'ref' ? 'active' : ''}}" id="consModeRef_${{idx}}" data-cons-mode="${{idx}}:ref">2. White Paper (Optional)</button>
      </div>
      <canvas id="consCanvas_${{idx}}" width="180" height="180" tabindex="0" aria-label="Slot ${{idx + 1}} photo canvas. Click to sample ${{sl.target === 'cheek' ? 'cheek skin' : 'white reference'}}." style="border:1.5px solid var(--gold);border-radius:10px;cursor:crosshair;background:#EAE2D6;align-self:center;"></canvas>
      <div style="font-size:12px;color:var(--espresso);min-height:34px;" id="consSlotMeta_${{idx}}">
        ${{sl.season ? `<strong>${{sl.season}}</strong> (${{sl.family}}) · Cast: ${{sl.castLevel}}${{sl.castFixApplied ? ' (fixed)' : ''}}` : (sl.rgba ? 'Tap cheek skin on canvas above (and optional white paper).' : 'No photo in this slot yet.')}}
      </div>
    </div>`).join('');

  const resultHtml = savedCheck ? `
    <div class="shortlist-box" id="consistencyResultCard" style="background:var(--white);border:2px solid var(--gold);margin-top:12px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <div>
          <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.1em;color:var(--espresso);font-weight:700;">Lighting Consistency Result (${{savedCheck.n}} Setups)</div>
          <div style="font-family:'Playfair Display',Georgia,serif;font-size:28px;font-weight:700;" id="trustScoreHeadline">Trust Score: ${{savedCheck.trustScore}}/100 · ${{savedCheck.label}}</div>
        </div>
        <span style="font-size:12.5px;padding:6px 12px;border-radius:999px;background:var(--sand);font-weight:700;">Stable Direction: ${{savedCheck.stableSeason}}</span>
      </div>
      <p style="font-size:13px;color:var(--espresso);margin:8px 0;">
        Across ${{savedCheck.n}} lighting conditions, your season family matched <strong>${{Math.round(savedCheck.familyAgreement * 100)}}%</strong> of the time and exact sub-season matched <strong>${{Math.round(savedCheck.seasonAgreement * 100)}}%</strong> (max skin lighting spread: <strong>${{savedCheck.spreadDe2000}} ΔE2000</strong>).
      </p>
      <div style="overflow-x:auto;margin:8px 0;">
        <table style="width:100%;border-collapse:collapse;font-size:12.5px;">
          <thead><tr style="background:var(--sand);text-align:left;"><th style="padding:6px 8px;">Lighting Slot</th><th style="padding:6px 8px;">Season</th><th style="padding:6px 8px;">Family</th><th style="padding:6px 8px;">Cast Level</th></tr></thead>
          <tbody>
            ${{savedCheck.slots.map(r => `<tr style="border-bottom:1px solid var(--sand);"><td style="padding:6px 8px;">${{r.label.replace(/</g,'&lt;')}}</td><td style="padding:6px 8px;"><strong>${{r.season}}</strong></td><td style="padding:6px 8px;">${{r.family}}</td><td style="padding:6px 8px;">${{r.castLevel}}${{r.castFixApplied ? ' (fixed)' : ''}}</td></tr>`).join('')}}
          </tbody>
        </table>
      </div>
      ${{savedCheck.stableSeason !== activeRec.season ? `
        <div style="background:var(--bg);border:1px solid var(--gold);border-radius:8px;padding:10px;margin:8px 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;">
          <span style="font-size:13px;">Your check leaned toward <strong>${{savedCheck.stableSeason}}</strong> (current saved season: <strong>${{activeRec.season}}</strong>).</span>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn btn-gold btn-sm" id="useStableSeasonBtn">Use ${{savedCheck.stableSeason}} as my season</button>
            <button type="button" class="btn btn-secondary btn-sm" id="keepCurrentSeasonBtn">Keep my current season</button>
          </div>
        </div>` : ''}}
      ${{state.consistencyKeepNote ? `<div style="font-size:12.5px;font-weight:600;color:var(--espresso);margin:4px 0;">${{state.consistencyKeepNote}}</div>` : ''}}
      <p style="font-size:12px;color:var(--espresso);margin:8px 0 0;">Consistency means your photos agree with each other; it does not guarantee accuracy.</p>
    </div>` : '';

  tabContent.innerHTML = `
    <div id="mainStage" style="max-width:780px;margin:0 auto;">
      <details class="photo-tool" style="margin-top:0;margin-bottom:10px;">
        <summary>How Consistency Check (Trust Score) works &amp; privacy</summary>
        <div class="tool-inner">
          Upload 2 or 3 filter-free selfies taken in different natural or room lights. Tap your cheek skin (and optionally a white collar or paper edge to reduce bulb cast). Everything runs in device RAM and photos are never stored or uploaded.
        </div>
      </details>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:10px;">
        ${{slotsHtml}}
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-top:12px;">
        <span style="font-size:12.5px;color:var(--espresso);">Active season: <strong>${{activeRec.season}}</strong> · Completed slots: <strong>${{readySlots.length}}/3</strong> (min 2)</span>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn btn-gold" id="calcTrustScoreBtn" ${{readySlots.length >= 2 ? '' : 'disabled'}}>Calculate Trust Score</button>
          <button type="button" class="btn btn-secondary" id="clearConsistencyBtn">Clear check</button>
        </div>
      </div>
      ${{resultHtml}}
    </div>`;

  for (let i = 0; i < 3; i++) {{ paintConsistencySlotCanvas(i); }}

  tabContent.querySelectorAll('[data-cons-file]').forEach(inp => inp.addEventListener('change', async (e) => {{
    const idx = +inp.dataset.consFile;
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    const loadImg = () => new Promise((resolve, reject) => {{
      const u = URL.createObjectURL(f);
      const im = new Image();
      im.onload = () => {{ URL.revokeObjectURL(u); resolve(im); }};
      im.onerror = (err) => {{ URL.revokeObjectURL(u); reject(err); }};
      im.src = u;
    }});
    try {{
      const im = await loadImg();
      const nw = im.naturalWidth || im.width || 240;
      const nh = im.naturalHeight || im.height || 240;
      const scale = Math.min(1, 1280 / Math.max(nw, nh));
      const sw = Math.max(16, Math.round(nw * scale));
      const sh = Math.max(16, Math.round(nh * scale));
      const off = document.createElement('canvas');
      off.width = sw; off.height = sh;
      const octx = off.getContext('2d');
      octx.drawImage(im, 0, 0, sw, sh);
      const rgba = octx.getImageData(0, 0, sw, sh).data;
      const prevCv = document.createElement('canvas');
      prevCv.width = 180; prevCv.height = 180;
      prevCv.getContext('2d').drawImage(off, 0, 0, 180, 180);
      off.width = 0; off.height = 0;
      resetSingleConsistencySlot(idx);
      const sl = state.consistencySlots[idx];
      sl.w = sw; sl.h = sh; sl.rgba = rgba; sl.previewCv = prevCv;
      render();
      announce(`Loaded photo into consistency slot ${{idx + 1}}. Tap cheek skin to sample.`);
    }} catch (_) {{
      announce('Could not decode photo for consistency slot.');
    }}
  }}));

  tabContent.querySelectorAll('[data-cons-mode]').forEach(btn => btn.addEventListener('click', () => {{
    const [idxStr, mode] = btn.dataset.consMode.split(':');
    state.consistencySlots[+idxStr].target = mode;
    render();
  }}));

  tabContent.querySelectorAll('[data-cons-retake]').forEach(btn => btn.addEventListener('click', () => {{
    const idx = +btn.dataset.consRetake;
    resetSingleConsistencySlot(idx);
    render();
    announce(`Cleared slot ${{idx + 1}}.`);
  }}));

  for (let idx = 0; idx < 3; idx++) {{
    const cv = document.getElementById('consCanvas_' + idx);
    if (!cv) continue;
    const sampleAt = (normX, normY) => {{
      const sl = state.consistencySlots[idx];
      if (!sl || !sl.rgba) return;
      const px = Math.max(0, Math.min(sl.w - 1, Math.round(normX * sl.w)));
      const py = Math.max(0, Math.min(sl.h - 1, Math.round(normY * sl.h)));
      if (sl.target === 'ref') sl.refPt = {{ x: px, y: py }};
      else sl.cheekPt = {{ x: px, y: py }};
      recomputeConsistencySlot(idx);
      render();
      announce(sl.season ? `Slot ${{idx + 1}} sampled: ${{sl.season}}` : `Slot ${{idx + 1}} reference sampled.`);
    }};
    cv.addEventListener('click', (e) => {{
      const r = cv.getBoundingClientRect();
      if (!r.width || !r.height) return;
      sampleAt((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    }});
    cv.addEventListener('keydown', (e) => {{
      if (e.key === 'Enter' || e.key === ' ') {{
        e.preventDefault();
        sampleAt(0.5, 0.5);
      }}
    }});
  }}

  document.getElementById('calcTrustScoreBtn').addEventListener('click', () => {{
    const ready = state.consistencySlots.filter(s => s.season && s.skinLab).map(s => ({{
      label: s.label,
      season: s.season,
      family: s.family,
      lab: s.skinLab,
      castLevel: s.castLevel,
      castFixApplied: s.castFixApplied
    }}));
    if (ready.length < 2) return;
    const computed = GlowViral.computeTrustScore(ready, THRESHOLDS, activeRec.season);
    computed.createdAt = new Date().toISOString();
    state.consistencyKeepNote = '';
    if (sharedStore) sharedStore.saveConsistency(computed);
    render();
    announce(`Trust Score ${{computed.trustScore}} out of 100: ${{computed.label}}.`);
  }});

  document.getElementById('clearConsistencyBtn').addEventListener('click', () => {{
    for (let i = 0; i < 3; i++) resetSingleConsistencySlot(i);
    state.consistencyKeepNote = '';
    if (sharedStore) sharedStore.clearConsistency();
    render();
    announce('Consistency check cleared.');
  }});

  if (document.getElementById('useStableSeasonBtn') && savedCheck) {{
    document.getElementById('useStableSeasonBtn').addEventListener('click', () => {{
      const sObj = SEASONS.find(s => s.season_name === savedCheck.stableSeason) || SEASONS[0];
      const idx = SEASONS.indexOf(sObj);
      if (idx >= 0) {{ state.seasonIdx = idx; state.seasonChosenOnce = true; updatePersistentBar(); }}
      saveResultRecord({{
        season: sObj.season_name,
        runnerUp: sObj.runner_up,
        confidence: savedCheck.trustScore >= 80 ? 'Clear' : 'Leaning',
        method: 'manual',
        candidates: [sObj.season_name, sObj.runner_up],
        votes: {{ A: 1, B: 0, tie: 0 }},
        note: `Updated from Consistency Check (Trust Score ${{savedCheck.trustScore}})`
      }});
    }});
  }}
  if (document.getElementById('keepCurrentSeasonBtn')) {{
    document.getElementById('keepCurrentSeasonBtn').addEventListener('click', () => {{
      state.consistencyKeepNote = `Kept ${{activeRec.season}} as your active direction.`;
      render();
      announce(state.consistencyKeepNote);
    }});
  }}
}}

// ---------------------------------------------------------------------------
// F7: Saved Results & My Palette PDF / Image Export
// ---------------------------------------------------------------------------
function renderMyPalette() {{
  const all = resultsStore ? resultsStore.loadAll() : [];
  const persistent = resultsStore ? resultsStore.isPersistent() : false;
  const storageWarn = !persistent
    ? `<div class="status-pill" style="border-color:#9E1B32;margin-bottom:10px;">Browser localStorage is unavailable in this browsing session — running in non-saving session mode. Use <strong>Export JSON</strong> to save a file copy.</div>`
    : '';

  const activeRec = all.find(r => r.id === state.activeSavedId) || all[0] || null;
  const activeSeason = activeRec ? (SEASONS.find(s => s.season_name === activeRec.season) || SEASONS[state.seasonIdx]) : SEASONS[state.seasonIdx];

  const listHTML = all.length === 0
    ? `<div class="shortlist-box">No saved results yet. Save a season first (Tab 3 or Settle-It), then come back. <div style="margin-top:8px;"><button type="button" class="btn btn-gold btn-sm" id="myPaletteGoTab3Btn">Go to Tab 3: All 16 Seasons &rarr;</button></div></div>`
    : `<div class="no-print" style="margin-bottom:14px;">
        ${{all.map(r => `<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;padding:8px 10px;background:var(--bg);border:1px solid var(--sand);border-radius:8px;margin-bottom:6px;">
          <div><strong>${{r.season}}</strong> (Runner-up: ${{r.runnerUp}} · ${{r.confidence}}) <span style="font-size:12px;color:var(--espresso);">${{r.createdAt.slice(0,10)}}${{r.note ? ' · ' + r.note.replace(/</g,'&lt;') : ''}}</span></div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button type="button" class="btn btn-secondary btn-sm" data-open-res="${{r.id}}">Open</button>
            <button type="button" class="btn btn-secondary btn-sm" data-note-res="${{r.id}}">Rename Note</button>
            <button type="button" class="btn btn-secondary btn-sm" data-del-res="${{r.id}}">Delete</button>
          </div>
        </div>`).join('')}}
      </div>`;

  tabContent.innerHTML = `
    <div id="mainStage">
      <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <span style="font-size:12.5px;color:var(--espresso);"><strong>Saved on this device only.</strong> (${{all.length}}/${{THRESHOLDS.saved_results_max || 20}} slots)</span>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <button type="button" class="btn btn-secondary btn-sm" id="exportJsonBtn">Export JSON</button>
          <label class="btn btn-secondary btn-sm" for="importJsonInput" tabindex="0">Import JSON</label>
          <input type="file" id="importJsonInput" accept="application/json,.json" hidden>
          <button type="button" class="btn btn-secondary btn-sm" id="clearAllResBtn">Clear All</button>
        </div>
      </div>
      ${{storageWarn}}
      <div id="importErrorMsg" style="color:#9E1B32;font-size:12.5px;font-weight:600;margin-bottom:8px;display:none;"></div>
      ${{listHTML}}

      <article class="season-info" style="max-width:100%;margin-top:8px;" id="myPalettePrintSheet">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;">
          <div>
            <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.1em;color:var(--espresso);">My Personal Palette Sheet · ${{activeRec ? activeRec.createdAt.slice(0,10) : 'Preview'}}</div>
            <h2 style="margin:2px 0;">${{activeSeason.season_name}}${{crosswalkDistinct(activeSeason.season_name, activeSeason.crosswalk_12) ? ` <span style="font-size:15px;font-weight:400;">(${{crosswalkDistinct(activeSeason.season_name, activeSeason.crosswalk_12)}})</span>` : ''}}</h2>
            <p style="margin:2px 0;font-size:13px;color:var(--espresso);">Runner-up: <strong>${{activeRec ? activeRec.runnerUp : activeSeason.runner_up}}</strong> · Confidence: <strong>${{activeRec ? activeRec.confidence : 'Shortlist'}}</strong> · Metals: ${{activeSeason.best_metals.join(', ')}}</p>
          </div>
          <div class="no-print" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
            <label style="font-size:12px;display:flex;align-items:center;gap:5px;min-height:44px;">
              <input type="checkbox" id="thumbExportToggle" ${{state.includeThumbOnce ? 'checked' : ''}}> Embed 128px selfie in export only
            </label>
            <button type="button" class="btn btn-gold btn-sm" id="savePalettePdfBtn">Save as PDF</button>
            <button type="button" class="btn btn-sm" id="savePaletteImgBtn">Save as Image (PNG)</button>
            ${{{passport_palette_btn_js}}}
            ${{{reveal_palette_btn_js}}}
            <a class="btn btn-secondary btn-sm" href="../blueprint/?season=${{encodeURIComponent(activeSeason.season_name)}}">Open Colour &amp; Beauty Blueprint &rarr;</a>
            <a class="btn btn-secondary btn-sm" href="../app/#reportSection">Personal Report &rarr;</a>
          </div>
        </div>
        <h3 style="font-size:14px;margin:10px 0 4px;">Core Colours (12)</h3>
        ${{swatchGridHTML(activeSeason.core_colors)}}
        ${{activeSeason.extended_core_colors ? `<h3 style="font-size:14px;margin:8px 0 4px;">Extended Core (8) &amp; Accents (8)</h3>${{swatchGridHTML(activeSeason.extended_core_colors.concat(activeSeason.accent_colors))}}` : ''}}
        <h3 style="font-size:14px;margin:8px 0 4px;">Power Neutrals (${{activeSeason.power_neutrals.length}}) &amp; Style With Caution (4)</h3>
        ${{swatchGridHTML(activeSeason.power_neutrals.concat(activeSeason.caution_colors))}}
        <p style="font-size:12px;color:var(--espresso);margin:8px 0 0;">Self-guided styling shortlist — confirm in natural daylight; your personal preference counts too. Any skin depth can suit any season. Saved on this device only.</p>
      </article>
    </div>`;

  tabContent.querySelectorAll('[data-open-res]').forEach(b => b.addEventListener('click', () => {{
    state.activeSavedId = b.dataset.openRes; render();
  }}));
  tabContent.querySelectorAll('[data-note-res]').forEach(b => b.addEventListener('click', () => {{
    const list = resultsStore.loadAll();
    const rec = list.find(x => x.id === b.dataset.noteRes);
    if (!rec) return;
    const nextNote = prompt('Update shortlist note (metadata only):', rec.note || '');
    if (nextNote !== null) {{
      rec.note = nextNote.slice(0, 200);
      resultsStore.saveAll(list);
      render();
    }}
  }}));
  tabContent.querySelectorAll('[data-del-res]').forEach(b => b.addEventListener('click', () => {{
    const list = resultsStore.loadAll().filter(x => x.id !== b.dataset.delRes);
    resultsStore.saveAll(list);
    render();
  }}));
  document.getElementById('exportJsonBtn').addEventListener('click', () => {{
    const data = JSON.stringify(resultsStore.loadAll(), null, 2);
    const blob = new Blob([data], {{ type: 'application/json' }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'glowup_v2_saved_palettes.json'; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }});
  document.getElementById('importJsonInput').addEventListener('change', e => {{
    const f = e.target.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = ev => {{
      const errEl = document.getElementById('importErrorMsg');
      try {{
        const validated = GlowStudioV2.validateAndMigrateResults(String(ev.target.result), SEASON_NAMES, THRESHOLDS.saved_results_max || 20);
        resultsStore.saveAll(validated);
        errEl.style.display = 'none';
        render();
        announce(`Imported ${{validated.length}} saved palette result(s).`);
      }} catch (err) {{
        errEl.textContent = String(err.message || err);
        errEl.style.display = 'block';
        announce('Import rejected: invalid or image-containing file.');
      }}
    }};
    reader.readAsText(f);
  }});
  document.getElementById('clearAllResBtn').addEventListener('click', () => {{
    resultsStore.clearAll(); render(); announce('Cleared all saved results.');
  }});
  document.getElementById('thumbExportToggle').addEventListener('change', e => {{
    state.includeThumbOnce = e.target.checked;
  }});
  document.getElementById('savePalettePdfBtn').addEventListener('click', () => {{ window.print(); }});
  document.getElementById('savePaletteImgBtn').addEventListener('click', () => {{
    exportFullPalettePng(activeSeason, activeRec);
  }});
  if (document.getElementById('myPaletteGoTab3Btn')) {{
    document.getElementById('myPaletteGoTab3Btn').addEventListener('click', () => activateTab('seasons', true));
  }}
  {passport_palette_bind_js}
  {reveal_palette_bind_js}
}}

function exportFullPalettePng(s, rec) {{
  const cv = document.createElement('canvas');
  cv.width = 1080; cv.height = 1520;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#FAF7F2'; ctx.fillRect(0, 0, 1080, 1520);
  ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 4; ctx.strokeRect(32, 32, 1016, 1456);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 48px "Playfair Display", Georgia, serif';
  ctx.fillText(`${{s.season_name}} · Personal Palette`, 68, 108);
  const cwExp = crosswalkDistinct(s.season_name, s.crosswalk_12);
  ctx.fillStyle = '#4A423B'; ctx.font = '400 22px "DM Sans", sans-serif';
  ctx.fillText(`Runner-up: ${{rec ? rec.runnerUp : s.runner_up}}${{cwExp ? ' · ' + cwExp : ''}} · Saved on device only`, 68, 146);

  const all40 = [].concat(s.core_colors || [], s.extended_core_colors || [], s.accent_colors || [], s.power_neutrals || [], s.caution_colors || []);
  all40.forEach((c, idx) => {{
    const col = idx % 4, row = Math.floor(idx / 4);
    const x = 68 + col * 240, y = 185 + row * 122;
    ctx.fillStyle = c.hex; ctx.fillRect(x, y, 224, 72);
    ctx.strokeStyle = 'rgba(0,0,0,0.2)'; ctx.lineWidth = 1; ctx.strokeRect(x, y, 224, 72);
    ctx.fillStyle = '#1E1E1E'; ctx.font = '600 17px "DM Sans", sans-serif';
    ctx.fillText(c.name, x, y + 92, 224);
    ctx.fillStyle = '#4A423B'; ctx.font = '400 15px "DM Sans", sans-serif';
    ctx.fillText(c.hex.toUpperCase(), x, y + 111);
  }});

  const finishDownload = () => {{
    const a = document.createElement('a');
    a.download = `${{s.season_id}}_my_palette_v2.png`;
    a.href = cv.toDataURL('image/png');
    a.click();
  }};

  if (state.includeThumbOnce && state.imgSrc && state.imgSrc !== DEMO_SVG) {{
    const im = new Image();
    im.onload = () => {{
      ctx.drawImage(im, 884, 52, 128, 128);
      ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 2; ctx.strokeRect(884, 52, 128, 128);
      finishDownload();
    }};
    im.src = state.imgSrc;
  }} else {{
    finishDownload();
  }}
}}

// ---------------------------------------------------------------------------
// F8: Multi-Photo Closet Audit (Worker Thread + Seeded Lab k-means + Gaps)
// ---------------------------------------------------------------------------
function renderClosetAudit() {{
  const s = SEASONS[state.seasonIdx];
  const sOpts = SEASONS.map((x, idx) => `<option value="${{idx}}" ${{idx===state.seasonIdx?'selected':''}}>${{x.season_name}}</option>`).join('');
  const classified = state.closetItems.map((it, idx) => ({{
    ...it,
    idx,
    match: GlowColor.classifyColourMatch(GlowColor.hexToLab(it.hex), s, THRESHOLDS)
  }}));
  const inList = classified.filter(x => x.match.classification === 'In your palette');
  const closeList = classified.filter(x => x.match.classification === 'Close');
  const outList = classified.filter(x => x.match.classification === 'Style with caution' || x.match.classification === 'Outside');
  const pct = classified.length > 0 ? Math.round(((inList.length + closeList.length * 0.5) / classified.length) * 100) : 0;
  const gaps = GlowStudioV2.computeClosetGaps(state.closetItems, s, THRESHOLDS.match_close_de2000 || 12.0);

  const renderGroup = (title, items) => `<div class="shortlist-box">
    <strong>${{title}} (${{items.length}})</strong>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px;margin-top:8px;">
      ${{items.map(it => `<div style="display:flex;align-items:center;gap:8px;background:var(--bg);padding:6px 8px;border-radius:8px;border:1px solid var(--sand);">
        <input type="color" value="${{it.hex}}" data-override-idx="${{it.idx}}" aria-label="Override colour for ${{it.label}}" style="width:44px;height:44px;border:1px solid #1E1E1E;border-radius:6px;cursor:pointer;">
        <div style="font-size:12px;"><strong>${{it.label}}</strong><br>${{it.hex}} &rarr; ${{it.match.nearest.name}} (${{it.match.distance}})</div>
      </div>`).join('') || '<span style="font-size:12.5px;color:var(--espresso);">None in this bucket yet.</span>'}}
    </div>
  </div>`;

  tabContent.innerHTML = `
    <div id="mainStage" style="max-width:760px;margin:0 auto;">
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:12px;">
        <label style="font-weight:600;">Auditing closet for: <select id="closetSeasonSel" class="export-select">${{sOpts}}</select></label>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">
          <label class="btn btn-gold btn-sm" for="closetFilesInput" tabindex="0">Select 10–30 Clothing Photos</label>
          <input type="file" id="closetFilesInput" accept="image/*" multiple hidden>
          <button type="button" class="btn btn-secondary btn-sm" id="cancelClosetBtn" ${{state.closetRunning ? '' : 'disabled'}}>Cancel</button>
          <button type="button" class="btn btn-sm" id="exportClosetCardBtn" ${{classified.length === 0 ? 'disabled' : ''}}>Export Closet Score Card (PNG)</button>
          <button type="button" class="btn btn-secondary btn-sm" id="sendClosetToInventoryBtn" ${{classified.length === 0 ? 'disabled' : ''}}>Send to Closet &amp; CPW Tracker &rarr;</button>
        </div>
      </div>
      <div id="closetProgressWrap" style="display:${{state.closetRunning ? 'block' : 'none'}};margin-bottom:10px;">
        <progress id="closetProgressBar" value="0" max="100" style="width:100%;height:20px;"></progress>
        <div id="closetProgressText" style="font-size:12.5px;color:var(--espresso);">Processing garments on device...</div>
      </div>
      ${{state.closetPendingFiles && state.closetPendingFiles.length > 0 ? `
        <div class="shortlist-box" id="closetMinConfirmBanner" role="alert" style="border-color:#9E1B32;background:#FFF8F6;">
          <strong>Add at least 10 photos for a useful audit</strong> (you selected ${{state.closetPendingFiles.length}} photo${{state.closetPendingFiles.length === 1 ? '' : 's'}}).
          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;">
            <button type="button" class="btn btn-gold btn-sm" id="confirmShortClosetBtn">Confirm &amp; Run With ${{state.closetPendingFiles.length}} Photo${{state.closetPendingFiles.length === 1 ? '' : 's'}}</button>
            <button type="button" class="btn btn-secondary btn-sm" id="dismissShortClosetBtn">Add More Photos</button>
          </div>
        </div>` : ''}}
      <div id="closetErrorBox" style="color:#9E1B32;font-size:12.5px;font-weight:600;margin-bottom:8px;display:none;"></div>
      <p style="font-size:12.5px;color:var(--espresso);margin:0 0 10px;">Photos are downscaled to 256px in memory, centre-cropped 40%, clustered via seeded Lab k-means, and immediately released—zero photos are stored or uploaded. Tap any swatch to override its colour.</p>

      ${{classified.length === 0 ? '<div class="shortlist-box">Empty rail: select up to 30 clothing photos (or click a swatch override after scanning) to see your Closet Harmony Score and Wardrobe Gaps.</div>' : `
        <div class="shortlist-box" style="background:var(--sand);">
          <strong style="font-size:16px;">Closet Harmony Score: ${{pct}}%</strong> (${{inList.length}} In Palette · ${{closeList.length}} Close · ${{outList.length}} Style with Caution / Outside across ${{classified.length}} items)
        </div>
        ${{renderGroup('✓ In Your Palette', inList)}}
        ${{renderGroup('≈ Close (Easy Away From Face or Layered)', closeList)}}
        ${{renderGroup('⚠ Style With Caution / Outside (Add Neckline Buffer)', outList)}}
        <div class="shortlist-box">
          <strong>Shopping Gaps — Core Shades With No Item Within CIEDE2000 12 (${{gaps.length}}):</strong>
          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;">
            ${{gaps.map(g => `<span style="display:inline-flex;align-items:center;gap:6px;padding:6px 10px;background:var(--bg);border:1px solid var(--gold);border-radius:999px;font-size:12.5px;"><span style="width:14px;height:14px;border-radius:50%;background:${{g.hex}};border:1px solid #1E1E1E;"></span>${{g.name}} (${{g.hex}})</span>`).join('') || '<span>All 12 core shades covered!</span>'}}
          </div>
        </div>
      `}}
    </div>`;

  document.getElementById('closetSeasonSel').addEventListener('change', e => {{
    state.seasonIdx = +e.target.value; exportSelect.value = state.seasonIdx; render();
  }});
  tabContent.querySelectorAll('[data-override-idx]').forEach(inp => inp.addEventListener('change', e => {{
    state.closetItems[+inp.dataset.overrideIdx].hex = e.target.value.toUpperCase();
    render();
  }}));
  document.getElementById('cancelClosetBtn').addEventListener('click', () => {{ state.closetCancel = true; }});
  if (document.getElementById('confirmShortClosetBtn')) {{
    document.getElementById('confirmShortClosetBtn').addEventListener('click', () => {{
      const pending = state.closetPendingFiles || [];
      state.closetPendingFiles = null;
      if (pending.length > 0) runClosetBatch(pending);
    }});
  }}
  if (document.getElementById('dismissShortClosetBtn')) {{
    document.getElementById('dismissShortClosetBtn').addEventListener('click', () => {{
      state.closetPendingFiles = null;
      render();
    }});
  }}
  document.getElementById('closetFilesInput').addEventListener('change', e => {{
    const files = Array.from(e.target.files || []);
    if (files.length === 0) return;
    if (files.length < 10) {{
      state.closetPendingFiles = files;
      render();
      announce('Add at least 10 photos for a useful audit. Confirm to continue with fewer photos.');
      return;
    }}
    state.closetPendingFiles = null;
    runClosetBatch(files);
  }});
  if (document.getElementById('exportClosetCardBtn')) {{
    document.getElementById('exportClosetCardBtn').addEventListener('click', () => {{
      const cv = document.createElement('canvas');
      cv.width = 1080; cv.height = 1080;
      const ctx = cv.getContext('2d');
      ctx.fillStyle = '#FAF7F2'; ctx.fillRect(0, 0, 1080, 1080);
      ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 4; ctx.strokeRect(36, 36, 1008, 1008);
      ctx.fillStyle = '#1E1E1E'; ctx.font = '600 50px "Playfair Display", Georgia, serif';
      ctx.fillText(`${{s.season_name}} · Closet Audit Score: ${{pct}}%`, 76, 128);
      ctx.fillStyle = '#4A423B'; ctx.font = '400 24px "DM Sans", sans-serif';
      ctx.fillText(`Audited ${{classified.length}} items · In palette: ${{inList.length}} · Close: ${{closeList.length}} · Outside/Caution: ${{outList.length}}`, 76, 174);
      ctx.fillText('AUDITED GARMENT SWATCHES (NO PHOTOS STORED)', 76, 234);
      classified.slice(0, 30).forEach((it, i) => {{
        const c = i % 6, r = Math.floor(i / 6);
        const x = 76 + c * 154, y = 260 + r * 102;
        ctx.fillStyle = it.hex; ctx.fillRect(x, y, 138, 62);
        ctx.strokeStyle = '#1E1E1E'; ctx.strokeRect(x, y, 138, 62);
        ctx.fillStyle = '#1E1E1E'; ctx.font = '600 16px "DM Sans", sans-serif';
        ctx.fillText(it.hex, x, y + 84);
      }});
      ctx.fillStyle = '#1E1E1E'; ctx.font = '600 22px "DM Sans", sans-serif';
      ctx.fillText('WARDROBE GAP COLOURS: ' + (gaps.map(g => g.name).slice(0, 6).join(', ') || 'None'), 76, 980, 928);
      const a = document.createElement('a');
      a.download = `${{s.season_id}}_closet_score_card.png`;
      a.href = cv.toDataURL('image/png');
      a.click();
    }});
  }}
  if (document.getElementById('sendClosetToInventoryBtn')) {{
    document.getElementById('sendClosetToInventoryBtn').addEventListener('click', () => {{
      if (!sharedStore || classified.length === 0) return;
      classified.forEach(it => {{
        sharedStore.addItem({{
          name: it.label,
          category: 'top',
          colourHex: it.hex,
          colourName: it.match.nearest.name,
          owned: true,
          decision: it.match.classification === 'In your palette' || it.match.classification === 'Close' ? 'keep' : 'restyle',
          notes: `Scanned in Closet Audit (${{it.match.classification}})`
        }});
      }});
      announce(`Added ${{classified.length}} scanned garments to your persistent Closet & Cost-Per-Wear inventory.`);
      window.location.href = '../planner/?tab=closet';
    }});
  }}
}}

async function runClosetBatch(files) {{
  const maxItems = THRESHOLDS.closet_max_items || 30;
  const batch = files.slice(0, maxItems);
  state.closetRunning = true;
  state.closetCancel = false;
  render();
  const errBox = document.getElementById('closetErrorBox');
  const prog = document.getElementById('closetProgressBar');
  const ptxt = document.getElementById('closetProgressText');
  const unsupported = [];
  const results = [];

  let worker = null;
  try {{ worker = new Worker('../js/closet_worker.js'); }} catch (_) {{ worker = null; }}

  const ds = THRESHOLDS.closet_downscale_px || 256;
  const cf = THRESHOLDS.closet_center_fraction || 0.4;
  const cropW = Math.max(16, Math.round(ds * cf));
  const cropOff = Math.floor((ds - cropW) / 2);

  for (let i = 0; i < batch.length; i++) {{
    if (state.closetCancel) break;
    const f = batch[i];
    if (prog) prog.value = Math.round(((i + 1) / batch.length) * 100);
    if (ptxt) ptxt.textContent = `Scanning garment ${{i + 1}} of ${{batch.length}}...`;

    if (/\\.heic$|\\.heif$/i.test(f.name)) {{
      unsupported.push(f.name + ' (HEIC)');
      continue;
    }}
    const objUrl = URL.createObjectURL(f);
    try {{
      const rgba = await new Promise((resolve, reject) => {{
        const im = new Image();
        im.onload = () => {{
          const cv = document.createElement('canvas');
          cv.width = ds; cv.height = ds;
          const ctx = cv.getContext('2d');
          ctx.drawImage(im, 0, 0, ds, ds);
          const data = ctx.getImageData(cropOff, cropOff, cropW, cropW).data;
          URL.revokeObjectURL(objUrl);
          resolve(data);
        }};
        im.onerror = () => {{ URL.revokeObjectURL(objUrl); reject(new Error('Unsupported image')); }};
        im.src = objUrl;
      }});

      let hexOut = '#808080';
      if (worker) {{
        hexOut = await new Promise((resolve) => {{
          worker.onmessage = (ev) => resolve(ev.data && ev.data.ok ? ev.data.hex : '#808080');
          worker.postMessage({{
            type: 'CLUSTER_GARMENT',
            id: i,
            rgba,
            k: THRESHOLDS.kmeans_k || 3,
            seed: THRESHOLDS.kmeans_seed || 20270512,
            nearWhiteL: THRESHOLDS.closet_near_white_l || 95.0
          }});
        }});
      }} else {{
        const pxLabs = [];
        for (let p = 0; p < rgba.length; p += 4) {{
          if (rgba[p + 3] >= 32) pxLabs.push(GlowColor.rgbToLab([rgba[p], rgba[p + 1], rgba[p + 2]]));
        }}
        hexOut = GlowColor.labToHex(GlowColor.extractDominantGarmentLab(pxLabs, THRESHOLDS.kmeans_k || 3, THRESHOLDS.kmeans_seed || 20270512, THRESHOLDS.closet_near_white_l || 95.0));
      }}
      results.push({{ label: f.name.replace(/\\.[^.]+$/, '').slice(0, 22) || `Item ${{i + 1}}`, hex: hexOut }});
    }} catch (_) {{
      unsupported.push(f.name);
    }}
  }}
  if (worker) worker.terminate();
  state.closetItems = results;
  state.closetRunning = false;
  render();
  if (unsupported.length > 0) {{
    const eb = document.getElementById('closetErrorBox');
    if (eb) {{
      eb.textContent = `Skipped unsupported/HEIC file(s): ${{unsupported.join(', ')}} — please export as JPEG or PNG.`;
      eb.style.display = 'block';
    }}
  }}
  announce(`Closet audit complete for ${{results.length}} garments.`);
}}

function selectWinner(name) {{
  const idx = SEASONS.findIndex(s => s.season_name === name);
  if (idx >= 0) {{
    state.seasonIdx = idx;
    state.seasonChosenOnce = true;
    exportSelect.value = idx;
    exportLabel.textContent = name;
    updatePersistentBar();
    activateTab('seasons', true);
  }}
}}

function openModal(dataUrl, triggerEl) {{
  lastFocusedBeforeModal = triggerEl || document.activeElement;
  document.getElementById('saveModalImg').src = dataUrl;
  const modal = document.getElementById('saveModal');
  modal.classList.add('open');
  document.getElementById('closeSaveModalBtn').focus();
}}

function closeModal() {{
  const modal = document.getElementById('saveModal');
  modal.classList.remove('open');
  if (lastFocusedBeforeModal && typeof lastFocusedBeforeModal.focus === 'function') lastFocusedBeforeModal.focus();
}}

// ---------------------------------------------------------------------------
// Feature C (Colour Passport) & Feature A (9:16 Drape Reveal Video + Fallback)
// ---------------------------------------------------------------------------
{passport_runtime_js}
{reveal_runtime_js}

document.getElementById('downloadCardBtn').addEventListener('click', (ev) => {{
  const s = SEASONS[state.seasonIdx];
  const canvas = document.getElementById('exportCanvas');
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#FAF7F2'; ctx.fillRect(0, 0, 1080, 1350);
  ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 4; ctx.strokeRect(42, 42, 996, 1266);
  ctx.fillStyle = '#4A423B'; ctx.font = '600 22px "DM Sans", sans-serif';
  ctx.fillText({json.dumps(cfg["brand_name"].upper() + " · " + cfg["edition_label"].upper())}, 86, 118);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 66px "Playfair Display", Georgia, serif';
  ctx.fillText(s.season_name, 86, 198);
  ctx.fillStyle = '#4A423B'; ctx.font = 'italic 28px "Playfair Display", Georgia, serif';
  ctx.fillText(s.tagline + ' · ' + s.undertone + ' · ' + s.chroma, 86, 242);
  const cwCard = crosswalkDistinct(s.season_name, s.crosswalk_12);
  if (cwCard) {{
    ctx.font = '600 20px "DM Sans", sans-serif';
    ctx.fillText('12-Season Match: ' + cwCard, 86, 276);
  }}

  const startX = 86, startY = 305, cellW = 212, cellH = 195, gapX = 20, gapY = 20;
  s.core_colors.slice(0, 12).forEach((c, idx) => {{
    const col = idx % 4, row = Math.floor(idx / 4);
    const x = startX + col * (cellW + gapX), y = startY + row * (cellH + gapY);
    ctx.fillStyle = c.hex; ctx.fillRect(x, y, cellW, 132);
    ctx.strokeStyle = 'rgba(30,30,30,0.14)'; ctx.lineWidth = 1; ctx.strokeRect(x, y, cellW, 132);
    ctx.fillStyle = '#1E1E1E'; ctx.font = '600 19px "DM Sans", sans-serif';
    ctx.fillText(c.name, x, y + 158, cellW);
    ctx.fillStyle = '#4A423B'; ctx.font = '400 17px "DM Sans", sans-serif';
    ctx.fillText(c.hex, x, y + 182);
  }});

  ctx.fillStyle = '#EAE2D6'; ctx.fillRect(86, 975, 908, 220);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 24px "DM Sans", sans-serif';
  ctx.fillText('BEST METALS', 118, 1026);
  ctx.font = '400 23px "DM Sans", sans-serif'; ctx.fillStyle = '#4A423B';
  ctx.fillText(s.best_metals.join('  ·  '), 118, 1062);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 24px "DM Sans", sans-serif';
  ctx.fillText('LIP & CHEEK GUIDE', 118, 1112);
  ctx.font = '400 21px "DM Sans", sans-serif'; ctx.fillStyle = '#4A423B';
  ctx.fillText(`Everyday Lip: ${{s.makeup_guide.lip.everyday}} · Bold Lip: ${{s.makeup_guide.lip.bold}}`, 118, 1146, 844);
  ctx.fillText(`Blush: ${{s.makeup_guide.blush}} · Eyeshadow: ${{s.makeup_guide.eyeshadow}}`, 118, 1176, 844);
  ctx.fillStyle = '#4A423B'; ctx.font = '500 19px "DM Sans", sans-serif';
  ctx.fillText('Shortlist card — confirm in natural daylight. Any skin depth can suit any season.', 86, 1265, 908);

  const dataUrl = canvas.toDataURL('image/png');
  const link = document.createElement('a');
  link.download = `${{s.season_id}}_shortlist_season_card.png`;
  link.href = dataUrl;
  link.click();
  if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {{
    openModal(dataUrl, ev.currentTarget);
  }}
}});

document.getElementById('closeSaveModalBtn').addEventListener('click', closeModal);
document.getElementById('saveModal').addEventListener('click', e => {{ if (e.target.id === 'saveModal') closeModal(); }});
document.addEventListener('keydown', e => {{
  const modal = document.getElementById('saveModal');
  if (!modal.classList.contains('open')) return;
  if (e.key === 'Escape') {{ e.preventDefault(); closeModal(); }}
  else if (e.key === 'Tab') {{ e.preventDefault(); document.getElementById('closeSaveModalBtn').focus(); }}
}});

drawPhotoToolsCanvases();
activateTab(state.tab, false);

// Guided 4-Dimension Assessment Handlers (Module 1)
if (document.getElementById('runGuidedAssessBtn')) {{
  document.getElementById('runGuidedAssessBtn').addEventListener('click', () => {{
    const u = document.getElementById('assessUndertone').value;
    const d = document.getElementById('assessDepth').value;
    const c = document.getElementById('assessChroma').value;
    const k = document.getElementById('assessContrast').value;
    const ev = GlowStudioV2.assessFourDimensions({{ undertone: u, depth: d, chroma: c, contrast: k }});
    const out = document.getElementById('guidedAssessOut');
    out.style.display = 'block';
    const candA = ev.candidates[0];
    const candB = ev.candidates[1];
    out.innerHTML = `
      <div style="font-size:14.5px;"><strong>Assessment Outcome (${{ev.confidence}}):</strong> ${{ev.primarySeason ? `Primary direction <strong>${{ev.primarySeason}}</strong> · Alternative / close sister <strong>${{ev.alternativeSeason}}</strong>` : `Insufficient cues for a single season — starting candidates: <strong>${{candA}}</strong> &amp; <strong>${{candB}}</strong>`}}</div>
      <p style="margin:6px 0;font-size:13px;color:var(--espresso);">${{ev.explanation}}</p>
      <p style="margin:0 0 8px;font-size:12.5px;color:var(--ink);"><strong>Recommended next step:</strong> ${{ev.nextStep}}</p>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button type="button" class="btn btn-gold btn-sm" id="loadAssessSettleBtn">Compare ${{candA}} vs. ${{candB}} in Settle-It &rarr;</button>
        ${{ev.primarySeason ? `<button type="button" class="btn btn-sm" id="saveAssessProfileBtn">Save ${{ev.primarySeason}} to My Profile</button><a class="btn btn-secondary btn-sm" href="../blueprint/?season=${{encodeURIComponent(ev.primarySeason)}}">Open Blueprint &rarr;</a>` : ''}}
      </div>`;
    document.getElementById('loadAssessSettleBtn').addEventListener('click', () => {{
      state.settleA = candA; state.settleB = candB; state.settleVotes = ['tie', 'tie', 'tie'];
      activateTab('settle', true);
    }});
    if (document.getElementById('saveAssessProfileBtn')) {{
      document.getElementById('saveAssessProfileBtn').addEventListener('click', () => {{
        const idx = SEASONS.findIndex(s => s.season_name === ev.primarySeason);
        if (idx >= 0) {{ state.seasonIdx = idx; state.seasonChosenOnce = true; updatePersistentBar(); }}
        saveResultRecord({{
          season: ev.primarySeason,
          runnerUp: ev.alternativeSeason || candB,
          confidence: ev.confidence,
          method: 'manual',
          candidates: [candA, candB],
          votes: {{ A: 1, B: 0, tie: 0 }},
          note: `4-Dimension Assessment (${{u}}/${{d}}/${{c}}/${{k}})`
        }});
        if (sharedStore) {{
          sharedStore.updateProfile({{
            colour: {{
              undertone: ['warm','cool','neutral','olive','unsure'].includes(u) ? u : 'unsure',
              depth: ['light','medium','deep','unsure'].includes(d) ? d : 'unsure',
              chroma: ['soft','medium','clear','unsure'].includes(c) ? c : 'unsure',
              contrast: ['low','medium','high','unsure'].includes(k) ? k : 'unsure'
            }}
          }});
        }}
      }});
    }}
    announce(`Assessment complete: ${{ev.confidence}}`);
  }});
  document.getElementById('resetGuidedAssessBtn').addEventListener('click', () => {{
    ['assessUndertone', 'assessDepth', 'assessChroma', 'assessContrast'].forEach(id => {{ document.getElementById(id).value = 'unsure'; }});
    const out = document.getElementById('guidedAssessOut');
    out.style.display = 'none'; out.innerHTML = '';
    announce('Guided assessment reset.');
  }});
}}
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
  navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
    (web_dir / "draping-studio" / "index.html").write_text(drape_html, encoding="utf-8")

    # 4. Gift Studio (dist/deploy_web/gift-studio/index.html) — C4 clean (zero "private" anywhere)
    wa_messages = [
        {"title": "Sister", "body": "[Name], a thoughtful style gift for you! The giver buys a separate gift copy for each recipient, and this voucher makes the greeting—open your gift kit: [GIFT KIT LINK]"},
        {"title": "Best Friend", "body": "[Name], next time we are choosing outfits, we will have seasonal palettes and capsule formulas ready! Your greeting card is attached—open your gift kit: [GIFT KIT LINK]"},
        {"title": "Mom or Aunt", "body": "[Name], I chose this digital styling kit for you—it has pocket colour cards, jewellery metal guides, and lookbooks. Open your gift kit: [GIFT KIT LINK]"},
        {"title": "Holiday or Colleague", "body": "Happy holidays, [Name]! Here is your own gift copy of the Personal Color & Capsule Styling Kit with pocket swatches and outfit ideas. Open your gift kit: [GIFT KIT LINK]"},
    ]
    gift_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Gift Voucher Studio · {brand} ({edition})</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:14px; line-height:1.45; padding-bottom:48px; }}
.topbar {{ background:var(--white); border-bottom:1px solid var(--sand); padding:12px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-size:17px; font-weight:600; color:var(--ink); text-decoration:none; display:inline-flex; align-items:center; min-height:44px; min-width:44px; padding:6px 8px; }}
.wrap {{ max-width:1020px; margin:0 auto; padding:16px; }}
.hero {{ text-align:center; margin-bottom:18px; }}
.hero .kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.14em; color:var(--espresso); font-weight:600; }}
.hero h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(24px,4.5vw,34px); font-weight:600; margin:4px 0 6px; }}
.gift-flow-note {{ background:var(--white); border:1px solid var(--gold); border-radius:12px; padding:12px 16px; margin-bottom:16px; font-size:13px; color:var(--espresso); }}
.layout {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; align-items:start; }}
.panel {{ background:var(--white); border:1px solid var(--sand); border-radius:14px; padding:18px; }}
.field {{ margin-bottom:13px; }}
.field label {{ display:block; font-size:13px; font-weight:600; color:var(--espresso); margin-bottom:5px; }}
.field input, .field textarea {{ width:100%; padding:11px 12px; min-height:44px; border:1px solid var(--ink); border-radius:8px; font-family:inherit; font-size:14px; background:var(--bg); color:var(--ink); }}
.pill-row {{ display:flex; flex-wrap:wrap; gap:8px; }}
.pill {{ border:1px solid var(--gold); background:var(--bg); color:var(--ink); font-family:inherit; font-size:13px; font-weight:600; padding:10px 14px; min-height:44px; border-radius:999px; cursor:pointer; }}
.pill.active {{ background:var(--ink); color:var(--bg); border-color:var(--ink); }}
.actions {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; }}
.btn {{ flex:1; min-width:180px; min-height:46px; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:14px; font-weight:600; padding:11px 14px; border-radius:999px; cursor:pointer; text-align:center; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.preview-wrap {{ display:flex; justify-content:center; }}
.voucher-sheet {{ width:100%; max-width:420px; min-height:530px; height:auto; position:relative; padding:18px; }}
.voucher-sheet.size-5x7 {{ min-height:570px; }}
.voucher-card {{ width:100%; min-height:494px; height:auto; border:1.5px solid var(--v-gold,#C8A97E); padding:22px; display:flex; flex-direction:column; justify-content:space-between; gap:14px; }}
.v-kicker {{ font-size:12px; text-transform:uppercase; letter-spacing:0.14em; font-weight:700; color:var(--v-gold,#C8A97E); margin:0; }}
.v-title {{ font-family:'Playfair Display',Georgia,serif; font-size:22px; line-height:1.12; font-weight:600; margin:4px 0; }}
.v-tag {{ font-family:Georgia,serif; font-style:italic; font-size:13.5px; margin:0; }}
.v-recip {{ border-top:1px solid var(--v-gold,#C8A97E); border-bottom:1px solid var(--v-gold,#C8A97E); padding:10px 0; font-size:13px; }}
.v-recip p {{ margin:3px 0; overflow-wrap:anywhere; }}
.v-inside {{ font-size:12.5px; }}
.v-inside ul {{ margin:4px 0 0; padding-left:18px; }}
.v-ribbon {{ display:grid; grid-template-columns:repeat(8,1fr); gap:5px; padding:4px 0; }}
.v-ribbon span {{ display:block; height:20px; border-radius:4px; border:1px solid rgba(200,169,126,0.65); }}
.v-access {{ border:1px solid var(--v-gold,#C8A97E); padding:9px 11px; font-size:12px; overflow-wrap:anywhere; }}
.v-license {{ font-size:12px; opacity:0.92; margin:0; line-height:1.35; }}
.accordion {{ margin-top:22px; background:var(--white); border:1px solid var(--sand); border-radius:14px; padding:14px 18px; }}
.accordion summary {{ font-family:'Playfair Display',Georgia,serif; font-size:18px; font-weight:600; cursor:pointer; min-height:44px; display:flex; align-items:center; }}
.wa-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:14px; }}
.wa-card {{ background:var(--bg); border:1px solid var(--sand); border-radius:10px; padding:12px; display:flex; flex-direction:column; justify-content:space-between; gap:8px; }}
.wa-card h3 {{ margin:0; font-size:15px; font-family:'Playfair Display',Georgia,serif; }}
.wa-card p {{ margin:0; font-size:13px; color:var(--espresso); overflow-wrap:anywhere; }}
.copy-btn {{ align-self:flex-start; border:1px solid var(--ink); background:var(--white); color:var(--ink); font-size:13px; font-weight:600; padding:10px 14px; min-height:44px; border-radius:999px; cursor:pointer; }}
.save-modal-backdrop {{ position:fixed; inset:0; background:rgba(30,30,30,0.78); display:none; align-items:center; justify-content:center; padding:16px; z-index:100; }}
.save-modal-backdrop.open {{ display:flex; }}
.save-modal {{ background:#FAF7F2; border:1.5px solid #C8A97E; border-radius:14px; max-width:420px; width:100%; padding:16px; text-align:center; }}
.save-modal img {{ width:100%; max-height:58vh; object-fit:contain; border-radius:8px; margin-bottom:10px; }}
footer.site-foot {{ max-width:1020px; margin:18px auto 0; padding:12px 16px; font-size:12px; color:var(--espresso); text-align:center; border-top:1px solid var(--sand); }}
footer.site-foot nav {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin-top:6px; }}
footer.site-foot a {{ color:var(--ink); font-weight:600; padding:10px 14px; min-height:44px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; }}
@media (max-width:780px) {{ .layout, .wa-grid {{ grid-template-columns:1fr; }} }}
@page {{ size:5in 7in; margin:0; }}
@media print {{
  body {{ padding:0; background:white; }}
  .topbar, .hero, .gift-flow-note, .controls-col, .accordion, .save-modal-backdrop, footer.site-foot {{ display:none !important; }}
  .wrap, .layout, .preview-wrap {{ margin:0; padding:0; display:block; }}
  .voucher-sheet {{ width:5in !important; height:7in !important; min-height:7in !important; max-width:none !important; print-color-adjust:exact; -webkit-print-color-adjust:exact; }}
  .voucher-card {{ height:100% !important; min-height:0 !important; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="{'../app/' if features.get('pwa') else '../'}">Gift Voucher Studio · {edition}</a>
  {(f'<a class="btn btn-gold" data-buy-slot="gift-studio-top" style="flex:0 0 auto;min-width:44px;min-height:44px;padding:8px 14px;" href="{gift_checkout}">Buy Separate Gift Copy &rarr;</a>' if gift_active else '<button type="button" class="btn btn-gold" data-buy-slot="gift-studio-top" style="flex:0 0 auto;min-width:44px;min-height:44px;padding:8px 14px;" disabled aria-disabled="true">Opening soon</button>')}
</header>
<main class="wrap">
  <section class="hero">
    <div class="kicker">Personalised Greeting Card Maker</div>
    <h1>Create a Custom Gift Voucher in 30 Seconds</h1>
  </section>
  <div class="gift-flow-note">
    <strong>How gifting works:</strong> The giver buys a separate gift copy for each recipient; this voucher studio makes the personalised greeting card image or 5&times;7&quot; print to send alongside their gift Start Here PDF.
  </div>
  <div class="layout">
    <div class="panel controls-col">
      <div class="field">
        <label>1. Voucher Theme</label>
        <div class="pill-row" id="themePills">
          <button type="button" class="pill active" data-theme="festive">Emerald Festive</button>
          <button type="button" class="pill" data-theme="cream">Editorial Cream</button>
          <button type="button" class="pill" data-theme="newyear">Espresso New Year</button>
        </div>
      </div>
      <div class="field">
        <label>2. Card Format</label>
        <div class="pill-row" id="sizePills">
          <button type="button" class="pill active" data-size="1080x1350">WhatsApp / Story (4:5)</button>
          <button type="button" class="pill" data-size="5x7">Printable 5&times;7&quot; Card</button>
        </div>
      </div>
      <div class="field">
        <label for="toInput">To (Recipient Name)</label>
        <input id="toInput" type="text" placeholder="e.g., Clara" maxlength="45">
      </div>
      <div class="field">
        <label for="fromInput">From (Your Name)</label>
        <input id="fromInput" type="text" placeholder="e.g., Elena" maxlength="45">
      </div>
      <div class="field">
        <label for="noteInput">Personal Note (<span id="charCount">0</span>/140 chars)</label>
        <textarea id="noteInput" rows="2" maxlength="140" placeholder="Wishing you effortless outfits and colours you love wearing!"></textarea>
      </div>
      <div class="field">
        <label for="linkInput">Recipient Start Here / Kit URL (optional)</label>
        <input id="linkInput" type="url" maxlength="120" placeholder="https://...">
        <div id="urlError" style="color:#9E1B32;font-size:12px;margin-top:4px;display:none;">Enter a valid https:// URL without spaces or credentials.</div>
      </div>
      <div class="actions">
        <button type="button" class="btn btn-gold" id="downloadPngBtn">Download Greeting Image (PNG)</button>
        <button type="button" class="btn" id="printPdfBtn">Print / Save 5&times;7&quot; Card (PDF)</button>
      </div>
    </div>

    <div class="preview-wrap">
      <div class="voucher-sheet" id="voucherSheet">
        <article class="voucher-card">
          <div>
            <p class="v-kicker" id="pvKicker">Holiday gift</p>
            <h2 class="v-title">A Style Gift For You: {prod} ({edition})</h2>
            <p class="v-tag" id="pvTag">A fresh ritual for colours and outfits you love.</p>
          </div>
          <div class="v-recip">
            <p><strong>To:</strong> <span id="pvTo">[Recipient Name]</span></p>
            <p><strong>From:</strong> <span id="pvFrom">[Your Name]</span></p>
            <p id="pvNote" style="margin-top:6px;font-style:italic;">A thoughtful style gift curated just for you.</p>
          </div>
          <div class="v-inside">
            <strong>What’s inside</strong>
            <ul>
              <li>16-season colour discovery ({counts['colours_per_season']} shades/season &amp; {counts['pocket_cards']} pocket cards)</li>
              <li>{counts['lookbook_pages']}-page seasonal lookbooks + {counts['prompts']} AI stylist prompts</li>
              <li>Capsule wardrobe &amp; cost-per-wear tracker (Sheets + Excel)</li>
            </ul>
          </div>
          <div class="v-ribbon" aria-hidden="true">
            <span style="background:#FF6F61"></span><span style="background:#FFD13B"></span><span style="background:#2EC4B6"></span><span style="background:#CE94A8"></span><span style="background:#96BCE0"></span><span style="background:#9C4A2D"></span><span style="background:#EBB82E"></span><span style="background:#0047AB"></span>
          </div>
          <div class="v-access">
            <strong>Open your gift kit:</strong> <span id="pvLink">Included with your gift Start Here PDF</span>
          </div>
          <p class="v-license">The giver buys a separate gift copy for each recipient; this voucher makes the greeting. {licence_line}</p>
        </article>
      </div>
    </div>
  </div>

  <details class="accordion" open>
    <summary>Ready-to-Send Gift Messages (1-Click Copy)</summary>
    <div class="wa-grid" id="waGrid"></div>
  </details>

  <details class="accordion" open>
    <summary>Gift Purchase, Recipient Redemption, Onboarding &amp; Terms</summary>
    <div style="margin-top:12px;font-size:13.5px;color:var(--espresso);display:grid;gap:8px;">
      <div><strong>1. Gift purchase link:</strong> Use the <em>Buy Separate Gift Copy</em> button at the top of this page (routed through our country-confirmed Gift Checkout). Each gift order supplies one single-recipient licence and delivers the recipient’s own Start Here PDF and full kit files.</div>
      <div><strong>2. Creating &amp; sending the greeting voucher:</strong> Enter your recipient’s name, note, and optional gift link above, then download the 4:5 PNG greeting image (for WhatsApp, iMessage, or email) or print the 5&times;7&quot; card. Send the greeting card together with their gift Start Here PDF or verified gift order confirmation.</div>
      <div><strong>3. Recipient redemption, activation &amp; onboarding:</strong> Your recipient opens their Start Here PDF (or the All-in-One App Hub at <code>/app/</code>) on their own phone or computer. No account registration or password is required—tools run on-device in their browser, and they can follow the guided Start Here steps at their own pace.</div>
      <div><strong>4. Voucher validity, support &amp; refund terms:</strong> The greeting card image created here has no countdown timer or expiry date of its own. {licence_line} {refund_sentence} Need help activating a gift? Visit our <a href="../help/" style="color:var(--ink);font-weight:700;display:inline-flex;align-items:center;min-height:44px;padding:6px 8px;">Help Centre</a>.</div>
    </div>
  </details>
</main>
<footer class="site-foot">
  <p>The giver buys a separate gift copy for each recipient; the voucher makes the greeting. · {licence_line}</p>
  <nav aria-label="Footer navigation">
    {('<a href="../app/">App Hub</a>' if features.get('pwa') else '<a href="../">Hub</a>')}
    <a href="../draping-studio/">Draping Studio</a>
    <a href="../blueprint/">Blueprint</a>
    <a href="../planner/">Capsule &amp; Planner</a>
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>

<div class="save-modal-backdrop" id="saveModal" role="dialog" aria-modal="true" aria-label="Save Gift Voucher">
  <div class="save-modal">
    <img id="saveModalImg" alt="Your Personalized Gift Voucher">
    <p>Tap &amp; hold the image to Save to Photos if your mobile browser blocks direct downloads.</p>
    <button type="button" class="btn" id="closeSaveModalBtn">Close</button>
  </div>
</div>
<canvas id="voucherCanvas" hidden></canvas>

<script>
const THEMES = {{
  festive: {{ bg: '#16372D', ink: '#FAF7F2', gold: '#C8A97E', kicker: 'Holiday gift', tag: 'A fresh ritual for colours and outfits you love.' }},
  cream:   {{ bg: '#FAF7F2', ink: '#1E1E1E', gold: '#8B6843', kicker: 'A gift for you', tag: 'A calm, practical way to wear what suits you.' }},
  newyear: {{ bg: '#30251F', ink: '#FAF7F2', gold: '#C8A97E', kicker: 'New year gift', tag: 'Shop with clarity and enjoy every outfit.' }}
}};
const WA_MESSAGES = {json.dumps(wa_messages, ensure_ascii=False)};
let currentTheme = 'festive', currentSize = '1080x1350', lastTrigger = null;

const sheet = document.getElementById('voucherSheet');
const toInput = document.getElementById('toInput');
const fromInput = document.getElementById('fromInput');
const noteInput = document.getElementById('noteInput');
const linkInput = document.getElementById('linkInput');
const charCount = document.getElementById('charCount');
const urlError = document.getElementById('urlError');
const printBtn = document.getElementById('printPdfBtn');
const dlBtn = document.getElementById('downloadPngBtn');

function isValidHttpsUrl(raw) {{
  if (!raw) return true;
  try {{
    const u = new URL(raw);
    if (u.protocol !== 'https:') return false;
    if (u.username || u.password) return false;
    if (/\\s/.test(raw)) return false;
    return Boolean(u.hostname && u.hostname.includes('.'));
  }} catch (_) {{ return false; }}
}}

function withRefParam(raw) {{
  if (!raw || !isValidHttpsUrl(raw)) return raw;
  try {{
    const u = new URL(raw);
    if (!u.searchParams.has('ref')) u.searchParams.set('ref', 'gift_voucher');
    return u.toString();
  }} catch (_) {{ return raw; }}
}}

function updatePreview() {{
  const t = THEMES[currentTheme];
  sheet.style.background = t.bg;
  sheet.style.color = t.ink;
  sheet.style.setProperty('--v-gold', t.gold);
  sheet.classList.toggle('size-5x7', currentSize === '5x7');

  const rawUrl = linkInput.value.trim();
  const okUrl = isValidHttpsUrl(rawUrl);
  urlError.style.display = okUrl ? 'none' : 'block';
  printBtn.disabled = !okUrl;
  dlBtn.disabled = !okUrl;

  document.getElementById('pvKicker').textContent = t.kicker;
  document.getElementById('pvTag').textContent = t.tag;
  document.getElementById('pvTo').textContent = toInput.value.trim() || '[Recipient Name]';
  document.getElementById('pvFrom').textContent = fromInput.value.trim() || '[Your Name]';
  document.getElementById('pvNote').textContent = noteInput.value.trim() || 'A thoughtful style gift curated just for you.';
  document.getElementById('pvLink').textContent = (okUrl && rawUrl) ? withRefParam(rawUrl) : 'Included with your gift Start Here PDF';
  charCount.textContent = noteInput.value.length;
  renderMessages(okUrl ? withRefParam(rawUrl) : '');
}}

document.querySelectorAll('#themePills .pill').forEach(p => p.addEventListener('click', () => {{
  document.querySelectorAll('#themePills .pill').forEach(x => x.classList.remove('active'));
  p.classList.add('active'); currentTheme = p.dataset.theme; updatePreview();
}}));
document.querySelectorAll('#sizePills .pill').forEach(p => p.addEventListener('click', () => {{
  document.querySelectorAll('#sizePills .pill').forEach(x => x.classList.remove('active'));
  p.classList.add('active'); currentSize = p.dataset.size; updatePreview();
}}));
[toInput, fromInput, noteInput, linkInput].forEach(el => el.addEventListener('input', updatePreview));

function wrapText(ctx, text, x, y, maxWidth, lineHeight) {{
  const words = text.split(' ');
  let line = '', currY = y;
  for (let n = 0; n < words.length; n++) {{
    const word = words[n];
    if (ctx.measureText(word).width > maxWidth) {{
      if (line.trim()) {{ ctx.fillText(line.trim(), x, currY); currY += lineHeight; line = ''; }}
      let chunk = '';
      for (let c = 0; c < word.length; c++) {{
        if (ctx.measureText(chunk + word[c]).width > maxWidth && chunk.length > 0) {{
          ctx.fillText(chunk, x, currY); currY += lineHeight; chunk = word[c];
        }} else {{ chunk += word[c]; }}
      }}
      line = chunk + ' '; continue;
    }}
    const testLine = line + word + ' ';
    if (ctx.measureText(testLine).width > maxWidth && line.trim()) {{
      ctx.fillText(line.trim(), x, currY); line = word + ' '; currY += lineHeight;
    }} else {{ line = testLine; }}
  }}
  if (line.trim()) {{ ctx.fillText(line.trim(), x, currY); currY += lineHeight; }}
  return currY;
}}

dlBtn.addEventListener('click', ev => {{
  if (!isValidHttpsUrl(linkInput.value.trim())) return;
  const t = THEMES[currentTheme], scale = 2, baseW = 1080, baseH = currentSize === '5x7' ? 1512 : 1350;
  const canvas = document.getElementById('voucherCanvas');
  canvas.width = baseW * scale; canvas.height = baseH * scale;
  const ctx = canvas.getContext('2d');
  ctx.scale(scale, scale);
  ctx.fillStyle = t.bg; ctx.fillRect(0, 0, baseW, baseH);
  ctx.strokeStyle = t.gold; ctx.lineWidth = 3; ctx.strokeRect(44, 44, baseW - 88, baseH - 88);

  const left = 92, maxW = baseW - 184;
  let y = 104;
  ctx.fillStyle = t.gold; ctx.font = '700 22px "DM Sans", sans-serif';
  ctx.fillText(t.kicker.toUpperCase(), left, y); y += 50;
  ctx.fillStyle = t.ink; ctx.font = '600 46px "Playfair Display", Georgia, serif';
  y = wrapText(ctx, 'A Style Gift For You: ' + {json.dumps(cfg["product_name"] + " (" + cfg["edition_label"] + ")")}, left, y, maxW, 54);
  y += 12;
  ctx.strokeStyle = t.gold; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(baseW - left, y); ctx.stroke(); y += 34;

  const toName = toInput.value.trim() || '[Recipient Name]';
  const fromName = fromInput.value.trim() || '[Your Name]';
  const noteTxt = noteInput.value.trim() || 'A thoughtful style gift curated just for you.';
  ctx.font = '600 26px "DM Sans", sans-serif';
  y = wrapText(ctx, 'To: ' + toName, left, y, maxW, 34);
  y = wrapText(ctx, 'From: ' + fromName, left, y, maxW, 34);
  ctx.font = 'italic 23px "DM Sans", sans-serif';
  y = wrapText(ctx, noteTxt, left, y + 4, maxW, 30); y += 20;

  const accessTop = baseH - 275;
  y = accessTop;
  ctx.strokeStyle = t.gold; ctx.lineWidth = 2; ctx.strokeRect(left, y, maxW, 130);
  ctx.font = '700 20px "DM Sans", sans-serif'; ctx.fillStyle = t.gold;
  ctx.fillText('OPEN YOUR GIFT KIT:', left + 20, y + 32);
  ctx.fillStyle = t.ink; ctx.font = '400 19px "DM Sans", sans-serif';
  const linkTxt = linkInput.value.trim() ? withRefParam(linkInput.value.trim()) : 'Included with your gift Start Here PDF';
  wrapText(ctx, linkTxt, left + 20, y + 62, maxW - 40, 24);

  ctx.font = '400 17px "DM Sans", sans-serif'; ctx.fillStyle = t.ink;
  wrapText(ctx, 'The giver buys a separate gift copy for each recipient; this voucher makes the greeting.', left, baseH - 108, maxW, 23);

  const dataUrl = canvas.toDataURL('image/png');
  const a = document.createElement('a');
  a.download = `Gift_Voucher_${{currentTheme}}.png`;
  a.href = dataUrl; a.click();
  if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {{
    lastTrigger = ev.currentTarget;
    document.getElementById('saveModalImg').src = dataUrl;
    document.getElementById('saveModal').classList.add('open');
    document.getElementById('closeSaveModalBtn').focus();
  }}
}});

printBtn.addEventListener('click', () => {{
  if (!isValidHttpsUrl(linkInput.value.trim())) return;
  currentSize = '5x7';
  document.querySelectorAll('#sizePills .pill').forEach(x => x.classList.toggle('active', x.dataset.size === '5x7'));
  updatePreview(); window.print();
}});

function escapeHtml(s) {{ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }}
function renderMessages(cleanUrl) {{
  const grid = document.getElementById('waGrid');
  const nameVal = toInput.value.trim() || '[Name]';
  const linkVal = cleanUrl || '[GIFT KIT LINK]';
  grid.innerHTML = WA_MESSAGES.map((m, idx) => {{
    const filled = escapeHtml(m.body.replaceAll('[Name]', nameVal).replaceAll('[GIFT KIT LINK]', linkVal));
    return `<div class="wa-card"><div><h3>${{escapeHtml(m.title)}}</h3><p>${{filled}}</p></div><button type="button" class="copy-btn" data-idx="${{idx}}">Copy Message</button></div>`;
  }}).join('');
  grid.querySelectorAll('.copy-btn').forEach(btn => btn.addEventListener('click', () => {{
    const m = WA_MESSAGES[+btn.dataset.idx];
    const filled = m.body.replaceAll('[Name]', nameVal).replaceAll('[GIFT KIT LINK]', linkVal);
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(filled);
    btn.textContent = 'Copied!'; setTimeout(() => {{ btn.textContent = 'Copy Message'; }}, 1600);
  }}));
}}

function closeGiftModal() {{
  document.getElementById('saveModal').classList.remove('open');
  if (lastTrigger) lastTrigger.focus();
}}
document.getElementById('closeSaveModalBtn').addEventListener('click', closeGiftModal);
document.getElementById('saveModal').addEventListener('click', e => {{ if (e.target.id === 'saveModal') closeGiftModal(); }});
document.addEventListener('keydown', e => {{
  const modal = document.getElementById('saveModal');
  if (!modal.classList.contains('open')) return;
  if (e.key === 'Escape') {{ e.preventDefault(); closeGiftModal(); }}
  else if (e.key === 'Tab') {{ e.preventDefault(); document.getElementById('closeSaveModalBtn').focus(); }}
}});
updatePreview();
if (window.location.search && window.location.search.length > 1) {{
  const rawQs = window.location.search.slice(1);
  document.querySelectorAll('a[data-buy-slot][href]').forEach(a => {{
    const base = a.getAttribute('href');
    if (base) a.setAttribute('href', base + (base.includes('?') ? '&' : '?') + rawQs);
  }});
}}
</script>
</body>
</html>
"""
    (web_dir / "gift-studio" / "index.html").write_text(gift_html, encoding="utf-8")

    # 5. Free 5-Question Taster (preserved intact from Wave 1)
    taster_questions = [
        {
            "id": "q1",
            "title": "1. Which jewellery metal feels most effortless right against your collarbone?",
            "opts": [
                {"label": "Yellow gold, warm brass, or copper", "w": 2, "v": 0, "c": 1},
                {"label": "Silver, platinum, or icy white gold", "w": -2, "v": 0, "c": 1},
                {"label": "Soft champagne, muted rose gold, or pewter", "w": 0, "v": 0, "c": -1},
            ],
        },
        {
            "id": "q2",
            "title": "2. In natural daylight, how do crisp white vs. warm ivory tops look near your face?",
            "opts": [
                {"label": "Warm ivory, cream, or oatmeal feels smoother and more harmonious", "w": 2, "v": 1, "c": 0},
                {"label": "Pure crisp white or cool pearl looks cleaner and sharper", "w": -2, "v": -1, "c": 1},
                {"label": "Soft off-white, linen, or dove grey works better than stark extremes", "w": 0, "v": 0, "c": -2},
            ],
        },
        {
            "id": "q3",
            "title": "3. How much natural contrast do you notice between your hair, brows, and iris pattern?",
            "opts": [
                {"label": "Delicate, airy, low-to-medium contrast", "w": 0, "v": 2, "c": 0},
                {"label": "Blended, velvety, soft-edged medium contrast", "w": 0, "v": 0, "c": -2},
                {"label": "Defined, high-contrast or richly grounded", "w": 0, "v": -2, "c": 1},
            ],
        },
        {
            "id": "q4",
            "title": "4. When you wear a saturated bright shade (coral, cobalt, emerald, magenta) vs. a dusty muted shade:",
            "opts": [
                {"label": "Clear, luminous brights wake up my features immediately", "w": 0, "v": 1, "c": 2},
                {"label": "Soft, dusty, smoky, or earthy shades look far more natural", "w": 0, "v": 0, "c": -2},
                {"label": "Rich, grounded jewel or burnished tones work best", "w": 0, "v": -2, "c": 0},
            ],
        },
        {
            "id": "q5",
            "title": "5. Which colour group earns you the easiest everyday compliments?",
            "opts": [
                {"label": "Fresh coral, peach, marigold, or warm turquoise", "w": 2, "v": 1, "c": 2},
                {"label": "Soft sage, rose-taupe, olive, or muted teal", "w": 0, "v": -1, "c": -2},
                {"label": "Cool berry, periwinkle, cobalt, or crisp emerald", "w": -2, "v": -1, "c": 1},
            ],
        },
    ]
    taster_questions_js = json.dumps(taster_questions, ensure_ascii=False)
    taster_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free 60-Second Colour Palette Taster · {brand}</title>
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
:root {{ --bg:#FAF7F2; --ink:#1E1E1E; --espresso:#4A423B; --gold:#C8A97E; --sand:#EAE2D6; --white:#FFFFFF; }}
* {{ box-sizing:border-box; }}
:focus-visible {{ outline:3px solid var(--ink); outline-offset:2px; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font-family:'DM Sans','Segoe UI',system-ui,sans-serif; font-size:15px; line-height:1.5; padding-bottom:48px; }}
header {{ background:var(--white); border-bottom:1px solid var(--sand); padding:12px 16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
.brand {{ font-family:'Playfair Display',Georgia,serif; font-weight:600; font-size:18px; }}
.wrap {{ max-width:680px; margin:0 auto; padding:20px 16px; }}
h1 {{ font-family:'Playfair Display',Georgia,serif; font-size:clamp(26px,5vw,36px); margin:6px 0 8px; line-height:1.15; }}
.q-card {{ background:var(--white); border:1px solid var(--sand); border-radius:14px; padding:18px; margin-bottom:14px; }}
.q-card legend {{ font-weight:700; font-size:16px; margin-bottom:10px; padding:0; }}
.opt-list {{ display:grid; gap:8px; }}
.opt-btn {{ display:flex; align-items:center; gap:10px; width:100%; min-height:46px; padding:10px 14px; border:1.5px solid var(--sand); border-radius:10px; background:var(--bg); color:var(--ink); font-family:inherit; font-size:14px; text-align:left; cursor:pointer; font-weight:500; }}
.opt-btn[aria-checked="true"] {{ border-color:var(--ink); background:var(--ink); color:var(--bg); font-weight:600; }}
.btn {{ appearance:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--bg); font-family:inherit; font-size:15px; font-weight:600; padding:12px 20px; min-height:48px; min-width:48px; border-radius:999px; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; justify-content:center; }}
.btn:disabled, .btn[aria-disabled="true"] {{ opacity:0.62; cursor:not-allowed; }}
.btn-gold {{ background:var(--gold); color:var(--ink); }}
.result-card {{ background:var(--white); border:2px solid var(--gold); border-radius:16px; padding:22px; margin-top:18px; display:none; }}
.result-card.show {{ display:block; }}
.swatches-6 {{ display:grid; grid-template-columns:repeat(6,1fr); gap:8px; margin:14px 0; }}
.sw-box {{ aspect-ratio:1/1; border-radius:8px; border:1px solid rgba(0,0,0,0.15); }}
footer {{ max-width:680px; margin:20px auto 0; padding:14px 16px; border-top:1px solid var(--sand); text-align:center; font-size:12.5px; color:var(--espresso); }}
footer nav {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin-top:6px; }}
footer a {{ color:var(--ink); font-weight:600; display:inline-flex; align-items:center; justify-content:center; min-height:44px; min-width:44px; padding:10px 14px; }}
@media (max-width:520px) {{ .swatches-6 {{ grid-template-columns:repeat(3,1fr); }} }}
</style>
</head>
<body>
<header>
  <div class="brand" id="partnerBrand">{brand} · Free Colour Taster</div>
  <span style="font-size:12.5px;background:var(--sand);padding:5px 10px;border-radius:999px;">No photo upload · Runs offline</span>
</header>
<main class="wrap">
  <p style="font-size:12px;text-transform:uppercase;letter-spacing:0.14em;color:var(--espresso);font-weight:600;margin:0;">60-Second Self-Guided Quiz</p>
  <h1>Find Your Starting Season Family</h1>
  <p style="color:var(--espresso);margin:0 0 18px;">Answer five quick questions about metal harmony, contrast, and colour energy. Any skin depth can suit any season—we never default brown or deep skin to Deep palettes.</p>

  <form id="tasterForm">
    <div id="questionsMount"></div>
    <button type="submit" class="btn btn-gold" style="width:100%;">See My Taster Shortlist &rarr;</button>
  </form>

  <section class="result-card" id="resultSection" aria-live="polite">
    <div style="font-size:12px;text-transform:uppercase;letter-spacing:0.12em;color:var(--espresso);font-weight:700;">Your Starting Family</div>
    <h2 id="resFamily" style="font-family:'Playfair Display',Georgia,serif;font-size:30px;margin:4px 0 6px;"></h2>
    <p id="resSubs" style="font-size:15px;margin:0 0 8px;"></p>
    <div class="swatches-6" id="resSwatches"></div>
    <p style="font-size:13.5px;color:var(--espresso);background:var(--bg);padding:10px 12px;border-radius:8px;border-left:3px solid var(--gold);">
      <strong>This is a taster shortlist. Confirm with the full kit.</strong> Real daylight draping across all 16 palettes and 10 sister tie-breakers reveals your exact sub-season.
    </p>
    <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:14px;">
      <button type="button" class="btn" id="sharePngBtn">Download Share Card (PNG)</button>
      {(f'<a class="btn btn-gold" id="fullKitCta" data-buy-slot="taster-global" href="{global_checkout}">Explore the Full $19 Kit ({one_payment}) &rarr;</a>' if global_active else '<button type="button" class="btn btn-gold" id="fullKitCta" data-buy-slot="taster-global" disabled aria-disabled="true">Opening soon</button>')}{('<a class="btn" href="../sales/" style="background:var(--sand);color:var(--ink);border-color:var(--gold);">View Kit Details &rarr;</a>' if (not global_active and sales_mode == "landing") else '')}
    </div>
  </section>
</main>
<footer>
  <p>{licence_line}</p>
  <nav aria-label="Footer navigation">
    {('<a href="../sales/">Kit Overview</a>' if sales_mode == "landing" else '')}
    <a href="../help/">Help</a>
    <a href="../privacy/">Privacy</a>
    <a href="../terms/">Terms</a>
    <a href="../licence/">Licence</a>
  </nav>
</footer>
<canvas id="tasterCanvas" width="1080" height="1350" hidden></canvas>

<script>
const SEASONS = {json.dumps(clean_seasons, ensure_ascii=False)};
const CHECKOUT_URL = {json.dumps(global_checkout)};
const CHECKOUT_VALID = {json.dumps(global_active)};

function formatTasterSeason(name) {{
  const obj = SEASONS.find(s => s.season_name === name);
  if (!obj) return name;
  const cw = String(obj.crosswalk_12 || '').replace(/\\s*\\(12-Season Core\\)\\s*$/i, '').trim();
  return (cw && cw.toLowerCase() !== name.toLowerCase()) ? `${{name}} (${{cw}})` : name;
}}

const QUESTIONS = {taster_questions_js};

const params = new URLSearchParams(window.location.search);
const refCode = params.get('ref') || 'taster';
const partnerName = params.get('partner');
if (partnerName) {{
  document.getElementById('partnerBrand').textContent = partnerName + ' × ' + {json.dumps(cfg["brand_name"])};
}}

const answers = {{ q1: 0, q2: 0, q3: 0, q4: 0, q5: 0 }};
const mount = document.getElementById('questionsMount');

function renderQuestions() {{
  mount.innerHTML = QUESTIONS.map(q => `
    <fieldset class="q-card" style="border:1px solid var(--sand);">
      <legend>${{q.title}}</legend>
      <div class="opt-list" role="radiogroup">
        ${{q.opts.map((o, idx) => `
          <button type="button" class="opt-btn" role="radio" aria-checked="${{answers[q.id]===idx?'true':'false'}}" data-q="${{q.id}}" data-i="${{idx}}">
            <span>${{o.label}}</span>
          </button>`).join('')}}
      </div>
    </fieldset>`).join('');
  mount.querySelectorAll('.opt-btn').forEach(btn => btn.addEventListener('click', () => {{
    answers[btn.dataset.q] = +btn.dataset.i;
    renderQuestions();
  }}));
}}

function scoreProfile(ans) {{
  let w = 0, v = 0, c = 0;
  QUESTIONS.forEach(q => {{
    const o = q.opts[ans[q.id] || 0];
    w += o.w; v += o.v; c += o.c;
  }});
  let family = 'Spring', sub1 = 'True Spring', sub2 = 'Warm Spring';
  const isWarm = (w > 0) || (w === 0 && c >= 0);
  if (isWarm) {{
    if (c > 0 || (c === 0 && v >= 0)) {{
      family = 'Spring';
      if (v >= 3) {{ sub1 = 'Light Spring'; sub2 = 'True Spring'; }}
      else if (c >= 4) {{ sub1 = 'Bright Spring'; sub2 = 'True Spring'; }}
      else if (w >= 4) {{ sub1 = 'Warm Spring'; sub2 = 'True Spring'; }}
      else {{ sub1 = 'True Spring'; sub2 = 'Warm Spring'; }}
    }} else {{
      family = 'Autumn';
      if (v <= -2) {{ sub1 = 'Deep Autumn'; sub2 = 'True Autumn'; }}
      else if (c <= -4) {{ sub1 = 'Soft Autumn'; sub2 = 'True Autumn'; }}
      else if (w >= 4) {{ sub1 = 'Warm Autumn'; sub2 = 'True Autumn'; }}
      else {{ sub1 = 'True Autumn'; sub2 = 'Soft Autumn'; }}
    }}
  }} else {{
    if (c <= 0) {{
      family = 'Summer';
      if (v >= 1) {{ sub1 = 'Light Summer'; sub2 = 'True Summer'; }}
      else if (c <= -4) {{ sub1 = 'Soft Summer'; sub2 = 'True Summer'; }}
      else if (w <= -4) {{ sub1 = 'Cool Summer'; sub2 = 'True Summer'; }}
      else {{ sub1 = 'True Summer'; sub2 = 'Cool Summer'; }}
    }} else {{
      family = 'Winter';
      if (v <= -3) {{ sub1 = 'Deep Winter'; sub2 = 'Cool Winter'; }}
      else if (c >= 4) {{ sub1 = 'Bright Winter'; sub2 = 'True Winter'; }}
      else if (w <= -4) {{ sub1 = 'Cool Winter'; sub2 = 'True Winter'; }}
      else {{ sub1 = 'True Winter'; sub2 = 'Bright Winter'; }}
    }}
  }}
  return {{ family, sub1, sub2, w, v, c }};
}}

let currentResult = null;
document.getElementById('tasterForm').addEventListener('submit', e => {{
  e.preventDefault();
  currentResult = scoreProfile(answers);
  const s1 = SEASONS.find(s => s.season_name === currentResult.sub1) || SEASONS[0];
  const s2 = SEASONS.find(s => s.season_name === currentResult.sub2) || SEASONS[1];
  document.getElementById('resFamily').textContent = currentResult.family + ' Family';
  document.getElementById('resSubs').innerHTML = `<strong>Top Sub-Season Shortlist:</strong> ${{formatTasterSeason(currentResult.sub1)}} &amp; ${{formatTasterSeason(currentResult.sub2)}}`;
  const sw6 = [...s1.core_colors.slice(0, 3), ...s2.core_colors.slice(0, 3)];
  document.getElementById('resSwatches').innerHTML = sw6.map(col => `<div title="${{col.name}} ${{col.hex}}"><div class="sw-box" style="background:${{col.hex}}"></div><div style="font-size:12px;text-align:center;margin-top:4px;">${{col.name}}<br>${{col.hex}}</div></div>`).join('');

  if (CHECKOUT_VALID) {{
    const rawQs = (window.location.search && window.location.search.length > 1) ? window.location.search.slice(1) : '';
    document.getElementById('fullKitCta').href = rawQs
      ? (CHECKOUT_URL + (CHECKOUT_URL.includes('?') ? '&' : '?') + rawQs)
      : CHECKOUT_URL;
  }}

  const sec = document.getElementById('resultSection');
  sec.classList.add('show');
  sec.scrollIntoView({{ behavior: 'smooth' }});
}});

document.getElementById('sharePngBtn').addEventListener('click', () => {{
  if (!currentResult) return;
  const s1 = SEASONS.find(s => s.season_name === currentResult.sub1) || SEASONS[0];
  const s2 = SEASONS.find(s => s.season_name === currentResult.sub2) || SEASONS[1];
  const sw6 = [...s1.core_colors.slice(0, 3), ...s2.core_colors.slice(0, 3)];
  const canvas = document.getElementById('tasterCanvas');
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#FAF7F2'; ctx.fillRect(0, 0, 1080, 1350);
  ctx.strokeStyle = '#C8A97E'; ctx.lineWidth = 4; ctx.strokeRect(44, 44, 992, 1262);
  ctx.fillStyle = '#4A423B'; ctx.font = '700 22px "DM Sans", sans-serif';
  ctx.fillText('60-SECOND COLOUR TASTER SHORTLIST', 88, 124);
  ctx.fillStyle = '#1E1E1E'; ctx.font = '600 68px "Playfair Display", Georgia, serif';
  ctx.fillText(currentResult.family + ' Palette Family', 88, 214);
  ctx.fillStyle = '#4A423B'; ctx.font = '400 30px "DM Sans", sans-serif';
  ctx.fillText(`Candidates to Drape: ${{currentResult.sub1}}  ·  ${{currentResult.sub2}}`, 88, 272);
  sw6.forEach((col, i) => {{
    const colIdx = i % 3, rowIdx = Math.floor(i / 3);
    const x = 88 + colIdx * 308, y = 340 + rowIdx * 310;
    ctx.fillStyle = col.hex; ctx.fillRect(x, y, 280, 210);
    ctx.strokeStyle = 'rgba(30,30,30,0.15)'; ctx.strokeRect(x, y, 280, 210);
    ctx.fillStyle = '#1E1E1E'; ctx.font = '600 22px "DM Sans", sans-serif';
    ctx.fillText(col.name, x, y + 245);
    ctx.fillStyle = '#4A423B'; ctx.font = '400 18px "DM Sans", sans-serif';
    ctx.fillText(col.hex, x, y + 272);
  }});
  const a = document.createElement('a');
  a.download = `${{currentResult.family.toLowerCase()}}_taster_shortlist.png`;
  a.href = canvas.toDataURL('image/png');
  a.click();
}});

renderQuestions();
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {{
  navigator.serviceWorker.register('../sw.js', {{ scope: '../' }}).catch(() => {{}});
}}
</script>
</body>
</html>
"""
    (web_dir / "free-taster" / "index.html").write_text(taster_html, encoding="utf-8")

    # 6. Build Module 2 Personal Colour & Beauty Blueprint (/blueprint/) & Modules 4–7 Planner Studio (/planner/)
    if (root / "data" / "season_guides.json").exists():
        from build_blueprint_page import build_blueprint_page
        build_blueprint_page(root)
    if (root / "data" / "season_guides.json").exists() and (root / "prompts" / "prompts_v2.json").exists():
        from build_planner_page import build_planner_page
        build_planner_page(root)


if __name__ == "__main__":
    build_studios()
    print("Built Studio v2, Gift Studio, Free Taster, What's New in v2, and Root Switcher.")
