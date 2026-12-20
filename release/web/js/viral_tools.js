/* Viral USP Pack v1 Pure Logic Library (Browser window.GlowViral + Node CommonJS)
 * Covers: Consistency Check (Trust Score), Drape Reveal 9:16 Timeline & Recorder Mime Selection,
 * Compare-Season Picker, WCAG 4.5:1 Contrast Text Picker, and Colour Passport Helpers.
 * Privacy guarantee: zero network calls, zero DOM/storage writes of image data.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(require('./color_science.js'));
  } else {
    root.GlowViral = factory(root.GlowColor);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function (GC) {
  'use strict';

  const CONSISTENCY_KEY = 'glowup.v3.consistency';
  const FORBIDDEN_IMG_RE = /data:image\/|blob:|base64,|JFIF|iVBORw0KGgo/i;
  const HEX6_RE = /^#[0-9A-Fa-f]{6}$/;

  const SEASONS16 = [
    'True Spring', 'Warm Spring', 'Light Spring', 'Bright Spring',
    'True Summer', 'Cool Summer', 'Light Summer', 'Soft Summer',
    'True Autumn', 'Warm Autumn', 'Soft Autumn', 'Deep Autumn',
    'True Winter', 'Cool Winter', 'Bright Winter', 'Deep Winter'
  ];

  const ALLOWED_LABELS = [
    'Stable',
    'Mostly stable',
    'Unstable — retake in daylight'
  ];

  const ALLOWED_CAST_LEVELS = ['unmeasured', 'low', 'medium', 'high', 'invalid'];

  const RECORDER_MIME_CANDIDATES = [
    'video/mp4;codecs=avc1.42E01E',
    'video/mp4',
    'video/webm;codecs=vp9',
    'video/webm;codecs=vp8',
    'video/webm'
  ];

  function isObj(v) {
    return v !== null && typeof v === 'object' && !Array.isArray(v);
  }

  function seasonFamily(seasonName) {
    const s = String(seasonName || '').trim();
    const parts = s.split(/\s+/);
    const fam = parts[parts.length - 1];
    return ['Spring', 'Summer', 'Autumn', 'Winter'].indexOf(fam) >= 0 ? fam : '';
  }

  function seasonSlug(seasonName) {
    return String(seasonName || 'season')
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '') || 'season';
  }

  function seasonHashtag(seasonName) {
    return '#' + String(seasonName || 'Season').replace(/[^A-Za-z0-9]+/g, '');
  }

  function relativeLuminance(hexStr) {
    const lin = GC.srgbToLinearRgb(GC.hexToRgb(hexStr));
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  }

  function wcagContrast(hexA, hexB) {
    const y1 = relativeLuminance(hexA);
    const y2 = relativeLuminance(hexB);
    const hi = Math.max(y1, y2);
    const lo = Math.min(y1, y2);
    return (hi + 0.05) / (lo + 0.05);
  }

  /**
   * Returns a high-contrast editorial text colour (#1E1E1E, #FAF7F2, #FFFFFF, or #000000)
   * mathematically guaranteed >= 4.5:1 WCAG contrast against any 6-digit sRGB background hex.
   */
  function pickTextColour(bgHex) {
    const bg = HEX6_RE.test(String(bgHex || '').trim()) ? String(bgHex).trim() : '#FAF7F2';
    const cInk = wcagContrast(bg, '#1E1E1E');
    if (cInk >= 4.5) return '#1E1E1E';
    const cCream = wcagContrast(bg, '#FAF7F2');
    if (cCream >= 4.5) return '#FAF7F2';
    const cWhite = wcagContrast(bg, '#FFFFFF');
    if (cWhite >= 4.5) return '#FFFFFF';
    const cBlack = wcagContrast(bg, '#000000');
    return cBlack >= cWhite ? '#000000' : '#FFFFFF';
  }

  function mixHex(hexA, hexB, weightB) {
    const wB = Math.max(0, Math.min(1, Number(weightB ?? 0.85)));
    const wA = 1 - wB;
    const a = GC.hexToRgb(hexA);
    const b = GC.hexToRgb(hexB);
    return GC.rgbToHex([
      a[0] * wA + b[0] * wB,
      a[1] * wA + b[1] * wB,
      a[2] * wA + b[2] * wB
    ]);
  }

  function generatePassportCode(rngFn) {
    const rnd = typeof rngFn === 'function' ? rngFn : Math.random;
    const chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    let out = 'CGS-';
    for (let i = 0; i < 6; i++) {
      out += chars.charAt(Math.floor(Math.max(0, Math.min(0.999999, rnd())) * chars.length));
    }
    return out;
  }

  /**
   * Feature B: Consistency Check ("Trust Score") pure calculation (§3.3).
   * slots: Array of 2..3 { label, season, family?, lab:[L,a,b], castLevel?, castFixApplied? }
   */
  function computeTrustScore(slots, thresholds, activeSeasonName) {
    if (!Array.isArray(slots)) throw new Error('slots must be an array');
    const cleanSlots = slots.filter((s) => isObj(s) && SEASONS16.indexOf(s.season) >= 0 && Array.isArray(s.lab) && s.lab.length === 3);
    if (cleanSlots.length < 2 || cleanSlots.length > 3) {
      throw new Error('computeTrustScore requires 2 or 3 completed lighting slots');
    }
    const thr = isObj(thresholds) ? thresholds : {};
    const n = cleanSlots.length;

    const normSlots = cleanSlots.map((s, idx) => {
      const fam = seasonFamily(s.season);
      const lab = [
        Number(Number(s.lab[0]).toFixed(1)),
        Number(Number(s.lab[1]).toFixed(1)),
        Number(Number(s.lab[2]).toFixed(1))
      ];
      if (!lab.every(Number.isFinite)) throw new Error('slot lab values must be finite numbers');
      const cl = ALLOWED_CAST_LEVELS.indexOf(s.castLevel) >= 0 ? s.castLevel : 'unmeasured';
      return {
        label: String(s.label || ('Slot ' + (idx + 1))).trim().slice(0, 80) || ('Slot ' + (idx + 1)),
        season: s.season,
        family: fam,
        lab,
        castLevel: cl,
        castFixApplied: Boolean(s.castFixApplied)
      };
    });

    const famCounts = {};
    const seaCounts = {};
    const seaFirstIdx = {};
    normSlots.forEach((s, idx) => {
      famCounts[s.family] = (famCounts[s.family] || 0) + 1;
      seaCounts[s.season] = (seaCounts[s.season] || 0) + 1;
      if (seaFirstIdx[s.season] === undefined) seaFirstIdx[s.season] = idx;
    });

    const maxFam = Math.max.apply(null, Object.keys(famCounts).map((k) => famCounts[k]));
    const maxSea = Math.max.apply(null, Object.keys(seaCounts).map((k) => seaCounts[k]));
    const famRatio = maxFam / n;
    const seaRatio = maxSea / n;

    // Pairwise max ΔE2000 across slot Labs (matches studio_v2_tools.evaluateLightingSpread)
    let maxD = 0.0;
    for (let i = 0; i < normSlots.length; i++) {
      for (let j = i + 1; j < normSlots.length; j++) {
        const d = GC.ciede2000Lab(normSlots[i].lab, normSlots[j].lab);
        if (d > maxD) maxD = d;
      }
    }
    const spreadDe2000 = Number(maxD.toFixed(2));
    const stableMax = Number(thr.cast_stable_spread_de2000 ?? 4.0);

    let penalty = spreadDe2000 <= stableMax ? 0 : (spreadDe2000 <= 8.0 ? 10 : 25);
    if (n === 2) penalty += 10;

    const rawScore = Math.round(60 * famRatio + 40 * seaRatio - penalty);
    const trustScore = Math.max(0, Math.min(100, rawScore));
    const label = trustScore >= 80
      ? 'Stable'
      : (trustScore >= 55 ? 'Mostly stable' : 'Unstable — retake in daylight');

    const tiedSeasons = Object.keys(seaCounts).filter((s) => seaCounts[s] === maxSea);
    let stableSeason = tiedSeasons[0];
    if (activeSeasonName && tiedSeasons.indexOf(activeSeasonName) >= 0) {
      stableSeason = activeSeasonName;
    } else {
      tiedSeasons.sort((a, b) => seaFirstIdx[a] - seaFirstIdx[b]);
      stableSeason = tiedSeasons[0];
    }

    return {
      schemaVersion: 1,
      slots: normSlots,
      n,
      familyAgreement: Number(famRatio.toFixed(3)),
      seasonAgreement: Number(seaRatio.toFixed(3)),
      spreadDe2000,
      trustScore,
      label,
      stableSeason
    };
  }

  function validateConsistency(raw) {
    const errors = [];
    if (!isObj(raw)) return { ok: false, errors: ['consistency record must be an object'] };
    let serialized = '';
    try { serialized = JSON.stringify(raw); } catch (_) { return { ok: false, errors: ['unserializable object'] }; }
    if (FORBIDDEN_IMG_RE.test(serialized)) {
      return { ok: false, errors: ['image data is never accepted in consistency storage'] };
    }

    const topAllowed = [
      'schemaVersion', 'createdAt', 'slots', 'n', 'familyAgreement',
      'seasonAgreement', 'spreadDe2000', 'trustScore', 'label', 'stableSeason'
    ];
    Object.keys(raw).forEach((k) => {
      if (topAllowed.indexOf(k) < 0) errors.push('unknown key: ' + k);
    });
    if (raw.schemaVersion !== 1) errors.push('schemaVersion must be 1');
    if (typeof raw.createdAt !== 'string' || !raw.createdAt.trim() || raw.createdAt.length > 40) {
      errors.push('createdAt must be an ISO string');
    }
    if (raw.n !== 2 && raw.n !== 3) errors.push('n must be 2 or 3');
    if (!Array.isArray(raw.slots) || raw.slots.length !== raw.n) {
      errors.push('slots length must match n (2..3)');
    } else {
      const slotAllowed = ['label', 'season', 'family', 'lab', 'castLevel', 'castFixApplied'];
      raw.slots.forEach((sl, idx) => {
        if (!isObj(sl)) { errors.push('slot ' + idx + ' must be object'); return; }
        Object.keys(sl).forEach((sk) => {
          if (slotAllowed.indexOf(sk) < 0) errors.push('unknown slot key: ' + sk);
        });
        if (typeof sl.label !== 'string' || !sl.label.trim() || sl.label.length > 80) {
          errors.push('slot ' + idx + ' invalid label');
        }
        if (SEASONS16.indexOf(sl.season) < 0) errors.push('slot ' + idx + ' invalid season');
        if (sl.family !== seasonFamily(sl.season)) errors.push('slot ' + idx + ' family mismatch');
        if (!Array.isArray(sl.lab) || sl.lab.length !== 3 || !sl.lab.every((v) => typeof v === 'number' && isFinite(v))) {
          errors.push('slot ' + idx + ' lab must be 3 finite numbers');
        } else if (sl.lab[0] < -1 || sl.lab[0] > 105 || Math.abs(sl.lab[1]) > 130 || Math.abs(sl.lab[2]) > 130) {
          errors.push('slot ' + idx + ' lab out of CIE range');
        }
        if (ALLOWED_CAST_LEVELS.indexOf(sl.castLevel) < 0) errors.push('slot ' + idx + ' invalid castLevel');
        if (typeof sl.castFixApplied !== 'boolean') errors.push('slot ' + idx + ' castFixApplied must be boolean');
      });
    }

    if (typeof raw.familyAgreement !== 'number' || raw.familyAgreement < 0 || raw.familyAgreement > 1) {
      errors.push('familyAgreement out of range 0..1');
    }
    if (typeof raw.seasonAgreement !== 'number' || raw.seasonAgreement < 0 || raw.seasonAgreement > 1) {
      errors.push('seasonAgreement out of range 0..1');
    }
    if (typeof raw.spreadDe2000 !== 'number' || !isFinite(raw.spreadDe2000) || raw.spreadDe2000 < 0 || raw.spreadDe2000 > 200) {
      errors.push('spreadDe2000 out of range');
    }
    if (typeof raw.trustScore !== 'number' || !Number.isInteger(raw.trustScore) || raw.trustScore < 0 || raw.trustScore > 100) {
      errors.push('trustScore must be integer 0..100');
    }
    if (ALLOWED_LABELS.indexOf(raw.label) < 0) errors.push('invalid trust label');
    if (SEASONS16.indexOf(raw.stableSeason) < 0) errors.push('invalid stableSeason');

    if (errors.length) return { ok: false, errors };
    const clean = JSON.parse(serialized);
    clean.slots.forEach((sl) => {
      sl.lab = [
        Number(Number(sl.lab[0]).toFixed(1)),
        Number(Number(sl.lab[1]).toFixed(1)),
        Number(Number(sl.lab[2]).toFixed(1))
      ];
    });
    return { ok: true, value: clean };
  }

  /**
   * Feature A: Choose the most contrasting comparison season by max ΔE2000
   * between mean core palette CIE Lab coordinates (§4.2).
   */
  function meanCoreLab(seasonObj) {
    const core = (seasonObj && Array.isArray(seasonObj.core_colors) && seasonObj.core_colors.length)
      ? seasonObj.core_colors
      : [{ hex: '#808080' }];
    let sL = 0, sA = 0, sB = 0;
    for (let i = 0; i < core.length; i++) {
      const lab = GC.hexToLab(core[i].hex);
      sL += lab[0]; sA += lab[1]; sB += lab[2];
    }
    return [sL / core.length, sA / core.length, sB / core.length];
  }

  function pickCompareSeason(allSeasons, yourSeasonName) {
    if (!Array.isArray(allSeasons) || allSeasons.length < 2) return 'True Winter';
    const yours = allSeasons.find((s) => s && s.season_name === yourSeasonName) || allSeasons[0];
    const yourLab = meanCoreLab(yours);
    let bestName = null;
    let bestDe = -1;
    for (let i = 0; i < allSeasons.length; i++) {
      const cand = allSeasons[i];
      if (!cand || cand.season_name === yours.season_name) continue;
      const d = GC.ciede2000Lab(yourLab, meanCoreLab(cand));
      if (d > bestDe) {
        bestDe = d;
        bestName = cand.season_name;
      }
    }
    return bestName || allSeasons[0].season_name;
  }

  /**
   * Feature A: Pure MediaRecorder mime negotiation (§4.5).
   */
  function pickRecorderMime(isTypeSupportedFn) {
    if (typeof isTypeSupportedFn !== 'function') return null;
    for (let i = 0; i < RECORDER_MIME_CANDIDATES.length; i++) {
      const candidate = RECORDER_MIME_CANDIDATES[i];
      try {
        if (isTypeSupportedFn(candidate)) return candidate;
      } catch (_) {
        /* ignore browser exception on unsupported codec string */
      }
    }
    return null;
  }

  /**
   * Feature A: Deterministic 8000 ms @ 30 fps (240 frames) reveal timeline (§4.4).
   */
  function buildRevealTimeline(opts) {
    const o = isObj(opts) ? opts : {};
    const durationMs = Number(o.durationMs ?? 8000);
    const fps = Number(o.fps ?? 30);
    const scale = durationMs / 8000;
    const r = (ms) => Math.round(ms * scale);
    const scenes = [
      { id: 'title', startMs: 0, endMs: r(1200) },
      { id: 'alternating', startMs: r(1200), endMs: r(4200), stepMs: Math.max(100, r(600)) },
      { id: 'split', startMs: r(4200), endMs: r(5800) },
      { id: 'reveal', startMs: r(5800), endMs: r(7200) },
      { id: 'outro', startMs: r(7200), endMs: durationMs }
    ];
    const totalFrames = Math.round((durationMs / 1000) * fps);

    function sceneAt(ms) {
      const t = Math.max(0, Math.min(durationMs - 1, Number(ms) || 0));
      for (let i = 0; i < scenes.length; i++) {
        const sc = scenes[i];
        if (t >= sc.startMs && t < sc.endMs) {
          let altIndex = 0;
          let side = 'yours';
          if (sc.id === 'alternating') {
            altIndex = Math.floor((t - sc.startMs) / sc.stepMs);
            side = (altIndex % 2 === 0) ? 'compare' : 'yours';
          }
          return {
            id: sc.id,
            startMs: sc.startMs,
            endMs: sc.endMs,
            localProgress: (t - sc.startMs) / Math.max(1, sc.endMs - sc.startMs),
            altIndex,
            side
          };
        }
      }
      return { id: 'outro', startMs: scenes[4].startMs, endMs: durationMs, localProgress: 1, altIndex: 0, side: 'yours' };
    }

    return { durationMs, fps, totalFrames, scenes, sceneAt };
  }

  function validateArchetypes(archMap) {
    const errors = [];
    if (!isObj(archMap)) return { ok: false, errors: ['archetypes must be an object'] };
    const keys = Object.keys(archMap);
    if (keys.length !== 16) errors.push('expected 16 archetypes, got ' + keys.length);
    SEASONS16.forEach((s) => {
      const entry = archMap[s];
      if (!isObj(entry)) { errors.push('missing archetype for ' + s); return; }
      if (typeof entry.title !== 'string' || !entry.title.trim() || entry.title.length > 24) {
        errors.push(s + ': title must be 1..24 chars (got ' + (entry.title ? entry.title.length : 0) + ')');
      }
      if (typeof entry.line !== 'string' || !entry.line.trim() || entry.line.length > 70) {
        errors.push(s + ': line must be 1..70 chars (got ' + (entry.line ? entry.line.length : 0) + ')');
      }
    });
    return errors.length ? { ok: false, errors } : { ok: true };
  }

  /**
   * Feature C: Shared 1080x1350 (4:5) & 1080x1920 (9:16) Colour Passport Canvas Renderer (§5).
   */
  function renderColourPassportCanvas(cv, params) {
    const p = isObj(params) ? params : {};
    const size = p.size === '1080x1920' ? '1080x1920' : '1080x1350';
    const W = 1080;
    const H = size === '1080x1920' ? 1920 : 1350;
    const tall = H === 1920;
    cv.width = W;
    cv.height = H;
    const ctx = cv.getContext('2d');

    const seasonObj = p.seasonObj || { season_name: 'True Spring', core_colors: [{ name: 'Coral', hex: '#FF6F61' }], power_neutrals: [], best_metals: ['Gold'] };
    const sName = seasonObj.season_name;
    const core = Array.isArray(seasonObj.core_colors) && seasonObj.core_colors.length ? seasonObj.core_colors : [{ name: 'Coral', hex: '#FF6F61' }];
    const sig6 = core.slice(0, 6);
    const neutrals4 = (seasonObj.power_neutrals || seasonObj.neutrals || core).slice(0, 4);
    const powerCol = sig6[0];

    const bgHex = mixHex(powerCol.hex, '#FAF7F2', 0.85);
    const inkHex = pickTextColour(bgHex);
    const subHex = wcagContrast(bgHex, '#4A423B') >= 4.5 ? '#4A423B' : inkHex;

    ctx.fillStyle = bgHex;
    ctx.fillRect(0, 0, W, H);

    // Editorial double gold frame
    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 5;
    ctx.strokeRect(36, 36, W - 72, H - 72);
    ctx.lineWidth = 1.5;
    ctx.strokeRect(50, 50, W - 100, H - 100);

    const padX = 84;
    let y = tall ? 118 : 102;

    // Brand + edition & Passport header
    const brandLine = String(p.brandUpper || 'CAPSULE GLOW STUDIO') + ' · ' + String(p.editionUpper || '2027 EDITION');
    ctx.fillStyle = subHex;
    ctx.font = '700 22px "DM Sans", sans-serif';
    ctx.fillText(brandLine, padX, y);

    y += tall ? 46 : 38;
    ctx.fillStyle = inkHex;
    ctx.font = '700 30px "DM Sans", sans-serif';
    ctx.fillText('COLOUR PASSPORT', padX, y);

    const passNo = generatePassportCode();
    const dNow = new Date();
    const localDate = dNow.getFullYear() + '-' + String(dNow.getMonth() + 1).padStart(2, '0') + '-' + String(dNow.getDate()).padStart(2, '0');
    y += 32;
    ctx.fillStyle = subHex;
    ctx.font = '600 20px "DM Sans", sans-serif';
    ctx.fillText('Passport No. ' + passNo + '   ·   Issued ' + localDate, padX, y);

    // Optional circular user photo crop (top-right, only when explicitly ticked & loaded)
    if (p.photoImage) {
      const cx = W - 166;
      const cy = tall ? 168 : 150;
      const r = 68;
      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.closePath();
      ctx.clip();
      const iw = p.photoImage.naturalWidth || p.photoImage.width || 200;
      const ih = p.photoImage.naturalHeight || p.photoImage.height || 200;
      const side = Math.min(iw, ih);
      ctx.drawImage(p.photoImage, (iw - side) / 2, (ih - side) / 2, side, side, cx - r, cy - r, r * 2, r * 2);
      ctx.restore();
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.stroke();
    }

    // Gold rule
    y += tall ? 30 : 24;
    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(padX, y);
    ctx.lineTo(W - padX, y);
    ctx.stroke();

    // Season Name + Runner-up / Confidence
    y += tall ? 84 : 72;
    ctx.fillStyle = inkHex;
    ctx.font = '700 ' + (tall ? '76px' : '66px') + ' "Playfair Display", Georgia, serif';
    ctx.fillText(sName, padX, y, W - padX * 2);

    const runnerUp = p.runnerUp || seasonObj.runner_up || 'Sister Season';
    const conf = p.confidence || 'Leaning';
    y += tall ? 42 : 36;
    ctx.fillStyle = subHex;
    ctx.font = '600 24px "DM Sans", sans-serif';
    ctx.fillText('Runner-up: ' + runnerUp + '  ·  ' + conf, padX, y, W - padX * 2);

    // Trust Score chip
    y += tall ? 34 : 26;
    const cons = p.consistency;
    const trustTxt = (cons && typeof cons.trustScore === 'number')
      ? ('Trust Score: ' + cons.trustScore + '/100 · ' + cons.label)
      : 'Consistency: not checked yet';
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(padX, y, 520, 48);
    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 2;
    ctx.strokeRect(padX, y, 520, 48);
    ctx.fillStyle = '#1E1E1E';
    ctx.font = '700 21px "DM Sans", sans-serif';
    ctx.fillText(trustTxt, padX + 18, y + 32, 484);

    // Archetype block
    const arch = (p.archetypes && p.archetypes[sName]) || { title: 'The Signature Edit', line: 'Personalised seasonal palette harmony.' };
    y += tall ? 92 : 76;
    ctx.fillStyle = inkHex;
    ctx.font = 'italic 600 ' + (tall ? '38px' : '32px') + ' "Playfair Display", Georgia, serif';
    ctx.fillText(arch.title, padX, y, W - padX * 2);
    y += tall ? 36 : 30;
    ctx.fillStyle = subHex;
    ctx.font = '500 22px "DM Sans", sans-serif';
    ctx.fillText(arch.line, padX, y, W - padX * 2);

    // Signature 6 Swatches (3 x 2 grid)
    y += tall ? 52 : 40;
    ctx.fillStyle = inkHex;
    ctx.font = '700 22px "DM Sans", sans-serif';
    ctx.fillText('SIGNATURE 6 SHADES', padX, y);
    y += 16;
    const colW = 286;
    const swH = tall ? 118 : 84;
    const rowStep = tall ? 182 : 140;
    sig6.forEach((sw, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const sx = padX + col * (colW + 26);
      const sy = y + row * rowStep;
      ctx.fillStyle = sw.hex;
      ctx.fillRect(sx, sy, colW, swH);
      ctx.strokeStyle = 'rgba(30,30,30,0.22)';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(sx, sy, colW, swH);
      ctx.fillStyle = inkHex;
      ctx.font = '700 20px "DM Sans", sans-serif';
      ctx.fillText(sw.name, sx, sy + swH + 26, colW);
      ctx.fillStyle = subHex;
      ctx.font = '500 18px "DM Sans", sans-serif';
      ctx.fillText(sw.hex.toUpperCase(), sx, sy + swH + 48, colW);
    });

    y += rowStep * 2 + (tall ? 28 : 12);

    // 4 Neutrals row
    ctx.fillStyle = inkHex;
    ctx.font = '700 22px "DM Sans", sans-serif';
    ctx.fillText('4 CORE NEUTRALS', padX, y);
    y += 16;
    const nW = 212;
    const nH = tall ? 86 : 60;
    neutrals4.forEach((nw, i) => {
      const nx = padX + i * (nW + 21);
      ctx.fillStyle = nw.hex;
      ctx.fillRect(nx, y, nW, nH);
      ctx.strokeStyle = 'rgba(30,30,30,0.22)';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(nx, y, nW, nH);
      ctx.fillStyle = inkHex;
      ctx.font = '700 18px "DM Sans", sans-serif';
      ctx.fillText(nw.name, nx, y + nH + 24, nW);
      ctx.fillStyle = subHex;
      ctx.font = '500 17px "DM Sans", sans-serif';
      ctx.fillText(nw.hex.toUpperCase(), nx, y + nH + 44, nW);
    });

    y += nH + (tall ? 92 : 76);

    // Power colour + Best metal summary card
    const boxH = tall ? 156 : 114;
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(padX, y, W - padX * 2, boxH);
    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 2;
    ctx.strokeRect(padX, y, W - padX * 2, boxH);

    ctx.fillStyle = powerCol.hex;
    ctx.fillRect(padX + 20, y + 20, boxH - 40, boxH - 40);
    ctx.strokeStyle = '#1E1E1E';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(padX + 20, y + 20, boxH - 40, boxH - 40);

    const metalsList = (p.metals && p.metals.length) ? p.metals.slice(0, 2).join(' · ') : (seasonObj.best_metals || ['Gold']).slice(0, 2).join(' · ');
    const txX = padX + boxH;
    ctx.fillStyle = '#1E1E1E';
    ctx.font = '700 22px "DM Sans", sans-serif';
    ctx.fillText('POWER COLOUR: ' + powerCol.name + ' (' + powerCol.hex.toUpperCase() + ')', txX, y + (tall ? 58 : 46), W - txX - padX - 18);
    ctx.fillStyle = '#4A423B';
    ctx.font = '600 21px "DM Sans", sans-serif';
    ctx.fillText('BEST METALS: ' + metalsList, txX, y + (tall ? 104 : 84), W - txX - padX - 18);

    // Footer
    const footY = H - (tall ? 78 : 66);
    ctx.fillStyle = subHex;
    ctx.font = '600 21px "DM Sans", sans-serif';
    ctx.fillText('Made on-device · capsule glow   |   #CapsuleGlow ' + seasonHashtag(sName), padX, footY, W - padX * 2);

    return { width: W, height: H, passportCode: passNo, issueDate: localDate };
  }

  /**
   * Feature A: Draw a single 1080x1920 frame of the 9:16 Drape Reveal Video / Fallback PNGs (§4.4).
   */
  function drawRadialDrapeWheel(ctx, cx, cy, radius, colours, angleOffset) {
    const arr = (colours && colours.length) ? colours : [{ hex: '#C8A97E' }];
    const n = 8;
    const baseRot = Number(angleOffset || 0);
    for (let i = 0; i < n; i++) {
      const a1 = baseRot + (i * 2 * Math.PI / n) - Math.PI / 2;
      const a2 = baseRot + ((i + 1) * 2 * Math.PI / n) - Math.PI / 2;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, radius, a1, a2);
      ctx.closePath();
      ctx.fillStyle = arr[i % arr.length].hex;
      ctx.fill();
    }
  }

  function drawFaceCircleOnReveal(ctx, imgSource, cx, cy, faceR, privacyCrop) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, faceR, 0, Math.PI * 2);
    ctx.closePath();
    ctx.clip();

    ctx.fillStyle = '#F3ECE2';
    ctx.fillRect(cx - faceR, cy - faceR, faceR * 2, faceR * 2);

    if (imgSource) {
      const iw = imgSource.width || imgSource.naturalWidth || 400;
      const ih = imgSource.height || imgSource.naturalHeight || 400;
      const side = Math.min(iw, ih);
      ctx.drawImage(imgSource, (iw - side) / 2, (ih - side) / 2, side, side, cx - faceR, cy - faceR, faceR * 2, faceR * 2);
    }

    if (privacyCrop) {
      // Mask upper 45% of face region so only lower face, jawline, lips & neck are shown (§4.3)
      const maskH = faceR * 2 * 0.45;
      ctx.fillStyle = '#FAF7F2';
      ctx.fillRect(cx - faceR, cy - faceR, faceR * 2, maskH);
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(cx - faceR, cy - faceR + maskH);
      ctx.lineTo(cx + faceR, cy - faceR + maskH);
      ctx.stroke();
      ctx.fillStyle = '#4A423B';
      ctx.font = '700 28px "DM Sans", sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('PRIVACY CROP', cx, cy - faceR + maskH - 28);
      ctx.textAlign = 'start';
    }
    ctx.restore();

    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.arc(cx, cy, faceR, 0, Math.PI * 2);
    ctx.stroke();
  }

  function renderRevealFrame(ctx, elapsedMs, timeline, opts) {
    const W = 1080;
    const H = 1920;
    const sc = timeline.sceneAt(elapsedMs);
    const yourS = opts.yourSeason;
    const compS = opts.compareSeason;
    const your4 = (yourS.core_colors || []).slice(0, 4);
    const comp4 = (compS.core_colors || []).slice(0, 4);
    const rot = (Number(elapsedMs) || 0) * 0.00055;

    ctx.fillStyle = '#FAF7F2';
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#C8A97E';
    ctx.lineWidth = 6;
    ctx.strokeRect(32, 32, W - 64, H - 64);

    if (sc.id === 'title') {
      const pulse = 340 + Math.sin((elapsedMs / 1200) * Math.PI) * 18;
      drawRadialDrapeWheel(ctx, W / 2, 760, pulse, your4.concat(comp4), rot);
      ctx.fillStyle = '#FAF7F2';
      ctx.beginPath();
      ctx.arc(W / 2, 760, 175, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 5;
      ctx.stroke();

      ctx.fillStyle = '#4A423B';
      ctx.font = '700 30px "DM Sans", sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(String(opts.brandUpper || 'CAPSULE GLOW STUDIO') + ' · ON-DEVICE DRAPE TEST', W / 2, 320);

      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 82px "Playfair Display", Georgia, serif';
      ctx.fillText('Which colour', W / 2, 1240);
      ctx.fillText('is mine?', W / 2, 1340);

      ctx.fillStyle = '#4A423B';
      ctx.font = '600 32px "DM Sans", sans-serif';
      ctx.fillText('Compare two palettes side by side', W / 2, 1440);
      ctx.textAlign = 'start';
    } else if (sc.id === 'alternating') {
      const isYours = sc.side === 'yours';
      const activeCols = isYours ? your4 : comp4;
      const singleSw = activeCols[sc.altIndex % Math.max(1, activeCols.length)];
      const stageCx = W / 2;
      const stageCy = 880;

      ctx.save();
      ctx.beginPath();
      ctx.roundRect ? ctx.roundRect(84, 340, W - 168, 1080, 36) : ctx.rect(84, 340, W - 168, 1080);
      ctx.clip();
      drawRadialDrapeWheel(ctx, stageCx, stageCy, 660, [singleSw, activeCols[(sc.altIndex + 1) % activeCols.length]], rot);
      ctx.restore();

      drawFaceCircleOnReveal(ctx, opts.photoSource, stageCx, stageCy, 280, Boolean(opts.privacyCrop));

      // Header prompt + active chip
      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 54px "Playfair Display", Georgia, serif';
      ctx.textAlign = 'center';
      ctx.fillText('Watch the jawline & lip clarity', W / 2, 210);

      const chipBg = isYours ? '#1E1E1E' : '#EAE2D6';
      const chipFg = pickTextColour(chipBg);
      ctx.fillStyle = chipBg;
      ctx.fillRect(240, 1490, 600, 96);
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 4;
      ctx.strokeRect(240, 1490, 600, 96);
      ctx.fillStyle = chipFg;
      ctx.font = '700 38px "DM Sans", sans-serif';
      ctx.fillText(isYours ? 'Your colour' : 'Compare colour', W / 2, 1552);

      ctx.fillStyle = '#4A423B';
      ctx.font = '600 30px "DM Sans", sans-serif';
      ctx.fillText(singleSw.name + ' · ' + singleSw.hex.toUpperCase(), W / 2, 1650);
      ctx.textAlign = 'start';
    } else if (sc.id === 'split') {
      const stageCy = 880;
      // Left half: Compare colour
      ctx.save();
      ctx.beginPath();
      ctx.rect(74, 320, (W - 148) / 2, 1100);
      ctx.clip();
      drawRadialDrapeWheel(ctx, W / 2, stageCy, 680, comp4, -rot);
      ctx.restore();

      // Right half: Your colour
      ctx.save();
      ctx.beginPath();
      ctx.rect(W / 2, 320, (W - 148) / 2, 1100);
      ctx.clip();
      drawRadialDrapeWheel(ctx, W / 2, stageCy, 680, your4, rot);
      ctx.restore();

      // Center vertical gold divider
      ctx.strokeStyle = '#FAF7F2';
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(W / 2, 320);
      ctx.lineTo(W / 2, 1420);
      ctx.stroke();

      drawFaceCircleOnReveal(ctx, opts.photoSource, W / 2, stageCy, 285, Boolean(opts.privacyCrop));

      ctx.textAlign = 'center';
      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 56px "Playfair Display", Georgia, serif';
      ctx.fillText('Side-by-Side Split Drape', W / 2, 210);

      ctx.fillStyle = '#EAE2D6';
      ctx.fillRect(84, 1475, 420, 88);
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 3;
      ctx.strokeRect(84, 1475, 420, 88);
      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 32px "DM Sans", sans-serif';
      ctx.fillText('Compare colour', 294, 1530);

      ctx.fillStyle = '#1E1E1E';
      ctx.fillRect(576, 1475, 420, 88);
      ctx.strokeStyle = '#C8A97E';
      ctx.strokeRect(576, 1475, 420, 88);
      ctx.fillStyle = '#FAF7F2';
      ctx.fillText('Your colour', 786, 1530);
      ctx.textAlign = 'start';
    } else if (sc.id === 'reveal') {
      const stageCy = opts.showSwatches ? 650 : 780;
      const stageH = opts.showSwatches ? 760 : 940;
      ctx.save();
      ctx.beginPath();
      ctx.rect(84, 260, W - 168, stageH);
      ctx.clip();
      drawRadialDrapeWheel(ctx, W / 2, stageCy, 640, (yourS.core_colors || your4).slice(0, 8), rot);
      ctx.restore();

      drawFaceCircleOnReveal(ctx, opts.photoSource, W / 2, stageCy, opts.showSwatches ? 235 : 275, Boolean(opts.privacyCrop));

      ctx.textAlign = 'center';
      ctx.fillStyle = '#4A423B';
      ctx.font = '700 30px "DM Sans", sans-serif';
      ctx.fillText('MORE HARMONIOUS DIRECTION', W / 2, 190);

      const cardY = opts.showSwatches ? 1065 : 1280;
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(84, cardY, W - 168, 220);
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 4;
      ctx.strokeRect(84, cardY, W - 168, 220);

      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 68px "Playfair Display", Georgia, serif';
      ctx.fillText(opts.showSeasonName !== false ? yourS.season_name : 'My Signature Palette', W / 2, cardY + 108, W - 220);
      ctx.fillStyle = '#4A423B';
      ctx.font = '600 30px "DM Sans", sans-serif';
      ctx.fillText('Your colour harmony · ' + (yourS.undertone || 'Balanced') + ' · ' + (yourS.chroma || 'Harmonised'), W / 2, cardY + 168, W - 220);
      ctx.textAlign = 'start';

      if (opts.showSwatches) {
        const sig6 = (yourS.core_colors || []).slice(0, 6);
        const swW = 286;
        sig6.forEach((sw, i) => {
          const col = i % 3;
          const row = Math.floor(i / 3);
          const sx = 84 + col * (swW + 27);
          const sy = 1325 + row * 240;
          ctx.fillStyle = sw.hex;
          ctx.fillRect(sx, sy, swW, 130);
          ctx.strokeStyle = '#1E1E1E';
          ctx.lineWidth = 1.5;
          ctx.strokeRect(sx, sy, swW, 130);
          ctx.fillStyle = '#1E1E1E';
          ctx.font = '700 28px "DM Sans", sans-serif';
          ctx.fillText(sw.name, sx, sy + 166, swW);
          ctx.fillStyle = '#4A423B';
          ctx.font = '600 28px "DM Sans", sans-serif';
          ctx.fillText(sw.hex.toUpperCase(), sx, sy + 202, swW);
        });
      }
    } else {
      // Outro (7200..8000 ms)
      drawRadialDrapeWheel(ctx, W / 2, 680, 360, (yourS.core_colors || your4).slice(0, 8), rot);
      ctx.fillStyle = '#FAF7F2';
      ctx.beginPath();
      ctx.arc(W / 2, 680, 175, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#C8A97E';
      ctx.lineWidth = 5;
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 64px "Playfair Display", Georgia, serif';
      ctx.fillText(String(opts.brandName || 'Capsule Glow Studio'), W / 2, 1180, W - 160);

      if (opts.showSeasonName !== false) {
        ctx.fillStyle = '#4A423B';
        ctx.font = '700 42px "DM Sans", sans-serif';
        ctx.fillText(yourS.season_name, W / 2, 1265);
      }

      ctx.fillStyle = '#1E1E1E';
      ctx.font = '700 34px "DM Sans", sans-serif';
      ctx.fillText('Made on-device · photo never uploaded', W / 2, 1375);

      ctx.fillStyle = '#4A423B';
      ctx.font = '700 34px "DM Sans", sans-serif';
      ctx.fillText('#CapsuleGlow ' + seasonHashtag(yourS.season_name), W / 2, 1455);
      ctx.textAlign = 'start';
    }

    // Subtle bottom timeline bar so every animation frame carries crisp motion
    const progW = Math.max(8, Math.min(W - 128, Math.round(((Number(elapsedMs) || 0) / timeline.durationMs) * (W - 128))));
    ctx.fillStyle = '#EAE2D6';
    ctx.fillRect(64, H - 56, W - 128, 12);
    ctx.fillStyle = '#C8A97E';
    ctx.fillRect(64, H - 56, progW, 12);
  }

  return {
    CONSISTENCY_KEY,
    SEASONS16,
    ALLOWED_LABELS,
    RECORDER_MIME_CANDIDATES,
    seasonFamily,
    seasonSlug,
    seasonHashtag,
    relativeLuminance,
    wcagContrast,
    pickTextColour,
    mixHex,
    generatePassportCode,
    computeTrustScore,
    validateConsistency,
    pickCompareSeason,
    pickRecorderMime,
    buildRevealTimeline,
    validateArchetypes,
    renderColourPassportCanvas,
    renderRevealFrame
  };
});
