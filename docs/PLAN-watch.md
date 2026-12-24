# Plan: AYK+ Apple Watch uygulaması (App Store 1.2, v99)

24 Aralık 2026. **TASLAK, kullanıcı onayı bekliyor. Kod yazılmadı.** Onaydan sonra ayrıntılı tasarım ve görsel örnekler (`temaci`), onlar da beğenilince kod.

## 1. Amaç

Salonda telefon çantada veya dolapta dururken antrenmanı bilekten yürütmek: sıradaki seti gör, gerekirse kiloyu ve tekrarı değiştir, tamamla, dinlenme bitince bilekte titreşim al. Kayıt yine telefonda durur.

**Bitti ölçütü:** sahibi gerçek salonda iki tam antrenman yapar (biri telefon yanında, biri telefon uzaktayken); iki kayıtta da eksik, çift veya yanlış set yoktur.

## 2. Yollar

| | A. Yalnız kart | **B. Eşlik eden saat uygulaması (öneri)** | C. Telefonsuz, bağımsız uygulama |
|---|---|---|---|
| Ne | 1.1'deki kilit ekranı kartı saatte de çıkar; ona saate uygun küçük görünüm | Antrenman saatte yürür, telefon asıl kayıt | Saatte ayrı kayıt, besin, program, geçmiş |
| Telefon uzaktayken | Çalışmaz | Çalışır; setler saatte birikir, telefon yaklaşınca aktarılır | Çalışır |
| Kilo / tekrar değiştirme | Yok | Var (saatin tekeri) | Var |
| Eksisi | Saatteki düğmelerin çalıştığı belli değil (§8) | Yeni bir uygulama: en çok emek ve deneme | İki ayrı kayıt birbirini bozabilir; sunucu yok, verisi buluşturulamaz |

C elendi: "kayıt telefonda, tek yerde" kuralına ters. A, B'nin içinde ucuza gelir: karta dokununca saatteki AYK+ açılır.

## 3. Kapsam

**1.2'de var**
- Ana ekran: bugünün antrenmanı ve "Başlat"; dinlenme günüyse öyle yazar, istenirse başka gün seçilir.
- Set ekranı: hareket, "Set 2/4", kilo × tekrar, büyük "Tamamla". Kiloya veya tekrara dokunup tekerle değiştirme.
- Dinlenme ekranı: kalan süre, sıradaki set, +15 sn, Atla, Geri al. Bitince titreşim.
- Hareket listesi: başka harekete geçme (alet doluysa).
- Süreli set (plank) için sayaç; kardiyoda dakika.
- Bitir: özet ve "Kaydet"; telefonda ayrıca onay istenmez.
- Seçmeli: antrenmanı Apple Sağlık'a yazma ve canlı nabız (§5).
- Kadran kısayolu ve Akıllı Yığın: sıradaki gün, sürerken sıradaki set.
- Çift dokunma hareketi (parmakları iki kez birleştirme) "Tamamla"yı çalıştırır (watchOS 11+, destekleyen saatler).
- Türkçe ve İngilizce, kg ve lb.

**Sonraki sürüme (1.3 fikri):** su ekle, kalan kalori. Antrenman saatte sağlam çalıştıktan sonra.

**Yok:** öğün kaydı, besin arama, program düzenleme, grafikler, mobilite, yakılan kaloriye göre hedef değiştirme (kullanıcı reddetti).

```
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│ Set 2/4    24:10 │   │ Dinlenme    ♥ 118 │   │ Üst Vücut A      │
│ Bench Press      │   │                  │   │ 18 set · 52 dk   │
│                  │   │      1:24        │   │ 6.240 kg         │
│   80 kg  ×  8    │   │  ▓▓▓▓▓▓░░░░      │   │ Ort. nabız 121   │
│                  │   │ Sıradaki: 80 × 8 │   │                  │
│ [   Tamamla   ]  │   │ [↶] [+15] [Atla] │   │ [    Kaydet    ] │
└──────────────────┘   └──────────────────┘   └──────────────────┘
```

(Yerleşim taslağı; renk ve ölçüleri `temaci` hazırlar. Saat her zaman koyu zeminli, vurgu turkuaz.)

## 4. Veri güvenliği (en önemli bölüm)

