/* 오프라인용: 처음 열 때 파일을 저장해 두고, 인터넷이 없으면 저장본으로 연다.
   화면(index.html)은 인터넷이 되면 새 버전을 먼저 받는다. 신호가 약해 4초 안에 못 받으면 저장본으로 열고, 받던 새 버전은 다음에 열 때 쓴다.
   저장본은 앱 주소(폴더 자체·index.html)의 정상 응답으로만 바꾼다 — 없는 주소의 404 화면이 저장본을 덮어쓰지 않게. */
const CACHE = 'aptopt-c5c65c3746';
const ROOT = new URL('./', location.href).pathname;
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'favicon.png', 'gs-logo.png', 'xi-white.png', 'xi-navy.png', 'pdf.min.mjs', 'pdf.worker.min.mjs', 'demo-1a.xlsx', 'demo-1b.xlsx', 'demo-2a.xlsx', 'demo-2b.xlsx'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {
    const path = new URL(r.url).pathname, app = path === ROOT || path === ROOT + 'index.html';
    const saved = () => caches.match('./').then(m => m || caches.match('index.html'));
    const net = fetch(r).then(res => { if (!app || !res.ok) return res; const cp = res.clone(); return caches.open(CACHE).then(c => c.put('./', cp)).then(() => res, () => res); });
    e.waitUntil(net.catch(() => {}));
    if (!app) { e.respondWith(net.catch(() => saved().then(m => m || Response.error()))); return; }
    e.respondWith(new Promise(done => {
      let over = false; const fin = x => { if (!over) { over = true; done(x); } };
      const t = setTimeout(() => saved().then(m => { if (m) fin(m); }), 4000);
      net.then(res => { clearTimeout(t); if (res.ok) fin(res); else saved().then(m => fin(m || res)); },
               () => { clearTimeout(t); saved().then(m => fin(m || Response.error())); });
    }));
    return;
  }
  e.respondWith(caches.match(r, {ignoreSearch: true}).then(m => m || fetch(r)));
});
