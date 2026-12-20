'use strict';
// Unit tests for dist/deploy_web/js/shared_store.js (run: node --test tests/js/shared_store.test.js)
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const GS = require(path.join(ROOT, 'dist', 'deploy_web', 'js', 'shared_store.js'));

function mockStorage(opts) {
  opts = opts || {};
  const m = new Map(Object.entries(opts.initial || {}));
  return {
    m,
    isPersistent: () => true,
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { if (opts.failWrites) throw new Error('quota'); m.set(k, v); },
    removeItem: (k) => { m.delete(k); }
  };
}
let tick = 0;
function newStore(storage) {
  return GS.createSharedStore({ storage, now: () => '2026-12-08T10:00:' + String(tick++ % 60).padStart(2, '0') + 'Z', idGen: (p) => p + '-' + (tick++) });
}
const V2_RESULT = {
  schemaVersion: 2, id: 'res-1', createdAt: '2026-12-01T00:00:00Z', appVersion: '2.0.0', season: 'Soft Autumn', runnerUp: 'Soft Summer',
  confidence: 'Leaning', method: 'manual', candidates: ['Soft Autumn', 'Soft Summer'], votes: { A: 1, B: 0, tie: 0 },
  lighting: 'Window daylight', castFixApplied: false, sampledHex: null, note: ''
};

test('season list matches master_16_seasons.json exactly', () => {
  const master = JSON.parse(fs.readFileSync(path.join(ROOT, 'master_16_seasons.json'), 'utf8'));
  assert.deepEqual(GS.SEASONS16, master.map((s) => s.season_name));
});

test('storage keys: v3 keys are new and the v2 key is unchanged', () => {
  assert.equal(GS.PROFILE_KEY, 'glowup.v3.profile');
  assert.equal(GS.WARDROBE_KEY, 'glowup.v3.wardrobe');
  assert.equal(GS.RESULTS_KEY, 'glowup.v2.results');
});

test('empty store: no profile, empty wardrobe, nothing written by loading', () => {
  const st = mockStorage();
  const s = newStore(st);
  assert.equal(s.loadProfile().status, 'empty');
  assert.equal(s.loadWardrobe().status, 'empty');
  assert.equal(st.m.size, 0);
});

test('profile update creates profile, validates, and persists across a new store instance', () => {
  const st = mockStorage();
  const r = newStore(st).updateProfile({ colour: { undertone: 'olive', depth: 'medium' }, budget: { currency: 'GBP', amount: 250 } });
  assert.equal(r.ok, true);
  const again = newStore(st).loadProfile();
  assert.equal(again.status, 'ok');
  assert.equal(again.profile.colour.undertone, 'olive');
  assert.equal(again.profile.budget.amount, 250);
  assert.equal(again.profile.colour.primarySeason, null); // nothing invented
});

test('profile rejects invalid values and does not save them', () => {
  const st = mockStorage();
  const s = newStore(st);
  s.updateProfile({ colour: { undertone: 'warm' } });
  const before = st.m.get(GS.PROFILE_KEY);
  for (const bad of [
    { colour: { primarySeason: 'Neon Spring' } },
    { colour: { undertone: 'purple' } },
    { budget: { currency: 'pounds' } },
    { budget: { amount: -5 } },
    { style: { preferredStyles: new Array(9).fill('x') } },
    { fit: { notes: 'x'.repeat(501) } },
    { colour: { bogus: 1 } },
    { notAsection: {} }
  ]) {
    assert.equal(s.updateProfile(bad).ok, false, JSON.stringify(bad));
  }
  assert.equal(st.m.get(GS.PROFILE_KEY), before);
});

test('profile rejects image data anywhere', () => {
  const s = newStore(mockStorage());
  assert.equal(s.updateProfile({ fit: { notes: 'data:image/png;base64,AAAA' } }).ok, false);
  assert.equal(s.updateProfile({ wardrobe: { notes: 'see blob:xyz' } }).ok, false);
});

