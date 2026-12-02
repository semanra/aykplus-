# AYK+ — Güvenlik incelemesi (2 Aralık 2026, v93)

Kod DEĞİŞTİRİLMEDİ; yalnız bulgular. Düzeltmeler kullanıcı onayıyla ayrı sürümde yapılır.
Kapsam: `src/app/*.js`, `src/markup.html`, `sw.js`, `privacy.html` / `support.html`, iOS Swift eklentileri (`ios/App/App/*.swift`, `ios/App/AykSayac/`), `capacitor.config.json`, `codemagic.yaml`, `vendor/zxing.min.js`, bütün git geçmişi (249 commit).
Ölçüt: OWASP MASVS'in yalnız yerel veri tutan bir uygulamaya uyan maddeleri (veri saklama, dış veri girişi, ağ, üçüncü parti, gizli bilgi).

## Özet

- **Yüksek önemde bulgu yok.** Kullanıcı metni ve dış veri (Open Food Facts, etiket okuma, yedek dosyası, iCloud) her yerde `esc()` / `num()` / `textContent` ile işleniyor; doğrulanmış bir betik enjeksiyonu (XSS) bulunmadı.
- **Gizli anahtar yok:** güncel dosyalarda ve git geçmişinin tamamında API anahtarı, şifre, sertifika ya da `.p8` / `.env` dosyası yok (`scripts/gizli_tara.py --gecmis` + elle anahtar kelime taraması). Codemagic anahtarları Codemagic'in kendi kasasında ("AYK ASC").
- Aşağıdaki maddeler derinlemesine savunma ve sağlamlık içindir.

## Orta

**1. Web uygulaması `semanra.github.io` kökünü (origin) başka sayfalarla paylaşıyor.**
Tarayıcı verileri adres köküne göre ayırır. Aynı GitHub hesabından yayınlanan HER sayfa (ör. ileride açılacak başka bir proje, bir deneme sayfası) web uygulamasının verilerini (IndexedDB `aykplus`, `ayk_plus_v5_state`) okuyabilir / silebilir; hesapta `semanra.github.io` adlı kök depo açılırsa onun service worker'ı uygulamanın isteklerine de karışabilir.
Olasılık düşük (sahibin kendi hesabına sayfa koyması gerekir), ama etkisi bütün veri.
Öneri: bu hesaptan başka GitHub Pages sitesi yayınlamamak. Planlanan depo ayrımında (yeni herkese açık `aykplus-` deposu) yalnız `privacy.html` / `support.html` bulunacağı için sorun yok — o depoya başka betik/sayfa konmamalı. iPhone uygulaması bundan etkilenmez (kendi kökü `capacitor://localhost`).

## Düşük

**2. Yedek dosyasındaki profil fotoğrafı adresi doğrulanmıyor.** `02-arayuz.js:443-447`, `08-profil-yedek.js:171,181`; `normalizeState` alanın `data:image/` ile başladığına bakmıyor.
Biri hazır bir yedek dosyası verip içine `https://...` adresi koyarsa uygulama her açılışta o sunucuya istek atar (IP + zaman öğrenilir; betik çalışmaz). Gizlilik sayfasındaki "yalnız Open Food Facts" sözünü bozar.
Öneri: `normalizeState`'te `data:image/` ile başlamıyorsa alanı boşalt + test.

**3. `constructor` / `__proto__` adlı kategori veya hareket bazı pencereleri açılmaz yapar.** Doğrulandı: `11-mutfak-akilli.js:188`, `41-gecmis-gun.js:74` (`(cats[cat] = cats[cat] || []).push`); benzeri `39-antrenman-duzelt.js:104`.
Özel besinin kategorisi "constructor" olursa (elle ya da yedek dosyasıyla) tarif malzemesi seçici / geçmiş güne ekleme penceresi hata verir. Veri kaybı yok; genel prototip kirlenmesi yok.
Öneri: bu tablolar `Object.create(null)` veya `Map`; `scripts/kontrol/html_enjeksiyon.py`'ye "constructor / __proto__ adları" senaryosu.

