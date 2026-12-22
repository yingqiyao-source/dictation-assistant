// 默写助手 PWA 缓存策略
// 关键：index.html/manifest 用 network-first（更新后设备立即拿到新版，离线时回退缓存）；
//       其余静态资源（vendor/models/audio）用 cache-first（大文件只下载一次）。
const VERSION = 'dictation-v2-20261222';
const CACHE = VERSION;
const SHELL = ['/index.html', '/manifest.json'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // 应用外壳（index.html / manifest）：network-first，保证更新即时生效
  if (url.origin === self.location.origin && (url.pathname === '/' || url.pathname === '/index.html' || url.pathname === '/manifest.json')) {
    e.respondWith(
      fetch(req).then(res => {
        if (res && res.ok) {
          const clone = res.clone();
          caches.open(CACHE).then(c => c.put(req, clone));
        }
        return res;
      }).catch(() => caches.match(req).then(r => r || caches.match('/index.html')))
    );
    return;
  }

  // 其余静态资源：cache-first（大文件只下载一次，离线可用）
  e.respondWith(
    caches.match(req).then(r => r || fetch(req).then(res => {
      if (res && res.ok && res.type === 'basic') {
        const clone = res.clone();
        caches.open(CACHE).then(c => c.put(req, clone));
      }
      return res;
    }))
  );
});