test('corrupt profile JSON: reported, backed up, then replaced only on explicit update', () => {
  const st = mockStorage({ initial: { [GS.PROFILE_KEY]: '{not json' } });
  const s = newStore(st);
  const l = s.loadProfile();
  assert.equal(l.status, 'corrupt');
  assert.equal(st.m.get(GS.PROFILE_KEY + '.corrupt-backup'), '{not json');
  assert.equal(st.m.get(GS.PROFILE_KEY), '{not json'); // load does not overwrite
  assert.equal(s.updateProfile({ colour: { depth: 'deep' } }).ok, true);
  assert.equal(st.m.get(GS.PROFILE_KEY + '.corrupt-backup'), '{not json'); // backup kept
});

test('newer-version profile is never overwritten', () => {
  const future = JSON.stringify({ schemaVersion: 99, profileId: 'x', mystery: true });
  const st = mockStorage({ initial: { [GS.PROFILE_KEY]: future } });
  const s = newStore(st);
  assert.equal(s.loadProfile().status, 'newer_version');
  assert.equal(s.updateProfile({ colour: { depth: 'deep' } }).ok, false);
  assert.equal(st.m.get(GS.PROFILE_KEY), future);
});

test('invalid-but-parseable profile is backed up and reported', () => {
  const bad = JSON.stringify({ schemaVersion: 1, profileId: 'p', createdAt: 'a', updatedAt: 'b', extra: 1 });
  const st = mockStorage({ initial: { [GS.PROFILE_KEY]: bad } });
  const l = newStore(st).loadProfile();
  assert.equal(l.status, 'invalid');
  assert.equal(st.m.get(GS.PROFILE_KEY + '.corrupt-backup'), bad);
});

test('write failure (storage full) is reported, not thrown', () => {
  const r = newStore(mockStorage({ failWrites: true })).updateProfile({ colour: { depth: 'deep' } });
  assert.equal(r.ok, false);
  assert.deepEqual(r.errors, ['storage_write_failed']);
});

test('unavailable storage falls back to memory and says so', () => {
  const win = { get localStorage() { throw new Error('blocked'); } };
  const stg = GS.createStorage(win);
  assert.equal(stg.isPersistent(), false);
  const s = GS.createSharedStore({ storage: stg });
  assert.equal(s.updateProfile({ colour: { depth: 'light' } }).ok, true);
  assert.equal(s.loadProfile().profile.colour.depth, 'light');
  assert.equal(s.isPersistent(), false);
});

test('linkColourResult copies season data from glowup.v2.results and never writes that key', () => {
  const raw = JSON.stringify([V2_RESULT]);
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: raw } });
  const s = newStore(st);
  const r = s.linkColourResult('res-1');
  assert.equal(r.ok, true);
  assert.equal(r.profile.colour.primarySeason, 'Soft Autumn');
  assert.equal(r.profile.colour.alternativeSeason, 'Soft Summer');
  assert.equal(r.profile.colour.confidence, 'Leaning');
  assert.equal(st.m.get(GS.RESULTS_KEY), raw);
  assert.equal(s.linkColourResult('nope').ok, false);
});

test('colour results with unknown season or garbage are ignored on read', () => {
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: JSON.stringify([V2_RESULT, { id: 'x', season: 'Fake', confidence: 'Clear' }, 5, null]) } });
  assert.equal(newStore(st).readColourResults().length, 1);
  const st2 = mockStorage({ initial: { [GS.RESULTS_KEY]: 'garbage' } });
  assert.deepEqual(newStore(st2).readColourResults(), []);
});

