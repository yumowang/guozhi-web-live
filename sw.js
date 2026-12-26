const CACHE = 'guozhi-v23';
const ASSETS = ['./', 'index.html', 'manifest.json', 'icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'og-image.png', 'screenshot-mobile-home.png', 'screenshot-wide-home.png'];
self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()).catch(() => {})
  );
});
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  // 跨域资源（如 CDN 上的云 SDK）不接管
  if (url.origin !== self.location.origin) return;
  // 页面导航请求走网络优先，避免更新后仍看到旧版页面
  if (e.request.mode === 'navigate') {
    e.respondWith(
      fetch(e.request).then(res => {
        try { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {}); } catch (err) {}
        return res;
      }).catch(() => caches.match(e.request).then(hit => hit || caches.match('./')))
    );
    return;
  }
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
      try {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {});
      } catch (err) {}
      return res;
    }).catch(() => caches.match('./')))
  );
});
