# App Store 1.3 — yayın adımları (tek sürüm: Apple Watch + v100–v104)

28 Aralık 2026'da yeniden yazıldı. Güncel durum `docs/DURUM.md`'de. Yayın bitince bu dosya silinir. **Her bölüm ayrı onay ister.**
Girişleri (şifre, doğrulama kodu) kullanıcı yapar. Ekrandaki yazı buradakinden farklıysa durup bakılır.

## 0. Başlamadan

- [x] Sürüm numaraları: `src/markup.html` + `sw.js` v104, `project.pbxproj` MARKETING_VERSION 1.3 (sekiz yerde).
- [x] `test:hepsi` 228/228, `kontrol --hizli`, `bozuk_veri`, `html_enjeksiyon`, `sim:zaman`, `sim:saat` (28 Aralık).
- [x] `sim` 100/100, `sim:dokunma` iki motorda 12/12 (28 Aralık).
- [x] İmzasız `ios-derleme-kontrol`: derleme 17 başarılı, 16 dk (28 Aralık). Aralık'ın 250 ücretsiz dakikasından yaklaşık 53'ü kaldı.
- [ ] 1.1'in durumu: Apple kabul ederse 1.1 yayına girer, bu sürüm onun üstüne gelir. Kabul etmezse 1.1 bırakılır, bu sürüm beklemez. App Store Connect reddedilmiş 1.1 dururken yeni sürüm açtırmazsa var olan kaydın numarası 1.3 yapılır (denenmedi, ekranda bakılır).

## A. Apple Developer (yapıldı, 28 Aralık)

1. Yeni App ID `com.aykplus.app.watchkitapp`: HealthKit + App Groups (`group.com.aykplus.app`).
2. Yeni App ID `com.aykplus.app.watchkitapp.kadran`: yalnız App Groups (aynı grup).
3. İkisi için App Store profili. Eski iki kimliğe dokunulmaz: iCloud ayarı bozulursa kullanıcı yedekleri çalışmaz.

## B. Codemagic (yapıldı, 28 Aralık: `ayk_saat_v104`, `ayk_saat_kadran_v104`)

4. İki yeni profil "AYK ASC" bağlantısından alınır; adları `codemagic.yaml` → `ios-testflight` profil listesine eklenir.
5. `ios-testflight` akışında watchOS kurulumu, "saat pakette mi" denetimi ve 60 dakikalık sınır hazır; profil adları da eklendi. İmza ilk kez 7. adımda denenir.

## C. `main` (yapıldı, 28 Aralık: 72a3d38)

6. `main`'e gönderme; canlıda sürüm, `privacy.html`, `support.html` kontrolü.

## D. App Store