test('wardrobe add/update/remove and persistence', () => {
  const st = mockStorage();
  const s = newStore(st);
  const a = s.addItem({ name: ' Navy blazer ', category: 'outerwear', price: '120', currency: 'gbp', wears: '10', colourHex: '#1a2b4c' });
  assert.equal(a.ok, true);
  assert.equal(a.item.price, 120);
  assert.equal(a.item.currency, 'GBP');
  assert.equal(a.item.colourHex, '#1A2B4C');
  assert.equal(a.item.name, 'Navy blazer');
  assert.equal(a.item.owned, true);
  const u = s.updateItem(a.item.id, { wears: 12, decision: 'keep' });
  assert.equal(u.ok, true);
  assert.equal(newStore(st).loadWardrobe().wardrobe.items[0].wears, 12);
  assert.equal(s.removeItem(a.item.id).ok, true);
  assert.equal(newStore(st).loadWardrobe().wardrobe.items.length, 0);
  assert.equal(s.removeItem('missing').ok, false);
  assert.equal(s.updateItem('missing', { wears: 1 }).ok, false);
  const b = s.addItem({ name: 'Tee', category: 'top' });
  assert.equal(s.updateItem(b.item.id, { bogus: 1 }).ok, false);
  assert.equal(s.updateItem(b.item.id, { price: 'abc' }).ok, false);
  assert.equal(newStore(st).loadWardrobe().wardrobe.items[0].price, null);
});

test('wardrobe rejects invalid inputs without saving', () => {
  const st = mockStorage();
  const s = newStore(st);
  for (const bad of [
    {}, { name: '' }, { name: 'x', category: 'hat' }, { name: 'x', price: 'abc' }, { name: 'x', price: -1 },
    { name: 'x', wears: 1.5 }, { name: 'x', wears: -2 }, { name: 'x', wears: 'many' }, { name: 'x', currency: 'US' },
    { name: 'x', colourHex: 'red' }, { name: 'x', lastWorn: '2026-02-30' }, { name: 'x', lastWorn: '12/08/2026' },
    { name: 'x', decision: 'burn' }, { name: 'x', owned: 'yes' }, { name: 'x', unknownField: 1 },
    { name: 'x'.repeat(61) }, { name: 'x', notes: 'data:image/png;base64,AAAA' }
  ]) {
    assert.equal(s.addItem(bad).ok, false, JSON.stringify(bad));
  }
  assert.equal(st.m.has(GS.WARDROBE_KEY), false);
});

test('wardrobe enforces the 500 item cap', () => {
  const s = newStore(mockStorage());
  const w = s.loadWardrobe().wardrobe;
  for (let i = 0; i < 500; i++) {
    w.items.push({ id: 'i' + i, name: 'n', category: 'top', colourHex: null, colourName: null, price: null, currency: null, wears: null, condition: 'unknown', lastWorn: null, decision: 'undecided', owned: true, shoppingPriority: false, notes: '' });
  }
  assert.equal(GS.validateWardrobe(w).ok, true);
  w.items.push(Object.assign({}, w.items[0], { id: 'i500' }));
  assert.equal(GS.validateWardrobe(w).ok, false);
});

test('wardrobe duplicate ids are rejected', () => {
  const it = { id: 'a', name: 'n', category: 'top', colourHex: null, colourName: null, price: null, currency: null, wears: null, condition: 'unknown', lastWorn: null, decision: 'undecided', owned: true, shoppingPriority: false, notes: '' };
  assert.equal(GS.validateWardrobe({ schemaVersion: 1, updatedAt: 'x', items: [it, it] }).ok, false);
});

test('wardrobe corrupt / newer-version handling', () => {
  const st = mockStorage({ initial: { [GS.WARDROBE_KEY]: 'oops' } });
  const s = newStore(st);
  assert.equal(s.loadWardrobe().status, 'corrupt');
  assert.equal(st.m.get(GS.WARDROBE_KEY + '.corrupt-backup'), 'oops');
  const future = JSON.stringify({ schemaVersion: 7, items: [] });
  const st2 = mockStorage({ initial: { [GS.WARDROBE_KEY]: future } });
  const s2 = newStore(st2);
  assert.equal(s2.addItem({ name: 'x', category: 'top' }).ok, false);
  assert.equal(st2.m.get(GS.WARDROBE_KEY), future);
});

