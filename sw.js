// AYK+ çevrimdışı önbellek. Uygulamayı güncellediğinde aşağıdaki sürümü artır (v4, v5...).
const CACHE = 'aykplus-v102';
const FILES = ['./', './index.html', './manifest.json', './icon.png', './icon-192.png', './icon-512.png', './img/kas-3d-etiket.png', './img/kas-3d-isik.webp', './vendor/zxing.min.js', './foods.js', './privacy.html', './support.html'];   // v93: gizlilik / destek uygulama penceresinde, internetsiz de
// İnternet bu süre içinde yanıt vermezse (spor salonunda zayıf sinyal) önbellekteki kopya açılır.
const NET_TIMEOUT_MS = 3000;
// v63: hareket görselleri (img/hareket/*.webp, ~16 MB) baştan indirilmez; görüldükçe AYRI önbelleğe girer. Bu önbellek
// sürüm değişince silinmez (görsel dosyası değişirse adı / IMG_CACHE numarası değişir). Önce önbellek, yoksa internet.
const IMG_CACHE = 'aykplus-gorsel-1';
// v98: aynı adla yeniden çizilen görseller; güncellemede yalnız bunlar silinir, ilk görüldüğünde yenisi iner (öbürleri durur).
// Yeni bir görsel aynı adla değişirse numarasını ekle; bir sonraki sürümde liste boşaltılabilir.
const IMG_CHANGED = [3, 10, 11, 12, 36, 68, 76, 82, 89, 91, 122, 126, 133, 145, 148, 155, 168, 170,
  ...Array.from({ length: 104 }, (_, i) => 189 + i)];   // v99: mobilite görselleri (189–292) lavantadan mora
const IMG_PATH = '/img/';   // v64: img/olcu/ (ölçü rehberi) de aynı kalıcı görsel önbelleğinde
// Bir istek zaman aşımına uğrar ya da internet yoksa, sonraki 30 sn boyunca dosyalar beklemeden önbellekten verilir
// (sayfa + foods.js için ayrı ayrı 3'er sn beklenmesin). İnternet yanıtı yine arka planda önbelleği günceller.
const SLOW_WINDOW_MS = 30000;
let netSlowUntil = 0;

self.addEventListener('install', e => {
  // v52: foods-en.js yalnızca çalışma anında önbelleğe girer; eski önbellek silinmeden önce yenisine taşınır
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)
    .then(() => caches.match('./foods-en.js', { ignoreSearch: true }))
    .then(r => r ? c.put('./foods-en.js', r) : null)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== IMG_CACHE).map(k => caches.delete(k))))
    .then(() => caches.open(IMG_CACHE)).then(c => Promise.all(IMG_CHANGED.map(n => c.delete('./img/hareket/' + n + '.webp', { ignoreSearch: true }))))
    .catch(() => {}));
  self.clients.claim();
});

// v25: Önce internetten dene (güncel kalsın). Şu durumlarda önbellekteki kopya açılır:
//  - internet yok,
//  - sunucu hata döndürdü (404 / 5xx; örn. GitHub Pages kapalı),
//  - 3 saniyede yanıt gelmedi (yanıt sonradan gelirse önbellek arka planda güncellenir).
// index.html yedeği yalnızca sayfa açılışında kullanılır (foods.js gibi dosyalara HTML dönmez).
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || !req.url.startsWith(self.location.origin)) return;
  const path = new URL(req.url).pathname;
  // v67/v68: kas haritası (img/kas-3d-*) kurulumda önbelleğe alınır ve sürümle yenilenir (etiket indeksleri koda bağlı) → kalıcı görsel önbelleğine girmez
  if (path.includes(IMG_PATH) && !path.includes('/kas-3d-')) {
    e.respondWith(caches.open(IMG_CACHE).then(c => c.match(req, { ignoreSearch: true }).then(hit => hit || fetch(req).then(res => {
      if (res && res.ok) { const copy = res.clone(); e.waitUntil(c.put(req, copy).catch(() => {})); }
      return res;
    }).catch(() => Response.error()))));   // v82: önbellekte yok + çevrimdışı: yakalanmamış hata yerine ağ hatası
    return;
  }
  const isPage = req.mode === 'navigate';
  const fromCache = () => caches.match(req, { ignoreSearch: true })
    .then(r => r || (isPage ? caches.match('./index.html') : undefined));

  const net = fetch(req).then(res => {
    if (res && res.ok) {
      const copy = res.clone();
      e.waitUntil(caches.open(CACHE).then(c => c.put(req, copy)).catch(() => {}));
    }
    return res;
  });
  // Ağ isteği zaman aşımından sonra da sürer; tamamlanana kadar service worker kapanmasın.
  e.waitUntil(net.then(() => {}, () => {}));

  e.respondWith(new Promise(resolve => {
    let done = false;
    const finish = r => { if (!done && r) { done = true; resolve(r); } };
    const fallback = res => fromCache().then(r => {
      if (r) finish(r);
      else finish(res || Response.error());
    });
    const wait = Date.now() < netSlowUntil ? 0 : NET_TIMEOUT_MS;
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      if (wait) netSlowUntil = Date.now() + SLOW_WINDOW_MS;
      fromCache().then(r => finish(r));   // önbellekte yoksa ağı beklemeye devam et
    }, wait);
    net.then(res => {
      clearTimeout(timer);
      if (res && wait && !timedOut) netSlowUntil = 0;   // zamanında yanıt geldi: internet iyi
      if (res && (res.ok || res.type === 'opaqueredirect')) finish(res);   // yönlendirme hata değildir
      else fallback(res);                 // 404 / 5xx → önbellek; o da yoksa sunucunun yanıtı
    }, () => {
      clearTimeout(timer);
      netSlowUntil = Date.now() + SLOW_WINDOW_MS;
      fallback(null);                      // internet yok → önbellek; o da yoksa ağ hatası
    });
  }));
});
