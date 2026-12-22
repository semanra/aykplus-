---
paths:
  - "tests/**"
  - "scripts/kontrol/**"
---
# Testler ve kontrol araçları

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- **WebKit (v61 sonrası, iPhone'daki Safari motoru):** `npm run test:webkit` (= `run_all.py --webkit`; ilk seferde `python -m playwright install webkit`). Test dosyaları değişmez: `tests/webkit/sitecustomize.py` `p.chromium`'u WebKit'e çevirir. `run_all.py` ayrıca ad parçasıyla süzer (`python tests/run_all.py --webkit v41_ v13_`). Playwright'ın Windows WebKit'i farkları (iPhone'da YOK, uygulama hatası değil): IndexedDB işlemi ~15 ms (açılış ~450 ms; `ortak_tohum` her `goto`/`reload` sonrası `window.aykBooted`'u en fazla 3 sn bekler), sayfa kapanırken bitmemiş IndexedDB yazması iptal → aynadan içe alma (tasarım gereği, veri doğru), `SpeechSynthesisUtterance` / `new Touch` / `navigator.mediaDevices` / pano izni yok (testler sahte nesne kurar), `route()` service worker'ın isteklerini görmez (ağ taklidi yapan testler `service_workers="block"`). Yeni testte sabit `wait_for_timeout` yerine koşul bekle. Sürüm çıkarırken ikisi de geçmeli.
- **Dil (v61 sonrası):** her `new_context(...)` dili açıkça verir (`locale="tr-TR"` / `"en-US"` / `"en-GB"`); yeni testte de unutma, yoksa test bilgisayarın diline bağlı olur. Saat dilimi bilinçli olarak sabitlenmez (Python tarafı da tarih kullanıyor). İngilizce sistem taklidi: Chromium'a `--lang=en-US` ekleyip bütün paketi çalıştırmak.
- Testler `tests/shots/` klasörüne ekran görüntüsü kaydeder (git'e girmez). Görsel değişikliklerde bu görüntülere bakıp kontrol et.
- **Kontrol araçları (v35, `scripts/kontrol/`):** `npm run kontrol` (ekran karşılaştırma + ölçüm), `bozuk_veri.py`, `html_enjeksiyon.py`; ayrıntı `scripts/kontrol/CLAUDE.md` (o klasörde çalışırken yüklenir). Veri yapısı veya normalizeState değişince `bozuk_veri.py` ve `html_enjeksiyon.py`'yi de çalıştır; yeni ekran eklenince `ortak.py` listesine ekle.
- Testler açılış animasyonunu (splash) bir başlangıç betiğiyle atlar. **v44:** yeni testler `from ortak_tohum import TEST_INIT` kullanır (`add_init_script(TEST_INIT)`): splash'i kaldırır ve `window.AYK_TEST_SEED` ile sahibin eski varsayılan kaydını (`tests/fixtures/eski_varsayilan.json`) tohum yapar, böylece kurulum ekranı çıkmaz; kısmi tohum `with_defaults(seed)` ile tamamlanır. Gerçek yeni kurulum yolunu denemek için tohumsuz `SEED_ONLY`/boş başlatılır (`localStorage.clear()` + `indexedDB.deleteDatabase('aykplus')`). `kontrol` aracı kurulum 1–7 ve boş başlangıç ekranlarını tohumsuz çeker (`ONBOARD_SCREENS`, `FRESH_SCREENS`).
- **Windows'ta Python (22 Aralık 2026):** eski testlerin bir kısmı sunucuyu `python3` adıyla açar. PATH'teki `python3` Microsoft Store kısayoluysa bu testler `ERR_CONNECTION_REFUSED` ile düşer (uygulama hatası değil). Çözüm: gerçek Python'dan bir sanal ortam kur, `Scripts/python.exe`'yi `Scripts/python3.exe` olarak kopyala, bu klasörü PATH'in başına koy ve `PYTHONUTF8=1` ver.