test('cost per wear: normal, zero, blank, invalid, no price', () => {
  assert.deepEqual(GS.costPerWear({ price: 100, wears: 4 }), { value: 25, basis: 'per-wear' });
  assert.deepEqual(GS.costPerWear({ price: 39, wears: 0 }), { value: 39, basis: 'unworn-full-price' });
  assert.deepEqual(GS.costPerWear({ price: 39, wears: null }), { value: 39, basis: 'unworn-full-price' });
  assert.deepEqual(GS.costPerWear({ price: 39, wears: 'abc' }), { value: 39, basis: 'unworn-full-price' });
  assert.deepEqual(GS.costPerWear({ price: 0, wears: 3 }), { value: 0, basis: 'per-wear' });
  assert.deepEqual(GS.costPerWear({ price: null, wears: 3 }), { value: null, basis: 'no-price' });
  assert.deepEqual(GS.costPerWear({ price: -4, wears: 3 }), { value: null, basis: 'no-price' });
  assert.deepEqual(GS.costPerWear(null), { value: null, basis: 'no-price' });
  assert.ok(Number.isFinite(GS.costPerWear({ price: 10, wears: 0 }).value));
});

test('report: empty data yields no sections; nothing is faked', () => {
  const r = GS.buildReport({ profile: null, wardrobe: { items: [] } });
  assert.equal(r.sections.length, 0);
  assert.match(GS.renderText(r), /No completed sections yet/);
  assert.match(GS.renderHtml(r), /No completed sections yet/);
  const p = GS.emptyProfile('p', 't');
  assert.equal(GS.buildReport({ profile: p, wardrobe: { items: [] } }).sections.length, 0);
});

test('report: only completed sections appear, with correct figures', () => {
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: JSON.stringify([V2_RESULT]) } });
  const s = newStore(st);
  s.linkColourResult('res-1');
  s.updateProfile({ style: { preferredStyles: ['classic'], climate: 'mild' }, budget: { currency: 'GBP', amount: 300 } });
  s.addItem({ name: 'Coat', category: 'outerwear', price: 100, currency: 'GBP', wears: 4, decision: 'keep' });
  s.addItem({ name: 'Dress', category: 'dress', price: 40, currency: 'GBP', wears: 0, decision: 'donate' });
  s.addItem({ name: 'Boots', category: 'shoes', price: 80, currency: 'GBP', owned: false, shoppingPriority: true });
  const rep = GS.buildReport({ profile: s.loadProfile().profile, wardrobe: s.loadWardrobe().wardrobe });
  const ids = rep.sections.map((x) => x.id);
  assert.deepEqual(ids, ['colour', 'style', 'budget', 'closet', 'shopping']);
  const closet = rep.sections.find((x) => x.id === 'closet').lines.join('\n');
  assert.match(closet, /Items recorded: 2/);
  assert.match(closet, /Recorded spend \(GBP\): 140\.00/);
  // (100/4 = 25.00 and the unworn 40 counts at full price) -> (25 + 40) / 2 = 32.50
  assert.match(closet, /Average cost per wear \(GBP\): 32\.50/);
  assert.match(rep.sections.find((x) => x.id === 'shopping').lines[0], /Boots/);
  assert.ok(!ids.includes('capsule') && !ids.includes('occasion'));
});

test('report HTML escapes user text', () => {
  const s = newStore(mockStorage());
  s.updateProfile({ style: { preferredStyles: ['<script>alert(1)</script>'] } });
  const html = GS.renderHtml(GS.buildReport({ profile: s.loadProfile().profile, wardrobe: { items: [] } }));
  assert.ok(!html.includes('<script>'));
  assert.ok(html.includes('&lt;script&gt;'));
});

