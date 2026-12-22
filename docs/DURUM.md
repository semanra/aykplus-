# AYK+ — Güncel durum

Son güncelleme: 22 Aralık 2026. Bu dosya her işin sonunda güncellenir; geçmiş `docs/SURUM-GECMISI.md`'dedir.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0 (içinde v94 olmalı; Profil'in en altında yazar, telefonda doğrulanacak) | 16 Aralık 2026 |
| Web sürümü (GitHub Pages) | v94 | 2 Aralık 2026 |

- v94'ten sonra uygulama kodu değişmedi; yerelde yalnız belge ve animasyon denemesi commit'leri var (GitHub'a gönderilmedi).
- Sahibin arkadaşları App Store sürümünü kullanıyor.

## Bekleyen işler (öncelik sırasıyla)

Her biri başlamadan önce kullanıcı onayı ister.

1. **Kullanıcı geri bildirimleri:** gelen hata ve istekler buraya yazılır. (Henüz kayıt yok.)
2. **Kontrol bulguları:** aşağıdaki "22 Aralık kontrolü" bölümü.
3. **Kodu gizleme:** depo gizli olacak; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` duracak, adresler aynı kalacak. Adımlar: `docs/YOL-HARITASI-appstore.md` → "kod deposunu gizleme". Önce sahip web sürümünden yedek alır.
4. **Aşama 7 — Apple Sağlık:** "bugün yaktığın" bilgisi yalnız gösterilir, kalori hedefini değiştirmez.
5. **Ana ekran widget'ı:** kalan kalori/protein, sıradaki antrenman.
6. **Abonelik (Pro):** karar verildiğinde. Web sürümünün geleceği o zaman konuşulur.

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

Yalnız kontrol yapıldı; uygulama kodu, canlı veri ve yayın değiştirilmedi.

### Bulgular (önem sırasıyla)

| # | Önem | Bulgu | Öneri |
|---|---|---|---|
| 1 | Yüksek | `support.html` App Store kullanıcısına yanlış bilgi veriyor (TR + EN): "kilitliyken sayaç ses çıkaramaz, iOS izin vermiyor" (iPhone uygulamasında bildirim var) ve "güncelleme gelmediyse iki kez kapatıp aç" (güncelleme App Store'dan gelir). Aynı sayfa uygulamanın içinde de açılıyor. | Metinleri iPhone uygulamasına göre düzelt. Web sayfası hemen, uygulama içindeki kopya sonraki App Store sürümünde düzelir. |
| 2 | Yüksek | Kod deposu herkese açık; `CLAUDE.md` web adresinden de okunuyor. | Kodu gizleme planı (Bekleyen işler 3). Gizlemeden önce GitHub'a gönderilen her belge de herkese açık olur. |
| 3 | Orta | Destek yalnız GitHub üzerinden; hata bildirmek için GitHub hesabı gerekiyor. 22 Aralık'a kadar hiç kullanıcı bildirimi yok. | Destek e-postası ekle (30 Kasım kararı "şimdilik yok"tu; artık gerçek kullanıcı var). |
| 4 | Düşük | 20 eski test sunucuyu `python3` adıyla açıyor; Windows'ta ortam ayarı yapılmazsa düşüyor. Testler sırayla koştuğu için iki motor uzun sürüyor. | `sys.executable` kullan; testleri aynı anda çalıştıran seçenek ekle (denendi: iki motor 11 dk). |
| 5 | Düşük | `npm run kontrol` görsellerin yüklenmesini beklemediği için ara sıra sahte fark gösteriyor (`g-aktif`, `m-ekle`, `g-paylas`). | Çekimden önce görselleri bekle. |
| 6 | Düşük | Kullanılmayan kod: `storeLoadNote`, `SHARE_STAT_KEYS`, `openSettings`; yalnız testlerin kullandığı `foodCatKey`, `libCatL`; eski `.m-reg` / `.m-regs` / `.m-lvl` stilleri. | Sonraki sürümle birlikte temizle. |
| 7 | Düşük | `README.md` ve `KURULUM.txt` hâlâ v12 / PWA anlatıyor. | Kısaca güncelle. |

Hız için düzeltme gerekmiyor.

### Kontrol listesi

- [x] Otomatik testler: Chromium 83/83, Safari motoru (WebKit) 83/83. Aynı anda koşarken 4 test yük nedeniyle düştü, tek başına tekrarında dördü de geçti.
- [x] Simülasyon: 100/100 sanal kullanıcı (60'ar gün); dokunma 12/12 Chromium, 12/12 WebKit (kullanıcı 5 yük altında zaman aşımı verdi, tek başına temiz); saat/gün değişimi iki motorda bulgusuz.
- [x] Bozuk veri: 0 veri kaybı, 0 hata. Zararlı metin: 21 alan × 38 ekran temiz.
- [x] Ekran ölçümü: okunurluk, 44 px, taşma ve İngilizce ekranda Türkçe metin sorunu yok.
- [x] Canlı ortam: web sürümü depoyla birebir aynı (v94), gizlilik ve destek sayfaları açılıyor, App Store sayfası TR + EN doğru.
- [x] Optimizasyon ölçümü (1 yıllık veri): açılış 85 ms, her dokunuş 1–3 ms; 4 kat yavaş işlemcide açılış 461 ms, dokunuş en fazla 25 ms.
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
