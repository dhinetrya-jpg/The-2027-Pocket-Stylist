'use strict';
// Unit tests for dist/deploy_web/js/viral_tools.js & data/passport_archetypes.json
// Run: node --test tests/js/viral_tools.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const GV = require(path.join(ROOT, 'dist', 'deploy_web', 'js', 'viral_tools.js'));
const SEASONS = JSON.parse(fs.readFileSync(path.join(ROOT, 'master_16_seasons.json'), 'utf8'));
const ARCHETYPES = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'passport_archetypes.json'), 'utf8'));

test('computeTrustScore: 11 cases covering n=2/3, full/partial/zero agreement, spread boundaries 4.0 & 8.0, and ties', () => {
  const thr = { cast_stable_spread_de2000: 4.0 };

  // 1. 3 slots, identical season & identical Lab -> 60*1 + 40*1 - 0 = 100 Stable
  const c1 = GV.computeTrustScore([
    { label: 'Window', season: 'True Spring', lab: [65, 12, 20], castLevel: 'low', castFixApplied: true },
    { label: 'Room', season: 'True Spring', lab: [65, 12, 20], castLevel: 'low', castFixApplied: false },
    { label: 'Shade', season: 'True Spring', lab: [65, 12, 20], castLevel: 'low', castFixApplied: true }
  ], thr);
  assert.equal(c1.trustScore, 100);
  assert.equal(c1.label, 'Stable');
  assert.equal(c1.stableSeason, 'True Spring');

  // 2. 3 slots, same family (3/3), 2/3 exact season, low spread -> round(60 + 26.667) = 87 Stable
  const c2 = GV.computeTrustScore([
    { label: 'Window', season: 'Soft Autumn', lab: [62.1, 12.4, 18.9] },
    { label: 'Room', season: 'Soft Autumn', lab: [62.6, 12.2, 18.5] },
    { label: 'Shade', season: 'Warm Autumn', lab: [61.9, 12.7, 19.1] }
  ], thr);
  assert.equal(c2.trustScore, 87);
  assert.equal(c2.label, 'Stable');
  assert.equal(c2.stableSeason, 'Soft Autumn');

  // 3. n=2 slots, identical season & Lab -> 100 - 10 (2-slot penalty) = 90 Stable
  const c3 = GV.computeTrustScore([
    { label: 'Window', season: 'Cool Winter', lab: [60, 8, 10] },
    { label: 'Shade', season: 'Cool Winter', lab: [60, 8, 10] }
  ], thr);
  assert.equal(c3.n, 2);
  assert.equal(c3.trustScore, 90);
  assert.equal(c3.label, 'Stable');

  // 4. n=2 tie broken by activeSeasonName
  const c4 = GV.computeTrustScore([
    { label: 'Window', season: 'True Summer', lab: [64, 9, 11] },
    { label: 'Room', season: 'Cool Summer', lab: [64, 9, 11] }
  ], thr, 'Cool Summer');
  assert.equal(c4.stableSeason, 'Cool Summer');
  // 60*1 + 40*0.5 - 10 = 70 -> Mostly stable
  assert.equal(c4.trustScore, 70);
  assert.equal(c4.label, 'Mostly stable');

  // 5. n=3 3-way tie without matching activeSeasonName -> picks first slot season
  const c5 = GV.computeTrustScore([
    { label: 'S1', season: 'True Autumn', lab: [60, 14, 20] },
    { label: 'S2', season: 'Warm Autumn', lab: [60, 14, 20] },
    { label: 'S3', season: 'Deep Autumn', lab: [60, 14, 20] }
  ], thr, 'True Winter');
  assert.equal(c5.stableSeason, 'True Autumn');
  // 60*1 + 40*(1/3) = 73 -> Mostly stable
  assert.equal(c5.trustScore, 73);

  // 6. Spread boundary <= 4.0 (zero spread penalty) vs > 4.0 and <= 8.0 (-10 penalty)
  const c6Low = GV.computeTrustScore([
    { label: 'S1', season: 'True Winter', lab: [60.0, 10.0, 15.0] },
    { label: 'S2', season: 'True Winter', lab: [63.5, 10.0, 15.0] },
    { label: 'S3', season: 'True Winter', lab: [61.5, 10.0, 15.0] }
  ], { cast_stable_spread_de2000: 4.0 });
  assert.ok(c6Low.spreadDe2000 <= 4.0);
  assert.equal(c6Low.trustScore, 100);

  const c6Med = GV.computeTrustScore([
    { label: 'S1', season: 'True Winter', lab: [55.0, 10.0, 15.0] },
    { label: 'S2', season: 'True Winter', lab: [62.5, 10.0, 15.0] },
    { label: 'S3', season: 'True Winter', lab: [58.0, 10.0, 15.0] }
  ], { cast_stable_spread_de2000: 4.0 });
  assert.ok(c6Med.spreadDe2000 > 4.0 && c6Med.spreadDe2000 <= 8.0);
  assert.equal(c6Med.trustScore, 90);

  // 7. Exact custom threshold boundary == spreadDe2000 -> penalty 0
  const exactThr = c6Med.spreadDe2000;
  const c7Exact = GV.computeTrustScore([
    { label: 'S1', season: 'True Winter', lab: [55.0, 10.0, 15.0] },
    { label: 'S2', season: 'True Winter', lab: [62.5, 10.0, 15.0] },
    { label: 'S3', season: 'True Winter', lab: [58.0, 10.0, 15.0] }
  ], { cast_stable_spread_de2000: exactThr });
  assert.equal(c7Exact.trustScore, 100);

  // 8. Exact 8.0 boundary check via spread > 8.0 (-25 penalty)
  const c8High = GV.computeTrustScore([
    { label: 'S1', season: 'True Spring', lab: [45.0, 5.0, 5.0] },
    { label: 'S2', season: 'True Summer', lab: [72.0, 22.0, 30.0] },
    { label: 'S3', season: 'True Winter', lab: [58.0, 12.0, 15.0] }
  ], thr);
  assert.ok(c8High.spreadDe2000 > 8.0);
  // 3 different families (1/3) & 3 different seasons (1/3) -> round(20 + 13.33 - 25) = 8 -> Unstable
  assert.equal(c8High.trustScore, 8);
  assert.equal(c8High.label, 'Unstable — retake in daylight');

  // 9. Clamp floor at 0 when n=2 + 2 different families + high spread (30 + 20 - 25 - 10 = 15; or custom clamp check)
  const c9 = GV.computeTrustScore([
    { label: 'S1', season: 'Light Spring', lab: [40, 0, 0] },
    { label: 'S2', season: 'Deep Winter', lab: [80, 30, 35] }
  ], thr);
  assert.equal(c9.trustScore, 15);
  assert.equal(c9.label, 'Unstable — retake in daylight');

  // 10 & 11. Invalid slot count (< 2 or > 3) throws
  assert.throws(() => GV.computeTrustScore([{ label: 'Only1', season: 'True Spring', lab: [60, 10, 10] }], thr));
  assert.throws(() => GV.computeTrustScore([
    { label: '1', season: 'True Spring', lab: [60, 10, 10] },
    { label: '2', season: 'True Spring', lab: [60, 10, 10] },
    { label: '3', season: 'True Spring', lab: [60, 10, 10] },
    { label: '4', season: 'True Spring', lab: [60, 10, 10] }
  ], thr));
});