test('export then import round-trips; import refuses to overwrite without replace', () => {
  const st = mockStorage();
  const s = newStore(st);
  s.updateProfile({ colour: { depth: 'deep' } });
  s.addItem({ name: 'Scarf', category: 'accessory', price: 20, currency: 'EUR' });
  const text = s.exportAll();
  const st2 = mockStorage();
  const s2 = newStore(st2);
  const r = s2.importAll(text);
  assert.equal(r.ok, true);
  assert.deepEqual(r.imported, ['profile', 'wardrobe']);
  assert.equal(s2.loadWardrobe().wardrobe.items[0].name, 'Scarf');
  const again = s2.importAll(text);
  assert.equal(again.ok, false);
  assert.equal(s2.importAll(text, { replace: true }).ok, true);
});

test('import is atomic: one bad item means nothing is written', () => {
  const s = newStore(mockStorage());
  s.updateProfile({ colour: { depth: 'deep' } });
  s.addItem({ name: 'Scarf', category: 'accessory' });
  const d = JSON.parse(s.exportAll());
  d.wardrobe.items[0].price = -9;
  const st2 = mockStorage();
  const r = newStore(st2).importAll(JSON.stringify(d));
  assert.equal(r.ok, false);
  assert.equal(st2.m.size, 0);
});

test('import rejects bad JSON, wrong version, images, oversize', () => {
  const s = newStore(mockStorage());
  assert.equal(s.importAll('nope').ok, false);
  assert.equal(s.importAll(JSON.stringify({ exportVersion: 2 })).ok, false);
  assert.equal(s.importAll(JSON.stringify({ exportVersion: 1, profile: null, note: 'data:image/png;base64,AAAA' })).ok, false);
  assert.equal(s.importAll('x'.repeat(5000001)).ok, false);
  assert.equal(s.importAll(null).ok, false);
});

test('reset removes v3 data and backups, keeps colour results unless explicitly asked', () => {
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: JSON.stringify([V2_RESULT]), [GS.PROFILE_KEY + '.corrupt-backup']: 'old' } });
  const s = newStore(st);
  s.updateProfile({ colour: { depth: 'deep' } });
  s.addItem({ name: 'Scarf', category: 'accessory' });
  const r = s.reset();
  assert.ok(r.removed.includes(GS.PROFILE_KEY) && r.removed.includes(GS.WARDROBE_KEY) && r.removed.includes(GS.PROFILE_KEY + '.corrupt-backup'));
  assert.equal(st.m.has(GS.RESULTS_KEY), true);
  assert.equal(s.reset({ includeColourResults: 'yes' }).removed.includes(GS.RESULTS_KEY), false); // must be exactly true
  assert.equal(s.reset({ includeColourResults: true }).removed.includes(GS.RESULTS_KEY), true);
  assert.equal(st.m.has(GS.RESULTS_KEY), false);
});

test('existing v2 sample data is never modified by any store operation', () => {
  const raw = JSON.stringify([V2_RESULT]);
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: raw } });
  const s = newStore(st);
  s.linkColourResult('res-1');
  s.updateProfile({ colour: { depth: 'light' } });
  s.addItem({ name: 'x', category: 'top' });
  s.exportAll();
  s.importAll(s.exportAll(), { replace: true });
  s.reset();
  assert.equal(st.m.get(GS.RESULTS_KEY), raw);
});

test('repeated actions are stable (idempotent updates, unique ids)', () => {
  const s = newStore(mockStorage());
  for (let i = 0; i < 5; i++) s.updateProfile({ colour: { depth: 'medium' } });
  assert.equal(s.loadProfile().profile.colour.depth, 'medium');
  const ids = new Set();
  for (let i = 0; i < 20; i++) ids.add(s.addItem({ name: 'n' + i, category: 'top' }).item.id);
  assert.equal(ids.size, 20);
});

