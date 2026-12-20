/* Shared Data Service (Stage 2): Personal Style Profile + Wardrobe + Report service.
   100% on-device. Never writes to the existing 'glowup.v2.results' key (read-only access).
   Never stores images. Corrupt or newer-version data is never silently overwritten. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.GlowShared = factory();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const PROFILE_KEY = 'glowup.v3.profile';
  const WARDROBE_KEY = 'glowup.v3.wardrobe';
  const SHOPPING_KEY = 'glowup.v3.shopping';
  const CAPSULE_KEY = 'glowup.v3.capsule';
  const OCCASIONS_KEY = 'glowup.v3.occasions';
  const PROGRESS_KEY = 'glowup.v3.progress';
  const CONSISTENCY_KEY = 'glowup.v3.consistency';
  const RESULTS_KEY = 'glowup.v2.results'; // READ-ONLY here; owned by studio_v2_tools.js
  const BACKUP_SUFFIX = '.corrupt-backup';
  const PROFILE_VERSION = 1;
  const WARDROBE_VERSION = 1;
  const MAX_ITEMS = 500;
  const FORBIDDEN_IMG_RE = /data:image\/|blob:|base64,|JFIF|iVBORw0KGgo/i;

  const SEASONS16 = [
    'True Spring', 'Warm Spring', 'Light Spring', 'Bright Spring',
    'True Summer', 'Cool Summer', 'Light Summer', 'Soft Summer',
    'True Autumn', 'Warm Autumn', 'Soft Autumn', 'Deep Autumn',
    'True Winter', 'Cool Winter', 'Bright Winter', 'Deep Winter'
  ];
  const ENUMS = {
    undertone: ['warm', 'cool', 'neutral', 'olive', 'unsure'],
    depth: ['light', 'medium', 'deep', 'unsure'],
    chroma: ['soft', 'medium', 'clear', 'unsure'],
    contrast: ['low', 'medium', 'high', 'unsure'],
    confidence: ['Clear', 'Leaning', 'Close call'],
    category: ['top', 'bottom', 'dress', 'outerwear', 'shoes', 'bag', 'accessory', 'jewellery', 'other'],
    condition: ['new', 'good', 'worn', 'damaged', 'unknown'],
    decision: ['undecided', 'keep', 'restyle', 'repair', 'donate', 'sell']
  };
  const HEX_RE = /^#[0-9A-Fa-f]{6}$/;
  const CURRENCY_RE = /^[A-Z]{3}$/;
  const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

  const PROFILE_SHAPE = {
    colour: ['resultId', 'primarySeason', 'alternativeSeason', 'undertone', 'depth', 'chroma', 'contrast', 'confidence'],
    style: ['preferredStyles', 'lifestyle', 'climate'],
    budget: ['currency', 'amount'],
    fit: ['notes'],
    wardrobe: ['notes']
  };
  const PROFILE_TOP = ['schemaVersion', 'profileId', 'createdAt', 'updatedAt'].concat(Object.keys(PROFILE_SHAPE));
  const ITEM_KEYS = ['id', 'name', 'category', 'colourHex', 'colourName', 'price', 'currency', 'wears',
    'condition', 'lastWorn', 'decision', 'owned', 'shoppingPriority', 'notes'];

  // ------------------------------------------------------------------ helpers
  function isObj(v) { return v !== null && typeof v === 'object' && !Array.isArray(v); }
  function str(v, max) { return typeof v === 'string' ? v.trim().slice(0, max) : v; }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function validDate(s) {
    if (typeof s !== 'string' || !DATE_RE.test(s)) return false;
    const d = new Date(s + 'T00:00:00Z');
    return !isNaN(d.getTime()) && d.toISOString().slice(0, 10) === s;
  }

  function createStorage(win) {
    let persistent = true;
    const mem = new Map();
    let ls = null;
    try {
      ls = win && win.localStorage ? win.localStorage : null;
      if (!ls) throw new Error('no localStorage');
      ls.setItem('__glowup_probe__', '1');
      ls.removeItem('__glowup_probe__');
    } catch (_) {
      persistent = false;
      ls = null;
    }
    return {
      isPersistent: () => persistent,
      getItem(k) { return persistent ? ls.getItem(k) : (mem.has(k) ? mem.get(k) : null); },
      setItem(k, v) {
        if (persistent) { ls.setItem(k, v); } else { mem.set(k, v); }
      },
      removeItem(k) { if (persistent) { ls.removeItem(k); } else { mem.delete(k); } }
    };
  }

  // ------------------------------------------------------------------ profile validation
  function emptyProfile(id, nowIso) {
    return {
      schemaVersion: PROFILE_VERSION, profileId: id, createdAt: nowIso, updatedAt: nowIso,
      colour: { resultId: null, primarySeason: null, alternativeSeason: null, undertone: null, depth: null, chroma: null, contrast: null, confidence: null },
      style: { preferredStyles: [], lifestyle: [], climate: null },
      budget: { currency: null, amount: null },
      fit: { notes: '' },
      wardrobe: { notes: '' }
    };
  }

  function validateProfile(raw) {
    const errors = [];
    if (!isObj(raw)) return { ok: false, errors: ['profile must be an object'], value: null };
    let json;
    try { json = JSON.stringify(raw); } catch (_) { return { ok: false, errors: ['profile not serialisable'], value: null }; }
    if (FORBIDDEN_IMG_RE.test(json)) return { ok: false, errors: ['image data is never accepted'], value: null };

    Object.keys(raw).forEach((k) => { if (PROFILE_TOP.indexOf(k) < 0) errors.push('unknown key: ' + k); });
    if (raw.schemaVersion !== PROFILE_VERSION) errors.push('unsupported schemaVersion');
    if (typeof raw.profileId !== 'string' || !raw.profileId || raw.profileId.length > 64) errors.push('invalid profileId');
    if (typeof raw.createdAt !== 'string' || typeof raw.updatedAt !== 'string') errors.push('invalid timestamps');

    Object.keys(PROFILE_SHAPE).forEach((sec) => {
      const o = raw[sec];
      if (!isObj(o)) { errors.push(sec + ' must be an object'); return; }
      Object.keys(o).forEach((k) => { if (PROFILE_SHAPE[sec].indexOf(k) < 0) errors.push('unknown key: ' + sec + '.' + k); });
    });
    if (errors.length) return { ok: false, errors, value: null };

    const c = raw.colour;
    if (c.resultId !== null && (typeof c.resultId !== 'string' || c.resultId.length > 64)) errors.push('colour.resultId invalid');
    ['primarySeason', 'alternativeSeason'].forEach((k) => {
      if (c[k] !== null && SEASONS16.indexOf(c[k]) < 0) errors.push('colour.' + k + ' is not one of the 16 seasons');
    });
    ['undertone', 'depth', 'chroma', 'contrast', 'confidence'].forEach((k) => {
      if (c[k] !== null && ENUMS[k].indexOf(c[k]) < 0) errors.push('colour.' + k + ' invalid');
    });
    const s = raw.style;
    ['preferredStyles', 'lifestyle'].forEach((k) => {
      if (!Array.isArray(s[k]) || s[k].length > 8 || s[k].some((x) => typeof x !== 'string' || !x.trim() || x.length > 40)) {
        errors.push('style.' + k + ' must be up to 8 strings of up to 40 characters');
      }
    });
    if (s.climate !== null && (typeof s.climate !== 'string' || s.climate.length > 60)) errors.push('style.climate invalid');
    const b = raw.budget;
    if (b.currency !== null && !CURRENCY_RE.test(String(b.currency))) errors.push('budget.currency must be a 3-letter code');
    if (b.amount !== null && (typeof b.amount !== 'number' || !isFinite(b.amount) || b.amount < 0 || b.amount > 1e9)) errors.push('budget.amount invalid');
    ['fit', 'wardrobe'].forEach((sec) => {
      if (typeof raw[sec].notes !== 'string' || raw[sec].notes.length > 500) errors.push(sec + '.notes must be a string up to 500 characters');
    });
    return errors.length ? { ok: false, errors, value: null } : { ok: true, errors: [], value: JSON.parse(json) };
  }

  // ------------------------------------------------------------------ wardrobe validation
  function unknownItemKeys(input) {
    return isObj(input) ? Object.keys(input).filter((k) => ITEM_KEYS.indexOf(k) < 0) : [];
  }

  function normaliseItemInput(input) {
    const o = {};
    ITEM_KEYS.forEach((k) => { if (input && Object.prototype.hasOwnProperty.call(input, k)) o[k] = input[k]; });
    if (typeof o.name === 'string') o.name = o.name.trim();
    if (typeof o.colourName === 'string') o.colourName = o.colourName.trim();
    if (typeof o.notes === 'string') o.notes = o.notes.trim();
    if (typeof o.colourHex === 'string') o.colourHex = o.colourHex.trim().toUpperCase();
    if (typeof o.currency === 'string') o.currency = o.currency.trim().toUpperCase();
    ['price', 'wears'].forEach((k) => {
      if (o[k] === '' || o[k] === undefined) o[k] = null;
      else if (typeof o[k] === 'string') o[k] = o[k].trim() === '' ? null : Number(o[k]);
    });
    if (o.lastWorn === '' || o.lastWorn === undefined) o.lastWorn = null;
    return o;
  }

  function validateItem(item) {
    const errors = [];
    if (!isObj(item)) return { ok: false, errors: ['item must be an object'] };
    if (FORBIDDEN_IMG_RE.test(JSON.stringify(item))) return { ok: false, errors: ['image data is never accepted'] };
    Object.keys(item).forEach((k) => { if (ITEM_KEYS.indexOf(k) < 0) errors.push('unknown key: ' + k); });
    if (typeof item.id !== 'string' || !item.id || item.id.length > 64) errors.push('invalid id');
    if (typeof item.name !== 'string' || !item.name || item.name.length > 60) errors.push('name is required (max 60 characters)');
    if (ENUMS.category.indexOf(item.category) < 0) errors.push('invalid category');
    if (item.colourHex !== null && !HEX_RE.test(String(item.colourHex))) errors.push('colourHex must be #RRGGBB');
    if (item.colourName !== null && (typeof item.colourName !== 'string' || item.colourName.length > 40)) errors.push('colourName invalid');
    if (item.price !== null && (typeof item.price !== 'number' || !isFinite(item.price) || item.price < 0 || item.price > 1e7)) errors.push('price must be a number 0 or more');
    if (item.currency !== null && !CURRENCY_RE.test(String(item.currency))) errors.push('currency must be a 3-letter code');
    if (item.wears !== null && (typeof item.wears !== 'number' || !Number.isInteger(item.wears) || item.wears < 0 || item.wears > 100000)) errors.push('wears must be a whole number 0 or more');
    if (ENUMS.condition.indexOf(item.condition) < 0) errors.push('invalid condition');
    if (item.lastWorn !== null && !validDate(item.lastWorn)) errors.push('lastWorn must be a real date YYYY-MM-DD');
    if (ENUMS.decision.indexOf(item.decision) < 0) errors.push('invalid decision');
    if (typeof item.owned !== 'boolean' || typeof item.shoppingPriority !== 'boolean') errors.push('owned and shoppingPriority must be true/false');
    if (typeof item.notes !== 'string' || item.notes.length > 200) errors.push('notes max 200 characters');
    return { ok: errors.length === 0, errors };
  }

  function validateWardrobe(raw) {
    const errors = [];
    if (!isObj(raw)) return { ok: false, errors: ['wardrobe must be an object'], value: null };
    Object.keys(raw).forEach((k) => { if (['schemaVersion', 'updatedAt', 'items'].indexOf(k) < 0) errors.push('unknown key: ' + k); });
    if (raw.schemaVersion !== WARDROBE_VERSION) errors.push('unsupported schemaVersion');
    if (typeof raw.updatedAt !== 'string') errors.push('invalid updatedAt');
    if (!Array.isArray(raw.items)) errors.push('items must be an array');
    else {
      if (raw.items.length > MAX_ITEMS) errors.push('too many items (max ' + MAX_ITEMS + ')');
      const ids = new Set();
      raw.items.forEach((it, i) => {
        const r = validateItem(it);
        r.errors.forEach((e) => errors.push('items[' + i + ']: ' + e));
        if (isObj(it)) { if (ids.has(it.id)) errors.push('items[' + i + ']: duplicate id'); ids.add(it.id); }
      });
    }
    return errors.length ? { ok: false, errors, value: null } : { ok: true, errors: [], value: JSON.parse(JSON.stringify(raw)) };
  }

  /* Cost per wear = purchase price / wears.
     Zero or blank wears -> full price is returned and flagged (same convention as the tracker sheets). */
  function costPerWear(item) {
    if (!item || typeof item.price !== 'number' || !isFinite(item.price) || item.price < 0) return { value: null, basis: 'no-price' };
    if (typeof item.wears !== 'number' || !Number.isInteger(item.wears) || item.wears <= 0) return { value: item.price, basis: 'unworn-full-price' };
    return { value: item.price / item.wears, basis: 'per-wear' };
  }

  // ------------------------------------------------------------------ store
  function createSharedStore(opts) {
    opts = opts || {};
    const storage = opts.storage || createStorage(typeof window !== 'undefined' ? window : null);
    const now = opts.now || (() => new Date().toISOString());
    let counter = 0;
    const genId = opts.idGen || ((prefix) => prefix + '-' + Date.now().toString(36) + '-' + (counter++).toString(36) + Math.floor(Math.random() * 1e6).toString(36));

    function readJson(key) {
      let raw;
      try { raw = storage.getItem(key); } catch (_) { return { status: 'unavailable', raw: null }; }
      if (raw === null || raw === undefined) return { status: 'empty', raw: null };
      try { return { status: 'parsed', raw, data: JSON.parse(raw) }; } catch (_) { return { status: 'corrupt', raw }; }
    }
    function backupOnce(key, raw) {
      try { if (storage.getItem(key + BACKUP_SUFFIX) === null) storage.setItem(key + BACKUP_SUFFIX, String(raw).slice(0, 200000)); } catch (_) { /* best effort */ }
    }
    function write(key, obj) {
      try { storage.setItem(key, JSON.stringify(obj)); return { ok: true }; }
      catch (e) { return { ok: false, errors: ['storage_write_failed'] }; }
    }

    // ---- profile
    function loadProfile() {
      const r = readJson(PROFILE_KEY);
      if (r.status === 'empty') return { status: 'empty', profile: null, persistent: storage.isPersistent() };
      if (r.status === 'corrupt') { backupOnce(PROFILE_KEY, r.raw); return { status: 'corrupt', profile: null, persistent: storage.isPersistent() }; }
      if (r.status === 'unavailable') return { status: 'unavailable', profile: null, persistent: false };
      if (isObj(r.data) && typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > PROFILE_VERSION) {
        return { status: 'newer_version', profile: null, persistent: storage.isPersistent() };
      }
      const v = validateProfile(r.data);
      if (!v.ok) { backupOnce(PROFILE_KEY, r.raw); return { status: 'invalid', profile: null, errors: v.errors, persistent: storage.isPersistent() }; }
      return { status: 'ok', profile: v.value, persistent: storage.isPersistent() };
    }

    function ensureProfile() {
      const l = loadProfile();
      if (l.status === 'ok') return { ok: true, profile: l.profile, created: false };
      if (l.status === 'newer_version') return { ok: false, errors: ['stored profile is from a newer version; refusing to overwrite'] };
      const p = emptyProfile(genId('prof'), now());
      const w = write(PROFILE_KEY, p);
      return w.ok ? { ok: true, profile: p, created: true, replacedStatus: l.status } : w;
    }

    /* patch: { colour:{...}, style:{...}, budget:{...}, fit:{...}, wardrobe:{...} } shallow-merged per section. */
    function updateProfile(patch) {
      if (!isObj(patch)) return { ok: false, errors: ['patch must be an object'] };
      const bad = Object.keys(patch).filter((k) => !PROFILE_SHAPE[k]);
      if (bad.length) return { ok: false, errors: bad.map((k) => 'cannot update: ' + k) };
      const e = ensureProfile();
      if (!e.ok) return e;
      const next = JSON.parse(JSON.stringify(e.profile));
      Object.keys(patch).forEach((sec) => {
        if (!isObj(patch[sec])) { next[sec] = patch[sec]; return; }
        Object.keys(patch[sec]).forEach((k) => { next[sec][k] = patch[sec][k]; });
      });
      next.updatedAt = now();
      const v = validateProfile(next);
      if (!v.ok) return { ok: false, errors: v.errors };
      const w = write(PROFILE_KEY, v.value);
      return w.ok ? { ok: true, profile: v.value } : w;
    }

    /* Read-only access to the existing colour results (never written here). */
    function readColourResults() {
      const r = readJson(RESULTS_KEY);
      if (r.status !== 'parsed' || !Array.isArray(r.data)) return [];
      return r.data.filter((x) => isObj(x) && typeof x.id === 'string' && SEASONS16.indexOf(x.season) >= 0 && ENUMS.confidence.indexOf(x.confidence) >= 0);
    }

    function linkColourResult(resultId) {
      const found = readColourResults().filter((x) => x.id === resultId)[0];
      if (!found) return { ok: false, errors: ['no saved colour result with that id'] };
      return updateProfile({
        colour: {
          resultId: found.id,
          primarySeason: found.season,
          alternativeSeason: SEASONS16.indexOf(found.runnerUp) >= 0 ? found.runnerUp : null,
          confidence: found.confidence
        }
      });
    }

    // ---- wardrobe
    function loadWardrobe() {
      const r = readJson(WARDROBE_KEY);
      const empty = { schemaVersion: WARDROBE_VERSION, updatedAt: now(), items: [] };
      if (r.status === 'empty') return { status: 'empty', wardrobe: empty, persistent: storage.isPersistent() };
      if (r.status === 'unavailable') return { status: 'unavailable', wardrobe: empty, persistent: false };
      if (r.status === 'corrupt') { backupOnce(WARDROBE_KEY, r.raw); return { status: 'corrupt', wardrobe: empty, persistent: storage.isPersistent() }; }
      if (isObj(r.data) && typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > WARDROBE_VERSION) {
        return { status: 'newer_version', wardrobe: empty, persistent: storage.isPersistent() };
      }
      const v = validateWardrobe(r.data);
      if (!v.ok) { backupOnce(WARDROBE_KEY, r.raw); return { status: 'invalid', wardrobe: empty, errors: v.errors, persistent: storage.isPersistent() }; }
      return { status: 'ok', wardrobe: v.value, persistent: storage.isPersistent() };
    }

    function saveWardrobe(w) {
      const cur = loadWardrobe();
      if (cur.status === 'newer_version') return { ok: false, errors: ['stored wardrobe is from a newer version; refusing to overwrite'] };
      w.updatedAt = now();
      const v = validateWardrobe(w);
      if (!v.ok) return { ok: false, errors: v.errors };
      const x = write(WARDROBE_KEY, v.value);
      return x.ok ? { ok: true, wardrobe: v.value } : x;
    }

    function addItem(input) {
      const cur = loadWardrobe();
      if (cur.status === 'newer_version') return { ok: false, errors: ['stored wardrobe is from a newer version; refusing to overwrite'] };
      const unknown = unknownItemKeys(input);
      if (unknown.length) return { ok: false, errors: unknown.map((k) => 'unknown key: ' + k) };
      const o = normaliseItemInput(input);
      const item = {
        id: genId('item'), name: o.name === undefined ? '' : o.name, category: o.category === undefined ? 'other' : o.category,
        colourHex: o.colourHex === undefined ? null : o.colourHex, colourName: o.colourName === undefined ? null : o.colourName,
        price: o.price === undefined ? null : o.price, currency: o.currency === undefined ? null : o.currency,
        wears: o.wears === undefined ? null : o.wears, condition: o.condition === undefined ? 'unknown' : o.condition,
        lastWorn: o.lastWorn === undefined ? null : o.lastWorn, decision: o.decision === undefined ? 'undecided' : o.decision,
        owned: o.owned === undefined ? true : o.owned, shoppingPriority: o.shoppingPriority === undefined ? false : o.shoppingPriority,
        notes: o.notes === undefined ? '' : o.notes
      };
      const iv = validateItem(item);
      if (!iv.ok) return { ok: false, errors: iv.errors };
      const w = cur.wardrobe;
      w.items.push(item);
      const s = saveWardrobe(w);
      return s.ok ? { ok: true, item } : s;
    }

    function updateItem(id, patch) {
      const cur = loadWardrobe();
      if (cur.status === 'newer_version') return { ok: false, errors: ['stored wardrobe is from a newer version; refusing to overwrite'] };
      const idx = cur.wardrobe.items.findIndex((x) => x.id === id);
      if (idx < 0) return { ok: false, errors: ['item not found'] };
      const unknown = unknownItemKeys(patch);
      if (unknown.length) return { ok: false, errors: unknown.map((k) => 'unknown key: ' + k) };
      const o = normaliseItemInput(patch);
      delete o.id;
      const item = Object.assign({}, cur.wardrobe.items[idx], o);
      const iv = validateItem(item);
      if (!iv.ok) return { ok: false, errors: iv.errors };
      cur.wardrobe.items[idx] = item;
      const s = saveWardrobe(cur.wardrobe);
      return s.ok ? { ok: true, item } : s;
    }

    function removeItem(id) {
      const cur = loadWardrobe();
      if (cur.status === 'newer_version') return { ok: false, errors: ['stored wardrobe is from a newer version; refusing to overwrite'] };
      const before = cur.wardrobe.items.length;
      cur.wardrobe.items = cur.wardrobe.items.filter((x) => x.id !== id);
      if (cur.wardrobe.items.length === before) return { ok: false, errors: ['item not found'] };
      return saveWardrobe(cur.wardrobe);
    }

    // ---- shopping matches, shortlist, buy-or-skip & impulse shield
    function loadShopping() {
      const empty = { schemaVersion: 1, updatedAt: now(), matchItems: [], impulseItems: [] };
      const r = readJson(SHOPPING_KEY);
      if (r.status === 'empty' || r.status === 'unavailable') return { status: r.status, shopping: empty };
      if (r.status === 'corrupt' || !isObj(r.data) || FORBIDDEN_IMG_RE.test(r.raw || '')) {
        if (r.raw) backupOnce(SHOPPING_KEY, r.raw);
        return { status: 'corrupt', shopping: empty };
      }
      if (typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > 1) return { status: 'newer_version', shopping: empty };
      return {
        status: 'ok',
        shopping: {
          schemaVersion: 1,
          updatedAt: String(r.data.updatedAt || now()),
          matchItems: Array.isArray(r.data.matchItems) ? r.data.matchItems.slice(0, 100) : [],
          impulseItems: Array.isArray(r.data.impulseItems) ? r.data.impulseItems.slice(0, 100) : []
        }
      };
    }

    function saveShopping(shopObj) {
      const cur = loadShopping();
      if (cur.status === 'newer_version') return { ok: false, errors: ['newer version'] };
      const rawStr = JSON.stringify(shopObj);
      if (FORBIDDEN_IMG_RE.test(rawStr)) return { ok: false, errors: ['image data is never accepted'] };
      const clean = {
        schemaVersion: 1,
        updatedAt: now(),
        matchItems: Array.isArray(shopObj.matchItems) ? shopObj.matchItems.slice(0, 100) : [],
        impulseItems: Array.isArray(shopObj.impulseItems) ? shopObj.impulseItems.slice(0, 100) : []
      };
      const w = write(SHOPPING_KEY, clean);
      return w.ok ? { ok: true, shopping: clean } : w;
    }

    function addShoppingMatch(entry) {
      if (!isObj(entry) || FORBIDDEN_IMG_RE.test(JSON.stringify(entry))) return { ok: false, errors: ['invalid match item'] };
      const hex = String(entry.hex || '').trim().toUpperCase();
      if (!HEX_RE.test(hex)) return { ok: false, errors: ['hex must be #RRGGBB'] };
      const cat = ENUMS.category.indexOf(entry.category) >= 0 ? entry.category : 'top';
      const cur = loadShopping();
      if (cur.status === 'newer_version') return { ok: false, errors: ['newer version'] };
      const item = {
        id: genId('match'),
        createdAt: now(),
        name: str(entry.name || 'Sampled Item', 60) || 'Sampled Item',
        category: cat,
        hex,
        season: SEASONS16.indexOf(entry.season) >= 0 ? entry.season : 'True Spring',
        classification: str(entry.classification || 'Close', 40),
        nearestName: str(entry.nearestName || '', 40),
        nearestHex: HEX_RE.test(String(entry.nearestHex || '')) ? String(entry.nearestHex).toUpperCase() : hex,
        distance: typeof entry.distance === 'number' && isFinite(entry.distance) ? Number(entry.distance.toFixed(2)) : 0,
        shortlisted: Boolean(entry.shortlisted),
        price: typeof entry.price === 'number' && isFinite(entry.price) && entry.price >= 0 ? entry.price : null,
        recommendation: str(entry.recommendation || '', 60),
        customerOverride: str(entry.customerOverride || '', 60),
        notes: str(entry.notes || '', 200)
      };
      cur.shopping.matchItems.unshift(item);
      const s = saveShopping(cur.shopping);
      return s.ok ? { ok: true, item, shopping: s.shopping } : s;
    }

    function updateShoppingMatch(id, patch) {
      if (!isObj(patch) || FORBIDDEN_IMG_RE.test(JSON.stringify(patch))) return { ok: false, errors: ['invalid patch'] };
      const cur = loadShopping();
      const idx = cur.shopping.matchItems.findIndex((x) => x.id === id);
      if (idx < 0) return { ok: false, errors: ['match item not found'] };
      const it = Object.assign({}, cur.shopping.matchItems[idx]);
      if (patch.shortlisted !== undefined) it.shortlisted = Boolean(patch.shortlisted);
      if (patch.customerOverride !== undefined) it.customerOverride = str(String(patch.customerOverride || ''), 60);
      if (patch.recommendation !== undefined) it.recommendation = str(String(patch.recommendation || ''), 60);
      if (patch.notes !== undefined) it.notes = str(String(patch.notes || ''), 200);
      cur.shopping.matchItems[idx] = it;
      return saveShopping(cur.shopping);
    }

    function removeShoppingMatch(id) {
      const cur = loadShopping();
      cur.shopping.matchItems = cur.shopping.matchItems.filter((x) => x.id !== id);
      return saveShopping(cur.shopping);
    }

    // ---- capsule plan
    function loadCapsule() {
      const r = readJson(CAPSULE_KEY);
      if (r.status !== 'parsed' || !isObj(r.data) || FORBIDDEN_IMG_RE.test(r.raw || '')) return { status: r.status === 'parsed' ? 'corrupt' : r.status, capsule: null };
      if (typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > 1) return { status: 'newer_version', capsule: null };
      return { status: 'ok', capsule: r.data };
    }

    function saveCapsule(planObj) {
      if (!isObj(planObj) || FORBIDDEN_IMG_RE.test(JSON.stringify(planObj))) return { ok: false, errors: ['invalid capsule plan'] };
      const cur = loadCapsule();
      if (cur.status === 'newer_version') return { ok: false, errors: ['newer version'] };
      const clean = {
        schemaVersion: 1,
        updatedAt: now(),
        settings: isObj(planObj.settings) ? planObj.settings : {},
        items: Array.isArray(planObj.items) ? planObj.items.slice(0, 120) : [],
        outfits: Array.isArray(planObj.outfits) ? planObj.outfits.slice(0, 40) : []
      };
      const w = write(CAPSULE_KEY, clean);
      return w.ok ? { ok: true, capsule: clean } : w;
    }

    // ---- occasion plans
    function loadOccasions() {
      const empty = { schemaVersion: 1, updatedAt: now(), plans: [] };
      const r = readJson(OCCASIONS_KEY);
      if (r.status !== 'parsed' || !isObj(r.data) || FORBIDDEN_IMG_RE.test(r.raw || '')) return { status: r.status === 'parsed' ? 'corrupt' : r.status, occasions: empty };
      if (typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > 1) return { status: 'newer_version', occasions: empty };
      return { status: 'ok', occasions: { schemaVersion: 1, updatedAt: String(r.data.updatedAt || now()), plans: Array.isArray(r.data.plans) ? r.data.plans.slice(0, 60) : [] } };
    }

    function saveOccasionPlan(plan) {
      if (!isObj(plan) || FORBIDDEN_IMG_RE.test(JSON.stringify(plan))) return { ok: false, errors: ['invalid occasion plan'] };
      const cur = loadOccasions();
      if (cur.status === 'newer_version') return { ok: false, errors: ['newer version'] };
      const entry = Object.assign({}, plan, { id: plan.id ? str(String(plan.id), 64) : genId('occ'), savedAt: now() });
      const idx = cur.occasions.plans.findIndex((x) => x.id === entry.id);
      if (idx >= 0) cur.occasions.plans[idx] = entry;
      else cur.occasions.plans.unshift(entry);
      cur.occasions.plans = cur.occasions.plans.slice(0, 60);
      cur.occasions.updatedAt = now();
      const w = write(OCCASIONS_KEY, cur.occasions);
      return w.ok ? { ok: true, plan: entry, occasions: cur.occasions } : w;
    }

    function removeOccasionPlan(id) {
      const cur = loadOccasions();
      cur.occasions.plans = cur.occasions.plans.filter((x) => x.id !== id);
      cur.occasions.updatedAt = now();
      const w = write(OCCASIONS_KEY, cur.occasions);
      return w.ok ? { ok: true, occasions: cur.occasions } : w;
    }

    // ---- progress / resume state
    function loadProgress() {
      const r = readJson(PROGRESS_KEY);
      if (r.status !== 'parsed' || !isObj(r.data)) return { lastModule: null, lastLabel: null, lastUrl: null, updatedAt: null };
      return {
        lastModule: str(String(r.data.lastModule || ''), 40) || null,
        lastLabel: str(String(r.data.lastLabel || ''), 80) || null,
        lastUrl: str(String(r.data.lastUrl || ''), 120) || null,
        updatedAt: str(String(r.data.updatedAt || ''), 40) || null
      };
    }

    function recordProgress(modId, label, url) {
      const clean = { schemaVersion: 1, lastModule: str(String(modId || ''), 40), lastLabel: str(String(label || ''), 80), lastUrl: str(String(url || ''), 120), updatedAt: now() };
      write(PROGRESS_KEY, clean);
      return clean;
    }

    // ---- consistency check (Trust Score — glowup.v3.consistency)
    function validateConsistencyRecord(raw) {
      const errors = [];
      if (!isObj(raw)) return { ok: false, errors: ['consistency record must be an object'] };
      let serialized = '';
      try { serialized = JSON.stringify(raw); } catch (_) { return { ok: false, errors: ['unserializable'] }; }
      if (FORBIDDEN_IMG_RE.test(serialized)) return { ok: false, errors: ['image data is never accepted'] };
      const topAllowed = ['schemaVersion', 'createdAt', 'slots', 'n', 'familyAgreement', 'seasonAgreement', 'spreadDe2000', 'trustScore', 'label', 'stableSeason'];
      Object.keys(raw).forEach((k) => { if (topAllowed.indexOf(k) < 0) errors.push('unknown key: ' + k); });
      if (raw.schemaVersion !== 1) errors.push('schemaVersion must be 1');
      if (typeof raw.createdAt !== 'string' || !raw.createdAt.trim() || raw.createdAt.length > 40) errors.push('invalid createdAt');
      if (raw.n !== 2 && raw.n !== 3) errors.push('n must be 2 or 3');
      const allowedLabels = ['Stable', 'Mostly stable', 'Unstable — retake in daylight'];
      const allowedCast = ['unmeasured', 'low', 'medium', 'high', 'invalid'];
      if (!Array.isArray(raw.slots) || raw.slots.length !== raw.n) {
        errors.push('slots length must equal n');
      } else {
        const slotAllowed = ['label', 'season', 'family', 'lab', 'castLevel', 'castFixApplied'];
        raw.slots.forEach((sl, idx) => {
          if (!isObj(sl)) { errors.push('slot ' + idx + ' must be object'); return; }
          Object.keys(sl).forEach((sk) => { if (slotAllowed.indexOf(sk) < 0) errors.push('unknown slot key: ' + sk); });
          if (typeof sl.label !== 'string' || !sl.label.trim() || sl.label.length > 80) errors.push('slot ' + idx + ' bad label');
          if (SEASONS16.indexOf(sl.season) < 0) errors.push('slot ' + idx + ' bad season');
          const expFam = String(sl.season || '').trim().split(/\s+/).pop();
          if (sl.family !== expFam) errors.push('slot ' + idx + ' family mismatch');
          if (!Array.isArray(sl.lab) || sl.lab.length !== 3 || !sl.lab.every((v) => typeof v === 'number' && isFinite(v))) errors.push('slot ' + idx + ' bad lab');
          if (allowedCast.indexOf(sl.castLevel) < 0) errors.push('slot ' + idx + ' bad castLevel');
          if (typeof sl.castFixApplied !== 'boolean') errors.push('slot ' + idx + ' bad castFixApplied');
        });
      }
      if (typeof raw.familyAgreement !== 'number' || raw.familyAgreement < 0 || raw.familyAgreement > 1) errors.push('bad familyAgreement');
      if (typeof raw.seasonAgreement !== 'number' || raw.seasonAgreement < 0 || raw.seasonAgreement > 1) errors.push('bad seasonAgreement');
      if (typeof raw.spreadDe2000 !== 'number' || !isFinite(raw.spreadDe2000) || raw.spreadDe2000 < 0 || raw.spreadDe2000 > 200) errors.push('bad spreadDe2000');
      if (typeof raw.trustScore !== 'number' || !Number.isInteger(raw.trustScore) || raw.trustScore < 0 || raw.trustScore > 100) errors.push('bad trustScore');
      if (allowedLabels.indexOf(raw.label) < 0) errors.push('bad label');
      if (SEASONS16.indexOf(raw.stableSeason) < 0) errors.push('bad stableSeason');
      if (errors.length) return { ok: false, errors };
      const clean = JSON.parse(serialized);
      clean.slots.forEach((sl) => { sl.lab = [Number(sl.lab[0].toFixed(1)), Number(sl.lab[1].toFixed(1)), Number(sl.lab[2].toFixed(1))]; });
      return { ok: true, value: clean };
    }

    function loadConsistency() {
      const r = readJson(CONSISTENCY_KEY);
      if (r.status === 'empty' || r.status === 'unavailable') return { status: r.status, consistency: null };
      if (r.status === 'corrupt') { backupOnce(CONSISTENCY_KEY, r.raw); return { status: 'corrupt', consistency: null }; }
      if (isObj(r.data) && typeof r.data.schemaVersion === 'number' && r.data.schemaVersion > 1) return { status: 'newer_version', consistency: null };
      const v = validateConsistencyRecord(r.data);
      if (!v.ok) { backupOnce(CONSISTENCY_KEY, r.raw); return { status: 'invalid', consistency: null, errors: v.errors }; }
      return { status: 'ok', consistency: v.value };
    }

    function saveConsistency(recObj) {
      const cur = loadConsistency();
      if (cur.status === 'newer_version') return { ok: false, errors: ['newer version'] };
      const candidate = isObj(recObj) ? Object.assign({ schemaVersion: 1, createdAt: recObj.createdAt || now() }, recObj) : recObj;
      const v = validateConsistencyRecord(candidate);
      if (!v.ok) return { ok: false, errors: v.errors };
      const w = write(CONSISTENCY_KEY, v.value);
      return w.ok ? { ok: true, consistency: v.value } : w;
    }

    function clearConsistency() {
      try { storage.removeItem(CONSISTENCY_KEY); } catch (_) { /* ignore */ }
      return { ok: true };
    }

    // ---- export / import / reset
    function exportAll() {
      const shop = loadShopping();
      const cap = loadCapsule();
      const occ = loadOccasions();
      const cons = loadConsistency();
      const payload = {
        exportVersion: 1,
        exportedAt: now(),
        note: 'Backup from this device. colourResults are included for reference only and are not re-imported by this file.',
        profile: loadProfile().profile,
        wardrobe: loadWardrobe().wardrobe,
        colourResults: readColourResults()
      };
      if (shop.status === 'ok' && (shop.shopping.matchItems.length || shop.shopping.impulseItems.length)) payload.shopping = shop.shopping;
      if (cap.status === 'ok' && cap.capsule) payload.capsule = cap.capsule;
      if (occ.status === 'ok' && occ.occasions.plans.length) payload.occasions = occ.occasions;
      if (cons.status === 'ok' && cons.consistency) payload.consistency = cons.consistency;
      return JSON.stringify(payload, null, 2);
    }

    /* Validates everything first; writes nothing unless the whole file is valid. */
    function importAll(text, options) {
      options = options || {};
      if (typeof text !== 'string' || text.length > 5000000) return { ok: false, errors: ['file missing or too large'] };
      if (FORBIDDEN_IMG_RE.test(text)) return { ok: false, errors: ['image data is never accepted'] };
      let d;
      try { d = JSON.parse(text); } catch (_) { return { ok: false, errors: ['not valid JSON'] }; }
      if (!isObj(d) || d.exportVersion !== 1) return { ok: false, errors: ['unsupported or missing exportVersion'] };
      const errors = [];
      let pv = null; let wv = null; let cv = null;
      if (d.profile !== null && d.profile !== undefined) { pv = validateProfile(d.profile); if (!pv.ok) pv.errors.forEach((e) => errors.push('profile: ' + e)); }
      if (d.wardrobe !== null && d.wardrobe !== undefined) { wv = validateWardrobe(d.wardrobe); if (!wv.ok) wv.errors.forEach((e) => errors.push('wardrobe: ' + e)); }
      if (d.shopping !== undefined && d.shopping !== null && !isObj(d.shopping)) errors.push('shopping: must be an object');
      if (d.capsule !== undefined && d.capsule !== null && !isObj(d.capsule)) errors.push('capsule: must be an object');
      if (d.occasions !== undefined && d.occasions !== null && !isObj(d.occasions)) errors.push('occasions: must be an object');
      if (d.consistency !== undefined && d.consistency !== null) {
        cv = validateConsistencyRecord(d.consistency);
        if (!cv.ok) cv.errors.forEach((e) => errors.push('consistency: ' + e));
      }
      if (errors.length) return { ok: false, errors };
      if (!options.replace) {
        const lp = loadProfile(); const lw = loadWardrobe();
        const ls = loadShopping(); const lc = loadCapsule(); const lo = loadOccasions(); const lcon = loadConsistency();
        if ((pv && lp.status === 'ok') || (wv && lw.status === 'ok' && lw.wardrobe.items.length)
            || (d.shopping && ls.status === 'ok' && (ls.shopping.matchItems.length || ls.shopping.impulseItems.length))
            || (d.capsule && lc.status === 'ok' && lc.capsule)
            || (d.occasions && lo.status === 'ok' && lo.occasions.plans.length)
            || (cv && lcon.status === 'ok' && lcon.consistency)) {
          return { ok: false, errors: ['existing data found; pass { replace: true } after the customer confirms'] };
        }
      }
      const imported = [];
      if (pv) { const w = write(PROFILE_KEY, pv.value); if (!w.ok) return w; imported.push('profile'); }
      if (wv) { const w = write(WARDROBE_KEY, wv.value); if (!w.ok) return w; imported.push('wardrobe'); }
      if (d.shopping && isObj(d.shopping)) { const w = saveShopping(d.shopping); if (!w.ok) return w; imported.push('shopping'); }
      if (d.capsule && isObj(d.capsule)) { const w = saveCapsule(d.capsule); if (!w.ok) return w; imported.push('capsule'); }
      if (d.occasions && isObj(d.occasions)) { const w = write(OCCASIONS_KEY, { schemaVersion: 1, updatedAt: now(), plans: Array.isArray(d.occasions.plans) ? d.occasions.plans.slice(0, 60) : [] }); if (!w.ok) return w; imported.push('occasions'); }
      if (cv) { const w = write(CONSISTENCY_KEY, cv.value); if (!w.ok) return w; imported.push('consistency'); }
      return { ok: true, imported, ignored: ['colourResults'] };
    }

    function reset(options) {
      options = options || {};
      const removed = [];
      [
        PROFILE_KEY, PROFILE_KEY + BACKUP_SUFFIX,
        WARDROBE_KEY, WARDROBE_KEY + BACKUP_SUFFIX,
        SHOPPING_KEY, SHOPPING_KEY + BACKUP_SUFFIX,
        CAPSULE_KEY, CAPSULE_KEY + BACKUP_SUFFIX,
        OCCASIONS_KEY, OCCASIONS_KEY + BACKUP_SUFFIX,
        CONSISTENCY_KEY, CONSISTENCY_KEY + BACKUP_SUFFIX,
        PROGRESS_KEY
      ].forEach((k) => {
        try { if (storage.getItem(k) !== null) { storage.removeItem(k); removed.push(k); } } catch (_) { /* ignore */ }
      });
      if (options.includeColourResults === true) {
        try { if (storage.getItem(RESULTS_KEY) !== null) { storage.removeItem(RESULTS_KEY); removed.push(RESULTS_KEY); } } catch (_) { /* ignore */ }
      }
      return { ok: true, removed };
    }

    return {
      isPersistent: () => storage.isPersistent(),
      loadProfile, ensureProfile, updateProfile, linkColourResult, readColourResults,
      loadWardrobe, addItem, updateItem, removeItem,
      loadShopping, saveShopping, addShoppingMatch, updateShoppingMatch, removeShoppingMatch,
      loadCapsule, saveCapsule,
      loadOccasions, saveOccasionPlan, removeOccasionPlan,
      loadConsistency, saveConsistency, clearConsistency,
      loadProgress, recordProgress,
      exportAll, importAll, reset
    };
  }

  // ------------------------------------------------------------------ report service
  function fmtMoney(v, cur) { return (cur ? cur + ' ' : '') + (Math.round(v * 100) / 100).toFixed(2); }

  /* Only completed sections are returned. Nothing is invented for empty data. */
  function buildReport(input) {
    const profile = input && input.profile ? input.profile : null;
    const items = input && input.wardrobe && Array.isArray(input.wardrobe.items) ? input.wardrobe.items : [];
    const sections = [];

    if (profile && profile.colour && profile.colour.primarySeason) {
      const c = profile.colour;
      const lines = ['Primary colour direction: ' + c.primarySeason];
      if (c.alternativeSeason) lines.push('Alternative direction: ' + c.alternativeSeason);
      if (c.confidence) lines.push('Result confidence: ' + c.confidence);
      ['undertone', 'depth', 'chroma', 'contrast'].forEach((k) => { if (c[k]) lines.push(k.charAt(0).toUpperCase() + k.slice(1) + ': ' + c[k]); });
      sections.push({ id: 'colour', title: 'Personal colour direction', lines });
    }
    if (profile && profile.style && (profile.style.preferredStyles.length || profile.style.lifestyle.length || profile.style.climate)) {
      const s = profile.style; const lines = [];
      if (s.preferredStyles.length) lines.push('Preferred styles: ' + s.preferredStyles.join(', '));
      if (s.lifestyle.length) lines.push('Lifestyle: ' + s.lifestyle.join(', '));
      if (s.climate) lines.push('Climate: ' + s.climate);
      sections.push({ id: 'style', title: 'Wardrobe preferences', lines });
    }
    if (profile && profile.budget && (profile.budget.currency || profile.budget.amount !== null)) {
      const b = profile.budget;
      sections.push({ id: 'budget', title: 'Budget', lines: ['Budget: ' + (b.amount !== null ? fmtMoney(b.amount, b.currency) : 'not set') + (b.currency && b.amount === null ? ' (currency ' + b.currency + ')' : '')] });
    }
    const owned = items.filter((x) => x.owned);
    if (owned.length) {
      const lines = ['Items recorded: ' + owned.length];
      const byDec = {};
      owned.forEach((x) => { byDec[x.decision] = (byDec[x.decision] || 0) + 1; });
      lines.push('Decisions: ' + Object.keys(byDec).sort().map((k) => k + ' ' + byDec[k]).join(', '));
      const spend = {}; const cpw = {};
      owned.forEach((x) => {
        if (typeof x.price !== 'number') return;
        const cur = x.currency || 'unspecified currency';
        spend[cur] = (spend[cur] || 0) + x.price;
        const r = costPerWear(x);
        if (r.value !== null) { (cpw[cur] = cpw[cur] || []).push(r.value); }
      });
      Object.keys(spend).sort().forEach((cur) => {
        lines.push('Recorded spend (' + cur + '): ' + (Math.round(spend[cur] * 100) / 100).toFixed(2));
        const arr = cpw[cur];
        if (arr && arr.length) lines.push('Average cost per wear (' + cur + '): ' + (Math.round((arr.reduce((a, b) => a + b, 0) / arr.length) * 100) / 100).toFixed(2) + ' (items with 0 wears count at full price)');
      });
      sections.push({ id: 'closet', title: 'Closet summary', lines });
    }
    const wanted = items.filter((x) => !x.owned && x.shoppingPriority);
    const shopMatches = input && input.shopping && Array.isArray(input.shopping.matchItems) ? input.shopping.matchItems.filter((x) => x.shortlisted) : [];
    if (wanted.length || shopMatches.length) {
      const sLines = wanted.map((x) => x.name + (typeof x.price === 'number' ? ' (about ' + fmtMoney(x.price, x.currency) + ')' : ''));
      shopMatches.forEach((m) => {
        sLines.push(m.name + ' [' + m.category + ' · ' + m.hex + ' · ' + m.classification + (m.customerOverride || m.recommendation ? ' · ' + (m.customerOverride || m.recommendation) : '') + ']');
      });
      sections.push({ id: 'shopping', title: 'Shopping priorities', lines: sLines });
    }
    const capsule = input && isObj(input.capsule) && Array.isArray(input.capsule.items) && input.capsule.items.length ? input.capsule : null;
    if (capsule) {
      const totalPieces = capsule.items.reduce((acc, it) => acc + (Number(it.qty) || 1), 0);
      const ownedPieces = capsule.items.filter((it) => it.owned).reduce((acc, it) => acc + (Number(it.qty) || 1), 0);
      const prioItems = capsule.items.filter((it) => it.shoppingPriority && !it.owned);
      const cLines = ['Planned capsule structure: ' + totalPieces + ' total pieces (' + ownedPieces + ' already owned)'];
      if (capsule.settings && capsule.settings.climate) cLines.push('Climate & context: ' + capsule.settings.climate + (capsule.settings.lifestyle ? ' · ' + capsule.settings.lifestyle : ''));
      if (prioItems.length) cLines.push('Capsule shopping gaps: ' + prioItems.slice(0, 8).map((it) => it.name + (it.shadeName ? ' (' + it.shadeName + ')' : '')).join(', '));
      if (Array.isArray(capsule.outfits) && capsule.outfits.length) cLines.push('Outfit formulas saved: ' + capsule.outfits.length);
      sections.push({ id: 'capsule', title: 'Capsule wardrobe plan', lines: cLines });
    }
    const occPlans = input && input.occasions && Array.isArray(input.occasions.plans) ? input.occasions.plans : [];
    if (occPlans.length) {
      sections.push({
        id: 'occasions',
        title: 'Occasion outfit plans',
        lines: occPlans.slice(0, 10).map((p) => (p.occasion || 'Occasion') + ' (' + (p.formality || 'flexible') + '): ' + (p.summary || p.selectedOption || 'Saved outfit formula'))
      });
    }
    if (input && input.blueprintSummary && Array.isArray(input.blueprintSummary.lines) && input.blueprintSummary.lines.length) {
      sections.push({ id: 'blueprint', title: 'Colour & beauty recommendations', lines: input.blueprintSummary.lines });
    }
    if (input && isObj(input.consistency) && typeof input.consistency.trustScore === 'number') {
      const cn = input.consistency;
      sections.push({
        id: 'consistency',
        title: 'Consistency check',
        lines: [
          'Trust Score: ' + cn.trustScore + '/100 (' + cn.label + ')',
          'Most consistent direction across ' + cn.n + ' lighting setups: ' + cn.stableSeason + ' (spread ΔE2000 ' + cn.spreadDe2000 + ')',
          'Consistency means your photos agree with each other; it does not guarantee accuracy.'
        ]
      });
    }
    if (profile && ((profile.fit && profile.fit.notes) || (profile.wardrobe && profile.wardrobe.notes))) {
      const nLines = [];
      if (profile.fit && profile.fit.notes) nLines.push('Fit & comfort notes: ' + profile.fit.notes);
      if (profile.wardrobe && profile.wardrobe.notes) nLines.push('Wardrobe notes: ' + profile.wardrobe.notes);
      sections.push({ id: 'notes', title: 'Useful styling notes', lines: nLines });
    }
    return {
      sections,
      disclaimer: 'Guided self-service styling aid generated on this device. It is not a professional colour analysis and does not promise a match for any unseen fabric or cosmetic.'
    };
  }

  function renderText(report) {
    const out = ['PERSONAL STYLE REPORT', ''];
    if (!report.sections.length) out.push('No completed sections yet. Complete a module to add it here.', '');
    report.sections.forEach((s) => { out.push(s.title.toUpperCase()); s.lines.forEach((l) => out.push('- ' + l)); out.push(''); });
    out.push(report.disclaimer);
    return out.join('\n');
  }

  function renderHtml(report) {
    const parts = ['<article class="report"><h1>Personal Style Report</h1>'];
    if (!report.sections.length) parts.push('<p>No completed sections yet. Complete a module to add it here.</p>');
    report.sections.forEach((s) => {
      parts.push('<section><h2>' + esc(s.title) + '</h2><ul>' + s.lines.map((l) => '<li>' + esc(l) + '</li>').join('') + '</ul></section>');
    });
    parts.push('<p><small>' + esc(report.disclaimer) + '</small></p></article>');
    return parts.join('');
  }

  return {
    PROFILE_KEY, WARDROBE_KEY, SHOPPING_KEY, CAPSULE_KEY, OCCASIONS_KEY, PROGRESS_KEY, CONSISTENCY_KEY, RESULTS_KEY, SEASONS16, ENUMS,
    createStorage, createSharedStore,
    validateProfile, validateItem, validateWardrobe, emptyProfile,
    costPerWear, buildReport, renderText, renderHtml
  };
});
