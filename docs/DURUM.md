# AYK+ — Güncel durum

Son güncelleme: 25 Aralık 2026. Bu dosya her işin sonunda güncellenir; geçmiş `docs/SURUM-GECMISI.md`'dedir.

## Yayında

| Ne | Sürüm | Tarih |
|---|---|---|
| App Store (uygulama no 6840189919) | 1.0.1 (içinde v96; Profil'in en altında yazar, telefonda doğrulanacak) | 24 Aralık 2026 |
| Web sürümü (GitHub Pages) | v98 | 24 Aralık 2026 |

- **v96 (App Store 1.0.1 adayı):** GitHub'a gönderildi, web sürümünde yayında. **App Store'da 1.0.1 olarak yayında (24 Aralık 2026, 01.13)**; Codemagic derleme kontrolü başarılı (23 Aralık, 6cfc508, 1 dk 27 sn); 1.0.1 paketi (derleme 8) aynı gün App Store Connect'e hatasız yüklendi; 23 Aralık 13.51'de incelemeye gönderildi, aynı gece onaylandı. Kullanıcı kararı: normal yayın, kademeli değil. İçinde v95 (destek sayfası, temizlik) + v96 (set girişi, set türleri, klavye, hızlı besin arama, hareketli görsel, sayaç).
- Sahibin arkadaşları App Store sürümünü kullanıyor.

## Bekleyen işler (öncelik sırasıyla)

Her biri başlamadan önce kullanıcı onayı ister.

1. **Yayın sırası (her adım onaylı):** ~~imzasız derleme kontrolü~~ (yapıldı) → App Store 1.0.1 (Codemagic `ios-testflight` yüklemesi + Apple incelemesi) → sahibi App Store sürümünde dener → birkaç gün sorunsuz çalışınca kodu gizleme. TestFlight çalışmıyor (Apple tarafındaki hata), kullanılmıyor.
2. **Mac:** sahibi eline geçince haber verecek (sorma); en değerlisi v96'yı App Store'dan önce Xcode ile kendi iPhone'una kurup denemek (klavye, kilit ekranı).
3. **Kodu gizleme:** depo gizli olacak; yeni, herkese açık `aykplus-` deposunda yalnız `privacy.html`, `support.html`, `icon.png` duracak, adresler aynı kalacak. Adımlar: `docs/YOL-HARITASI-appstore.md` → "kod deposunu gizleme". Sahibi web verilerinin yedeğini aldı (23 Aralık), web sürümünü artık kullanmıyor. Yeni depoya `index.html` KONMAZ: konursa telefondaki eski web uygulaması kendi önbelleği yerine onu açar ve verilere ulaşılamaz.
4. **1.1 (toplu güncelleme, geliştiriliyor):** kullanıcı kararı (23 Aralık 2026): ayrı 1.0.2 çıkmaz, v97 + v98 + küçük işler birlikte gider; sonra depo gizlenir, sonra yeni fikirler konuşulur. Plan `docs/PLAN-v97-v98.md`. 24 Aralık: `main`'e gönderildi (cbcb850), web'de canlı; imzalı paket (1.1, derleme 9) App Store Connect'e hatasız yüklendi. **1.1 (derleme 9) 24 Aralık'ta incelemeye gönderildi ("Waiting for Review")**; onaylanınca kendiliğinden, bütün kullanıcılara hemen yayınlanır (kullanıcı 7 günlük kademeli yayını istemedi). Reddedilirse düzeltme `main`'den. Sıradaki iş: Apple Watch ve küçük animasyonlar, App Store 1.2; tasarım `docs/PLAN-watch.md` (dört uzmanın kararları; dal `v99-saat`, yalnız yerelde). Animasyonlar kodlandı. Saat görselleri hazır (Masaüstü `AYK+ Saat örnekleri`); **kullanıcı A'yı seçti** (24 Aralık), saati watchOS 27.2.1. Animasyonlu örnek ve esneme ekranları hazırlanıyor (kullanıcı esnemeyi de saatte istiyor olabilir; sürüm kararı onda). Öndeki hareket yarımken son hareket bitince dinlenme başlar (kullanıcı kararı, kodlandı). Telefondaki dört eski hata (sahte rekor, şişen süre, süperset dinlenmesi, yanlış günün menüsü) düzeltildi, aynı belgenin 8. bölümünde. Çin'le ilgilenilmiyor (kullanıcı kararı).
   - Biten: simge kısayolları; 187 hareketin adımları (TR + EN) ve ekranı; Profil → Hatırlatmalar (antrenman, tartı, sabah / gün içi / akşam takviyesi, su); programı gönder / ekle; üç küçük kusur; animasyonlar. Dört denetçi baktı (ekran, pratiklik, veri, iPhone), bulguları düzeltildi.
   - v97 bölümü bitti. **v98 bölümü kodlandı (23 Aralık):** kilit ekranı ve ada düğmeleri, widget, Siri / Kısayollar / Denetim Merkezi, cam menü (iOS 26+), Apple Sağlık. Dört denetçi baktı, bulguları düzeltildi; pratiklik önerilerinden yedisini kullanıcı kabul etti (bildirim izni: uygulama ilk açılınca bir kez), eklendi. **Swift Codemagic'te imzasız derlendi, başarılı** (24 Aralık gecesi, `v98-derleme` dalı; son derleme 6 = 25fd9f3, uyarısız); bütün testler 188/188 (iki motor; yoğun bilgisayarda ilk denemede düşen dört paket tek başına geçti), 100 sanal kullanıcı ve bozuk veri testi temiz.
   - **Yayın sırası (her adım ayrı onay ister):**
     1. ~~Kodu GitHub'da **ayrı bir dala** gönder (`main` değil)~~ (yapıldı, `v98-derleme`) → Codemagic `ios-derleme-kontrol` (Swift derlemesi + eski iPhone'da açılış + Siri verisi). Apple hesabı gerekmez; hata çıkarsa dalda düzeltilir. `main`'e 1.0.1 sonuçlanmadan gönderilmez: destek ve gizlilik sayfaları hemen 1.1'i anlatmaya başlar.
     2. **Yapıldı (24 Aralık):** grup, izinler, iki profil; Codemagic'e yeni adlarla eklendi (`ayk_appstore_v98`, `ayk_sayac_v98`; `codemagic.yaml` bunları kullanır, eski ikisi geçersiz, onayla silinebilir). Adım metni: 1.0.1 sonuçlanınca Apple Developer hesabı: `group.com.aykplus.app` uygulama grubunu aç; `com.aykplus.app` kimliğine App Groups + HealthKit, `com.aykplus.app.sayac` kimliğine App Groups ekle; **grubu iki kimlikte de seç, iCloud kapsayıcısı seçili kalsın**; iki App Store profilini yenile; Codemagic'e aynı adlarla (`ayk_appstore`, `ayk_sayac`) yeniden al. Yetenek değişince eski profiller geçersiz olur (bu yüzden 1.0.1'den önce yapma). Yapılmazsa `ios-testflight` imzada durur (imzasız kontrol bunu yakalamaz).
     3. ~~`main`'e gönder → web sürümünü, destek ve gizlilik sayfalarını canlıda kontrol et.~~ (yapıldı, 24 Aralık)
     4. ~~`ios-testflight` yüklemesi~~ (yapıldı: derleme 9, 3 dk 28 sn; imza çalışıyor) → App Store Connect'e yeni açıklama, "Yenilikler" ve inceleme notu (`docs/MAGAZA-asama6.md`) → incelemeye gönder. TestFlight çalışmadığı için aşağıdaki telefon listesi yayından ÖNCE denenemez; göndermeden önce kullanıcıya sor (risk onayı yalnız cam menü için verildi, set kaydeden kilit ekranı düğmeleri için ayrıca sorulacak).
   - "Yenilikler" metni (TR + EN) ve inceleme notu `docs/MAGAZA-asama6.md`'de; kullanıcı görecek.
   - 1.0.1 reddedilirse düzeltmesi `6cfc508`'den dal açılarak yapılır.
   - Küçük işler (onaylandı): ~~"Hareket Ekle"de gün seçimi~~, ~~bilgi penceresinin düğmesi açık temada koyu turkuaz~~ (kodlandı); ~~dört yanlış görsel (10, 126, 133, 148)~~ yeniden çizildi (Gemini Pro, tarayıcıdan, ücretsiz; kaynaklar `tasarimlar/hareket-yeni/aday/`).
   - 1.1 örnek görselleri masaüstünde (`AYK+ 1.1 örnekler`). Kullanıcı A önerilerinin hepsini ve kilit ekranındaki geri al okunu onayladı (23 Aralık). Metin tablosu ve kurallar: `docs/PLAN-v97-v98.md` sonu. Kullanıcı cam menünün gerçek iPhone'da denenmeden çıkma riskini kabul etti (23 Aralık); yerel menü açılamazsa bugünkü menü görünür. Swift ile baştan yazım konuşuldu, yapılmıyor.
   - **24 Aralık gecesi eklendi:** beş küçük düzeltme (bitince sıradaki gün; unutulan antrenman yapıldığı güne; widget "84 g kaldı"; Siri "su ekle"; dar ekranda "102,5") ve 14 görsel. Ayrıntı `docs/SURUM-GECMISI.md`; tıklama sırası `docs/YAYIN-1.1-adimlar.md`; eski / yeni karşılaştırma masaüstünde (`AYK+ 1.1 örnekler`).
   - **24 Aralık kontrolleri (son kod):** iki motorda 190 paket; 188'i ilk koşuda geçti, kalan ikisi destek sayfasının eski soru sayısını bekliyordu, düzeltilip iki motorda geçti. Sanal kullanıcı 100/100, dokunma iki motorda 12/12, zaman, bozuk veri (80 deneme) ve HTML testi temiz; ekran karşılaştırmasında sorun yok. iPhone denetçisi ve spor eğitmeni baktı. Denenemeyen: gerçek iPhone.
   - Sonraya kalan küçük öneri: karttan plank sayacı. **Karar (24 Aralık):** unutulan setler ertesi sabah serbestçe işaretlenir (telefonun şarjı bitmiş olabilir), uygulama gün sormaz, kayıt işaretlendiği güne yazılır. Yan etkisi: o gün widget "Bugün tamam" der ve antrenman hatırlatması gelmez.
   - Bilinen: arkadaşın programı sona eklenir, sıradaki gün dönüşüne de girer ("+ Yeni gün" gibi).
   - Görsellerde kalan küçük kusurlar (yanlış öğretmez): 11 dizler sehpanın üstünde; 36 bitişte dirsekler fazla bükük; 82 çekişte gövde biraz kalkıyor; 91 omuz başı da boyalı; 170'te ok yok, sap iki pozda farklı; 122 ve 168'de boyalı kasın çevresinde açık hale.
   - **1.1 telefonda denenecek** (iPhone denetçisi): üç kısayol uygulama kapalıyken ve arka plandayken (su bir kez eklenmeli), iPad'de kısayol; `.aykprogram` dosyası WhatsApp, Mail, AirDrop ve Dosyalar'dan; uygulama kapalıyken hatırlatmaya dokunmak doğru ekranı açıyor mu; son takviyeyi işaretleyip hemen kilitlemek (o günkü bildirim gelmemeli); hatırlatma ile dinlenme sayacı birlikte; uygulama açıkken hatırlatma saatinin gelmesi; "%100 Whey" gibi adın bildirimde düzgün görünmesi ve bildirim sesi; "Ayarları aç" ve izni kapatıp açmak; saat kutusu (tekerlek, Sıfırla, "10:00 PM" sığıyor mu); "Program ekle"de dosyanın seçilebilmesi.
   - **1.1 telefonda denenecek, v98 bölümü:** (1) uygulama tamamen kapalıyken "Seti tamamla": kart ilerliyor mu, dinlenme bildirimi geliyor mu; (2) kilitliyken art arda set, +15 sn, Atla, geri al; (3) süre bitince kart kendiliğinden set hâline dönüyor mu; (4) dinlenme kartının ve geniş adanın üst / alt boşluğu; (5) karta ve widget'a dokununca doğru sekme; (6) cam menü: pencere, klavye, Profil, iki tema, iPad, ana ekran düğmeli iPhone, büyük yazıda basılı tutma; (7) Denetim Merkezi'nden su: uygulama açıkken, kapalıyken, kilitliyken; (8) Türkçe Siri cümleleri; (9) Sağlık izni verilince ve reddedilince; (10) iOS 17'li bir telefonda widget ve kart; (11) yeni kurulumda bildirim izni ilk açılışta bir kez çıkıyor, sonra hiç çıkmıyor; (12) karta dokununca sıradaki set, bütün setler bitince kaydetme sorusu; (13) set ekranında geri al oku ile "Seti tamamla" yan yana rahat mı (küçük iPhone).
   - Bilinen sınır: saat dilimi değişince hatırlatma, uygulama bir kez açılana kadar eski saate göre gelir.
5. **1.2: Apple Watch (geliştiriliyor, dal `v99-saat`; `main`'e girmedi).** Plan ve kararlar `docs/PLAN-watch.md`, kod kuralları `.claude/rules/saat.md`. Kullanıcı kararları (24 Aralık): tasarım **A "Sayı önde"**, animasyonlu; esneme de olsun; saatin sürümü watchOS 27.2.1; deneme yayından sonra kendi saatinde.
   - Biten (yerel kayıtlar): 1. görseller · 2. telefondaki dört hata · 3. çekirdek · 4. saatten gelenleri işleme ve kart (üç tur veri denetimi, 198/198 paket, 109 saat kontrolü, son koddan sonra 600 yeni rastgele antrenman temiz) · 5'in kod kısmı: Swift çekirdeği ve testleri, telefon kutusu, saate giden plan.
   - **5. adım bitti (25 Aralık):** `v99-saat` dalı GitHub'a gönderildi (69c3553), Codemagic imzasız derleme 7 ilk denemede başarılı (1 dk 51 sn); saat çekirdeğinin Swift testleri 23/23. Tek derleyici uyarısı (`AykWatchBox.swift`) düzeltildi, bir sonraki derlemede doğrulanacak.
   - **Kararlar (25 Aralık):** esneme ekranları onaylandı, **1.3'te** gelir; özetteki "Esneme · 8 dk" düğmesi de onunla. 190 numaralı görselin (90/90 Hip Switch) karnı onarıldı (`scripts/gorsel/onar_190.py`), kullanıcılara 1.2 ile gider.
   - **6. adım, saat ekranları: kod yazıldı (25 Aralık), henüz derlenmedi.** `ios/App/AykSaat/` (8 Swift dosyası), çekirdeğe süreli set, kardiyo, rekor, zorluk sorusu ve sayı biçimi (12 yeni Swift testi). iPhone denetçisi baktı; bulduğu 8 davranış hatası düzeltildi (çift basışın yeni ekranın düğmesine gitmesi, yersiz "Antrenman sürüyor mu?", oynamayan ✓, kaybolan "+0:35"…). Sırada: Codemagic'te derleme ve 31 ekranın benzetici görüntüleri [ONAY], sonra `ekran-denetcisi`.
   - **Bu dal, saat uygulamasının Apple profili Codemagic'e eklenmeden `main`'e girmez:** `ios-testflight` imzada durur, acil iPhone düzeltmesi de çıkamaz (10. adım).
   - **1.2 telefonda denenecek:** telefon kilitliyken ve uygulama kapalıyken saatten set · telefonu yeniden başlatıp kilidi açmadan set · saat uygulamasını silip yeniden kurunca planın gelmesi · iPad'de açılış.
   - Kullanıcıdan beklenen: yok.
6. App Store puan isteği ertelendi.
7. **Abonelik (Pro):** karar verildiğinde. Web sürümünün geleceği o zaman konuşulur.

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
**Bilinen küçük eksik:** 320 px ekranda yazı boyutu "En büyük" iken alt menü yazıları birbirine değer (kilo kutusundaki "102,5" v98'de düzeldi).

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
