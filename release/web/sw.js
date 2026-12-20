/* F10 Versioned Offline Service Worker — Same-Origin Only, <= 12 MB Core Shell */
'use strict';

const CACHE_VERSION = "glowup-v3-66a3c2e8df";
const LAZY_CACHE = CACHE_VERSION + '-assets';
const PRECACHE_URLS = [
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
  "./js/viral_tools.js",
  "./blueprint/",
  "./blueprint/index.html",
  "./planner/",
  "./planner/index.html"
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) => cache.addAll(PRECACHE_URLS))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(
      keys.map((k) => (k !== CACHE_VERSION && k !== LAZY_CACHE) ? caches.delete(k) : Promise.resolve())
    )).then(() => self.clients.claim())
  );
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (/\/(api|checkout|order|refunds|support|admin)(\/|$)/.test(url.pathname)) return;

  const isLazyAsset = url.pathname.includes('/assets/cards/') || url.pathname.includes('/assets/lookbooks/');
  if (isLazyAsset) {
    event.respondWith(
      caches.open(LAZY_CACHE).then((cache) =>
        cache.match(req).then((cached) => cached || fetch(req).then((resp) => {
          if (resp && resp.status === 200) cache.put(req, resp.clone());
          return resp;
        }))
      )
    );
    return;
  }

  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      const netFetch = fetch(req).then((resp) => {
        if (resp && resp.status === 200) {
          caches.open(CACHE_VERSION).then((c) => c.put(req, resp.clone()));
        }
        return resp;
      }).catch(() => cached);
      return cached || netFetch;
    })
  );
});