**Kural: asıl kayıt yalnız telefondadır. Saat kaydı değiştirmez, telefona istek gönderir.** 1.1'deki kilit ekranı düğmelerinin düzeni (`57-kilit-ekrani.js`, `AykLiveCore.swift`) aynen bu mantıktadır ve örnek alınır.

1. **Telefon → saat:** günün planı (hareketler, setler, önceki kilolar, dinlenme süreleri, birim, dil) uygulama her değiştiğinde gönderilir (`updateApplicationContext`: saatte hep en son hâli durur). Bugünkü `livePlan()` yalnız SÜREN antrenmanın kalan setlerini verir; başlamamış gün ve değiştirilebilir kilo için yeni bir plan biçimi gerekir.
2. **Saat → telefon:** her işlem (başla, tamamla, geri al, kilo, bitir) önce SAATE yazılır, sonra gönderilir. Gönderim `transferUserInfo` ile: Apple teslimi ve sırayı garanti ediyor. Telefon yakınsa ayrıca `sendMessage`: saatten çağrılınca iPhone uygulamasını arka planda uyandırır.
3. **Telefonda gelen kutusu Swift'tedir.** Uygulama arka planda uyanınca sayfası (JS) çalışmıyor olabilir; istek saklanır, sayfa açılınca işlenir, kayıt DİSKE yazılınca silinir.
4. **Çift kayıt olmaz:** her işlemin kendine özgü kimliği vardır; iki yoldan gelen aynı işlem bir kez işlenir.
5. **Yanlış sete yazılmaz:** set kimliği tutmazsa işlem uygulanmaz ama KAYBOLMAZ: telefonda "saatten gelen şu set yerine konamadı" diye değerleriyle gösterilir.
6. **Aynı set iki yerde değişirse** son yapılan geçerlidir (saat bilgisiyle).
7. **Kaydetme günü:** telefon iki gün sonra açılsa da antrenman yapıldığı güne yazılır.

**Bugünkü kodda değişmesi gerekenler (okuyarak bulundu):**
- Kilit ekranı isteği yalnız "yapıldı / geri al" taşır; kilo ve tekrar alanı yok.
- `finishAndLogWorkout()` iki soru sorar ("kaydedilsin mi?", "programda da kalsın mı?"). Saatten bitirince sorusuz yol gerekir; ikinci soru telefon açılınca sorulur.
- Kilit ekranı kaydı, kullanıcı Canlı Etkinlikler'i kapattıysa hiç çalışmaz. Saatin kutusu ondan AYRI olmalı.
- Dinlenme bildirimi (7001) kilitli telefondan saate de yansır; saat kendisi titreşirken çift titreşim olmamalı.

`DATA_VER` değişmesi beklenmiyor (yeni alan: işlenen saat isteklerinin listesi, `liveSeen` gibi). Değişirse eski kayıtla test şart.

## 5. Kullanıcı kararı: antrenman Apple Sağlık'a yazılsın mı?

Apple'ın kuralı: bilek inince uygulama uykuya geçer. Sürekli açık kalmanın antrenmana uygun yolu "antrenman oturumu"dur (`HKWorkoutSession`); o da Sağlık'a antrenman yazma izni ister.

| | Yazsın (öneri: isteğe bağlı, saatte ilk başlatmada sorulur) | Yazmasın |
|---|---|---|
| Bilek inince | AYK+ ekranda kalır | Saat kadrana dönebilir, uygulama yeniden açılır |
| Dinlenme bitince | Titreşim uygulamadan | Titreşim bildirimle |
| Nabız | Canlı görünür | Yok |
| Halkalar | Egzersiz halkasına sayılır, Fitness'ta görünür | Etkisi yok |
| Bedeli | "Hiçbir şey yazmaz" cümlesi değişir: uygulama içi yazı, `privacy.html`, mağaza metni, izin metinleri, inceleme notu | Yok |

- İzin vermeyen de saat uygulamasını sağdaki hâliyle kullanabilir.
- Aynı anda tek uygulama antrenman oturumu açabilir: Apple'ın Antrenman uygulaması birlikte çalışmaz, yerine AYK+ geçer.
- Nabız ve kalori AYK+ kaydına, yedeğe ve iCloud'a YAZILMAZ (Apple kuralı 5.1.3; 1.1'deki kuralın aynısı).

