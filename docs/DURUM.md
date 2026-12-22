# AYK+ — Güncel durum

Son güncelleme: 22 Aralık 2026. Bu dosya her işin sonunda güncellenir; geçmiş `docs/SURUM-GECMISI.md`'dedir.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0 (içinde v94 olmalı; Profil'in en altında yazar, telefonda doğrulanacak) | 16 Aralık 2026 |
| Web sürümü (GitHub Pages) | v94 | 2 Aralık 2026 |

- **v95 (App Store 1.0.1 adayı) hazır, gönderilmedi:** destek sayfası düzeltmesi, küçük temizlik, test araçları. Yalnız bu bilgisayarda.
- Sahibin arkadaşları App Store sürümünü kullanıyor.

## Bekleyen işler (öncelik sırasıyla)

Her biri başlamadan önce kullanıcı onayı ister.

1. **Sahibin yapacakları (evde):** aşağıdaki iPhone deneme listesi · veriler web sürümündeyse yedek dosyası al ve App Store uygulamasına yükle.
2. **Yayın sırası (her adım onaylı):** 1.0.1'e girecek diğer geliştirmeler konuşulur ve yapılır → v95 GitHub'a → Codemagic derlemesi → App Store 1.0.1 → birkaç gün sorunsuz çalışınca kodu gizleme.
3. **Kodu gizleme:** depo gizli olacak; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` duracak, adresler aynı kalacak. Adımlar: `docs/YOL-HARITASI-appstore.md` → "kod deposunu gizleme". Sahibin yedeği alınmadan başlanmaz. Yeni depoya `index.html` KONMAZ: konursa telefondaki eski web uygulaması kendi önbelleği yerine onu açar ve verilere ulaşılamaz.
4. **Aşama 7 — Apple Sağlık:** "bugün yaktığın" bilgisi yalnız gösterilir, kalori hedefini değiştirmez.
5. **Ana ekran widget'ı:** kalan kalori/protein, sıradaki antrenman.
6. **Abonelik (Pro):** karar verildiğinde. Web sürümünün geleceği o zaman konuşulur.

## Kullanıcı geri bildirimleri

**22 Aralık 2026, Hevy ve YAZIO kullanan bir kullanıcı (1.0.1 adayları, hiçbiri henüz onaylanmadı):**

| İstek | Bugün AYK+'ta |
|---|---|
| Kiloya dokununca eski sayıyı silmek zorunda kalmamak; önceki değer silik dursun, tik onu kaydetsin | Kutu dolu geliyor, imleç sona gidiyor; başka kilo için silmek gerekiyor (tik zaten kutudakini kaydediyor) |
| Seti sola kaydırıp silme, istenen seti silme | Yalnız ⋯ → "Son seti sil" |
| Set numarasına dokunup tür seçme (ısınma, tükeniş, drop) | Isınma yalnız öneri penceresinde, tükeniş set bitince zorluk olarak, drop set yok; süperset ⋯ menüsünde |
| Setten bağımsız, sağ üstte sayaç | Yok; sayaç yalnız set tamamlanınca başlıyor |
| Hareketin animasyonu ve yapılış adımları | Sabit iki pozlu görsel; yazılı adımlar yalnız mobilitede |
| YAZIO'yu incele | Somut istek yok, ayrıntı sorulacak |

## Durdurulan

- **Hareket animasyonları (3D figür):** 16 Aralık 2026'da kullanıcı durdurdu. Betikler `scripts/animasyon/` içinde.

## Tekrar sorulabilir

- Makinede büyük kademe sıçramasında önce tekrar artırma önerisi.
- iPhone–iPad eşitleme (iCloud).

## İstenmedi (yeniden önerme)

- Yakılan kaloriye göre değişen günlük kalori hedefi.
- Antrenman saatine göre öğün kaydırma.
- Pişmiş / çiğ dönüştürücü ("şimdilik olmasın").
- Diğerleri: `CLAUDE.md` §8.

## 22 Aralık kontrolü

Kontrol v94 üzerinde yapıldı; düzeltmeler aynı gün v95'te.

### Bulgular (önem sırasıyla)

| # | Bulgu | Durum |
|---|---|---|
| 1 | Destek sayfası App Store kullanıcısına yanlış bilgi veriyordu (kilitliyken sayaç, güncelleme) | **Düzeltildi (v95)**, yayına gönderilmeyi bekliyor |
| 2 | Kod deposu herkese açık | Bekliyor: önce sahibin yedeği, sonra onay |
| 3 | Hata bildirmek için GitHub hesabı gerekiyor | **Düzeltildi (v95):** aykplusapp@gmail.com destek ve gizlilik sayfasında |
| 4 | Eski testler Windows'ta ortam ayarı istiyordu; testler yavaştı | **Düzeltildi:** `npm run test:hepsi`, iki motor aynı anda |
| 5 | Ekran kontrolü ara sıra sahte fark gösteriyordu | **Düzeltildi:** görseller yüklenip çizilmeden çekim yapılmıyor |
| 6 | Kullanılmayan kod ve stiller | **Silindi** (`foodCatKey`, `libCatL` testler kullandığı için kaldı) |
| 7 | `README.md` ve `KURULUM.txt` eskiydi | **Güncellendi** |

Hız için düzeltme gerekmiyor.

### Kontrol listesi

- [x] Otomatik testler: v95'te iki motorda 168/168 (3'ü aynı anda koşarken düştü, tek başına tekrarında geçti).
- [x] Simülasyon (v94): 100/100 sanal kullanıcı (60'ar gün); dokunma 12/12 Chromium, 12/12 WebKit (kullanıcı 5 yük altında zaman aşımı verdi, tek başına temiz); saat/gün değişimi iki motorda bulgusuz.
- [x] Bozuk veri (v94; v95 kayıt biçimini değiştirmiyor): 0 veri kaybı, 0 hata. Zararlı metin: 21 alan × 38 ekran temiz.
- [x] Ekran ölçümü: okunurluk, 44 px, taşma ve İngilizce ekranda Türkçe metin sorunu yok.
- [x] Canlı ortam: web sürümü v94 ile birebir aynı, gizlilik ve destek sayfaları açılıyor, App Store sayfası TR + EN doğru.
- [x] Optimizasyon ölçümü (v94, 1 yıllık veri): açılış 85 ms, her dokunuş 1–3 ms; 4 kat yavaş işlemcide açılış 461 ms, dokunuş en fazla 25 ms.
- [x] Bağımlılıklar: `npm audit` 0 açık.
- [ ] **Gerçek iPhone'da deneme** (kullanıcı yapacak, aşağıda).
- [ ] Gereksiz özellik listesi: yapılmadı; kullanıcıların neyi kullandığını bilmeden (uygulama veri toplamıyor) sağlıklı olmaz, arkadaşlara sorulacak.
- [ ] Yedek ve geri dönüş: App Store'da eski sürüme dönülemez; sahibin yedeği alındı mı kullanıcı doğrulayacak.

### iPhone'da deneme listesi (App Store sürümü)

1. Profil'in en altındaki sürüm numarası v94 mü?
2. Bugün'de bir öğün ekle, tikle; uygulamayı tamamen kapatıp aç: duruyor mu?
3. Bir barkod okut, bir besin etiketinin fotoğrafını çek.
4. Antrenman başlat, bir set tikle, telefonu kilitle: kilit ekranında sayaç görünüyor mu, bitince bildirim ve titreşim geliyor mu?
5. Antrenmanı bitir, paylaşım kartını Fotoğraflar'a veya WhatsApp'a gönder.
6. Profil → Veri ve yedekleme: iCloud yedeğinin tarihi bugün mü? Dosyalar uygulamasında yedek dosyası görünüyor mu?
7. Uçak modunda aç: uygulama ve hareket görselleri çalışıyor mu?
