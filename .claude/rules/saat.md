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
- **"Geri al":** saatten veya kilit ekranından kaydı değiştiren istek işlenince `undoForget()` (eski kopya o seti silerdi); dinlenme / atlama isteği `undoKeep()` içinde, düğme durur. Kullanıcının görmediği düzenleme (kimlik verme) `undoKeep()` içinde yapılır, düğme kaybolmaz.
- **Set silen her yeni yol** `watchForget(silinen setler)` çağırır (geri alınca `watchForget(…, true)`); yoksa saat bitirince set geri gelir. Silme bilgisi TEK yerdedir ve silinen İŞARETİN kendisidir: `state.watch.no = [[set, işaret anı]]`. Yalnız o işaret geri gelmez; aynı setin başka işareti (yeniden yapıldı, başka hafta / başka antrenman, henüz görülmemiş) gelir ya da sorulur. Set kimlikleri her hafta aynıdır: set kimliğine veya "şu andan öncesi"ne bakan genel bir engel ekleme, başka antrenmanı sessizce yutar.
- **Cevapsız kart sorusu sessizce silinmez:** antrenman bitince kayda bağlanır (`watchClose` → `watchLate(…, true)`); yalnız aynı değer kayda girdiyse kalkar.
- **Yedekten dönünce** aynı antrenman hem programda (✓'leriyle) hem bekleyende olabilir: karttan "Ekle" programdakine katılır (`watchWaitDo`), ikinci kayıt açılmaz.
- **Karttan eklenen set / hareket bugünlüktür** (`tmp: 1`; `woTmpClean`, `swapSettle` içinden). Program kalıcı değişmez.
- **Birleşen antrenman:** iki cihazda ayrı başlayan aynı gün tek kimlikte birleşir (`watchJoin` → `same`); her istek girişte `watchRoot` ile asıl kimliğe çevrilir. Karttaki sorular da taşınır (`watchBoxMove`).
- **Geri alma işarete bağlıdır:** saat `d: 0` ile kaldırdığı işaretin anını (`ma`) yollar; `watchSaw` ondan sonra konan ✓'yi ve sorusunu korur. Aynı işaret (set + an) bir kayıttaysa `watchSaved`, programa konduysa `watchWaitDrop` bekleyenden düşürür. Sıra numarası (`n`) değil, `at` / `vt` hangisinin yeni olduğunu söyler.
- **Yeri bulunamayan set silinmez, tahminle yazılmaz:** `box` → "Saatten gelenler" kartı. Kaydedilmiş antrenman sessizce değişmez.
- **Kayıt okunamadan açılış (`storageBlind`, 00):** saat, telefon yeniden başlatılıp kilidi hiç açılmadan uygulamayı arka planda açabilir. Depo da ayna da okunamıyorsa oturum salt okunurdur (hiçbir yere yazmaz, set onaylamaz), ekrana gelince sayfa yeniden yüklenir.
- **Swift kaydına (`SaatDurum`, `SaatPlan` ve içindekiler) eklenen alan isteğe bağlı (`?`) olur;** zorunlu alan eski kaydı okunmaz yapar. Paket bölünürse `first` her parçada kuyruğun başıdır.
- **Kayıt değişince saatteki eski istekler:** `state`'i baştan değiştiren her yol (`state = next`) `watchNewEpoch()` çağırır.
- Saatten gelen her alan `watchItem` / `watchTxt` / `watchIdOk`'tan geçer; nabız ve enerji kayda, yedeğe, günlüğe girmez.
- Kullanıcı Antrenman'da yazarken veya hareket penceresi açıkken istekler bekler (`watchBusy`); başka sekmede yazıyorsa ekran, kutudan çıkınca çizilir.
- Test: `tests/test_v99_saat.py` sahte saatle konuşur (`window.__w`). Yeni kural = yeni senaryo. Akış değişince `npm run sim:saat` (`tests/sim/saat_rastgele.py`): benzersiz ağırlıklarla rastgele antrenman; kaybolan veya iki kez yazılan seti bulur. Hatalı denemeyi izlemek: `python tests/sim/saat_rastgele.py 1 <tohum> --iz`.
- Sıra veya dinlenme kuralı (`nextSetPtr`, `ssPick`, `restAfterSet`) değişince `python scripts/ios/saat_ornekleri.py`: Swift testi aynı örnekleri bekler.
