# Aşama 6 — App Store mağaza hazırlığı (30 Kasım 2026)

Bu dosya App Store Connect'e girilecek her şeyin hazır hâlidir. Metinler kopyala-yapıştır içindir; karakter sayıları Apple sınırına göre kontrol edildi (bkz. en alttaki tablo).
App Store Connect uygulama no: 6840189919. Paket kimliği: com.aykplus.app.

---

## 1. Ad ve alt başlık

| Alan | Sınır | Türkçe (Türkiye mağazası) | İngilizce (ABD/İngiltere ve diğerleri) |
|---|---|---|---|
| Ad | 30 | AYK+: Spor, Makro ve Mobilite | AYK+: Gym, Macro & Mobility |
| Alt başlık | 30 | Kalori, antrenman ve esneme | Calorie, workout & stretch log |

Ad kontrolü (30 Kasım 2026): App Store'da "AYK+" adıyla başka uygulama bulunamadı; en yakın "AYK Rewards" (Myanmar, sadakat programı), çakışma yok. Ad zaten App Store Connect'te bizim kaydımızla ayrılmış durumda.

## 2. Tanıtım metni (170 karakter; inceleme olmadan her an değiştirilebilir)

**TR:** Menünü kur, antrenmanını kaydet, esnemeni unutma. Hesap yok, reklam yok; bütün verilerin telefonunda ve iCloud'unda kalır.

**EN:** Plan your meals, log every set, never skip mobility. No account, no ads: all your data stays on your phone and in your own iCloud.

## 3. Açıklama (4000 karakter)

### TR

AYK+ beslenmeni, antrenmanını ve mobiliteni tek yerde toplar. Hesap açman gerekmez, reklam yoktur, verilerin hiçbir sunucuya gitmez.

BESLENME
• Hedefine göre kalori ve makro hesabı: kilo ver, koru ya da al
• Antrenman günü ve dinlenme günü için ayrı menüler
• 1.800'den fazla besin, Türk mutfağından 120'yi aşkın tarif, markalı içecekler
• Barkod okut ya da besin değeri etiketinin fotoğrafını çek, değerler forma dolsun
• Su ve takviye takibi, günlük ve haftalık geçmiş
• Kilo trendine bakıp hedefini ayarlamanı öneren kalori koçu

ANTRENMAN
• Kendi programını kur; set, tekrar, kilo ve zorluk kaydet
• Bir sonraki seferde ne kaldıracağını söyleyen ilerleme önerileri
• Dinlenme sayacı: bitince bildirim ve titreşim, kilit ekranında ve Dynamic Island'da geri sayım
• 190'ı aşkın hareketlik kütüphane, görseller, süperset ve devre
• Plaka hesaplayıcı, kişisel rekorlar, ayrıntılı takvim
• Hangi kası ne kadar çalıştırdığını gösteren 3D kas haritası
• Antrenmanını hikâye ya da gönderi kartı olarak paylaş

MOBİLİTE
• Hazır rutinler ya da kendi rutinin; nefes dairesiyle süre sayacı
• Çalıştığın kaslara göre esneme önerisi
• İsteğe bağlı sesli yönlendirme

İLERLEME
• Kilo, ölçü, güç ve beslenme grafikleri
• Aylık ve yıllık özet

VERİLERİN SENİN
• Her şey telefonunda saklanır; iCloud Drive'a otomatik yedek
• Yedek dosyası ve tabloya (CSV) aktarma
• Türkçe ve İngilizce, kg ve lb, koyu ve aydınlık tema, büyük yazı desteği

AYK+ genel bilgi amaçlıdır, tıbbi tavsiye yerine geçmez. Beslenme ya da egzersiz planını değiştirmeden önce bir doktora veya diyetisyene danış.

### EN

AYK+ brings your nutrition, training and mobility together in one place. No account to create, no ads, and your data never goes to any server.

NUTRITION
• Calorie and macro targets for your goal: lose, maintain or gain
• Separate menus for training days and rest days
• 1,800+ foods, 120+ Turkish recipes and branded drinks
• Scan a barcode or snap the nutrition label and the values fill in for you
• Water and supplement tracking, daily and weekly history
• A calorie coach that watches your weight trend and suggests adjustments

TRAINING
• Build your own program; log sets, reps, weight and effort
• Progression tips that tell you what to lift next time
• Rest timer with notification and haptics, plus a countdown on the Lock Screen and in the Dynamic Island
• 190+ exercise library with images, supersets and circuits
• Plate calculator, personal records and a detailed calendar
• A 3D muscle map that shows how much each muscle worked
• Share your workout as a story or post card

MOBILITY
• Ready-made routines or your own, with a breathing-circle timer
• Stretch suggestions based on the muscles you trained
• Optional voice guidance

