---
paths:
  - "ios/**"
  - "src/app/42-*.js"
  - "src/app/43-*.js"
  - "src/app/44-*.js"
  - "src/app/45-*.js"
  - "scripts/native.mjs"
  - "codemagic.yaml"
  - "capacitor.config.json"
  - "sw.js"
  - "tests/test_v8[6-9]*.py"
  - "tests/test_v25_sw.py"
---
# iPhone uygulaması (v86–v93)

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- (v93) Uygulamanın içinden kendi sayfasına (aynı kapsamda bir .html) ASLA doğrudan gidilmez — ana ekran uygulamasında geri dönüş yok; pencerede göster (`openDocPage`, `#docModal`). Uygulama GitHub Pages'e hiç bağlanmaz.
- (v89) `ios/App/AykSayac` uzantısının `MARKETING_VERSION`'ı uygulamanınkiyle aynı olmalı (CI yalnız derleme numarasını eşitler). Sürüm öncesi `npm run sim` (sanal kullanıcı simülasyonu); v90'dan beri ayrıca `npm run sim:dokunma`, `npm run sim:zaman`.
- (v87) iCloud'a yazan kod yalnız `icloudSync` üzerinden; başka kurulumun dosyasının üzerine sormadan yazılmaz; Swift değişince Codemagic derlemesiyle doğrula (Mac yok).
- (v86) iPhone uygulaması: Capacitor 8, `ios/`, `codemagic.yaml`, `scripts/native.mjs` → `www/` (plan `docs/PLAN-asama-B.md`). Dosya indirme/paylaşma, dış bağlantı, service worker gibi tarayıcıya özgü davranışlar `isNative()` ile dallanır; uygulamada `<a download>` çalışmaz. `ios/` değişince `npx cap sync ios`.
- **iOS sınırları (çözmeye çalışma, kullanıcıya dürüstçe söyle):** web uygulamasında (PWA) titreşim API'si yok, uygulama kapalıyken sayaç sesi çalmaz, bildirim sunucu ister, Apple Sağlık bağlanamaz; sessiz modda ses çıkmaz. iPhone uygulamasında (v89) dinlenme bildirimi, titreşim ve kilit ekranı sayacı yerel olarak var (`45-sayac-yerel.js`).
- **Çevrimdışı:** `sw.js` (service worker) dosyaları önbelleğe alır; spor salonunda internetsiz çalışır. v25'ten beri: önce internet; internet yoksa, sunucu 404/5xx döndürürse veya 3 sn'de yanıt gelmezse önbellekteki kopya açılır (zaman aşımından sonra 30 sn boyunca dosyalar beklemeden önbellekten verilir, yanıt arka planda önbelleği günceller). `index.html` yedeği yalnızca sayfa açılışında (`navigate`) kullanılır. Test: `tests/test_v25_sw.py` (kendi sunucusuyla 404/503/yavaş/çevrimdışı).
- **Dosyalar:** `42-yerel` (`isNative`/`capPlugin`/`nativeShareFile`, `applyZoom`, `diagLog`) · `43-icloud` (`AykICloudPlugin.swift`) · `44-etiket-oku` (`AykOcrPlugin.swift`) · `45-sayac-yerel` (`AykLivePlugin.swift` + uzantı `ios/App/AykSayac/`).
- Telefon dışına OTOMATİK yedek web sürümünde mümkün değil; iPhone uygulamasında iCloud.
- (v96) `AykSayacAttributes.ContentState.next` (isteğe bağlı): kilit ekranında "Sıradaki: …" (`ntNextText()`); metin değişince `nativeTimerNext()` bildirimi ve sayacı yeniden kurar.