test('validateConsistency: accepts valid record and rejects unknown keys, bad seasons, and image strings', () => {
  const base = Object.assign({ createdAt: '2026-12-16T12:00:00Z' }, GV.computeTrustScore([
    { label: '1. Window daylight', season: 'Soft Autumn', lab: [62.14, 12.44, 18.89], castLevel: 'low', castFixApplied: true },
    { label: '2. Room light', season: 'Soft Autumn', lab: [62.5, 12.1, 18.6], castLevel: 'medium', castFixApplied: false }
  ], { cast_stable_spread_de2000: 4.0 }));

  const ok = GV.validateConsistency(base);
  assert.equal(ok.ok, true);
  assert.deepEqual(ok.value.slots[0].lab, [62.1, 12.4, 18.9]);

  // Unknown key rejected
  assert.equal(GV.validateConsistency(Object.assign({}, base, { extraKey: 1 })).ok, false);
  // Bad season rejected
  assert.equal(GV.validateConsistency(Object.assign({}, base, { stableSeason: 'Electric Neon' })).ok, false);
  // Image data rejected
  const withImg = JSON.parse(JSON.stringify(base));
  withImg.slots[0].label = 'data:image/png;base64,iVBORw0KGgoAAA';
  assert.equal(GV.validateConsistency(withImg).ok, false);
});