PROGRESS
• Weight, measurement, strength and nutrition charts
• Monthly and yearly recap

YOUR DATA STAYS YOURS
• Everything is stored on your phone, with automatic backup to iCloud Drive
• Backup file and spreadsheet (CSV) export
• English and Turkish, kg and lb, dark and light themes, larger text support

AYK+ is for general information only and is not medical advice. Talk to a doctor or dietitian before changing your diet or exercise plan.

## 4. Anahtar kelimeler (100 karakter, virgülle, boşluksuz; ad ve alt başlıktaki kelimeler tekrar edilmez)

**TR:** protein,diyet,fitness,egzersiz,kilo,beslenme,barkod,ağırlık,takip,vücut,kas,sayacı,öğün,zayıflama

**EN:** protein,diet,counter,meal,food,tracker,weight,lifting,bodybuilding,strength,nutrition,barcode,loss

(1 Aralık 2026 güncellemesi, App Store Connect'e girildi: alt başlıkta geçen "kalori/calories" çıkarıldı; az aranan "set, su, program" yerine "sayacı, öğün, zayıflama" / "counter, meal, food, loss, strength". Apple ad + alt başlık + anahtar kelimeleri birleştirir: "Calorie" + "counter", "weight" + "loss".)

## 5. "Bu sürümde yenilikler" (ilk yayında istenmez; sonraki sürümler için örnek)

**TR:** Hata düzeltmeleri ve iyileştirmeler.
**EN:** Bug fixes and improvements.

**1.1 (taslak; v98 özellikleri eklenecek, kullanıcı görecek):**

**TR:** Hatırlatmalar geldi: antrenman, tartı, sabah ve akşam takviyelerin ve su için günü ve saati sen seç (Profil → Hatırlatmalar). 187 harekette artık adım adım yapılışı ve dikkat edeceğin nokta yazıyor. Programını arkadaşına gönder, onunkini kendi programına ekle; kiloların ve notların gitmez. Uygulama simgesine basılı tutunca antrenmanı başlat, besin veya su ekle. Yeni geçişler ve küçük düzeltmeler.
**EN:** Reminders are here: pick the days and times for training, weigh-ins, morning and evening supplements, and water (Profile → Reminders). 187 exercises now have step-by-step instructions and a key point to watch. Send your program to a friend or add theirs to yours; your weights and notes are never included. Touch and hold the app icon to start a workout, add food or log water. New transitions and small fixes.

**1.0.1 (23 Aralık 2026'da incelemeye gönderildi):**

**TR:** Set girişi çok daha hızlı: eski kiloyu silmeden yaz, kilo sonraki setlere geçsin, istediğin seti sola kaydırıp sil. Isınma, tükeniş ve drop setleri işaretle. Isınma setlerini tek dokunuşla ekle. Makine doluysa hareketi yalnız bugün için değiştir. Ağırlıksız setlerde "Vücut" yazıyor. Hareket görselleri artık hareketli, kilit ekranında sıradaki set yazıyor. Besin ararken sonuçlar hemen kutunun altında; son eklediklerini tek dokunuşla ekle. Klavye açılınca ekran düzenli kalıyor. Destek sayfası yenilendi.
**EN:** Logging sets is much faster: type over the old weight, it carries to your next sets, and swipe left to delete any set. Mark warm-up, failure and drop sets. Add warm-up sets with one tap. If a machine is busy, swap the exercise just for today. Bodyweight sets show as BW. Exercise pictures now move, and the lock screen shows your next set. Food results appear right under the search box, and recent foods are one tap away. The screen stays tidy when the keyboard opens. Updated support page.

## 6. Bağlantılar

- Gizlilik politikası: https://semanra.github.io/aykplus-/privacy.html
- Destek: https://semanra.github.io/aykplus-/support.html
- Pazarlama sitesi: boş bırakılabilir.
- **22 Aralık 2026:** destek e-postası açıldı: aykplusapp@gmail.com (v95). Eski karar (30 Kasım 2026): ayrı destek e-postası şimdilik yok; destek sayfası (GitHub) yeterli. İnceleme iletişim bilgisi Apple'a özel, mağazada görünmez.

## 7. Kategori, fiyat, ülkeler

- Birincil kategori: **Sağlık ve Fitness** (Health & Fitness). İkincil: **Yemek ve İçecek** (Food & Drink).
- Fiyat: **Ücretsiz**, uygulama içi satın alma yok (abonelik sonra; kararı kullanıcıda).
- Ülkeler: bütün ülkeler; AB "tacir" beyanı kararına göre AB ülkeleri dahil/hariç (bkz. 11).

## 8. Uygulama gizliliği formu (App Privacy)

- "Bu uygulamadan veri topluyor musunuz?" → **Hayır, veri toplamıyoruz** (Data Not Collected).
- Gerekçe (Apple tanımı): "toplamak" = veriyi cihaz dışına, gerçek zamanlı isteği karşılamaktan daha uzun süre erişilebilecek şekilde göndermek. Bizde:
  - Barkod numarası yalnızca o an ürün bilgisi almak için Open Food Facts'e gider; kişisel veri değil, bize ya da reklamcıya gelmez.
  - iCloud yedeği kullanıcının kendi Apple hesabındaki iCloud Drive'a gider; geliştirici erişemez (Apple bu durumu "toplama" saymaz).
  - Analiz, reklam, hata bildirimi aracı yok.
- Gizlilik bildirimi dosyası (`ios/App/App/PrivacyInfo.xcprivacy`, 30 Kasım 2026): takip yok, toplanan veri yok; tek "gerekçeli API" dosya zaman damgası (C617.1, iCloud yedeğinin tarihini okumak için).

## 9. Yaş derecelendirmesi

Sorulara verilecek cevaplar: şiddet, cinsellik, küfür, kumar, alkol/uyuşturucu, korku, kullanıcı içeriği/sohbet, web tarayıcı, reklam → **Yok / Hayır**.
"Tıbbi veya tedaviye yönelik bilgi" / "Sağlık ve zindelik konuları" → **Evet (seyrek/hafif)**: kalori, protein ve egzersiz önerisi var, tıbbi teşhis yok.
Sonuç yaşı Apple hesaplar (beklenen: 4+ ya da 9+/13+). Gizlilik sayfasında "çocuklara yönelik değil" yazıyor; bu bir çelişki değil.

## 10. İçerik hakları, şifreleme

- Üçüncü taraf içerik: **Evet, gerekli haklara sahibim.**
  - USDA besin verisi: ABD kamu malı.
  - Open Food Facts: ODbL (Hakkında'da belirtiliyor).
  - Yazı tipi Barlow Condensed: OFL. Barkod okuyucu zxing: Apache-2.0.
  - Hareket görselleri ve 3D kas haritası: kullanıcının Gemini Pro aboneliğiyle üretildi. Google'ın Gemini kullanım şartları üretilen içerik üzerinde hak iddia etmiyor ve ticari kullanımı yasaklamıyor; yayından önce güncel şartlara son bir kez bakılmalı (yapılacak).
- Şifreleme: Info.plist'te `ITSAppUsesNonExemptEncryption = false` (yalnız standart HTTPS). Form sorulursa: "Yalnızca muaf şifreleme".

## 11. AB Dijital Hizmetler Yasası (DSA) — "tacir" beyanı

- Apple, AB'de yayınlanan her uygulama için geliştiricinin tacir olup olmadığını sorar; beyan yoksa uygulama AB mağazalarında gösterilmez (17 Şubat 2025'ten beri).
- **Tacir:** Adres, telefon ve e-posta Apple tarafından belge ile doğrulanır ve AB mağaza sayfasında herkese açık görünür.
- **Tacir değil:** İletişim bilgisi gösterilmez; AB kullanıcılarına "bu geliştiriciyle yapılan sözleşmelerde AB tüketici hukuku uygulanmaz" notu gösterilir.
- **KARAR (30 Kasım 2026, son):** 1) Şimdi her ülkede ücretsiz, AB için "tacir değilim". 2) Abonelik önce yalnız AB DIŞINDA (Türkiye, ABD ve diğer AB dışı ülkeler); abonelik açılmadan ÖNCE uygulama AB mağazalarından geçici kaldırılır (tacir değilim beyanı ticari faaliyetle çelişmesin). 3) Abonelik gelirleriyle iş adresi (sanal ofis / şahıs şirketi) ayarlanınca "tacir" beyanı + AB'ye ücretli dönüş. Gerekçe: ilk aşamada cepten masraf yok. Abonelikten önce muhasebeci (GVK 20/B istisnası, W-8BEN) ve web sürümünün durumu konuşulacak.

