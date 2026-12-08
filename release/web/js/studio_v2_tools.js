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
    computeClosetGaps
  };
});
