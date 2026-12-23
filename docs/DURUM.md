# AYK+ — Güncel durum

Son güncelleme: 23 Aralık 2026. Bu dosya her işin sonunda güncellenir; geçmiş `docs/SURUM-GECMISI.md`'dedir.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0 (içinde v94 olmalı; Profil'in en altında yazar, telefonda doğrulanacak) | 16 Aralık 2026 |
| Web sürümü (GitHub Pages) | v96 | 23 Aralık 2026 |

- **v96 (App Store 1.0.1 adayı):** GitHub'a gönderildi, web sürümünde yayında. App Store kullanıcılarına henüz ulaşmadı; Codemagic derleme kontrolü başarılı (23 Aralık, 6cfc508, 1 dk 27 sn); 1.0.1 paketi (derleme 8) aynı gün App Store Connect'e hatasız yüklendi; **incelemeye gönderildi (23 Aralık 13.51, "Waiting for Review")**; onaylanınca kendiliğinden yayınlanır. Kullanıcı kararı: normal yayın, kademeli değil. İçinde v95 (destek sayfası, temizlik) + v96 (set girişi, set türleri, klavye, hızlı besin arama, hareketli görsel, sayaç).
- Sahibin arkadaşları App Store sürümünü kullanıyor.

## Bekleyen işler (öncelik sırasıyla)

Her biri başlamadan önce kullanıcı onayı ister.

