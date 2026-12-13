/* Studio v2 Client-Side Tooling Engine (F2 Settle-It, F3 Colour Match, F4 Cast Fix,
   F5 Hex Sampler & Prompt Builder, F6 Guides View, F7 Saved Results & My Palette PDF/PNG,
   F8 Closet Audit with Worker/Fallback).
   100% On-Device · Zero External Requests · Zero Image Data in localStorage. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(require('./color_science.js'));
  } else {
    root.GlowStudioV2 = factory(root.GlowColor);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function (GC) {
  'use strict';

  const STORAGE_KEY = 'glowup.v2.results';
  const APP_VERSION = '2.0.0';
  const FORBIDDEN_IMG_RE = /data:image\/|blob:|base64,|JFIF|iVBORw0KGgo/i;
  const HEX6_RE = /^#[0-9A-Fa-f]{6}$/;

  // ---------------------------------------------------------------------------
  // F4: Linear-RGB Colour-Cast Fix & 3-Slot Lighting Stability Compare
  // ---------------------------------------------------------------------------
  function computePatchLinearMean(rgbaData, width, height, cx, cy, patchPx) {
    const half = Math.floor((patchPx || 9) / 2);
    let rSum = 0, gSum = 0, bSum = 0, count = 0;
    const x0 = Math.max(0, Math.round(cx) - half);
    const x1 = Math.min(width - 1, Math.round(cx) + half);
    const y0 = Math.max(0, Math.round(cy) - half);
    const y1 = Math.min(height - 1, Math.round(cy) + half);
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) {
        const idx = (y * width + x) * 4;
        rSum += GC.srgbChannelToLinear(rgbaData[idx]);
        gSum += GC.srgbChannelToLinear(rgbaData[idx + 1]);
        bSum += GC.srgbChannelToLinear(rgbaData[idx + 2]);
        count++;
      }
    }
    if (count === 0) return [0.5, 0.5, 0.5];
    return [rSum / count, gSum / count, bSum / count];
  }

  function evaluateReferencePatch(linMean, thresholds) {
    const lab = GC.xyzToLab(GC.linearRgbToXyz(linMean));
    const lch = GC.labToLch(lab);
    const L = lch[0], C = lch[1];
    const minL = Number(thresholds.reference_min_l ?? 35.0);
    const maxL = Number(thresholds.reference_max_l ?? 97.0);
    const maxC = Number(thresholds.reference_max_chroma ?? 25.0);
    const skipC = Number(thresholds.cast_skip_below_chroma ?? 3.0);
    const lowMax = Number(thresholds.cast_low_max_chroma ?? 8.0);
    const medMax = Number(thresholds.cast_medium_max_chroma ?? 16.0);
    const gMin = Number(thresholds.cast_gain_min ?? 0.75);
    const gMax = Number(thresholds.cast_gain_max ?? 1.33);

    const castLevel = C < lowMax ? 'low' : (C < medMax ? 'medium' : 'high');

    if (L < minL || L > maxL || C > maxC) {
      return {
        valid: false,
        noFixNeeded: false,
        warning: 'This does not look white or grey',
        castLevel,
        lab,
        chroma: Number(C.toFixed(2)),
        gains: [1, 1, 1]
      };
    }
    if (C < skipC) {
      return {
        valid: true,
        noFixNeeded: true,
        message: 'No fix needed',
        castLevel: 'low',
        lab,
        chroma: Number(C.toFixed(2)),
        gains: [1, 1, 1]
      };
    }
    const meanCh = (linMean[0] + linMean[1] + linMean[2]) / 3.0;
    const clampG = (c) => Math.max(gMin, Math.min(gMax, c > 1e-6 ? meanCh / c : 1.0));
    const gains = [clampG(linMean[0]), clampG(linMean[1]), clampG(linMean[2])];
    return {
      valid: true,
      noFixNeeded: false,
      castLevel,
      lab,
      chroma: Number(C.toFixed(2)),
      gains
    };
  }

  function applyLinearGainsToRgba(srcRgba, gains) {
    const out = new Uint8ClampedArray(srcRgba.length);
    const gR = gains[0], gG = gains[1], gB = gains[2];
    for (let i = 0; i < srcRgba.length; i += 4) {
      out[i] = GC.linearChannelToSrgb(GC.srgbChannelToLinear(srcRgba[i]) * gR);
      out[i + 1] = GC.linearChannelToSrgb(GC.srgbChannelToLinear(srcRgba[i + 1]) * gG);
      out[i + 2] = GC.linearChannelToSrgb(GC.srgbChannelToLinear(srcRgba[i + 2]) * gB);
      out[i + 3] = srcRgba[i + 3];
    }
    return out;
  }

  function evaluateLightingSpread(slotLabs, thresholds) {
    const valid = (slotLabs || []).filter(Boolean);
    if (valid.length < 2) return { maxSpread: 0.0, label: 'Need 2+ slots' };
    let maxD = 0.0;
    for (let i = 0; i < valid.length; i++) {
      for (let j = i + 1; j < valid.length; j++) {
        const d = GC.ciede2000Lab(valid[i], valid[j]);
        if (d > maxD) maxD = d;
      }
    }
    const stableMax = Number(thresholds.cast_stable_spread_de2000 ?? 4.0);
    return {
      maxSpread: Number(maxD.toFixed(2)),
      label: maxD <= stableMax ? 'Stable' : 'Unstable'
    };
  }

  // ---------------------------------------------------------------------------
  // F5: Shared Prompt #1 Builder (Zero Image Data)
  // ---------------------------------------------------------------------------
  function buildPromptOne(templateStr, samples, lightingLabel, castFixApplied) {
    const s = samples || {};
    const castNote = castFixApplied
      ? 'Colour-cast fix applied in linear RGB'
      : 'Original unadjusted lighting';
    return String(templateStr || '')
      .replace('{{SKIN_HEX}}', s.skin || '#D8B29C')
      .replace('{{HAIR_HEX}}', s.hair || '#4B362A')
      .replace('{{EYE_HEX}}', s.eye || '#5A4638')
      .replace('{{LIP_HEX}}', s.lip || '#B97876')
      .replace('{{LIGHTING_LABEL}}', (lightingLabel || 'Window daylight').trim())
      .replace('{{CAST_FIX_NOTE}}', castNote);
  }

  // ---------------------------------------------------------------------------
  // F3: Top-3 Seasons Finder for Any Sampled Colour
  // ---------------------------------------------------------------------------
  function rankSeasonsForColour(sampleLab, allSeasons) {
    const ranked = allSeasons.map((s) => {
      const pool = []
        .concat(s.core_colors || [])
        .concat(s.extended_core_colors || [])
        .concat(s.accent_colors || [])
        .concat(s.power_neutrals || []);
      let bestSw = pool[0], minD = Infinity, sumCore = 0;
      for (let i = 0; i < pool.length; i++) {
        const d = GC.ciede2000Lab(sampleLab, GC.hexToLab(pool[i].hex));
        if (d < minD) { minD = d; bestSw = pool[i]; }
      }
      const core = s.core_colors || [];
      for (let j = 0; j < core.length; j++) {
        sumCore += GC.ciede2000Lab(sampleLab, GC.hexToLab(core[j].hex));
      }
      return {
        season_name: s.season_name,
        nearest_swatch: bestSw,
        nearest_de2000: Number(minD.toFixed(2)),
        mean_core_de2000: Number((sumCore / Math.max(1, core.length)).toFixed(2))
      };
    });
    ranked.sort((a, b) => a.nearest_de2000 - b.nearest_de2000 || a.mean_core_de2000 - b.mean_core_de2000);
    return ranked.slice(0, 3);
  }

  // ---------------------------------------------------------------------------
  // F7: Versioned Saved Results Store, Schema Validator, Migration & Quota Guard
  // ---------------------------------------------------------------------------
  function validateAndMigrateResults(rawInput, validSeasonNames, maxItems) {
    maxItems = maxItems || 20;
    const rawStr = typeof rawInput === 'string' ? rawInput : JSON.stringify(rawInput);
    if (FORBIDDEN_IMG_RE.test(rawStr)) {
      throw new Error('Rejected: saved results file must never contain image data or data-URLs.');
    }
    const parsed = typeof rawInput === 'string' ? JSON.parse(rawStr) : rawInput;
    if (!Array.isArray(parsed)) {
      throw new Error('Rejected: saved results JSON must be an array.');
    }
    const allowedSet = new Set(validSeasonNames || []);
    const allowedKeys = new Set([
      'schemaVersion', 'id', 'createdAt', 'appVersion', 'season', 'runnerUp',
      'confidence', 'method', 'candidates', 'votes', 'lighting',
      'castFixApplied', 'sampledHex', 'note'
    ]);

    const out = [];
    for (let i = 0; i < Math.min(parsed.length, maxItems); i++) {
      const item = parsed[i];
      if (!item || typeof item !== 'object' || Array.isArray(item)) {
        throw new Error('Rejected: invalid entry at index ' + i);
      }
      // Migration path for v1 / schemaVersion=1 objects vs strict v2 validation
      const isV1 = item.schemaVersion === undefined || item.schemaVersion === 1;
      if (!isV1) {
        for (const k of Object.keys(item)) {
          if (!allowedKeys.has(k)) throw new Error('Rejected: unexpected field "' + k + '" in saved result.');
        }
        if (item.schemaVersion !== 2) throw new Error('Rejected: unsupported schemaVersion ' + item.schemaVersion);
      }
      const season = String(item.season || item.season_name || '');
      const runnerUp = String(item.runnerUp || item.runner_up || '');
      if (allowedSet.size > 0 && (!allowedSet.has(season) || !allowedSet.has(runnerUp))) {
        throw new Error('Rejected: unknown season name in saved result.');
      }
      const conf = item.confidence || 'Leaning';
      if (!['Clear', 'Leaning', 'Close call'].includes(conf)) {
        throw new Error('Rejected: invalid confidence "' + conf + '".');
      }
      const method = item.method || 'manual';
      if (!['settle-it', 'manual'].includes(method)) {
        throw new Error('Rejected: invalid method "' + method + '".');
      }
      let sh = null;
      if (item.sampledHex !== null && item.sampledHex !== undefined) {
        if (typeof item.sampledHex !== 'object' || Array.isArray(item.sampledHex)) {
          throw new Error('Rejected: malformed sampledHex.');
        }
        sh = {
          skin: item.sampledHex.skin || null,
          hair: item.sampledHex.hair || null,
          eye: item.sampledHex.eye || null,
          lip: item.sampledHex.lip || null
        };
        for (const hk of ['skin', 'hair', 'eye', 'lip']) {
          if (sh[hk] !== null && !HEX6_RE.test(String(sh[hk]))) {
            throw new Error('Rejected: invalid hex in sampledHex.' + hk);
          }
        }
      }
      const votesObj = item.votes || { A: 1, B: 0, tie: 0 };
      out.push({
        schemaVersion: 2,
        id: String(item.id || ('res-' + Date.now() + '-' + i)).slice(0, 64),
        createdAt: String(item.createdAt || new Date().toISOString()),
        appVersion: String(item.appVersion || APP_VERSION),
        season,
        runnerUp,
        confidence: conf,
        method,
        candidates: Array.isArray(item.candidates) && item.candidates.length === 2
          ? [String(item.candidates[0]), String(item.candidates[1])]
          : [season, runnerUp],
        votes: {
          A: Math.max(0, parseInt(votesObj.A ?? 0, 10) || 0),
          B: Math.max(0, parseInt(votesObj.B ?? 0, 10) || 0),
          tie: Math.max(0, parseInt(votesObj.tie ?? 0, 10) || 0)
        },
        lighting: String(item.lighting || 'Window daylight').slice(0, 80),
        castFixApplied: Boolean(item.castFixApplied),
        sampledHex: sh,
        note: String(item.note || '').slice(0, 200)
      });
    }
    return out;
  }

  function createResultsStore(validSeasonNames, maxItems) {
    maxItems = maxItems || 20;
    let memoryFallback = [];
    let storageAvailable = true;

    try {
      const testKey = '__glowup_probe__';
      window.localStorage.setItem(testKey, '1');
      window.localStorage.removeItem(testKey);
    } catch (_) {
      storageAvailable = false;
    }

    function loadAll() {
      if (!storageAvailable) return memoryFallback.slice();
      try {
        const raw = window.localStorage.getItem(STORAGE_KEY);
        if (!raw) return [];
        return validateAndMigrateResults(raw, validSeasonNames, maxItems);
      } catch (_) {
        return memoryFallback.slice();
      }
    }

    function saveAll(list) {
      const clean = validateAndMigrateResults(list.slice(0, maxItems), validSeasonNames, maxItems);
      memoryFallback = clean;
      if (storageAvailable) {
        try {
          window.localStorage.setItem(STORAGE_KEY, JSON.stringify(clean));
        } catch (_) {
          storageAvailable = false;
        }
      }
      return clean;
    }

    function addEntry(entry) {
      const curr = loadAll();
      const next = [entry].concat(curr).slice(0, maxItems);
      return saveAll(next);
    }

    return {
      isPersistent: () => storageAvailable,
      loadAll,
      saveAll,
      addEntry,
      clearAll: () => saveAll([])
    };
  }

  // ---------------------------------------------------------------------------
  // F8: Closet Audit Wardrobe Gaps Calculator
  // ---------------------------------------------------------------------------
  function computeClosetGaps(auditedItems, seasonObj, closeDe2000) {
    const thr = Number(closeDe2000 ?? 12.0);
    const core = seasonObj.core_colors || [];
    const itemLabs = (auditedItems || []).map((it) => GC.hexToLab(it.hex));
    return core.filter((sw) => {
      if (itemLabs.length === 0) return true;
      const swLab = GC.hexToLab(sw.hex);
      for (let i = 0; i < itemLabs.length; i++) {
        if (GC.ciede2000Lab(swLab, itemLabs[i]) <= thr) return false;
      }
      return true;
    });
  }

  // ---------------------------------------------------------------------------
  // Module 1: Guided 4-Dimension Assessment (Honest Uncertainty & Inclusive Rules)
  // ---------------------------------------------------------------------------
  const SEASON_PROFILES_16 = [
    { name: 'True Spring', u: ['warm'], d: ['light', 'medium'], c: ['clear'], k: ['medium'] },
    { name: 'Warm Spring', u: ['warm'], d: ['medium'], c: ['medium', 'clear'], k: ['medium'] },
    { name: 'Light Spring', u: ['warm', 'neutral'], d: ['light'], c: ['medium', 'clear'], k: ['low'] },
    { name: 'Bright Spring', u: ['warm', 'neutral', 'olive'], d: ['light', 'medium', 'deep'], c: ['clear'], k: ['high'] },
    { name: 'True Summer', u: ['cool'], d: ['light', 'medium'], c: ['soft'], k: ['medium'] },
    { name: 'Cool Summer', u: ['cool'], d: ['medium'], c: ['medium', 'soft'], k: ['medium'] },
    { name: 'Light Summer', u: ['cool', 'neutral'], d: ['light'], c: ['soft', 'medium'], k: ['low'] },
    { name: 'Soft Summer', u: ['cool', 'neutral', 'olive'], d: ['light', 'medium'], c: ['soft'], k: ['low', 'medium'] },
    { name: 'True Autumn', u: ['warm'], d: ['medium', 'deep'], c: ['soft', 'medium'], k: ['medium'] },
    { name: 'Warm Autumn', u: ['warm'], d: ['medium'], c: ['medium', 'soft'], k: ['medium'] },
    { name: 'Soft Autumn', u: ['warm', 'neutral', 'olive'], d: ['light', 'medium'], c: ['soft'], k: ['low', 'medium'] },
    { name: 'Deep Autumn', u: ['warm', 'neutral', 'olive'], d: ['deep', 'medium'], c: ['medium'], k: ['high', 'medium'] },
    { name: 'True Winter', u: ['cool'], d: ['medium', 'deep'], c: ['clear'], k: ['high'] },
    { name: 'Cool Winter', u: ['cool'], d: ['medium', 'deep'], c: ['clear', 'medium'], k: ['high', 'medium'] },
    { name: 'Bright Winter', u: ['cool', 'neutral', 'olive'], d: ['light', 'medium', 'deep'], c: ['clear'], k: ['high'] },
    { name: 'Deep Winter', u: ['cool', 'neutral', 'olive'], d: ['deep', 'medium'], c: ['medium', 'clear'], k: ['high', 'medium'] }
  ];

  function assessFourDimensions(inputs) {
    const inp = inputs || {};
    const u = inp.undertone || 'unsure';
    const d = inp.depth || 'unsure';
    const c = inp.chroma || 'unsure';
    const k = inp.contrast || 'unsure';

    const answered = [u, d, c, k].filter((v) => v && v !== 'unsure').length;
    const scored = SEASON_PROFILES_16.map((sp) => {
      let pts = 0;
      if (u !== 'unsure') {
        if (sp.u.indexOf(u) >= 0) pts += (sp.u[0] === u ? 3.5 : 2.5);
        else if (u === 'olive' && sp.u.indexOf('neutral') >= 0) pts += 2.2;
      }
      if (d !== 'unsure' && sp.d.indexOf(d) >= 0) pts += (sp.d[0] === d ? 2.2 : 1.5);
      if (c !== 'unsure' && sp.c.indexOf(c) >= 0) pts += (sp.c[0] === c ? 3.0 : 1.8);
      if (k !== 'unsure' && sp.k.indexOf(k) >= 0) pts += (sp.k[0] === k ? 2.0 : 1.3);
      return { name: sp.name, score: Number(pts.toFixed(2)) };
    });
    scored.sort((a, b) => b.score - a.score);

    const top1 = scored[0];
    const top2 = scored[1];
    const top3 = scored[2];
    const margin = Number((top1.score - top2.score).toFixed(2));

    if (answered <= 1) {
      return {
        uncertain: true,
        confidence: 'Close call',
        primarySeason: null,
        alternativeSeason: null,
        candidates: [top1.name, top2.name],
        rankedTop3: [top1.name, top2.name, top3.name],
        explanation: 'Evidence is insufficient to suggest a single season because fewer than two visual traits were observed clearly.',
        nextStep: 'Start with Tab 1 (Undertone & Metals) and Tab 2 (Inclusive Calibration) near indirect window daylight, then compare two candidates side by side in Tab 5 (Settle It).'
      };
    }

    const isClose = answered === 2 || margin < 1.1 || u === 'olive';
    const conf = (!isClose && answered === 4 && margin >= 1.8) ? 'Clear' : (isClose ? 'Close call' : 'Leaning');
    const oliveNote = u === 'olive'
      ? ' Olive overtones can harmonise with either warm-neutral or cool-neutral palettes depending on clarity and contrast, so comparing both candidates in daylight is essential.'
      : '';

    return {
      uncertain: conf === 'Close call',
      confidence: conf,
      primarySeason: top1.name,
      alternativeSeason: top2.name,
      candidates: [top1.name, top2.name],
      rankedTop3: [top1.name, top2.name, top3.name],
      explanation: conf === 'Close call'
        ? `Your selected cues sit right on the boundary between ${top1.name} and ${top2.name} (margin ${margin}). Rather than forcing one exact label, treat both as your working shortlist.${oliveNote}`
        : `Your combination of ${u} undertone, ${d} value, ${c} clarity, and ${k} contrast aligns most closely with ${top1.name}, with ${top2.name} as your closest sister direction.${oliveNote}`,
      nextStep: `Load ${top1.name} vs. ${top2.name} in Tab 5 (Settle It) and confirm with two real tops near an open daylight window.`
    };
  }

  // ---------------------------------------------------------------------------
  // Module 3: Garment Image Patch Quality & Buy-or-Skip Decision Support
  // ---------------------------------------------------------------------------
  function analyzeImagePatchQuality(rgbaData, width, height, cx, cy, patchPx) {
    const warnings = [];
    if (!rgbaData || !width || !height) {
      return { sufficient: false, meanL: 0, spreadDe: 0, warnings: ['No image loaded yet.'] };
    }
    if (width < 80 || height < 80) {
      warnings.push('Image resolution is very small; compression blocks may shift the sampled colour.');
    }
    const half = Math.floor((patchPx || 7) / 2);
    const x0 = Math.max(0, Math.round(cx) - half);
    const x1 = Math.min(width - 1, Math.round(cx) + half);
    const y0 = Math.max(0, Math.round(cy) - half);
    const y1 = Math.min(height - 1, Math.round(cy) + half);
    const labs = [];
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) {
        const idx = (y * width + x) * 4;
        if (rgbaData[idx + 3] < 32) continue;
        labs.push(GC.rgbToLab([rgbaData[idx], rgbaData[idx + 1], rgbaData[idx + 2]]));
      }
    }
    if (labs.length === 0) {
      return { sufficient: false, meanL: 0, spreadDe: 0, warnings: ['Sampled area is transparent — tap a solid fabric area.'] };
    }
    let lSum = 0, aSum = 0, bSum = 0;
    for (let i = 0; i < labs.length; i++) {
      lSum += labs[i][0]; aSum += labs[i][1]; bSum += labs[i][2];
    }
    const meanLab = [lSum / labs.length, aSum / labs.length, bSum / labs.length];
    let maxDe = 0;
    for (let j = 0; j < labs.length; j++) {
      const d = GC.ciede2000Lab(meanLab, labs[j]);
      if (d > maxDe) maxDe = d;
    }
    if (meanLab[0] < 13) {
      warnings.push('Sampled patch is very dark (L* < 13). Deep shadow folds can hide true navy, espresso, or black undertone.');
    } else if (meanLab[0] > 95) {
      warnings.push('Sampled patch is near pure white (L* > 95). Studio glare or background bleed can wash out subtle cream or icy tints.');
    }
    if (maxDe > 14) {
      warnings.push('High colour variation inside patch (print, stripe, heavy weave, or shadow edge). Nudge crosshair onto a smooth mid-tone fabric area.');
    }
    return {
      sufficient: warnings.length === 0 || (meanLab[0] >= 8 && meanLab[0] <= 98),
      meanL: Number(meanLab[0].toFixed(1)),
      spreadDe: Number(maxDe.toFixed(1)),
      warnings
    };
  }

  function getCategoryStylingAdvice(classification, category, seasonObj) {
    const cat = category || 'top';
    const nearFace = ['top', 'dress', 'outerwear', 'accessory', 'jewellery'].indexOf(cat) >= 0;
    const n0 = (seasonObj && seasonObj.power_neutrals && seasonObj.power_neutrals[0]) ? seasonObj.power_neutrals[0].name : 'a power neutral';
    const c0 = (seasonObj && seasonObj.core_colors && seasonObj.core_colors[0]) ? seasonObj.core_colors[0].name : 'a core shade';
    if (classification === 'In your palette') {
      return nearFace
        ? `Great face-framing choice for ${cat}: wear right at the neckline or pair with ${n0} for an easy capsule outfit.`
        : `Harmonious ${cat} colour: coordinates effortlessly with ${n0} layers and ${c0} tops.`;
    }
    if (classification === 'Close') {
      return nearFace
        ? `Workable near-palette ${cat}: soften any slight undertone difference with your best jewellery metal or a ${n0} layer.`
        : `Very easy ${cat} match: sitting away from your face makes minor shade differences virtually unnoticeable.`;
    }
    return nearFace
      ? `Test carefully for a ${cat} worn near your chin: open the neckline or add a scarf, collar, or layer in ${c0} or ${n0}.`
      : `Low-risk placement for ${cat}: because bottoms, shoes, and bags sit away from your face, you can wear this easily below a ${c0} or ${n0} top.`;
  }

  function evaluateBuyOrSkip(params) {
    const p = params || {};
    const cls = p.classification || 'Close';
    const cat = p.category || 'top';
    const nearFace = ['top', 'dress', 'outerwear', 'jewellery'].indexOf(cat) >= 0;
    const price = (typeof p.price === 'number' && isFinite(p.price) && p.price >= 0) ? p.price : null;
    const budget = (typeof p.budget === 'number' && isFinite(p.budget) && p.budget > 0) ? p.budget : null;
    const outfits = p.outfits || '1to2'; // '3plus' | '1to2' | '0'
    const lifestyle = p.lifestyle || 'occasional'; // 'high' | 'occasional' | 'rare'
    const hex = p.hex || '#808080';
    const wardrobeItems = Array.isArray(p.wardrobeItems) ? p.wardrobeItems.filter((x) => x && x.owned !== false) : [];

    let score = 0;
    const factors = [];

    // 1. Colour compatibility
    if (cls === 'In your palette') {
      score += 3;
      factors.push('Colour fit: In your palette (+strong match for your saved direction).');
    } else if (cls === 'Close') {
      score += 2;
      factors.push('Colour fit: Close neighbour shade (easy to pair, especially with your neutrals).');
    } else if (!nearFace) {
      score += 1;
      factors.push(`Colour fit: Outside core palette, but low facial impact for ${cat} worn away from the collarbone.`);
    } else {
      score -= 2;
      factors.push(`Colour fit: ${cls} on a face-framing ${cat} — requires a scarf or collar buffer.`);
    }

    // 2. Existing wardrobe overlap & gap check
    const sampleLab = HEX6_RE.test(hex) ? GC.hexToLab(hex) : [50, 0, 0];
    const sameCat = wardrobeItems.filter((w) => w.category === cat);
    const overlaps = sameCat.filter((w) => w.colourHex && HEX6_RE.test(w.colourHex) && GC.ciede2000Lab(sampleLab, GC.hexToLab(w.colourHex)) <= 10.0);

    if (overlaps.length > 0) {
      score -= 2;
      factors.push(`Wardrobe overlap: You already own ${overlaps.length} similar ${cat} item(s) (${overlaps.slice(0, 2).map((o) => o.name).join(', ')}).`);
    } else if (sameCat.length === 0 && wardrobeItems.length > 0) {
      score += 2;
      factors.push(`Wardrobe gap: Fills an open ${cat} category in your recorded closet.`);
    } else {
      score += 1;
      factors.push('Wardrobe overlap: No near-duplicate colour detected in your recorded items.');
    }

    // 3. Versatility / multiple outfits
    if (outfits === '3plus') {
      score += 2;
      factors.push('Versatility: Pairs with at least 3 items you already own.');
    } else if (outfits === '1to2') {
      score += 0;
      factors.push('Versatility: Forms 1–2 outfits right now; check if it needs extra purchases to wear.');
    } else {
      score -= 2;
      factors.push('Versatility: Orphan item risk — cannot yet form a complete outfit with what you own.');
    }

    // 4. Lifestyle suitability
    if (lifestyle === 'high') {
      score += 2;
      factors.push('Lifestyle: Fits your regular weekly routine and comfort needs.');
    } else if (lifestyle === 'occasional') {
      score += 0;
      factors.push('Lifestyle: Occasional wear — best kept within a modest spend.');
    } else {
      score -= 2;
      factors.push('Lifestyle: Rarely needed for your actual calendar.');
    }

    // 5. Budget fit
    if (price !== null && budget !== null) {
      if (price > budget) {
        score -= 3;
        factors.push(`Budget: Item price (${price.toFixed(2)}) exceeds your set budget (${budget.toFixed(2)}).`);
      } else if (price <= budget * 0.5) {
        score += 1;
        factors.push(`Budget: Comfortably within your set budget (${price.toFixed(2)} of ${budget.toFixed(2)}).`);
      } else {
        factors.push(`Budget: Within your set budget (${price.toFixed(2)} of ${budget.toFixed(2)}), using a notable share.`);
      }
    }

    const recommendation = score >= 4
      ? 'Good potential purchase'
      : (score >= 1 ? 'Consider before purchasing' : 'Probably unnecessary right now');

    return {
      recommendation,
      score,
      factors,
      overlapItems: overlaps,
      disclaimer: 'Decision-support guide based on the inputs you selected — not an objective purchase rule or financial promise. Your own preference always comes first.'
    };
  }

  return {
    STORAGE_KEY,
    APP_VERSION,
    computePatchLinearMean,
    evaluateReferencePatch,
    applyLinearGainsToRgba,
    evaluateLightingSpread,
    buildPromptOne,
    rankSeasonsForColour,
    validateAndMigrateResults,
    createResultsStore,
    computeClosetGaps,
    assessFourDimensions,
    analyzeImagePatchQuality,
    getCategoryStylingAdvice,
    evaluateBuyOrSkip
  };
});