test('shopping matches, shortlist, customer override & impulse shield persistence', () => {
  const st = mockStorage();
  const s = newStore(st);
  const m1 = s.addShoppingMatch({
    name: 'Silk rust blouse',
    category: 'top',
    hex: '#9c4a2d',
    season: 'True Autumn',
    classification: 'In your palette',
    nearestName: 'Spiced Terracotta',
    nearestHex: '#9c4a2d',
    distance: 1.24,
    shortlisted: false,
    price: 68,
    recommendation: 'Good potential purchase'
  });
  assert.equal(m1.ok, true);
  assert.equal(m1.item.hex, '#9C4A2D');
  assert.equal(m1.item.shortlisted, false);

  const up = s.updateShoppingMatch(m1.item.id, { shortlisted: true, customerOverride: 'Buy after payday' });
  assert.equal(up.ok, true);
  const loaded = newStore(st).loadShopping();
  assert.equal(loaded.status, 'ok');
  assert.equal(loaded.shopping.matchItems.length, 1);
  assert.equal(loaded.shopping.matchItems[0].shortlisted, true);
  assert.equal(loaded.shopping.matchItems[0].customerOverride, 'Buy after payday');

  // Impulse shield item
  loaded.shopping.impulseItems.push({ id: 'imp-1', name: 'Sequin jacket', waitHours: 48, status: 'pausing' });
  assert.equal(s.saveShopping(loaded.shopping).ok, true);
  assert.equal(newStore(st).loadShopping().shopping.impulseItems.length, 1);

  // Reject image data
  assert.equal(s.addShoppingMatch({ name: 'bad', hex: '#112233', notes: 'data:image/png;base64,AAA' }).ok, false);

  assert.equal(s.removeShoppingMatch(m1.item.id).ok, true);
  assert.equal(newStore(st).loadShopping().shopping.matchItems.length, 0);
});

test('capsule, occasion plans, progress, full export/import & expanded report', () => {
  const st = mockStorage({ initial: { [GS.RESULTS_KEY]: JSON.stringify([V2_RESULT]) } });
  const s = newStore(st);
  s.linkColourResult('res-1');
  s.updateProfile({ fit: { notes: 'Breathable linen' }, wardrobe: { notes: 'Plenty of coats' } });
  s.addShoppingMatch({ name: 'Camel trousers', category: 'bottom', hex: '#C8A97E', season: 'Soft Autumn', classification: 'In your palette', shortlisted: true, recommendation: 'Good potential purchase' });

  const capRes = s.saveCapsule({
    settings: { climate: 'temperate', lifestyle: 'hybrid' },
    items: [
      { id: 'c1', name: 'Cream blouse', category: 'top', qty: 2, owned: true, shoppingPriority: false },
      { id: 'c2', name: 'Olive trousers', category: 'bottom', qty: 1, owned: false, shoppingPriority: true, shadeName: 'Soft Olive' }
    ],
    outfits: [{ name: 'Work Formula 1', pieces: ['Cream blouse', 'Olive trousers'] }]
  });
  assert.equal(capRes.ok, true);

  const occRes = s.saveOccasionPlan({
    occasion: 'Weddings',
    formality: 'Formal',
    summary: 'Soft sage silk midi dress + brushed gold earrings'
  });
  assert.equal(occRes.ok, true);
  s.recordProgress('occasions', 'Occasion Planner', '../planner/?tab=occasions');
  assert.equal(s.loadProgress().lastModule, 'occasions');

  const rep = GS.buildReport({
    profile: s.loadProfile().profile,
    wardrobe: s.loadWardrobe().wardrobe,
    shopping: s.loadShopping().shopping,
    capsule: s.loadCapsule().capsule,
    occasions: s.loadOccasions().occasions,
    blueprintSummary: { lines: ['Signature colours: Sage, Warm Taupe', 'Jewellery metals: Brushed Gold'] }
  });
  const ids = rep.sections.map((x) => x.id);
  assert.deepEqual(ids, ['colour', 'shopping', 'capsule', 'occasions', 'blueprint', 'notes']);

  // Export & import round-trip with all extended keys
  const exported = s.exportAll();
  const st2 = mockStorage();
  const s2 = newStore(st2);
  const imp = s2.importAll(exported);
  assert.equal(imp.ok, true);
  assert.deepEqual(imp.imported, ['profile', 'wardrobe', 'shopping', 'capsule', 'occasions']);
  assert.equal(s2.loadCapsule().capsule.items.length, 2);
  assert.equal(s2.loadOccasions().occasions.plans.length, 1);
  assert.equal(s2.loadShopping().shopping.matchItems.length, 1);

  // Reset clears all v3 keys
  const rst = s.reset();
  assert.ok(rst.removed.includes(GS.SHOPPING_KEY));
  assert.ok(rst.removed.includes(GS.CAPSULE_KEY));
  assert.ok(rst.removed.includes(GS.OCCASIONS_KEY));
  assert.ok(rst.removed.includes(GS.PROGRESS_KEY));
  assert.equal(st.m.has(GS.RESULTS_KEY), true);
});