7. `ios-testflight` derlemesi: yapıldı (28 Aralık, derleme 10, 7 dk 44 sn, saat imzası çalıştı).
8. **Mağaza sayfası kullanıcıyla birlikte yapılır: buraya gelince dur, haber ver, önce plan sun** (kullanıcı, 28 Aralık).
   App Store Connect → sürüm 1.3 → derlemeyi seç → açıklama, "Yenilikler", inceleme notu, iPhone ve Apple Watch görüntüleri. App Privacy: "Data Not Collected" kalır (nabız, antrenman ve fotoğraflar yalnız cihazda ve Apple Sağlık'ta).
9. Son onay → inceleme.
10. Yayından sonra `docs/PLAN-watch.md` §10 listesi gerçek saatte denenir.

## Metinler (birleşik taslak, 28 Aralık; hiçbiri kullanıcıya gösterilip onaylanmadı)

**Güncel metinler `scripts/magaza/paket.py` içinde** (tanıtım metni, Yenilikler, açıklama, anahtar kelimeler; TR + EN, sınırları orada denetlenir). Aşağıdakilerden yalnız inceleme notu geçerli.

**Yenilikler, TR:**
AYK+ artık Apple Watch'ta (watchOS 11 ve üstü). Setini bileğinden tek dokunuşla tamamla, dinlenme bitince bileğin titreşsin, esneme rutinini saatten izle. Telefon yanında değilse setlerin saatte bekler, sonra kendiliğinden geçer. İzin verirsen nabzını görürsün ve antrenmanın Apple Sağlık'a yazılır.
Ne yediğini tek cümleyle yaz ya da söyle. Vaktin azsa antrenmanını 45 ya da 30 dakikaya sığdır. Makine kiloların her salonda ayrı tutulsun. Esnekliğini ölç, gelişimini gör. Kendi yapay zekâ uygulamandan program, menü ve rutin al. Değişim fotoğrafların yalnız telefonunda kalır. Uygulamada istediğini ara.

**Yenilikler, EN:**
AYK+ is now on Apple Watch (watchOS 11 or later). Complete sets from your wrist, feel a tap when your rest ends, and follow your stretching routine on the watch. If your phone isn't nearby, your sets wait on the watch and transfer on their own later. If you allow it, you'll see your heart rate and your workouts are saved to Apple Health.
Type or say what you ate in one sentence. Short on time? Fit your workout into 45 or 30 minutes. Keep separate machine weights for each gym. Measure your flexibility and see it improve. Bring programs, menus and routines from your own AI app. Progress photos stay only on your phone. Search the whole app.

**1.1 hiç yayımlanmazsa sona eklenir** (kullanıcılar 1.0.1'den geçer), TR: Kilit ekranından setini tamamla (iOS 17 ve üstü), ana ekrana widget ekle, Siri'yle su ekle. Antrenman, tartı, takviye ve su için hatırlatma kur. Programını arkadaşına gönder.
EN: Complete sets from the Lock Screen (iOS 17 or later), add the Home Screen widget, and log water with Siri. Set reminders for training, weigh-ins, supplements and water. Send your program to a friend.

**Açıklamaya, TR:** • Apple Watch: setlerini saatten tamamla, dinlenme bitince titreşim, kadranda sıradaki antrenman
**EN:** • Apple Watch: complete sets from your wrist, feel a tap when your rest ends, see your next workout on the watch face

**Açıklamadaki Sağlık satırı değişir (yoksa yanlış olur), TR:** • Apple Sağlık (isteğe bağlı): bugünkü aktif enerjini gösterir; Apple Watch'ta istersen antrenmanını Sağlık'a yazar
**EN:** • Apple Health (optional): shows today's active energy; on Apple Watch, saves your workouts to Health if you agree
Eski inceleme notundaki "it only reads today's active energy" cümlesi "on iPhone it only reads…" olur.

**İnceleme notu, EN (başa):**
> APPLE HEALTH (previous rejection, 2.5.1): Apple Health is now identified in the app in two places, visible before any permission is given. (1) Progress tab → Overview → the "Apple Health" row; tap "Turn on" to see the system permission sheet. (2) Profile → Data and backup → the "Apple Health" section (titled "Apple Watch and Apple Health" when the AYK+ watch app is installed). On iPhone the app only reads today's active energy and shows it; it is never stored.
>
> APPLE WATCH APP (new in version 1.3): The watch shows the program created on the iPhone. Please finish setup on the iPhone first: do not tap "Skip", and turn on the sample program in step 6. Then open AYK+ on the watch and tap Start. On the first workout the watch explains why it uses Apple Health, then the system permission sheet appears. With permission it runs a HealthKit workout session, shows heart rate and saves one workout to Apple Health; without permission every other feature works the same, and the watch asks to send notifications instead so it can tell you when a rest ends. The Audio background mode is on because the watch gives haptic feedback at the end of a rest during a running workout session, as described in Apple's "Running workout sessions" documentation. The physical-therapy session runs only during a user-started guided stretching routine, to time holds and signal side changes with haptics. Data goes only between the paired iPhone and watch.

**Mağaza görüntüleri tamamen baştan yapılacak** (kullanıcı kararı): iPhone, iPad ve Apple Watch. Saat görüntüsü 410 × 502 (Ultra / Ultra 2; Apple'ın kabul ettiği boylardan, 25 Aralık'ta bakıldı), saydamlıksız, TR ve EN aynı boyda; ham ekranlar kontrol derlemesinin `saat-ekranlari.zip` dosyasında. 25 Aralık'ın geçici seti masaüstünde artık yok.

## Bilinen küçük inceleme riski

- Saat uygulamasında arka plan "Audio" kipi açık: Apple belgesi antrenman oturumunda titreşim için istiyor; gerekçesi inceleme notunda.
