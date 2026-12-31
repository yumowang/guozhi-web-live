const CACHE = 'guozhi-v57';
const ASSETS = ['./', 'index.html', 'privacy.html', 'manifest.json', 'icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'og-image.png', 'screenshot-mobile-home.png', 'screenshot-wide-home.png'];

/* v3.31：逐资源容错预缓存 —— 单个资源失败不再让整次安装失败；首次安装直接接管，旧版本等待用户点「立即更新」 */
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    try {
      const c = await caches.open(CACHE);
      await Promise.all(ASSETS.map(async u => {
        try {
          const res = await fetch(u, { cache: 'reload' });
          if (res && (res.ok || res.type === 'opaque')) await c.put(u, res.clone());
        } catch (err) {}
      }));
    } catch (err) {}
    if (!self.registration.active) return self.skipWaiting();
  })());
});

self.addEventListener('message', e => {
  if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    try {
      const cur = await caches.open(CACHE);
      const n = (await cur.keys()).length;
      // 仅当新缓存基本完整时才清理旧缓存；离线更新导致新缓存不完整时保留旧缓存兜底
      if (n >= ASSETS.length - 2) {
        const ks = await caches.keys();
        await Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)));
      }
    } catch (err) {}
    return self.clients.claim();
  })());
});

function fetchWithTimeout(req, ms) {
  return new Promise((resolve, reject) => {
    let done = false;
    const timer = setTimeout(() => { if (!done) { done = true; reject(new Error('timeout')); } }, ms);
    fetch(req).then(res => { if (!done) { done = true; clearTimeout(timer); resolve(res); } },
                     err => { if (!done) { done = true; clearTimeout(timer); reject(err); } });
  });
}

async function shellFallback() {
  try {
    for (const k of await caches.keys()) {
      const c = await caches.open(k);
      const hit = (await c.match('./')) || (await c.match('index.html'));
      if (hit) return hit;
    }
  } catch (err) {}
  return null;
}

function offlineDoc() {
  const html = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>果知 · 暂时离线</title><style>body{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#faf6f0;color:#2b2118;display:flex;min-height:100vh;margin:0;align-items:center;justify-content:center;padding:24px;box-sizing:border-box}main{max-width:420px;text-align:center}h1{font-size:22px;margin:0 0 10px}p{font-size:14px;line-height:1.8;color:#6b5b4d;margin:0 0 18px}button{background:#bf4310;color:#fff;border:0;border-radius:999px;padding:10px 22px;font-size:14px;font-weight:700;cursor:pointer}</style></head><body><main><h1>果知 · 暂时离线</h1><p>还没有可用的离线缓存。请连接网络后重新打开一次，之后就能离线查看已缓存的页面与数据。</p><button onclick="location.reload()">重新加载</button></main></body></html>';
  return new Response(html, { status: 200, headers: { 'Content-Type': 'text/html;charset=utf-8' } });
}

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  // 跨域资源（如 CDN 上的云 SDK、反地理编码服务）不接管
  if (url.origin !== self.location.origin) return;

  // 页面导航：网络优先，3.5 秒未返回或离线时回退到已缓存页面
  if (e.request.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const res = await fetchWithTimeout(e.request, 3500);
        if (res && res.ok) {
          try { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {}); } catch (err) {}
          return res;
        }
      } catch (err) {}
      const hit = (await caches.match(e.request)) || (await shellFallback());
      if (hit) return hit;
      return offlineDoc();
    })());
    return;
  }

  // 静态资源：缓存优先，未命中再走网络并回写当前缓存；离线时返回 504 而不是错误 HTML
  e.respondWith((async () => {
    const hit = await caches.match(e.request);
    if (hit) return hit;
    try {
      const res = await fetch(e.request);
      if (res && res.ok) {
        try { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {}); } catch (err) {}
      }
      return res;
    } catch (err) {
      return new Response('', { status: 504, statusText: 'Offline' });
    }
  })());
});
