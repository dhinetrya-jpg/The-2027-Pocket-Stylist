/* F8 Closet Audit Web Worker — Deterministic Seeded Lab k-means (No network, no storage) */
'use strict';

importScripts('./color_science.js');

self.onmessage = function (ev) {
  const msg = ev.data || {};
  if (msg.type !== 'CLUSTER_GARMENT') return;
  try {
    const rgba = msg.rgba; // Uint8ClampedArray of centre-cropped downscaled image
    const k = msg.k || 3;
    const seed = msg.seed || 20270512;
    const nearWhiteL = msg.nearWhiteL || 95.0;

    const labPixels = [];
    // Sample every pixel (e.g. 102x102 = ~10,404 pixels -> < 4 ms in JS!)
    for (let i = 0; i < rgba.length; i += 4) {
      if (rgba[i + 3] < 32) continue; // skip transparent pixels
      labPixels.push(self.GlowColor.rgbToLab([rgba[i], rgba[i + 1], rgba[i + 2]]));
    }
    const domLab = self.GlowColor.extractDominantGarmentLab(labPixels, k, seed, nearWhiteL);
    const domHex = self.GlowColor.labToHex(domLab);
    self.postMessage({ id: msg.id, ok: true, hex: domHex, lab: domLab });
  } catch (err) {
    self.postMessage({ id: msg.id, ok: false, error: String(err && err.message ? err.message : err) });
  }
};