## 12. İnceleme notu (App Review Information)

- Giriş bilgisi: **Gerekmez** (hesap yok).
- İletişim: kullanıcının adı, telefonu, e-postası (Apple'a özel, mağazada görünmez).
- Not (EN):

> AYK+ needs no account. On first launch a 7-step setup appears; choose "Add sample content" in step 6 to fill in a sample menu, workout program and mobility routine. Barcode scanning (Nutrition → add food → barcode) and nutrition-label reading (the custom food form → "Take photo" / "From library") use the camera or a photo; text is read on-device with Apple Vision. iCloud backup runs automatically when iCloud Drive is on (Profile → Backup). The rest timer (Training → start a workout → complete a set) shows a notification and a Lock Screen / Dynamic Island countdown. All data stays on the device; the only network request is the barcode lookup to Open Food Facts.

## 13. Ekran görüntüleri

**v5 (1 Aralık 2026, GÜNCEL; kullanıcı v4'e "bir tık AI ve garip" dedi, ChatGPT + Gemini aynı teşhis):** büyük harf italik başlık, neon ışıma, grain, degrade yazı, etiket çizgileri ve aynı kalıp = "şablon/AI" hissi. Yeni dil (Apple Fitness sadeliği + Hevy ürün odağı): başlık **Inter 700, normal cümle düzeni, sola hizalı** + tek satır alt açıklama (bölüm renginde nokta), efekt yok, düz zemin (bölüm tonunda koyu; vitrin ve gizlilik açık `#F2F2EF`), ekran kenarı 1 px + hafif gölge; Beslenme/İlerleme/Besinler telefonda alttan taşar (altta zemine yumuşak geçiş), diğerleri tam görünür; vitrin iki düz ekran (öndeki Antrenman, arkadaki Beslenme). Başlıklar ChatGPT'nin ürün dili önerisi ("Tüm rutinin tek yerde.", "Setlerini kolayca kaydet." …, `CAPTIONS`). Inter sayfa çizilirken Google Fonts'tan gelir (internet gerekir; gelmezse üretim durur). v4'te bulunan hata: başlık yazı tipinin yalnız Latin Ext. parçası gömülüyordu, harfler Arial Narrow'a düşüp İ/Ş farklı görünüyordu.

**v4 (1 Aralık 2026, kullanıcı v3'ü beğenmedi; ChatGPT + Gemini ortak kararı + iki tur eleştiri):** cihaz çerçevesi kaldırıldı; her ekranda tek büyük gerçek ekran (yuvarlak köşe), aynı kart iki kez yok, bölüm renkli zemin (Antrenman turkuaz, Beslenme zümrüt, Mobilite lavanta, İlerleme grafit) + hafif ışıma + grain (ızgara kalktı). Ekranlar **uygulama kipinde** çekilir (`FAKE_NATIVE`, iCloud yedeği görünür). Sıra: 01 vitrin (4 bölüm 2×2, hepsi tam görünür) · 02 antrenman · 03 beslenme · 04 ilerleme · 05 kas haritası · 06 besinler · 07 mobilite · 08 gizlilik (3 madde + gerçek "Veri ve yedekleme" ekranı) · 09 paylaş. Başlık düzeltmeleri: "sayaç otomatik başlar", "hedefini takip et", "grafikte izle", "Rehberli esneme rutinleri" ("Esnemeyi atlama" iki AI'ya göre iki anlamlı). Kırpmalar `CROPS` (iPad'de pencereler yatay da kırpılır). Eski v3: Masaüstü\AYK-magaza-ekranlari-eski-v3.

Eski not (v3, 30 Kasım 2026):

- Üretim: `python scripts/magaza/ekranlar.py` (yalnız çerçeve: `--yalniz-cerceve`) → `build/magaza/<tr|en>/<iphone-6.9|iphone-6.5|ipad-13>/`; kopya: Masaüstü\AYK-magaza-ekranlari. Boyutlar 1320×2868, 1284×2778, 2064×2752 (RGB, şeffaflık yok).
- 9 ekran: 01 vitrin (3 cihaz + Hesap yok / Reklam yok / İnternetsiz çalışır) · 02 antrenman · 03 beslenme (büyütülmüş kart) · 04 kas haritası (büyütülmüş) · 05 ilerleme (büyütülmüş grafik) · 06 besinler (1.800+) · 07 mobilite · 08 gizlilik kartı · 09 paylaşım.
- ChatGPT + Gemini eleştirisiyle düzenlendi (ortak öneriler: ilk ekranda ana vaat, fark yaratan 'hesap yok / reklam yok' öne, önemli bölge büyütülsün, monotonluk kırılsın). Apple 2.3.3: ekranların yarısından fazlası gerçek uygulama (9'un 8'i). Gemini'nin '6,3 inç zorunlu' iddiası Apple sayfasıyla doğrulanmadı.
- Abonelik gelince: 'ücretsiz' ifadesi zaten kullanılmadı; 'Reklam yok' sürdükçe geçerli.

## Karakter kontrolü

| Alan | Sınır | TR | EN |
|---|---|---|---|
| Ad | 30 | 29 | 27 |
| Alt başlık | 30 | 27 | 30 |
| Tanıtım | 170 | 122 | 130 |
| Açıklama | 4000 | ~1570 | ~1590 |
| Anahtar kelime | 100 | 97 | 98 |
