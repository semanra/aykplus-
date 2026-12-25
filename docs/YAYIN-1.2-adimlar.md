# App Store 1.2 (Apple Watch) — yayın adımları

Taslak, 25 Aralık 2026. Güncel durum `docs/DURUM.md`'de. Yayın bitince bu dosya silinir. **Her bölüm ayrı onay ister.**
Girişleri (şifre, doğrulama kodu) kullanıcı yapar. Ekrandaki yazı buradakinden farklıysa durup bakılır.

## 0. Başlamadan

- [ ] 1.1 yayında (reddedildiyse düzeltme `main`'den çıkar, 1.2 bekler).
- [ ] `yayin-denetcisi` "gönderilebilir" dedi; bütün testler geçti.
- [ ] Sürüm numaraları: `src/markup.html` + `sw.js` v99, `project.pbxproj` MARKETING_VERSION 1.2 (sekiz yerde).
- [ ] Kullanıcı aşağıdaki metinleri ve saat görüntülerini onayladı.

## A. Apple Developer

1. Yeni App ID `com.aykplus.app.watchkitapp`: HealthKit + App Groups (`group.com.aykplus.app`).
2. Yeni App ID `com.aykplus.app.watchkitapp.kadran`: yalnız App Groups (aynı grup).
3. İkisi için App Store profili. Eski iki kimliğe dokunulmaz: iCloud ayarı bozulursa kullanıcı yedekleri çalışmaz.

## B. Codemagic

4. İki yeni profil "AYK ASC" bağlantısından alınır; adları `codemagic.yaml` → `ios-testflight` profil listesine eklenir.
5. `ios-testflight` akışına watchOS kurulum adımı (imzasız akıştaki "watchOS kurulu mu" adımının aynısı).

## C. `main` · D. App Store

6. `main`'e gönderme; canlıda sürüm, `privacy.html`, `support.html` kontrolü.
7. `ios-testflight` derlemesi. İmza hatası ilk kez burada çıkar.
8. App Store Connect → 1.2: açıklamaya saat satırı, "Yenilikler", inceleme notu, Apple Watch görüntüleri. App Privacy: "Data Not Collected" kalır (nabız ve antrenman yalnız cihazda ve Apple Sağlık'ta).
9. Son onay → inceleme.

## Metin taslakları (onay bekliyor)

**Yenilikler, TR:** AYK+ artık Apple Watch'ta (watchOS 11 ve üstü). Antrenmanı saatten başlat, setini tek dokunuşla tamamla; dinlenme bitince bileğin titreşsin. Telefon yanında değilse setlerin saatte bekler, sonra kendiliğinden geçer. Dinlenirken sıradaki setin kilosunu değiştir, nabzını gör. İstersen antrenmanın Apple Sağlık'a yazılır. Sıradaki antrenmanın saat kadranında. Mobilite bölümünün rengi de yenilendi.
**Yenilikler, EN:** AYK+ is now on Apple Watch (watchOS 11 or later). Start your workout from your wrist, complete a set with one tap and feel a tap when your rest ends. If your phone isn't nearby, your sets wait on the watch and transfer on their own later. Change the weight of your next set while you rest and see your heart rate. If you like, your workouts are saved to Apple Health. Your next workout is on your watch face. The Mobility section also has a fresh new color.

**Açıklamaya, TR:** • Apple Watch: setlerini saatten tamamla, dinlenme bitince titreşim, kadranda sıradaki antrenman
**Açıklamaya, EN:** • Apple Watch: complete sets from your wrist, feel a tap when your rest ends, see your next workout on the watch face

**İnceleme notu, EN:** New in version 1.2: an Apple Watch app. The watch shows the program created on the iPhone, so please finish setup on the iPhone first (turn on the sample program in step 6), then open AYK+ on the watch and tap Start. On the first workout the watch explains why it uses Apple Health and, if you agree, the system permission sheet appears. With permission it runs a HealthKit workout session, shows heart rate and saves one workout to Apple Health; without permission every other feature works the same. The Audio background mode is on because the watch gives haptic feedback at the end of a rest during a running workout session, as described in Apple's "Running workout sessions" documentation. Data goes only between the paired iPhone and watch.

## Bilinen küçük inceleme riskleri

- Sağlık izninden önce kendi sorumuzda "Hayır" düğmesi var (Apple bazen izin öncesi ekranda vazgeçme düğmesi istemez).
- Saat uygulamasında arka plan "Audio" kipi açık: Apple belgesi antrenman oturumunda titreşim için istiyor; gerekçesi inceleme notunda.