## 6. Kendi saatinde deneme (en büyük belirsizlik)

Kural önerisi: **bilekte denenmeden saat uygulaması yayınlanmaz.** Yollar, sırayla:

1. **TestFlight'ı yeniden dene.** 7 Aralık'ta Apple'ın sistemi "422, sonra tekrar deneyin" vermişti; uygulama o zaman daha onaylanmamıştı. Forumda aynı hata için hem "düzeldi" hem "düzelmedi" yazanlar var. Deneme ücretsiz, bir gönderim. Dış test grubunun bağlantısı davet e-postası ve kod istemez.
2. **Kabloyla Windows'tan kurma** ("ad hoc" paket). Apple bu yolda telefonda ve saatte Geliştirici Modu istiyor. Telefonda anahtar Windows'tan görünür yapılabiliyor (`pymobiledevice3`); saatte olup olmadığı BELLİ DEĞİL. Bunu vaat eden küçük araçlar var ama aynı açıklamayla kopyalanmış depolar: kaynak kodu incelenmeden kurulmaz, indirmeden önce sorulur. Saat ve telefonun Apple hesabına cihaz olarak eklenmesi gerekir.
3. **Promosyon kodu:** Apple onayladıktan sonra yayını elle tutup kodla yalnız kendi telefonuna kurma. Apple'ın sayfası yayınlanmamış sürümler için kullanılabildiğini yazıyor; forumda "eski sürüm geldi" diyen de var. Son kontrol için iyi, geliştirme için geç.
4. **Mac + Xcode:** kesin çalışan yol.

**Bileğe gerek olmayan denemeler:** Codemagic'in Mac'inde saat benzetici çalışır; ekran görüntüleri (mağaza için de gerekli) ve kuyruk testleri orada alınabilir. Titreşim, nabız, bilek indirme ve gerçek telefon–saat aktarımı benzeticide denenemez (Apple `transferUserInfo` için bunu açıkça yazıyor).

## 7. Adımlar

Her adımın sonunda durulur; **[ONAY]** olanlar ayrıca sorulur.

