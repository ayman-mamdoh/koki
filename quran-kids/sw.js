const SHELL = 'qk-shell-v1';
const AUDIO = 'qk-audio-v1';
const CORE = [
  './', 'index.html', 'app.css', 'app.js', 'manifest.webmanifest',
  'data/quran.json', 'fonts/amiri-quran.woff2', 'fonts/baloo-ar.woff2',
  'icons/icon-192.png', 'icons/icon-512.png'
];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(SHELL);
    for (const u of CORE) { try { await c.add(new Request(u, { cache: 'reload' })); } catch (err) { } }
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k !== SHELL && k !== AUDIO).map(k => caches.delete(k)));
    self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // تلاوة: من الكاش أولًا (حتى تعمل بدون إنترنت بعد التحميل)
  if (url.hostname === 'cdn.islamic.network') {
    e.respondWith((async () => {
      const cache = await caches.open(AUDIO);
      const hit = await cache.match(req.url);
      if (hit) return hit;
      try {
        const res = await fetch(req);
        if (res && (res.ok || res.type === 'opaque')) cache.put(req.url, res.clone());
        return res;
      } catch (err) {
        return new Response('', { status: 504 });
      }
    })());
    return;
  }

  if (url.origin !== location.origin) return;

  e.respondWith((async () => {
    const cache = await caches.open(SHELL);
    const hit = await cache.match(req);
    const net = fetch(req).then(res => {
      if (res && res.ok) cache.put(req, res.clone());
      return res;
    }).catch(() => null);
    return hit || (await net) || new Response('غير متاح بدون إنترنت', { status: 504 });
  })());
});
