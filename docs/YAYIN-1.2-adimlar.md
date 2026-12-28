# App Store 1.2 (Apple Watch) — yayın adımları

Taslak, 25 Aralık 2026. Güncel durum `docs/DURUM.md`'de. Yayın bitince bu dosya silinir. **Her bölüm ayrı onay ister.**
Girişleri (şifre, doğrulama kodu) kullanıcı yapar. Ekrandaki yazı buradakinden farklıysa durup bakılır.

## 0. Başlamadan

- [ ] 1.1 yayında (reddedildiyse düzeltme `main`'den çıkar, 1.2 bekler).
- [ ] `yayin-denetcisi` "gönderilebilir" dedi; bütün testler geçti.
- [x] Sürüm numaraları: `src/markup.html` + `sw.js` v99, `project.pbxproj` MARKETING_VERSION 1.2 (sekiz yerde).
- [x] Kullanıcı aşağıdaki metinleri ve saat görüntülerini onayladı (25 Aralık; ekranlar, "Yenilikler", geçici mağaza görüntüleri).

## A. Apple Developer

1. Yeni App ID `com.aykplus.app.watchkitapp`: HealthKit + App Groups (`group.com.aykplus.app`).
2. Yeni App ID `com.aykplus.app.watchkitapp.kadran`: yalnız App Groups (aynı grup).
3. İkisi için App Store profili. Eski iki kimliğe dokunulmaz: iCloud ayarı bozulursa kullanıcı yedekleri çalışmaz.

## B. Codemagic

4. İki yeni profil "AYK ASC" bağlantısından alınır; adları `codemagic.yaml` → `ios-testflight` profil listesine eklenir.
5. `ios-testflight` akışında watchOS kurulumu, "saat pakette mi" denetimi ve 60 dakikalık sınır hazır (25 Aralık); yalnız iki profil adı eksik.

## C. `main` · D. App Store

6. `main`'e gönderme; canlıda sürüm, `privacy.html`, `support.html` kontrolü.
   Göndermeden önce `/surum` A5'in tamamı ve `npm run sim:saat`.
7. `ios-testflight` derlemesi. İmza hatası ilk kez burada çıkar.
8. App Store Connect → yeni sürüm 1.2 → derlemeyi seç. Mağazadaki Mobilite görüntüsü eski lavanta renkte olabilir: bakılır, gerekirse yenilenir. Açıklamaya saat satırı, "Yenilikler", inceleme notu, Apple Watch görüntüleri. App Privacy: "Data Not Collected" kalır (nabız ve antrenman yalnız cihazda ve Apple Sağlık'ta).
9. Son onay → inceleme.
10. Yayından sonra `docs/PLAN-watch.md` §10 listesi gerçek saatte denenir.

## Metinler ("Yenilikler" onaylandı; diğerleri gönderirken gösterilir)

**Yenilikler, TR:** AYK+ artık Apple Watch'ta (watchOS 11 ve üstü). Antrenmanı saatten başlat, setini tek dokunuşla tamamla; dinlenme bitince bileğin titreşsin. Telefon yanında değilse setlerin saatte bekler, sonra kendiliğinden geçer. Dinlenirken sıradaki setin kilosunu değiştir. İzin verirsen nabzını görürsün ve antrenmanın Apple Sağlık'a yazılır. Sıradaki antrenmanın saat kadranında. Mobilite bölümünün rengi de yenilendi.
**Yenilikler, EN:** AYK+ is now on Apple Watch (watchOS 11 or later). Start your workout from your wrist, complete a set with one tap and feel a tap when your rest ends. If your phone isn't nearby, your sets wait on the watch and transfer on their own later. Change the weight of your next set while you rest. If you allow it, you'll see your heart rate and your workouts are saved to Apple Health. Your next workout is on your watch face. The Mobility section also has a fresh new color.

**Açıklamaya, TR:** • Apple Watch: setlerini saatten tamamla, dinlenme bitince titreşim, kadranda sıradaki antrenman
**Açıklamaya, EN:** • Apple Watch: complete sets from your wrist, feel a tap when your rest ends, see your next workout on the watch face

**Açıklamadaki Sağlık satırı değişir (yoksa yanlış olur), TR:** • Apple Sağlık (isteğe bağlı): bugünkü aktif enerjini gösterir; Apple Watch'ta istersen antrenmanını Sağlık'a yazar
**EN:** • Apple Health (optional): shows today's active energy; on Apple Watch, saves your workouts to Health if you agree
Eski inceleme notundaki "it only reads today's active energy" cümlesi "on iPhone it only reads…" olur.

**İnceleme notu, EN:** New in version 1.2: an Apple Watch app. The watch shows the program created on the iPhone, so please finish setup on the iPhone first (turn on the sample program in step 6), then open AYK+ on the watch and tap Start. On the first workout the watch explains why it uses Apple Health, then the system permission sheet appears. With permission it runs a HealthKit workout session, shows heart rate and saves one workout to Apple Health; without permission every other feature works the same, and the watch asks to send notifications instead so it can tell you when a rest ends. The Audio background mode is on because the watch gives haptic feedback at the end of a rest during a running workout session, as described in Apple's "Running workout sessions" documentation. Data goes only between the paired iPhone and watch.

**İnceleme notuna eklenecek (1.1 bu yüzden reddedildi), EN:** Apple Health is identified in the app here: Progress tab → Overview → the "Apple Health" row (tap "Turn on" to see the system permission sheet), and Profile → Data and backup → "Apple Health". On iPhone the app only reads today's active energy and shows it; it is never stored. The physical-therapy session on Apple Watch runs only during a user-started guided stretching routine, to time holds and signal side changes with haptics.

**Yenilikler'e eklenecek (v100–v104, taslak), TR:** Ne yediğini tek cümleyle yaz ya da söyle. Vaktin azsa antrenmanını 45 ya da 30 dakikaya sığdır. İki salonun varsa makine kiloları ayrı tutulur. Esnekliğini ölç, gelişimini gör. Esneme rutinin saatinde. Kendi yapay zekâ uygulamandan program, menü ve rutin al. Değişim fotoğraflarını yalnız telefonunda sakla. Uygulamada ara.
**EN:** Type or say what you ate in one sentence. Short on time? Fit your workout into 45 or 30 minutes. Machine weights are kept separately for two gyms. Measure your flexibility and see it improve. Follow your stretching routine on your watch. Bring programs, menus and routines from your own AI app. Keep progress photos only on your phone. Search the whole app.

**Mağaza görüntüleri güncellemeler bitince tamamen baştan yapılacak (kullanıcı kararı, 25 Aralık).** Aşağıdaki set 1.2'ye geçici olarak konur (onaylandı); iPhone görüntülerine dokunulmaz.

**Saat görüntüleri (geçici set):** 410 × 502 (Ultra / Ultra 2; Apple'ın kabul ettiği boylardan, 25 Aralık'ta bakıldı), saydamlıksız, TR ve EN altışar: ana, set, dinlenme, zorluk, liste, özet. Bütün dillerde aynı boy kullanılır. Yer: Masaüstü `AYK+ Saat örnekleri/Mağaza görüntüleri (1.2)`.

## Bilinen küçük inceleme riski

- Saat uygulamasında arka plan "Audio" kipi açık: Apple belgesi antrenman oturumunda titreşim için istiyor; gerekçesi inceleme notunda.