test('studio_v2_tools: assessFourDimensions, analyzeImagePatchQuality, styling & evaluateBuyOrSkip', () => {
  global.GlowColor = require(path.join(ROOT, 'dist', 'deploy_web', 'js', 'color_science.js'));
  const ST = require(path.join(ROOT, 'dist', 'deploy_web', 'js', 'studio_v2_tools.js'));
  const seasons = JSON.parse(fs.readFileSync(path.join(ROOT, 'master_16_seasons.json'), 'utf8'));

  // 1. Insufficient cues -> honest uncertainty, primarySeason === null
  const rUncertain = ST.assessFourDimensions({ undertone: 'warm', depth: 'unsure', chroma: 'unsure', contrast: 'unsure' });
  assert.equal(rUncertain.uncertain, true);
  assert.equal(rUncertain.primarySeason, null);
  assert.equal(rUncertain.confidence, 'Close call');

  // 2. Olive undertone -> always treated honestly as Close call shortlist with olive explanation
  const rOlive = ST.assessFourDimensions({ undertone: 'olive', depth: 'medium', chroma: 'soft', contrast: 'medium' });
  assert.equal(rOlive.confidence, 'Close call');
  assert.match(rOlive.explanation, /Olive overtones/);

  // 3. Deep value + clear chroma + warm undertone -> can match Bright Spring (never forced exclusively to Deep seasons)
  const rDeepBright = ST.assessFourDimensions({ undertone: 'warm', depth: 'deep', chroma: 'clear', contrast: 'high' });
  assert.equal(rDeepBright.primarySeason, 'Bright Spring');

  // 4. Patch quality detection: clean mid-tone vs dark shadow vs high-variance pattern
  const cleanBuf = new Uint8ClampedArray(100 * 100 * 4);
  for (let i = 0; i < cleanBuf.length; i += 4) {
    cleanBuf[i] = 140; cleanBuf[i + 1] = 90; cleanBuf[i + 2] = 75; cleanBuf[i + 3] = 255;
  }
  const qClean = ST.analyzeImagePatchQuality(cleanBuf, 100, 100, 50, 50, 7);
  assert.equal(qClean.warnings.length, 0);

  const darkBuf = new Uint8ClampedArray(100 * 100 * 4);
  for (let i = 0; i < darkBuf.length; i += 4) {
    darkBuf[i] = 8; darkBuf[i + 1] = 8; darkBuf[i + 2] = 8; darkBuf[i + 3] = 255;
  }
  const qDark = ST.analyzeImagePatchQuality(darkBuf, 100, 100, 50, 50, 7);
  assert.ok(qDark.warnings.some((w) => /very dark/.test(w)));

  const stripeBuf = new Uint8ClampedArray(100 * 100 * 4);
  for (let i = 0; i < stripeBuf.length; i += 4) {
    const hi = ((i / 4) % 2 === 0);
    stripeBuf[i] = hi ? 240 : 20; stripeBuf[i + 1] = hi ? 20 : 220; stripeBuf[i + 2] = 50; stripeBuf[i + 3] = 255;
  }
  const qStripe = ST.analyzeImagePatchQuality(stripeBuf, 100, 100, 50, 50, 7);
  assert.ok(qStripe.warnings.some((w) => /High colour variation/.test(w)));

  // 5. Category styling advice
  assert.match(ST.getCategoryStylingAdvice('Outside', 'shoes', seasons[0]), /away from your face/);
  assert.match(ST.getCategoryStylingAdvice('In your palette', 'top', seasons[0]), /face-framing/);

  // 6. Buy-or-Skip decision outcomes
  const buyGood = ST.evaluateBuyOrSkip({
    classification: 'In your palette', category: 'top', hex: '#FF6F61',
    outfits: '3plus', lifestyle: 'high', price: 45, budget: 150, wardrobeItems: []
  });
  assert.equal(buyGood.recommendation, 'Good potential purchase');

  const buySkip = ST.evaluateBuyOrSkip({
    classification: 'Style with caution', category: 'top', hex: '#FF6F61',
    outfits: '0', lifestyle: 'rare', price: 220, budget: 100,
    wardrobeItems: [{ id: 'w1', name: 'Coral Tee', category: 'top', colourHex: '#FF6F61', owned: true }]
  });
  assert.equal(buySkip.recommendation, 'Probably unnecessary right now');
  assert.equal(buySkip.overlapItems.length, 1);
});