1. **Yayın sırası (her adım onaylı):** ~~imzasız derleme kontrolü~~ (yapıldı) → App Store 1.0.1 (Codemagic `ios-testflight` yüklemesi + Apple incelemesi) → sahibi App Store sürümünde dener → birkaç gün sorunsuz çalışınca kodu gizleme. TestFlight çalışmıyor (Apple tarafındaki hata), kullanılmıyor.
2. **Mac:** sahibi eline geçince haber verecek (sorma); en değerlisi v96'yı App Store'dan önce Xcode ile kendi iPhone'una kurup denemek (klavye, kilit ekranı).
3. **Kodu gizleme:** depo gizli olacak; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` duracak, adresler aynı kalacak. Adımlar: `docs/YOL-HARITASI-appstore.md` → "kod deposunu gizleme". Sahibi web verilerinin yedeğini aldı (23 Aralık), web sürümünü artık kullanmıyor. Yeni depoya `index.html` KONMAZ: konursa telefondaki eski web uygulaması kendi önbelleği yerine onu açar ve verilere ulaşılamaz.
4. **1.1 (toplu güncelleme, geliştiriliyor):** kullanıcı kararı (23 Aralık 2026): ayrı 1.0.2 çıkmaz, v97 + v98 + küçük işler birlikte gider; sonra depo gizlenir, sonra yeni fikirler konuşulur. Plan `docs/PLAN-v97-v98.md`. Yerelde kayıtlı, GitHub'a gönderilmedi.
   - Biten: simge kısayolları; 187 hareketin adımları (TR + EN) ve ekranı; Profil → Hatırlatmalar (antrenman, tartı, sabah / gün içi / akşam takviyesi, su); programı gönder / ekle; üç küçük kusur; animasyonlar. Dört denetçi baktı (ekran, pratiklik, veri, iPhone), bulguları düzeltildi.
   - v97 bölümü bitti (testler geçti, `yayin-denetcisi` kodda engel bulmadı). Sırada: ada / kilit ekranı düğmeleri → widget → Liquid Glass menü → Siri / Denetim Merkezi → Apple Sağlık; önce `temaci` görselleri ve kullanıcı onayı.
   - Yayından önce: `privacy.html` tarihi (TR + EN), "Yenilikler" metni, Swift için Codemagic `ios-derleme-kontrol`.
   - 1.0.1 reddedilirse düzeltmesi `6cfc508`'den dal açılarak yapılır.
   - Küçük işler (onaylandı): ~~"Hareket Ekle"de gün seçimi~~, ~~bilgi penceresinin düğmesi açık temada koyu turkuaz~~ (kodlandı); ~~dört yanlış görsel (10, 126, 133, 148)~~ yeniden çizildi (Gemini Pro, tarayıcıdan, ücretsiz; kaynaklar `tasarimlar/hareket-yeni/aday/`).
   - 1.1 örnek görselleri masaüstünde (`AYK+ 1.1 örnekler`). **Kullanıcı A önerilerinin hepsini ve kilit ekranındaki geri al okunu onayladı (23 Aralık); kodlanıyor.** Metin tablosu ve kurallar: `docs/PLAN-v97-v98.md` sonu. Kullanıcı cam menünün gerçek iPhone'da denenmeden çıkma riskini kabul etti (23 Aralık); yerel menü açılamazsa bugünkü menü görünür. Swift ile baştan yazım konuşuldu, yapılmıyor.
   - Bilinen: arkadaşın programı sona eklenir, sıradaki gün dönüşüne de girer ("+ Yeni gün" gibi).
   - Küçük çizim kusurları: 12, 145, 11, 68, 76, 82, 89, 91, 155, 3, 36, 122, 170, 168.
   - **1.1 telefonda denenecek** (iPhone denetçisi): üç kısayol uygulama kapalıyken ve arka plandayken (su bir kez eklenmeli), iPad'de kısayol; `.aykprogram` dosyası WhatsApp, Mail, AirDrop ve Dosyalar'dan; uygulama kapalıyken hatırlatmaya dokunmak doğru ekranı açıyor mu; son takviyeyi işaretleyip hemen kilitlemek (o günkü bildirim gelmemeli); hatırlatma ile dinlenme sayacı birlikte; uygulama açıkken hatırlatma saatinin gelmesi; "%100 Whey" gibi adın bildirimde düzgün görünmesi ve bildirim sesi; "Ayarları aç" ve izni kapatıp açmak; saat kutusu (tekerlek, Sıfırla, "10:00 PM" sığıyor mu); "Program ekle"de dosyanın seçilebilmesi.
   - Bilinen sınır: saat dilimi değişince hatırlatma, uygulama bir kez açılana kadar eski saate göre gelir.
5. App Store puan isteği ertelendi.
6. **Abonelik (Pro):** karar verildiğinde. Web sürümünün geleceği o zaman konuşulur.

## Kullanıcı geri bildirimleri

**22 Aralık 2026, Hevy ve YAZIO kullanan bir kullanıcı:**

| İstek | v96'da |
|---|---|
| Kiloyu silmeden yazma, önceki değer silik | **Yapıldı** |
| Seti sola kaydırıp silme | **Yapıldı**, Geri al ile |
| Set numarasından tür seçme | **Yapıldı:** ısınma, normal, tükeniş, drop |
| Sağ üstte bağımsız sayaç | **Yapıldı** |
| Hareketin animasyonu ve yapılış adımları | Animasyon **yapıldı** (iki poz sırayla); yazılı adımlar antrenmanda hâlâ yok |
| YAZIO'yu incele | Arama ve tek dokunuşla ekleme **yapıldı**; sahibi arkadaşına sordu |

**Onaylanan dört öneri (23 Aralık, v96'ya eklendi):** setlerin altında "+ Isınma" · besin ekleyince "Yedim deyince sayılır" · antrenmanda değiştirilen hareket için bitirirken "Programda da kalsın mı?" · 0 kg: ağırlıksız harekette "Vücut", ötekilerde geçen seferki kilo silik ve ✓ ile kaydedilir.
**v96 kontrolleri:** testler 172/172; sanal kullanıcı 100/100; dokunma Chromium 12/12, WebKit 11/12. WebKit'teki bulgu test aracının bekleme sorunu: ekran sabitken Playwright 3 sn içinde "sabit" sayamıyor, o anda ham dokunuş 0,18 sn'de çalışıyor; tekrarda başka kullanıcıya geçti.
**Kilit ekranında bakılacak:** sayaç alanı 140'tan 120'ye indi, "BİTTİ!" / "DONE!" sığıyor mu.
**Bilinen küçük eksik:** 320 px ekranda yazı boyutu "En büyük" iken kilo kutusunda "102,5" kırpılır, alt menü yazıları birbirine değer.

**v96'yı telefonda deneme (burada denenemeyenler):** gerçek iPhone klavyesinde set yazma, besin arama, Profil kutuları · kilit ekranında "Sıradaki" yazısı · parmakla set kaydırma.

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
| 2 | Kod deposu herkese açık | Bekliyor: yedek alındı; 1.0.1 sorunsuz çalışınca, onayla |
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
