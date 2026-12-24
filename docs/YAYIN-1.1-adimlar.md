# App Store 1.1 — yayın adımları (tıklama sırası)

Hazırlandı: 23 Aralık 2026 gecesi. Sıra ve gerekçeler `docs/DURUM.md` madde 4'te. Yayın bitince bu dosya silinir.
Apple ve Codemagic ekranlarındaki yazılar değişmiş olabilir; farklıysa durup bakılır, tahminle basılmaz.
Girişleri (şifre, doğrulama kodu) kullanıcı yapar.

## 0. Başlamadan

- [x] (24 Aralık: 1.0.1 yayında) App Store Connect'te 1.0.1'in durumu: "Ready for Distribution" (yayında) olmalı. "Waiting for Review" / "In Review" ise A bölümüne GEÇİLMEZ.
- [ ] Reddedildiyse: düzeltme `6cfc508`'den açılan dalda yapılır, 1.1 bekler.
- [x] Kullanıcı "Yenilikler" metnini ve 14 yeni görseli onayladı (24 Aralık).
- [ ] Kullanıcı kilit ekranı düğmelerinin gerçek iPhone'da denenmeden çıkmasına karar verdi.

## A. Apple Developer (developer.apple.com → Certificates, Identifiers & Profiles) — YAPILDI, 24 Aralık

1. **Grup:** Identifiers → "+" → App Groups → açıklama `AYK Plus`, kimlik `group.com.aykplus.app` → Register.
2. **Uygulama kimliği** `com.aykplus.app`:
   - App Groups işaretle → Configure → `group.com.aykplus.app` seç.
   - HealthKit işaretle. "Clinical Health Records" ve arka planda okuma İŞARETLENMEZ (uygulama kullanmıyor).
   - iCloud işaretli ve kapsayıcı `iCloud.com.aykplus.app` seçili KALMALI. Kaldırılırsa kullanıcıların iCloud yedeği çalışmaz.
   - Save.
3. **Uzantı kimliği** `com.aykplus.app.sayac`: App Groups işaretle → Configure → aynı grubu seç → Save. HealthKit gerekmez.
4. **Profiller:** Profiles → iki App Store profili artık "Invalid" görünür. Her birini aç → Edit → aynı sertifika seçili kalsın → Save. Durum "Active" olmalı.

## B. Codemagic (imza dosyaları) — YAPILDI, 24 Aralık

5. Code signing identities → iOS provisioning profiles: eski `ayk_appstore` ve `ayk_sayac` yerine yenilenenler "AYK ASC" bağlantısından alınır.
6. Codemagic aynı adı ikinci kez kabul etmiyor. Yeni adlar: uygulama = `ayk_appstore_v98`, uzantı = `ayk_sayac_v98` (`codemagic.yaml` bu adları arar). Eski ikisi duruyor, geçersiz.

## C. `main` ve web sürümü — YAPILDI, 24 Aralık

7. `git push origin main`. 1–2 dakika sonra canlıda: sürüm v98, `privacy.html` ve `support.html` iki dilde açılıyor.

## D. App Store — YAPILDI, 24 Aralık (inceleme bekleniyor)

8. **(YAPILDI: derleme 9, 24 Aralık)** Codemagic → dal `main`, akış `AYK+ iOS → TestFlight`. İmza hatası burada çıkar (imzasız kontrol yakalamaz); hatada A ve B'ye dönülür.
9. App Store Connect → yeni sürüm **1.1** → `docs/MAGAZA-asama6.md`'den TR ve EN: açıklama (3), "Yenilikler" (5), inceleme notu (12). Derlemeyi seç.
10. App Privacy cevapları değişmez: "Data Not Collected".
11. Son onay → incelemeye gönder.

## E. Yayından sonra

12. Kullanıcı ve arkadaşları `docs/DURUM.md`'deki "1.1 telefonda denenecek" listelerini dener.
13. GitHub'daki `v98-derleme` dalı silinir (içeriği `main`'de olduktan sonra, onayla).
