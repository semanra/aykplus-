---
paths:
  - "ios/**"
  - "src/app/42-*.js"
  - "src/app/43-*.js"
  - "src/app/44-*.js"
  - "src/app/45-*.js"
  - "src/app/5[02-47-9]-*.js"
  - "src/app/60-*.js"
  - "scripts/native.mjs"
  - "codemagic.yaml"
  - "capacitor.config.json"
  - "sw.js"
  - "tests/test_v8[6-9]*.py"
  - "tests/test_v98*.py"
  - "tests/test_v25_sw.py"
---
# iPhone uygulaması (v86–v98)

- (v93) Uygulamanın içinden kendi sayfasına (aynı kapsamda bir .html) ASLA doğrudan gidilmez — ana ekran uygulamasında geri dönüş yok; pencerede göster (`openDocPage`, `#docModal`). Uygulama GitHub Pages'e hiç bağlanmaz.
- (v89) `ios/App/AykSayac` uzantısının `MARKETING_VERSION`'ı uygulamanınkiyle aynı olmalı (CI yalnız derleme numarasını eşitler). Sürüm öncesi `npm run sim` (sanal kullanıcı simülasyonu); v90'dan beri ayrıca `npm run sim:dokunma`, `npm run sim:zaman`.
- (v87) iCloud'a yazan kod yalnız `icloudSync` üzerinden; başka kurulumun dosyasının üzerine sormadan yazılmaz; Swift değişince Codemagic derlemesiyle doğrula (Mac yok).
- (v86) iPhone uygulaması: Capacitor 8, `ios/`, `codemagic.yaml`, `scripts/native.mjs` → `www/` (plan `docs/PLAN-asama-B.md`). Dosya indirme/paylaşma, dış bağlantı, service worker gibi tarayıcıya özgü davranışlar `isNative()` ile dallanır; uygulamada `<a download>` çalışmaz. `ios/` değişince `npx cap sync ios`.
- **iOS sınırları (çözmeye çalışma, kullanıcıya dürüstçe söyle):** web uygulamasında (PWA) titreşim API'si yok, uygulama kapalıyken sayaç sesi çalmaz, bildirim sunucu ister, Apple Sağlık bağlanamaz; sessiz modda ses çıkmaz. iPhone uygulamasında (v89) dinlenme bildirimi, titreşim ve kilit ekranı sayacı yerel olarak var (`45-sayac-yerel.js`).
- **Çevrimdışı:** `sw.js` (service worker) dosyaları önbelleğe alır; spor salonunda internetsiz çalışır. v25'ten beri: önce internet; internet yoksa, sunucu 404/5xx döndürürse veya 3 sn'de yanıt gelmezse önbellekteki kopya açılır (zaman aşımından sonra 30 sn boyunca dosyalar beklemeden önbellekten verilir, yanıt arka planda önbelleği günceller). `index.html` yedeği yalnızca sayfa açılışında (`navigate`) kullanılır. Test: `tests/test_v25_sw.py` (kendi sunucusuyla 404/503/yavaş/çevrimdışı).
- **Dosyalar:** `42-yerel` (`isNative`/`capPlugin`/`nativeShareFile`, `applyZoom`, `diagLog`) · `43-icloud` (`AykICloudPlugin.swift`) · `44-etiket-oku` (`AykOcrPlugin.swift`) · `45-sayac-yerel` (`AykLivePlugin.swift` + uzantı `ios/App/AykSayac/`).
- Telefon dışına OTOMATİK yedek web sürümünde mümkün değil; iPhone uygulamasında iCloud.
- (v96) `AykSayacAttributes.ContentState.next` (isteğe bağlı): kilit ekranında "Sıradaki: …" (`ntNextText()`); metin değişince `nativeTimerNext()` bildirimi ve sayacı yeniden kurar.
- **Hatırlatmalar (v97, `52-hatirlatma.js` + ekranı `54-hatirlatma-ekrani.js`):** `state.settings.reminders` = workout / weigh / am / mid / pm / water (`normReminders`, 01-temel.js). Tek tek bildirim kurulur (kimlik 7100–7155, en çok 56; su, öteki hatırlatmalar yer isterse 20'ye iner), haftalık tekrar yok: o gün iş yapıldıysa (`remDone`) kurulmaz ve yazı güncel kalır. `remPlan()` listeyi, `remTexts()` yazıları üretir (birkaç çeşit, güne göre döner). Yalnız değişen kurulur (`remSent`), önce yenisi kurulur sonra fazlası silinir. Uygulama uzun süre açılmazsa kurulu olanlar bitince hatırlatma durur. İzin uygulamanın ilk açılışında sorulur (`ntAskOnce`, aşağıda); hatırlatma ekranı yalnız o ana kadar hiç sorulmadıysa sorar (`remAskPerm`).
- **Takviye vakti (v97):** `remSuppSlot` takviyenin kendi zamanından bulur; ekrandaki elle seçim `add` / `skip` kimlikleriyle saklanır, bir takviye tek vakitte durur, Beslenme'de zamanı değişince elle seçim silinir (`remSuppFree`).
- **Dışarıdan giriş (v97, `AykEntryPlugin.swift`):** simge kısayolları, `.aykprogram` dosyası ve `openSettings`. İstek Swift'te saklanır, JS `take()` ile bir kez alır; dosya kurulum veya zorunlu soru bitene kadar `progPending`'de bekler.

## v98 (App Store 1.1)

- **Proje kontrolü:** Swift, plist, `.strings` veya `project.pbxproj` değişince `python scripts/kontrol/ios_proje.py` (hedef üyelikleri, iki dildeki metinler, eklenti kaydı). Swift'in derlendiğini yalnız Codemagic `ios-derleme-kontrol` söyler.
- **Hedefler:** uzantıda `AYK_EXTENSION` tanımlıdır. `AykSayacAttributes`, `AykLiveIntents`, `AykAppIntents`, `AykShared` ve `Localizable.strings` HER İKİ hedefte; `AykLiveCore` ve eklentiler yalnız uygulamada. Yeni eklenti `AykBridgeViewController`'da kaydedilir.
- **Kilit ekranı kartı** (`57-kilit-ekrani.js` ↔ `AykLiveCore.swift`): JS kalan bütün setleri baştan verir, düğmeye basılınca sayfa çalışmasa da Swift ilerletir ve isteği sıra numarasıyla saklar. JS `take()` → `liveApply` → `saveSettled()` → `ack()`; `saveSettled()` false dönerse (kayıt hiçbir yere yazılamadı) istek SİLİNMEZ. `state.liveSeen` işlenmiş isteği tutar, yeniden gelince işlenmez. Kartın günü `workoutDay()` (✓'li gün), `activeDay()` değil. İşlenmemiş istek varken Swift yeni planı kabul etmez. Set kimliği `gün~hareket~set~set sayısı~hareket adı`; tutmazsa hiçbir sete yazılmaz, kullanıcıya söylenir. Kuralları değiştirirsen `tests/test_v98_kilit.py`'deki taklidi de değiştir.
- **Bildirim izni (kullanıcı kararı):** uygulama İLK açıldığında bir kez sorulur (`ntAskOnce`); cevap verildiyse hiçbir yerde yeniden sorulmaz (o an sorulamadıysa sayaç veya hatırlatma ekranı sorar); "Bildirimler kapalı" uyarısı da bir kez (`settings.notifWarned`). Yeni bir bildirim eklerken yeniden izin sorma.
- **App Group** `group.com.aykplus.app` yalnız iki şey taşır: widget'ın hazır yazıları ve uygulama kapalıyken eklenen suyun saati (her ekleme ayrı anahtar). Asıl kayıt buraya taşınmaz.
- **Widget** (`58-widget.js` → `AykHomeWidget.swift`): hesap JS'te; Swift yalnız çizer. Gün dönünce (`flip`) hazır gelen boş güne kendisi geçer. Yalnız içerik değişince gönderilir.
- **Dışarıdan su** (`quickWaterApply`): eklendiği güne yazılır; uygulamanın açılmadığı güne `{ water }` kaydı açılır (`dayHasFood` false: kalori ve protein ekranları o günü saymaz); `state.quickSeen` aynı suyun iki kez sayılmasını önler.
- **Cam menü** (`60-cam-menu.js` ↔ `AykTabsPlugin.swift`): iOS 26+'da menü Apple'ın `UIGlassEffect` camıyla sayfanın HER ZAMAN üstünde çizilir (tek başına `UITabBar` kullanma: arkasından içerik geçince bulanıklık oluşmadığı bildirilmiş). Yeni tam ekran katman `<body>`'nin doğrudan çocuğu olmalı, yoksa menü üstünde kalır. Cam açılamazsa `glassFail` bugünkü menüyü gösterir. Alttan konumlar `--over-nav` / `--over-pill` değişkenlerinden.
- **Apple Sağlık** (`59-saglik.js`): yalnız okur, yalnız gösterir. Okunan sayı `state`'e, yedeğe, iCloud'a, tanılama günlüğüne YAZILMAZ (Apple 5.1.3); kalori hedefini etkilemez. iOS okuma izninin reddedildiğini söylemez: "izin yok" yazma. **Arayüzde görünür kalmalı (v104):** Apple 1.1'i "HealthKit arayüzde açıkça belirtilmiyor" diye geri çevirdi (2.5.1); bu yüzden İlerleme → Genel'deki "Apple Sağlık" satırı kapalıyken de durur ("Aç") ve Profil listesinde adı geçer. Kaldırma.
- **Yazı tipi:** kart ve widget `scripts/ios/yazi_tipi.mjs`'in ürettiği iki TTF'yi kullanır (Latin + Türkçe harfler).
- **Değişen görsel (v98, yalnız web):** var olan bir `img/hareket/<no>.webp` yeniden çizilince numarasını `sw.js` `IMG_CHANGED` listesine yaz; yoksa web kullanıcısının önbelleğinde eskisi kalır. Liste her sürümde yalnız o sürümde değişenleri taşır.