| # | İş | Bitti sayılır |
|---|---|---|
| 0 | **Deneme yolu** (§6). [ONAY: Apple'a test gönderimi] | Bugünkü sürüm App Store dışından telefona kuruldu |
| 1 | **Görsel örnekler:** `temaci`, set / dinlenme / liste / bitiş / kadran, küçük ve büyük saat | Kullanıcı seçti |
| 2 | **İskelet:** boş saat uygulaması, yeni kimlikler ve imza profilleri. [ONAY: Apple hesabı, Codemagic yüklemesi] | AYK+ simgesi saatte açılıyor |
| 3 | **Telefon tarafı:** plan gönderme, gelen kutusu, sorusuz bitirme | Kopuk, çift, sırasız, iki gün geç gelen isteklerle testler geçer; `veri-bekcisi` baktı |
| 4 | **Saatte antrenman** | Benzeticide baştan sona bir antrenman |
| 5 | **Sağlık ve nabız** (karara göre) | İzin verilince ve reddedilince çalışıyor |
| 6 | **Kadran, Akıllı Yığın, çift dokunma, kilit ekranı kartından saate geçiş** | Bilekte görüldü |
| 7 | **Animasyonlar** (§9) | İki temada görüldü |
| 8 | **Denetim ve salon denemesi:** `iphone-denetcisi`, `ekran-denetcisi`, `profesyonel-kullanici`, bütün testler; sahibin iki antrenmanı | §1'deki ölçüt |
| 9 | **Yayın:** saat ekran görüntüleri, metinler, gizlilik, inceleme notu. [ONAY: `main`, yükleme, inceleme] | Yayında |

0. adım olmazsa 1 ve 3 yine yapılabilir; 2'den sonrasına başlamadan durulur ve karar kullanıcıya sorulur.

## 8. Teknik notlar

- Hedefler: `AykSaat` (watchOS uygulaması, SwiftUI) + kadran uzantısı. `project.pbxproj` elle düzenlenir (Mac yok), `ios_proje.py` yeni hedefleri de denetler. Kimlikler `com.aykplus.app.watchkitapp` ve onun altında; ikisi için birer App ID ve profil. En düşük watchOS 10 (karar: tasarımda kesinleşir).
- Plist: `WKCompanionAppBundleIdentifier` = `com.aykplus.app`; `WKSupportsLiveActivityLaunchAttributeTypes` (karta dokununca saat uygulaması); arka plan kipleri "Workout processing" ve titreşim için "Audio".
- Hazır Capacitor saat eklentisi KULLANILMAZ: resmî olanı deneysel; küçük bir `AykWatchPlugin` yeter.
- Kilit ekranı kartı iOS 18 + watchOS 11'de saatte kendiliğinden görünür (1.1 ile birlikte gelir). Karttaki düğmelerin saatte çalıştığını Apple belgelemiyor; bir geliştirici çalışmadığını yazmış. Küçük saat görünümü: `supplementalActivityFamilies([.small])`, iOS 18+.
- Mağaza: saat ekran görüntüsü zorunlu; bir ölçü yeterli, iki dilde aynı ölçü.
- Bugünkü SDK şartı Xcode 26 / watchOS 26; Codemagic en yeni Xcode'u kullanıyor.
- Yeni ağ isteği yok; veri yalnız telefon ile saat arasında gider.

**Doğrulanmayanlar:** saat kimliğinin ön ek kuralı; küçük görünümde düğmeler; saatte Geliştirici Modu'nun Mac'siz açılması; promosyon kodunun hangi sürümü getirdiği; plan paketinin boyut sınırı. İlgili adımda denenecek.

## 9. Animasyonlar (üç yer)

| Yer | Karar önerisi | Neden |
|---|---|---|
| Kilit ekranı kartı ve ada | **Evet, küçük:** set değişince yazı aşağıdan kayar, sayılar yuvarlanır, tamamlanınca onay işareti belirir | Tam bakıldığı an oluyor ve "basıldı" bilgisini veriyor. Apple kendi animasyonlarına izin veriyor, özel animasyonu yok sayıyor; hep açık ekranda oynatmıyor |
| Sağlık satırı | **Evet, çok küçük:** sayı gelince sayarak artar | Öteki kutularda zaten var (`animNum`); satır tek başına cansız kalıyor |
| Ana ekran widget'ı | **Hayır** | Sayı, uygulama açıkken yani widget görünmüyorken değişir; animasyonu gören olmaz |

1.1 incelemede olduğu için hepsi 1.2 ile gider.

## 10. Kaynaklar (24 Aralık 2026'da okundu)

- Apple: [sendMessage](https://developer.apple.com/documentation/watchconnectivity/wcsession/sendmessage(_:replyhandler:errorhandler:)), [transferUserInfo](https://developer.apple.com/documentation/watchconnectivity/wcsession/transferuserinfo(_:)), [updateApplicationContext](https://developer.apple.com/documentation/watchconnectivity/wcsession/updateapplicationcontext(_:)), [antrenman oturumu](https://developer.apple.com/documentation/healthkit/running-workout-sessions), [uzatılmış çalışma oturumları](https://developer.apple.com/documentation/watchkit/using-extended-runtime-sessions), [Geliştirici Modu](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device), [karttan uygulama açma](https://developer.apple.com/documentation/activitykit/launching-your-app-from-a-live-activity), [Canlı Etkinlik ve animasyon](https://developer.apple.com/documentation/activitykit/displaying-live-data-with-live-activities), [güncel şartlar](https://developer.apple.com/news/upcoming-requirements/), [promosyon kodları](https://developer.apple.com/help/app-store-connect/offer-promo-codes/request-and-manage-promo-codes), [ekran görüntüsü ölçüleri](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)
- Yalnız arama özetinden, sayfası açılmadan: Apple forumu [757358](https://developer.apple.com/forums/thread/757358) (saatte düğmeler), [699148](https://developer.apple.com/forums/thread/699148) ve [22455](https://developer.apple.com/forums/thread/22455) (promosyon kodu), [857429](https://developer.apple.com/forums/thread/857429) (TestFlight hatası), [819307](https://developer.apple.com/forums/thread/819307) (tek antrenman oturumu)
- Kod: [pymobiledevice3](https://github.com/doronz88/pymobiledevice3)
