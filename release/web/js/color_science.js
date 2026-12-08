/* Shared Colour Science Library (Browser + Node/Test Twin of tools/color_science.py) */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.GlowColor = factory();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const CIE_EPSILON = 216.0 / 24389.0;
  const CIE_KAPPA = 24389.0 / 27.0;
  const D65_XN = 0.95047;
  const D65_YN = 1.00000;
  const D65_ZN = 1.08883;
  const P25_7 = 6103515625.0;
  const DEG2RAD = Math.PI / 180.0;
  const RAD2DEG = 180.0 / Math.PI;

  function hexToRgb(hexStr) {
    const h = String(hexStr || '').trim().replace(/^#/, '');
    if (h.length !== 6) throw new Error('Invalid 6-digit hex: ' + hexStr);
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }

  function rgbToHex(rgb) {
    const clamp8 = (v) => Math.max(0, Math.min(255, Math.round(v)));
    return '#' + [rgb[0], rgb[1], rgb[2]].map((c) => clamp8(c).toString(16).padStart(2, '0').toUpperCase()).join('');
  }

  function srgbChannelToLinear(c8) {
    const v = Math.max(0.0, Math.min(255.0, Number(c8))) / 255.0;
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  }

  function linearChannelToSrgb(lin) {
    const u = Math.max(0.0, Math.min(1.0, Number(lin)));
    const v = u <= 0.0031308 ? 12.92 * u : 1.055 * Math.pow(u, 1.0 / 2.4) - 0.055;
    return Math.max(0, Math.min(255, Math.round(v * 255.0)));
  }

  function srgbToLinearRgb(rgb) {
    return [srgbChannelToLinear(rgb[0]), srgbChannelToLinear(rgb[1]), srgbChannelToLinear(rgb[2])];
  }

  function linearRgbToSrgb(linRgb) {
    return [linearChannelToSrgb(linRgb[0]), linearChannelToSrgb(linRgb[1]), linearChannelToSrgb(linRgb[2])];
  }

  function linearRgbToXyz(linRgb) {
    const r = linRgb[0], g = linRgb[1], b = linRgb[2];
    return [
      r * 0.4124564 + g * 0.3575761 + b * 0.1804375,
      r * 0.2126729 + g * 0.7151522 + b * 0.0721750,
      r * 0.0193339 + g * 0.1191920 + b * 0.9503041
    ];
  }

  function xyzToLinearRgb(xyz) {
    const x = xyz[0], y = xyz[1], z = xyz[2];
    return [
      x * 3.2404542 + y * -1.5371385 + z * -0.4985314,
      x * -0.9692660 + y * 1.8760108 + z * 0.0415560,
      x * 0.0556434 + y * -0.2040259 + z * 1.0572252
    ];
  }

  function xyzToLab(xyz) {
    const xr = xyz[0] / D65_XN;
    const yr = xyz[1] / D65_YN;
    const zr = xyz[2] / D65_ZN;
    const f = (t) => (t > CIE_EPSILON ? Math.cbrt(t) : (CIE_KAPPA * t + 16.0) / 116.0);
    const fx = f(xr), fy = f(yr), fz = f(zr);
    return [116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)];
  }

  function labToXyz(lab) {
    const L = lab[0], a = lab[1], b = lab[2];
    const fy = (L + 16.0) / 116.0;
    const fx = a / 500.0 + fy;
    const fz = fy - b / 200.0;
    const fx3 = fx * fx * fx;
    const fz3 = fz * fz * fz;
    const xr = fx3 > CIE_EPSILON ? fx3 : (116.0 * fx - 16.0) / CIE_KAPPA;
    const yr = L > CIE_KAPPA * CIE_EPSILON ? Math.pow((L + 16.0) / 116.0, 3) : L / CIE_KAPPA;
    const zr = fz3 > CIE_EPSILON ? fz3 : (116.0 * fz - 16.0) / CIE_KAPPA;
    return [xr * D65_XN, yr * D65_YN, zr * D65_ZN];
  }

  function rgbToLab(rgb) {
    return xyzToLab(linearRgbToXyz(srgbToLinearRgb(rgb)));
  }

  function labToRgb(lab) {
    return linearRgbToSrgb(xyzToLinearRgb(labToXyz(lab)));
  }

  function hexToLab(hexStr) {
    return rgbToLab(hexToRgb(hexStr));
  }

  function labToHex(lab) {
    return rgbToHex(labToRgb(lab));
  }

  function labToLch(lab) {
    const L = lab[0], a = lab[1], b = lab[2];
    const C = Math.hypot(a, b);
    const h = C < 1e-9 ? 0.0 : ((Math.atan2(b, a) * RAD2DEG) % 360.0 + 360.0) % 360.0;
    return [L, C, h];
  }

  function deltaECie76Lab(lab1, lab2) {
    const dL = lab1[0] - lab2[0], da = lab1[1] - lab2[1], db = lab1[2] - lab2[2];
    return Math.sqrt(dL * dL + da * da + db * db);
  }

  function deltaECie76(hex1, hex2) {
    return deltaECie76Lab(hexToLab(hex1), hexToLab(hex2));
  }

  function ciede2000Lab(lab1, lab2, kL, kC, kH) {
    kL = kL || 1.0; kC = kC || 1.0; kH = kH || 1.0;
    const L1 = lab1[0], a1 = lab1[1], b1 = lab1[2];
    const L2 = lab2[0], a2 = lab2[1], b2 = lab2[2];

    const C1 = Math.hypot(a1, b1);
    const C2 = Math.hypot(a2, b2);
    const CBar = (C1 + C2) / 2.0;
    const cBar7 = Math.pow(CBar, 7);
    const G = 0.5 * (1.0 - Math.sqrt(cBar7 / (cBar7 + P25_7)));

    const a1p = (1.0 + G) * a1;
    const a2p = (1.0 + G) * a2;
    const C1p = Math.hypot(a1p, b1);
    const C2p = Math.hypot(a2p, b2);

    const h1p = (a1p === 0.0 && b1 === 0.0) ? 0.0 : ((Math.atan2(b1, a1p) * RAD2DEG) % 360.0 + 360.0) % 360.0;
    const h2p = (a2p === 0.0 && b2 === 0.0) ? 0.0 : ((Math.atan2(b2, a2p) * RAD2DEG) % 360.0 + 360.0) % 360.0;

    const dLp = L2 - L1;
    const dCp = C2p - C1p;
    let dhp = 0.0;
    if (C1p * C2p !== 0.0) {
      const diff = h2p - h1p;
      if (Math.abs(diff) <= 180.0) dhp = diff;
      else if (diff > 180.0) dhp = diff - 360.0;
      else dhp = diff + 360.0;
    }
    const dHp = 2.0 * Math.sqrt(C1p * C2p) * Math.sin((dhp / 2.0) * DEG2RAD);

    const LpBar = (L1 + L2) / 2.0;
    const CpBar = (C1p + C2p) / 2.0;
    let hpBar = h1p + h2p;
    if (C1p * C2p !== 0.0) {
      const adiff = Math.abs(h1p - h2p);
      const hsum = h1p + h2p;
      if (adiff <= 180.0) hpBar = hsum / 2.0;
      else if (hsum < 360.0) hpBar = (hsum + 360.0) / 2.0;
      else hpBar = (hsum - 360.0) / 2.0;
    }

    const T = 1.0
      - 0.17 * Math.cos((hpBar - 30.0) * DEG2RAD)
      + 0.24 * Math.cos((2.0 * hpBar) * DEG2RAD)
      + 0.32 * Math.cos((3.0 * hpBar + 6.0) * DEG2RAD)
      - 0.20 * Math.cos((4.0 * hpBar - 63.0) * DEG2RAD);

    const dTheta = 30.0 * Math.exp(-Math.pow((hpBar - 275.0) / 25.0, 2));
    const cpBar7 = Math.pow(CpBar, 7);
    const RC = 2.0 * Math.sqrt(cpBar7 / (cpBar7 + P25_7));
    const lm50Sq = Math.pow(LpBar - 50.0, 2);
    const SL = 1.0 + (0.015 * lm50Sq) / Math.sqrt(20.0 + lm50Sq);
    const SC = 1.0 + 0.045 * CpBar;
    const SH = 1.0 + 0.015 * CpBar * T;
    const RT = -Math.sin(2.0 * dTheta * DEG2RAD) * RC;

    const tL = dLp / (kL * SL);
    const tC = dCp / (kC * SC);
    const tH = dHp / (kH * SH);
    return Math.sqrt(tL * tL + tC * tC + tH * tH + RT * tC * tH);
  }

  function deltaECiede2000(hex1, hex2) {
    return ciede2000Lab(hexToLab(hex1), hexToLab(hex2));
  }

  function classifyColourMatch(sampleLab, seasonObj, thresholds) {
    const nonCaution = []
      .concat(seasonObj.core_colors || [])
      .concat(seasonObj.extended_core_colors || [])
      .concat(seasonObj.accent_colors || [])
      .concat(seasonObj.power_neutrals || []);
    const caution = seasonObj.caution_colors || seasonObj.avoid_colors || [];

    let bestNc = nonCaution[0], dNc = Infinity;
    for (let i = 0; i < nonCaution.length; i++) {
      const d = ciede2000Lab(sampleLab, hexToLab(nonCaution[i].hex));
      if (d < dNc) { dNc = d; bestNc = nonCaution[i]; }
    }
    let bestC = null, dC = Infinity;
    for (let j = 0; j < caution.length; j++) {
      const d = ciede2000Lab(sampleLab, hexToLab(caution[j].hex));
      if (d < dC) { dC = d; bestC = caution[j]; }
    }

    const cautThr = Number(thresholds.caution_de2000 ?? 8.0);
    const inThr = Number(thresholds.match_in_de2000 ?? 6.0);
    const closeThr = Number(thresholds.match_close_de2000 ?? 12.0);

    if (bestC && dC <= cautThr && dC < dNc) {
      return {
        classification: 'Style with caution',
        icon: '⚠',
        nearest: bestC,
        distance: Number(dC.toFixed(2)),
        advice: 'Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.'
      };
    }
    if (dNc <= inThr) {
      return {
        classification: 'In your palette',
        icon: '✓',
        nearest: bestNc,
        distance: Number(dNc.toFixed(2)),
        advice: 'Strong match for tops, knitwear, scarves, and collars right near your face.'
      };
    }
    if (dNc <= closeThr) {
      return {
        classification: 'Close',
        icon: '≈',
        nearest: bestNc,
        distance: Number(dNc.toFixed(2)),
        advice: 'Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.'
      };
    }
    return {
      classification: 'Outside',
      icon: '○',
      nearest: bestNc,
      distance: Number(dNc.toFixed(2)),
      advice: 'Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.'
    };
  }

  function scoreSettleIt(votesArray) {
    // votesArray elements: 'A' | 'B' | 'tie'
    let countA = 0, countB = 0, countTie = 0;
    for (let i = 0; i < votesArray.length; i++) {
      if (votesArray[i] === 'A') countA++;
      else if (votesArray[i] === 'B') countB++;
      else countTie++;
    }
    const diff = Math.abs(countA - countB);
    if (diff >= 2) {
      return {
        leader: countA > countB ? 'A' : 'B',
        confidence: 'Clear',
        votes: { A: countA, B: countB, tie: countTie }
      };
    }
    if (diff === 1) {
      return {
        leader: countA > countB ? 'A' : 'B',
        confidence: 'Leaning',
        votes: { A: countA, B: countB, tie: countTie }
      };
    }
    return {
      leader: 'tie',
      confidence: 'Close call',
      votes: { A: countA, B: countB, tie: countTie }
    };
  }

  // Seeded Mulberry32 PRNG + deterministic CIE Lab k-means (used by F8 Closet Audit & unit tests)
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function extractDominantGarmentLab(labPixels, k, seed, nearWhiteL) {
    k = k || 3;
    seed = seed || 20270512;
    nearWhiteL = nearWhiteL || 95.0;
    if (!labPixels || labPixels.length === 0) return [50, 0, 0];
    const rng = mulberry32(seed);
    const centroids = [];
    for (let c = 0; c < k; c++) {
      const idx = Math.floor(rng() * labPixels.length);
      centroids.push([labPixels[idx][0], labPixels[idx][1], labPixels[idx][2]]);
    }
    const counts = new Array(k).fill(0);
    for (let iter = 0; iter < 12; iter++) {
      const sums = Array.from({ length: k }, () => [0, 0, 0]);
      counts.fill(0);
      for (let i = 0; i < labPixels.length; i++) {
        const p = labPixels[i];
        let bestK = 0, bestD = Infinity;
        for (let c = 0; c < k; c++) {
          const dL = p[0] - centroids[c][0], da = p[1] - centroids[c][1], db = p[2] - centroids[c][2];
          const d2 = dL * dL + da * da + db * db;
          if (d2 < bestD) { bestD = d2; bestK = c; }
        }
        sums[bestK][0] += p[0]; sums[bestK][1] += p[1]; sums[bestK][2] += p[2];
        counts[bestK]++;
      }
      for (let c = 0; c < k; c++) {
        if (counts[c] > 0) {
          centroids[c] = [sums[c][0] / counts[c], sums[c][1] / counts[c], sums[c][2] / counts[c]];
        }
      }
    }
    const clusters = centroids.map((lab, idx) => ({ lab, count: counts[idx] })).filter((x) => x.count > 0);
    clusters.sort((x, y) => y.count - x.count);
    const nonWhite = clusters.filter((x) => x.lab[0] <= nearWhiteL);
    return (nonWhite.length > 0 ? nonWhite[0] : clusters[0]).lab;
  }

  return {
    hexToRgb,
    rgbToHex,
    srgbChannelToLinear,
    linearChannelToSrgb,
    srgbToLinearRgb,
    linearRgbToSrgb,
    linearRgbToXyz,
    xyzToLinearRgb,
    xyzToLab,
    labToXyz,
    rgbToLab,
    labToRgb,
    hexToLab,
    labToHex,
    labToLch,
    deltaECie76Lab,
    deltaECie76,
    ciede2000Lab,
    deltaECiede2000,
    classifyColourMatch,
    scoreSettleIt,
    mulberry32,
    extractDominantGarmentLab
  };
});
