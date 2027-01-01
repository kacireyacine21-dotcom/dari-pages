const APP_ROOT = new URL('./', self.location.href);
const APP_PATH_KEY = APP_ROOT.pathname.replace(/[^a-z0-9]+/gi, '-');
const CACHE_PREFIX = `dari${APP_PATH_KEY}-`;
const CACHE_NAME = `${CACHE_PREFIX}v3`;
const INDEX_URL = new URL('index.html', APP_ROOT).href;
const CORE_ASSETS = [
  APP_ROOT.href,
  INDEX_URL,
  new URL('manifest.webmanifest', APP_ROOT).href,
  new URL('icons/icon-192.png', APP_ROOT).href,
  new URL('icons/icon-512.png', APP_ROOT).href
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(CORE_ASSETS)));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys
        .filter(key => key !== CACHE_NAME && (key.startsWith(CACHE_PREFIX) || /^sakanat-v\d+$/.test(key)))
        .map(key => caches.delete(key))
    ))
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  const requestUrl = new URL(event.request.url);
  if (
    event.request.method !== 'GET' ||
    requestUrl.origin !== APP_ROOT.origin ||
    !requestUrl.pathname.startsWith(APP_ROOT.pathname)
  ) return;

  event.respondWith(fetch(event.request).catch(async () => {
    const cache = await caches.open(CACHE_NAME);
    const cachedResponse = await cache.match(event.request);
    if (cachedResponse) return cachedResponse;
    if (event.request.mode === 'navigate') {
      const cachedIndex = await cache.match(INDEX_URL);
      if (cachedIndex) return cachedIndex;
    }
    return Response.error();
  }));
});