**4. Yedek dosyasında boyut sınırı yok.** `08-profil-yedek.js:587,608-615`. Yüzlerce MB'lık dosya sekmeyi dondurabilir (denenmedi). Mevcut veri bozulmaz (onaydan önce değişmez).
Öneri: 50 MB üstünde uyarıp dur.

**5. Sabit tablolara erişimde kendi-özellik kontrolü eksik.** Ör. `ex.equip = "constructor"` → `10-antrenman-arayuzu.js:21` çipte anlamsız metin (HTML oluşmaz). Öneri: `hasOwnProperty`.

## Bilgi

6. **İçerik güvenlik politikası (CSP) yok.** Bugün açık yok, ama tek bir unutulmuş `esc()` doğrudan betik çalıştırır. Satır içi `onclick` yoğun olduğu için tam CSP zor; ileride `connect-src 'self' https://world.openfoodfacts.org` gibi kısmi bir CSP düşünülebilir.
7. **Kilit ekranı / bildirimde hareket adı görünür** (`45-sayac-yerel.js:52-68`, `AykLivePlugin.swift:32`). Sağlık verisi değil; kabul edilebilir.
8. **Telefondaki veri şifrelemesi iOS varsayılanı** ("ilk kilit açılışına kadar"). Daha sıkı koruma istenirse `App.entitlements`'a `com.apple.developer.default-data-protection` eklenebilir (doğrulanmadı, isteğe bağlı).
9. **Etiket okuma eklentisinde nadir çökme riski** (`AykOcrPlugin.swift:26,73,105`: `pending` iki iş parçacığından erişiliyor). Güvenlik değil. Öneri: erişimi ana kuyruğa al.
10. **Service worker sorgu dizeli her isteği ayrı önbelleğe alıyor** (`sw.js:49-53`). Yalnız aynı kök ve başarılı yanıt → zehirlenme yok; önbellek biraz şişebilir.

## Sorunsuz bulunanlar

- Open Food Facts: barkod yalnız rakam, ad/marka `esc`, değerler `num`, 10 sn zaman aşımı.
- Etiket okuma metni yalnız `.value` / `.textContent` ile.
- Yedek, iCloud ve kurtarma kopyası aynı yoldan (`restoreFromText` → `looksLikeBackup` → onay → `normalizeState`); hata olursa mevcut veri değişmez, önce iç yedek alınır.
- 85 `innerHTML` yeri tarandı: kimlikler `esc(JSON.stringify())`, tarih anahtarları `esc`, sayılar `num` / `fmtInt`; bildirim ve onay pencereleri `textContent`.
- CSV dışa aktarma formül enjeksiyonuna karşı korumalı; CSV içe alma yok. Paylaşım kartı canvas'a çizilir.
- `privacy.html` / `support.html`: `?tema` yalnız `dark|light`.
- iCloud eklentisi: sabit dosya adları, yol geçişi yok, atomik yazma.
- Capacitor: `server.url` / `allowNavigation` yok, uygulama yerel dosyadan açılır; özel URL şeması yok; ATS istisnası yok.
- Veriden açılan URL yok (dış bağlantılar sabit); `eval` / `Function` yok.
- Üçüncü parti: `vendor/zxing.min.js` = @zxing/library 0.21.3 (bilinen açık bilinmiyor; ağdan kontrol edilmedi); uzak CDN betiği yok.
- `diagLog` yalnız hata mesajı yazar, kullanıcı verisi yazmaz; dışarı yalnız kullanıcı kopyalarsa çıkar.

## Alınan önlemler (2 Aralık 2026)

- `scripts/gizli_tara.py`: her commit'ten önce kendiliğinden çalışan gizli anahtar taraması (git pre-commit kancası; `--hepsi`, `--gecmis`). Üçüncü parti araç (gitleaks) indirmek yerine yalnız Python standart kitaplığı.
- CLAUDE.md kuralları: tarama kancası atlanmaz; üçüncü parti araç kurmadan önce incelenir ve kullanıcıdan izin alınır.

## Önerilen düzeltme sürümü (onay bekliyor)

Madde 2, 3, 4, 5 (+ isteğe bağlı 9) tek küçük sürümde, testleriyle: hepsi web tarafı, kullanıcı verisini değiştirmez (yalnız 2'de dış adresli fotoğraf alanı boşaltılır).
