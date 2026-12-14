/* 极简 Service Worker
   策略：页面/样式/脚本/数据一律「网络优先，失败回退缓存」，
        图片字体等静态资源「缓存优先」。
   原因：这个站每周都在改数据，缓存优先会让老用户一直看到旧版本。 */

const CACHE = 'haida-career-v18';
const ASSETS = [
  './',
  './index.html',
  './browse.html',
  './calendar.html',
  './about.html',
  './coop.html',
  './report.html',
  './share.html',
  './js/share.js',
  './data/majors.json',
  './assets/qr-wechat.png',
  './assets/qr-mp.png',
  './css/style.css',
  './css/portal.css',
  './js/app.js',
  './manifest.webmanifest'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// 这些每次都要拿最新的
function isLive(path) {
  return path.endsWith('.json')
    || path.endsWith('/')
    || /\.(html|css|js|webmanifest)$/i.test(path);
}

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;

  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;

  if (isLive(url.pathname)) {
    e.respondWith(
      fetch(e.request).then(r => {
        const copy = r.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {});
        return r;
      }).catch(() => caches.match(e.request).then(hit => hit || Response.error()))
    );
    return;
  }

  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {});
      return r;
    }).catch(() => Response.error()))
  );
});
