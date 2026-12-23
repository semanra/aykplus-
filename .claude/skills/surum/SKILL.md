---
name: surum
description: AYK+ için yeni sürüm (vN) çıkarma adımları. Kullanıcı "sürüm çıkar", "yayınla", "App Store'a gönder" dediğinde veya /surum yazdığında kullan. Yalnız onaylanmış ve bitmiş değişiklikler için.
---

# Sürüm çıkarma

`[ONAY]` yazan her adımdan önce dur ve kullanıcıya sor. Bir onay sonraki `[ONAY]` adımını kapsamaz.

## A. Hazırlık (yalnız bu bilgisayarda)

1. `git status` ve son sürümden beri değişenlere bak; sürüme ne girdiğini 1–2 cümleyle söyle.
2. Yeni davranışın testi var mı? Yoksa `tests/` altına ekle. Veri biçimi değiştiyse eski formatla test şart.
3. Sürüm numarasını iki yerde birlikte artır: `src/markup.html` (`AYK+ vN`) ve `sw.js` (`aykplus-vN`). Yeni statik dosya varsa `sw.js` `FILES` listesine ekle.
4. `npm run build` → çıktıda "✓ index.html oluşturuldu" ve doğru sürüm yazmalı (sözdizimi hatasında eski index.html kalır).
5. `npm run test:hepsi` (iki motor birlikte), sonra `npm run kontrol -- --hizli`. Hepsi geçmeli; kontrol raporunda (`build/kontrol/RAPOR.md`) yalnız bilinçli farklar olmalı.
   - Veri yapısı değiştiyse: `scripts/kontrol/bozuk_veri.py` ve `scripts/kontrol/html_enjeksiyon.py`.
   - App Store sürümünden önce: `npm run sim`, `npm run sim:dokunma`, `npm run sim:zaman`.
   - Windows'ta Python ayarı: `.claude/rules/test.md`.
6. Sürüm notunu `docs/SURUM-GECMISI.md`'ye, güncel durumu `docs/DURUM.md`'ye yaz.
   - Denetçiler (`CLAUDE.md` §8): değişikliğe göre `veri-bekcisi`, `ekran-denetcisi`, `profesyonel-kullanici`; göndermeden önce `yayin-denetcisi`.
7. Açıklayıcı Türkçe mesajla commit et. Kanca durdurursa anahtarı çıkar, kancayı atlama.

## B. Web sürümü

8. `[ONAY]` `main`'e gönder. 1–2 dakika sonra canlı sayfada sürüm numarasını kontrol et; `privacy.html` ve `support.html` de açılmalı.

## C. App Store sürümü (istenirse)

9. Geri dönüş yolunu söyle: App Store'da eski sürüme dönülemez; hata çıkarsa düzeltilmiş yeni sürüm gönderilir. Bu yüzden veri göçü olan sürümde 5. adımın hepsi şart.
10. `ios/App/App.xcodeproj/project.pbxproj` içindeki BÜTÜN `MARKETING_VERSION` satırlarını aynı yeni sürüme çek (uygulama + `AykSayac` uzantısı). Derleme numarasını Codemagic verir.
11. Swift veya `ios/` değiştiyse önce Codemagic'te imzasız `ios-derleme-kontrol` akışı (Mac yok, başka doğrulama yolu yok). `ios/` değişince `npx cap sync ios`.
12. `[ONAY]` Codemagic'te `ios-testflight` akışını başlat (GitHub'daki `main`'i derler; önce 8. adım yapılmış olmalı).
13. "Yenilikler" metnini TR ve EN yaz, kullanıcıya göster. Yeni ağ isteği veya veri kullanımı varsa `privacy.html` ve gizlilik formunu güncelle.
14. `[ONAY]` App Store Connect'te incelemeye gönder.
15. Yayına girince: kullanıcı App Store'dan güncelleyip ana işlemleri kendi telefonunda dener (verileri duruyor mu, öğün ekleme, set kaydı, sayaç bildirimi, yedek).

## D. Kapanış

16. Kullanıcıya kısa Türkçe özet: ne değişti, ne yapması gerekiyor (web sürümünde "uygulamayı iki kez tamamen kapatıp aç"), neyi denedin, neyi kontrol edemedin.