test('consistency key: backup export/import round-trip, Safe Reset removal, and corrupt backup handling', () => {
  assert.equal(GS.CONSISTENCY_KEY, 'glowup.v3.consistency');

  // Corrupt JSON is backed up and ignored
  const stCorrupt = mockStorage({ initial: { [GS.CONSISTENCY_KEY]: '{broken_json' } });
  const sCorrupt = newStore(stCorrupt);
  assert.equal(sCorrupt.loadConsistency().status, 'corrupt');
  assert.equal(stCorrupt.m.get(GS.CONSISTENCY_KEY + '.corrupt-backup'), '{broken_json');

  // Valid consistency save -> exportAll -> Safe Reset -> importAll round-trip
  const st = mockStorage();
  const s = newStore(st);
  const validRec = {
    schemaVersion: 1,
    createdAt: '2026-12-16T10:00:00Z',
    slots: [
      { label: '1. Window daylight', season: 'Soft Autumn', family: 'Autumn', lab: [62.1, 12.4, 18.9], castLevel: 'low', castFixApplied: true },
      { label: '2. Room light', season: 'Soft Autumn', family: 'Autumn', lab: [63.0, 12.1, 18.4], castLevel: 'low', castFixApplied: false },
      { label: '3. Outdoor shade', season: 'Warm Autumn', family: 'Autumn', lab: [61.8, 12.9, 19.2], castLevel: 'low', castFixApplied: true }
    ],
    n: 3,
    familyAgreement: 1,
    seasonAgreement: 0.667,
    spreadDe2000: 1.4,
    trustScore: 87,
    label: 'Stable',
    stableSeason: 'Soft Autumn'
  };
  const saved = s.saveConsistency(validRec);
  assert.equal(saved.ok, true);
  assert.equal(s.loadConsistency().consistency.trustScore, 87);

  // Unified report includes Consistency check only when present
  const repWith = GS.buildReport({ consistency: saved.consistency });
  assert.ok(repWith.sections.some((sec) => sec.id === 'consistency'));
  const repWithout = GS.buildReport({});
  assert.ok(!repWithout.sections.some((sec) => sec.id === 'consistency'));

  const backupJson = s.exportAll();
  assert.ok(JSON.parse(backupJson).consistency);

  // Safe Reset clears consistency and its corrupt backup
  st.m.set(GS.CONSISTENCY_KEY + '.corrupt-backup', 'old');
  const rst = s.reset();
  assert.ok(rst.removed.includes(GS.CONSISTENCY_KEY));
  assert.ok(rst.removed.includes(GS.CONSISTENCY_KEY + '.corrupt-backup'));
  assert.equal(s.loadConsistency().status, 'empty');

  // Restore via importAll
  const imp = s.importAll(backupJson, { replace: false });
  assert.equal(imp.ok, true);
  assert.ok(imp.imported.includes('consistency'));
  assert.equal(s.loadConsistency().consistency.stableSeason, 'Soft Autumn');
});
