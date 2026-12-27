---
paths:
  - "src/app/6[12]-*.js"
  - "tests/test_v99_saat.py"
  - "tests/test_v99_cekirdek.py"
  - "ios/App/AykSaat*/**"
---
# Apple Watch (v99, App Store 1.2)

Tasarım ve bütün kararlar: `docs/PLAN-watch.md`. Burada yalnız kod yazarken bozulmaması gerekenler var.

- **Asıl kayıt telefondadır.** Saat haber verir, telefon işler (`62-saat.js`). Saat uygulaması yoksa (`AykWatch` eklentisi / `status().installed`) hiçbir şey yapmaz, kayda alan açmaz.
- **Sıra:** `watchPull` (al) → `watchApply` → `saveSettled()` → `ack`. Kayıt diske yazılmadan onay verme. İşlem bir kez işlenir: `state.watch.seen` (saat başına son `n`). Eksik `n` beklenir; `first` ilerideyse aradakiler işlenmiş sayılır, ama kutuda duran eski işlem yine işlenir (`watchPull` en ileri `first`'ü bütün pakete yazar).
- **Antrenman kimliği `sid`:** açık (`open`), biten (`done`), bekleyen (`wait`). Bir `sid` en çok bir kayıt üretir (`logId = "w" + sid`). Telefonda bitirme de `woFinish({ o: watchOpenFor(day) })` ile aynı yoldan geçer; bitirmeyi atlayan yeni bir yol yazma.
- **Set kimliği kalıcıdır** (`s.id`, `ex.id`; `woIds()` verir). Seti kopyalayan kod `id`, `at`, `vt` alanlarını silmeli. `s.at` = işaretin anı, `s.vt` = değerin anı; kullanıcı değeri değiştiren her yeni yol `s.vt = Date.now()` yazar, kendiliğinden taşınan kilo YAZMAZ.
- **"Geri al":** saatten veya kilit ekranından kaydı değiştiren istek işlenince `undoForget()` (eski kopya o seti silerdi); dinlenme / atlama isteği `undoKeep()` içinde, düğme durur. Kullanıcının görmediği düzenleme (kimlik verme, Sağlık ayarı) `undoKeep()` içinde yapılır, düğme kaybolmaz.
- **Set silen her yeni yol** `watchForget(silinen setler)` çağırır (geri alınca `watchForget(…, true)`); yoksa saat bitirince set geri gelir. Silme bilgisi TEK yerdedir ve silinen İŞARETİN kendisidir: `state.watch.no = [[set, işaret anı]]`. Yalnız o işaret geri gelmez; aynı setin başka işareti (yeniden yapıldı, başka hafta / başka antrenman, henüz görülmemiş) gelir ya da sorulur. Set kimlikleri her hafta aynıdır: set kimliğine veya "şu andan öncesi"ne bakan genel bir engel ekleme, başka antrenmanı sessizce yutar.
- **Cevapsız kart sorusu sessizce silinmez:** antrenman bitince kayda bağlanır (`watchClose` → `watchLate(…, true)`); yalnız aynı değer kayda girdiyse kalkar.
- **Yedekten dönünce** aynı antrenman hem programda (✓'leriyle) hem bekleyende olabilir: karttan "Ekle" programdakine katılır (`watchWaitDo`), ikinci kayıt açılmaz.
- **Karttan eklenen set / hareket bugünlüktür** (`tmp: 1`; `woTmpClean`, `swapSettle` içinden). Program kalıcı değişmez.
- **Birleşen antrenman:** iki cihazda ayrı başlayan aynı gün tek kimlikte birleşir (`watchJoin` → `same`); her istek girişte `watchRoot` ile asıl kimliğe çevrilir. Karttaki sorular da taşınır (`watchBoxMove`).
- **Geri alma işarete bağlıdır:** saat `d: 0` ile kaldırdığı işaretin anını (`ma`) yollar; `watchSaw` ondan sonra konan ✓'yi ve sorusunu korur. Aynı işaret (set + an) bir kayıttaysa `watchSaved`, programa konduysa `watchWaitDrop` bekleyenden düşürür. Sıra numarası (`n`) değil, `at` / `vt` hangisinin yeni olduğunu söyler.
- **Yeri bulunamayan set silinmez, tahminle yazılmaz:** `box` → "Saatten gelenler" kartı. Kaydedilmiş antrenman sessizce değişmez.
- **Boş plan yalnız sıfırlamada gider** (`watchWipe`). Kurulumu bitmemiş yeni telefon saate plan göndermez: saatte süren antrenman silinmesin.
- **Kayıt okunamadan açılış (`storageBlind`, 00):** saat, telefon yeniden başlatılıp kilidi hiç açılmadan uygulamayı arka planda açabilir. Depo da ayna da okunamıyorsa oturum salt okunurdur (hiçbir yere yazmaz, set onaylamaz), ekrana gelince sayfa yeniden yüklenir.
- **Swift kaydına (`SaatDurum`, `SaatPlan` ve içindekiler) eklenen alan isteğe bağlı (`?`) olur;** zorunlu alan eski kaydı okunmaz yapar. Paket bölünürse `first` her parçada kuyruğun başıdır.
- **Kayıt değişince saatteki eski istekler:** `state`'i baştan değiştiren her yol (`state = next`) `watchNewEpoch()` çağırır.
- Saatten gelen her alan `watchItem` / `watchTxt` / `watchIdOk`'tan geçer; nabız ve enerji kayda, yedeğe, günlüğe girmez.
- Kullanıcı Antrenman'da yazarken veya hareket penceresi açıkken istekler bekler (`watchBusy`); başka sekmede yazıyorsa ekran, kutudan çıkınca çizilir.
- Test: `tests/test_v99_saat.py` sahte saatle konuşur (`window.__w`). Yeni kural = yeni senaryo. Akış değişince `npm run sim:saat` (`tests/sim/saat_rastgele.py`): benzersiz ağırlıklarla rastgele antrenman; kaybolan veya iki kez yazılan seti bulur. Hatalı denemeyi izlemek: `python tests/sim/saat_rastgele.py 1 <tohum> --iz`.
- Sıra veya dinlenme kuralı (`nextSetPtr`, `ssPick`, `restAfterSet`) değişince `python scripts/ios/saat_ornekleri.py`: Swift testi aynı örnekleri bekler.

## Esneme (v100, App Store 1.3)

- **Telefon tarafı:** plan `mob` (ilk satır öneri, `id` boş) ve `mh` (hafta) taşır; not ve bölge gitmez. Biten hareket `mob` işlemiyle gelir, `watchMob` günlüğe Türkçe adıyla ve hareketin yapıldığı güne yazar. Aynı ad günde bir kez yazılır.
- **Fabrika ayarı:** `state.watch.rst` anından önce yapılmış esneme yeni kayda yazılmaz. Yalnız `ep` karşılaştırması koyma: yedekten dönünce o hareketler yazılmalıdır. Boş plan saatte süren seansı kapatır.
- **Saat tarafı:** kural `SaatEsneme` durum makinesinde (hazırlık, çalış, geçiş, tekrar). Seans kendi kopyasıyla sürer, yeni plan onu değiştirmez. Antrenmanla aynı anda açılmaz.
- **`SaatUzatma`** bilek aşağıdayken saymayı ayakta tutar (physical-therapy, en çok 1 saat). Yalnız süre sayılırken açıktır; son titreşim çalsın diye 2 sn geç kapanır.
- **Unutulan seans (30 dk):** önce süresi dolan hareket yazılır, sonra seans özetsiz kapanır.

## Saat uygulaması (`ios/App/AykSaat/`)

- **Katmanlar:** kural `AykSaatCekirdek`'te (Codemagic'te `swift test`), ekranla kural arası `SaatModel`, ekranlar `SaatEkran*.swift`, ortak parçalar ve ölçüler `SaatStil.swift`. Ekran dosyasına kural yazma: sayı biçimi, adım, rekor, süre tahmini `SaatYazi` / `SaatCekirdek`'tedir ve testi vardır.
- **Sıra (`SaatModel.yap`):** disk → ekran → titreşim → gönderme. Diske yazılamayan işlem ekranda da yapılmış görünmez. Disk okunamıyorsa (`hazir` false) hiçbir şey yazılmaz, gönderilmez.
- **Animasyon kaydı bekletmez:** Tamamla'da set o anda kaydolur; yalnız eski set karesi (`gecis`) 0,4 sn daha görünür.
- **Hangi ekran açık:** yalnız `Ekranlar` (`AykSaatApp.swift`) karar verir. NavigationStack yok; sağ üst köşe sistem saatinindir, başlık `Kalip` ile çizilir.
- **Ölçü:** sabit sayı yazma, `@Environment(\.olcu)` kullan (40 / 45 / 49 mm arası orantılanır). Dokunma alanı 40 mm'de de 44 pt. Kısık ekranda (`isLuminanceReduced`) dolgu ve animasyon yok, saniye yazılmaz.
- **Yerleşim tuzakları (derleme 8'de görüldü):** başlık `Olcu.saatY`'ye, yani sistem saatinin ortasına oturur (güvenli alandan hesaplanır; 40, 41, 46 ve 49 mm'de ölçüldü). `BuyukYazi` `fixedSize` olmadan yer darken yarı boya iner. `VStack` içinde `Spacer` ile yan yana duran `ViewThatFits`'e `.layoutPriority(1)` ver, yoksa boşluklar yeri paylaşır ve sığan seçenek elenir. Uzun metinde değer (kilo × tekrar) hiç kesilmez, ad kısalır.
- **Metin:** `m("Türkçe", "English")`; dil planla telefondan gelir. Büyük harf `m.buyuk()` ile (tr "İ").
- **Zaman hep `Double` / `Int64`:** eski saatlerde `Int` 32 bittir. `ios_proje.py` saat dosyalarında milisaniyeyi `Int`'e çevirmeyi, `!`, `try!`, `as!`, `fatalError`'ı yakalar.
- **Apple Sağlık (`SaatSaglik.swift`):** Sağlık'a yalnız saat yazar. Setler oturuma bağlı değildir. Oturumu tek yerden `SaatModel.saglikEsitle()` açar ve kapatır; 20 dk işlem yoksa son setin saatinde kapanır, sonraki işlem yenisini açar. Başka uygulama keserse (`SaatOturum.kesildi`) o antrenmanda yeniden açılmaz; arka planda da açılmaz. Çalışma seti yoksa ya da bir dakikadan kısaysa yazılmaz. Nabız yalnız `@Published nabiz`'dedir: çekirdeğe, diske, telefona, günlüğe konmaz.
- **Ayarın sahibi telefondur** (`state.watch.hw` → plan `hw`; yok = henüz sorulmadı). Saatteki cevap `health` işlemiyle gider, o işlem kuyruktayken saatinki geçerlidir. `perm: 0` = saatte izin kapalı, yalnız saatin haberiyle değişir (plana `hp: 0` olarak gider, saat farklıysa söyler).
- **Dinlenme bitince kim haber verir:** saat yalnız haber verebilecekse (Sağlık oturumu ya da bildirim izni var) işleme `vb: 1` koyar; telefon o zaman susar (`timer.watch`), yoksa kendi bildirimini kurar. Telefonda başlayan dinlenmeyi saat `buzz` ile üstlenir. Verilen söz `SaatOturum.soz`'dadır; saat tutamayacaksa `haberEsitle` `buzz d: 0` yollar. Telefonda dinlenmenin bitişini değiştiren her yeni yol `timer.watch = false` yapar. Saat kendisi titreşince yedek bildirimini iptal eder. `UIBackgroundModes: audio` yalnız titreşim içindir (Apple belgesi istiyor).
- **Saat km ve eğimi bilmez:** kardiyo setini kayda yazan her yol `watchCardio(it)` kullanır.
- **Kadran kısayolu (`ios/App/AykSaatKadran/`, ayrı hedef):** bilgiyi yalnız `SaatModel.kadranYaz` App Group'a yazar (`KadranBilgi`: gün adı, hareket, dk, dil); set, plan ve kuyruk oraya konmaz. Yalnız değişince yeniden çizdirir (günlük hak sınırlı). `KadranGorunum` ve `KadranBilgi` görüntü örneği için `AykSaat`'te de derlenir. Tek renk kadran için vurgulu parçalar `widgetAccentable`. Köşe yazısı (`widgetLabel`) yalnız gerçek kadranda görünür.
- **Yapılmış seti düzeltmeye açan her düğme** `.tekrar` (en çok o yanlış olur), sıradaki seti açan `.kilo` seçer. Dinlenirken sırayı veya kiloyu değiştiren iş `dinlenmeHaberi()` çağırır (bildirimin yazısı eskimesin).
- **Çift dokunma** (`handGestureShortcut`) yalnız "Tamamla"dadır; başka düğmeye eklenmez, üstü örtülüyken kapalıdır.
- **Yeni dosya** `project.pbxproj`'da `AykSaat` hedefine eklenir; `python scripts/kontrol/ios_proje.py` eksikse söyler.
- **Yeni ekran veya durum** `SaatOrnek.swift`'e ve `scripts/ios/saat_goruntu.sh` listesine eklenir: Codemagic `ios-derleme-kontrol` hepsinin görüntüsünü 40 ve 49 mm'de iki dilde, en dolu olanları 41 ve 46 mm'de çeker (`saat-ekranlari.zip`). Betik, uygulamanın yazdığı `tmp/ornek-hazir` dosyasını bekler.
