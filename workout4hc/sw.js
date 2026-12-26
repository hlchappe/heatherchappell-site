/* Service worker: keeps the app opening with no signal. The app page is fetched fresh when online and the last
   signed-in copy is used when offline; the exercise list, scripts and pictures come from the cache. Saving and
   syncing go straight to the network (store.js keeps an outbox for when there is none). */
const V = 'wkhc-f80ff7026b';
const SHELL = ['./', '/workout4hc/store.js', '/workout4hc/data/ex.json', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => Promise.all(SHELL.map(u => c.add(new Request(u, { credentials: 'same-origin' })).catch(() => {})))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('wkhc-') && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, url = new URL(r.url);
  if (r.method !== 'GET' || url.origin !== location.origin) return;
  const scope = new URL(self.registration.scope).pathname;
  const p = url.pathname;
  if (r.mode === 'navigate' && (p === scope || p === scope + 'index.php')) {
    e.respondWith(fetch(r).then(res => {
      if (res.ok && res.headers.get('X-WK-App')) { const cp = res.clone(); caches.open(V).then(c => c.put('./', cp)); }
      return res;
    }).catch(() => caches.match('./', { cacheName: V }).then(m => m || Response.error())));
    return;
  }
  if (p.endsWith('/api/thumb.php')) {
    e.respondWith(caches.open(V).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }))));
    return;
  }
  if (p.includes('/api/') || p.includes('/setup/') || p.includes('/import/')) return;
  if (p === '/workout4hc/store.js' || p === '/workout4hc/data/ex.json' || p.startsWith(scope)) {
    e.respondWith(caches.open(V).then(c => c.match(r).then(m => {
      const net = fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }).catch(() => m);
      return m || net;
    })));
  }
});