test('pickRecorderMime: negotiates MP4/WebM priority order and returns null when unsupported', () => {
  assert.equal(GV.pickRecorderMime(null), null);
  assert.equal(GV.pickRecorderMime(() => false), null);
  assert.equal(GV.pickRecorderMime((m) => m === 'video/webm'), 'video/webm');
  assert.equal(
    GV.pickRecorderMime((m) => m === 'video/webm;codecs=vp9' || m === 'video/webm'),
    'video/webm;codecs=vp9'
  );
  assert.equal(
    GV.pickRecorderMime(() => true),
    'video/mp4;codecs=avc1.42E01E'
  );
  assert.equal(
    GV.pickRecorderMime((m) => { if (m.includes('mp4')) throw new Error('codec err'); return m === 'video/webm;codecs=vp8'; }),
    'video/webm;codecs=vp8'
  );
});

test('buildRevealTimeline: exact 8000ms boundaries, 240 frames @ 30fps, and sceneAt transitions', () => {
  const tl = GV.buildRevealTimeline({ durationMs: 8000, fps: 30 });
  assert.equal(tl.durationMs, 8000);
  assert.equal(tl.fps, 30);
  assert.equal(tl.totalFrames, 240);
  assert.deepEqual(
    tl.scenes.map((s) => [s.id, s.startMs, s.endMs]),
    [
      ['title', 0, 1200],
      ['alternating', 1200, 4200],
      ['split', 4200, 5800],
      ['reveal', 5800, 7200],
      ['outro', 7200, 8000]
    ]
  );
  assert.equal(tl.sceneAt(0).id, 'title');
  assert.equal(tl.sceneAt(1200).side, 'compare');
  assert.equal(tl.sceneAt(1800).side, 'yours');
  assert.equal(tl.sceneAt(4500).id, 'split');
  assert.equal(tl.sceneAt(6000).id, 'reveal');
  assert.equal(tl.sceneAt(7999).id, 'outro');
});

test('pickCompareSeason: deterministic and never returns your own season across all 16 seasons', () => {
  for (const s of SEASONS) {
    const comp1 = GV.pickCompareSeason(SEASONS, s.season_name);
    const comp2 = GV.pickCompareSeason(SEASONS, s.season_name);
    assert.equal(comp1, comp2);
    assert.notEqual(comp1, s.season_name);
    assert.ok(GV.SEASONS16.includes(comp1));
  }
});

test('pickTextColour: WCAG contrast >= 4.5:1 across all 640 swatches and 85%-tinted Passport backgrounds', () => {
  let checked = 0;
  for (const s of SEASONS) {
    const allSw = [].concat(
      s.core_colors || [],
      s.extended_core_colors || [],
      s.accent_colors || [],
      s.power_neutrals || [],
      s.caution_colors || s.avoid_colors || []
    );
    for (const sw of allSw) {
      const fg1 = GV.pickTextColour(sw.hex);
      const ratio1 = GV.wcagContrast(sw.hex, fg1);
      assert.ok(ratio1 >= 4.5, `Contrast ${ratio1.toFixed(2)} < 4.5 on ${sw.hex} with ${fg1}`);

      const tinted = GV.mixHex(sw.hex, '#FAF7F2', 0.85);
      const fg2 = GV.pickTextColour(tinted);
      const ratio2 = GV.wcagContrast(tinted, fg2);
      assert.ok(ratio2 >= 4.5, `Tinted contrast ${ratio2.toFixed(2)} < 4.5 on ${tinted} with ${fg2}`);
      checked++;
    }
  }
  assert.equal(checked, 640);
});

test('passport_archetypes.json: 16 canonical seasons, lengths <= 24 / <= 70, and zero banned claim-linter words', () => {
  const res = GV.validateArchetypes(ARCHETYPES);
  assert.equal(res.ok, true, JSON.stringify(res.errors));
  const banned = /\b(guarantee[ds]?|accura(?:te|tely|cy)|diagnos(?:is|tic|e|ed)|avoid|sallow|washed out|free AI tools)\b|★/i;
  for (const k of GV.SEASONS16) {
    assert.equal(banned.test(ARCHETYPES[k].title), false, `Banned word in title for ${k}`);
    assert.equal(banned.test(ARCHETYPES[k].line), false, `Banned word in line for ${k}`);
  }
  const code = GV.generatePassportCode(() => 0.5);
  assert.match(code, /^CGS-[0-9A-Z]{6}$/);
});
