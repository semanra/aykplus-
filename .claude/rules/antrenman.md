---
paths:
  - "src/app/05-*.js"
  - "src/app/09-*.js"
  - "src/app/10-*.js"
  - "src/app/21-*.js"
  - "src/app/3[0-9]-*.js"
  - "src/app/5[1356]-*.js"
  - "src/app/45-*.js"
  - "tests/test_v10*.py"
  - "tests/test_v23*.py"
  - "tests/test_v7[2-8]*.py"
---
# Antrenman mimarisi

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- **Antrenman alt görünümleri:** `state.gymView` = `today | program | library | history`; `state.gymActive` = aktif antrenman modu. Antrenman arayüzü tamamen `renderGym()` tarafından `#gymRoot` içine çizilir (v10 bölümü).
- **Hareket modeli:** `ex.kind` = `weight | cardio | time`; `ex.sets[]`; isteğe bağlı `ex.muscle`, `ex.equip` (`plates | stack | dumbbell | bodyweight`), `ex.levels` (`{mode:"step",start,step,addon}` veya `{mode:"list",list,addon}`), `ex.inc`, `ex.rest`.
- **Geçmiş:** `state.exerciseHistory[exKey(ad)]` = oturum listesi; `state.workoutLogs`; `state.dailyLogs[YYYY-AA-GG]` (gece yarısı arşivi).
- **Set zorluğu ve dinlenme haftası (v23):** Ağırlık setinde isteğe bağlı `s.e` = 1 Kolay · 2 Orta · 3 Zor · 4 Tükeniş (`EFFORT_LABELS`, dosyanın başında; `normalizeExercise` geçersiz/tamamlanmamış sette siler). Seçim satırı yalnızca hareketin son tamamlanan setinin altında (`effortRowHtml`, `[data-effort-row]`, `setEffort`); önceki setlerde numaranın altında etiket. Kayıtta geçmiş setlerine `e` yazılır. `overloadSuggestion`: hedef tamam ama son set Tükeniş veya puanlananların çoğu Zor/Tükeniş → `type: "hold"` (aynı kiloda kal, `[data-hold]`); hepsi Kolay → artır. `deloadInfo`/`deloadHtml` (`[data-deload]`): son 21 günde ≥3 seans, en iyi tahmini 1RM öncekini geçmedi ve puanlanan setlerin ≥%70'i Zor/Tükeniş → yalnızca not ("Anladım" → `ex.deloadDismiss`).
- **Sayaç:** Tek sayaç alttaki `#restPill` (set tamamlanınca / `startTimer()`).
- **Sürükle-bırak:** Tek `pointerdown/move/up` mantığı hem öğün kartlarını (`.drag-handle[data-midx]`, `#mealsContainer`) hem Programım'daki hareketleri (`.drag-handle[data-exidx]`, `#progExList [data-ex-row]`) taşır.
- **Set girişi (v96, `46-set-girisi.js`):** satır `.sw-wrap[data-set-row="e-i"]` > `.sw-act` (Sil) + `.sw-row`; sütunlar `SET_COLS` = `--set-cols` (markup). `s.tp` = `w` ısınma · `f` tükeniş · `d` drop (yoksa normal). **Sayan her yeni kod `workSets(ex)` / `isWarmSet(s)` kullanır**, `ex.sets`'i doğrudan saymaz. Geçmiş: `histSet(s)`, ısınmalar `sess.warm = [{kg, reps}]`; `sess.sets` yalnız çalışma setleri. `carrySetKg` kiloyu aynı türdeki, aynı eski kilodaki yapılmamış sonraki setlere taşır.
- **Sayı kutusu (v96):** `data-ghost` = dokununca eski değer silik; canlı `oninput`'lu kutu boşta eski değere döner. `commitBeforeClick(e, btn)` düğmeden önce açık kutuyu kaydeder; kaydetme listeyi değiştirdiyse sıra numaralı düğmenin tıklaması durur.
- **Geri al (v96):** ekranda yalnız son "Geri al" durur. `offerUndo(msg)` bütün kaydı, `offerUndo(msg, fn)` yalnız o işi geri alır. ✓ ve antrenmanı bitirme eski `state` geri allarını kaldırır (`dropUndo`).
- **Geri al kendiliğinden kalkar (v96):** bütün kaydı geri alan düğme, üstüne başka bir değişiklik kaydedilince silinir (`undoArm` / `undoStale`, `saveState` başında); yoksa sonraki işi de geri alırdı. Sekme / görünüm değişmesi sayılmaz (`UNDO_VIEW_KEYS`; yeni bir "yalnız görünüm" alanı eklenirse oraya yaz).
- **Bugünlük değiştirme (v96, `33-kutuphane.js`):** antrenman sürerken (`gymActive` veya günde ✓'li set varken) `swapExercise` programdaki aslı `day.swaps = [{ id, at, org, add }]`'te saklar; ilgili satırlar `ex.sw = id` taşır, `ex.swR` = `org` (aslın yapılan setleri) / `old` (ara hareket), yoksa şu anki hareket. Eşleştirme hep kimlikle, asla adla (aynı hareket günde iki kez olabilir). Bitirirken `swapPending` kadar soru, sonra `swapSettle(day, kalacaklar)`: her değişiklik tek satıra iner, süperset bağı `ex.ssW`'den geri kurulur (süperseti elle değiştiren kod `ssW`'yi siler). Yeni hareket kaldırılınca asıl hemen yerine döner. Antrenman dışında değiştirmek doğrudan programı değiştirir. Günü kopyalayan kod önce kopyada `swapSettle(kopya, [])` çalıştırır.
- **0 kg (v96):** kayıt hep `kg: 0`; `canBodyweight(ex)` (ad kalıbı `BW_YES` / `BW_NO` veya ekipman vücut ağırlığı) ise kutuda ve özetlerde "Vücut" (`kgBox`, `kgTxt`). Değilse geçen seferki kilo silik görünür, ✓ onu yazar (`setKgFill`); elle yazılan 0 `s.z = 1` ile korunur, bitince silinir. Yeni bir 0 kg gösterimi `kgTxt` kullanır.
- **+ Isınma (v96):** `quickWarmup(exIdx)`; öneri `warmupSets` (bar) / `warmupLevels` (kademe), öneri yoksa tek boş ısınma seti. İlk çalışma seti yapılınca düğme kalkar.
- **İki poz (v96, `47-poz.js`):** `exPoseHtml(ad)`; yeni hareket görseli eklenince `python scripts/gorsel/poz.py` ile tabloyu yenile.
- **Programı gönder / ekle (v97, `53-program.js` kurallar, `55-program-ekrani.js` pencere `#programModal`):** dosyaya yalnız gün, hareket, set sayısı, hedef, dinlenme, kas ve süperset gider; kilo, not, kademe ve geçmiş ASLA. Gelen dosya `progRead` ile doğrulanır, günler sona eklenir, Geri al vardır. Pencere rengi `--d-tq` / `--d-on-tq` (aydınlıkta parlak turkuaz göz yoruyordu).
- **Yapılış adımları (v97, metin `51-hareket-rehberi.js`, ekran `56-hareket-bilgi.js`):** `exGuide(ad)` yalnız kütüphane adlarında dolu; özel ad ve kardiyoda bölüm çizilmez. Yeni hareket eklenince TR + EN adım yaz, `spor-egitmeni`'ne denetlet. Hareketler listesinde satıra dokunmak bilgi penceresini açar (`#exInfoModal`).
- **Kaydın günü (v98):** `day.lastAt` = günün son ✓'inin anı (kilit ekranından gelirse basıldığı an; asla ileri olmaz; yanlış ✓ kaldırılınca öncekine döner). `finishAndLogWorkout` kaydı `workoutEndTs(day)` anına yazar: başka takvim günüyse o güne; aynı günse şimdi, ama son ✓'in üstünden 20 dk + ✓'li kardiyo dakikası geçtiyse son ✓'in anı (v99: geç kaydedilen antrenmanın süresi şişmesin; süre kardiyodan kısa da olamaz). Geçmişe ekleme `pushByTs` ile (tarih sırası, sona eklenmediyse `markPartDirty`). Bitince `quickCloseWindows()` + `autoSelectNextDay()`: biten günü `activeDay()` ile arama, `state.workoutLogs`'tan bul.
- **Dinlenme (`restAfterSet`):** süperset turu bitmeden yok (sıra gruptan, `ssPick`); drop'a geçerken yok; ısınmada en çok 60 sn; antrenmanda yapılacak set kalmadıysa yok. Öndeki bir hareket yarım kaldıysa son hareketten sonra da BAŞLAR (v99, kullanıcı kararı); orada yalnız ısınma seti kaldıysa başlamaz.
- **Antrenman çekirdeği (v99, `61-antrenman-cekirdek.js`):** set tamamlama (`woSetDone`), kilo taşıma (`woCarry`), rekor (`woPr`), toplam (`woTotals`) ve kaydetme (`woFinish`) kuralları yalnız orada; gün parametredir, ekran / soru / sayaç yoktur. Ekrandaki ✓, kilit ekranı ve saat aynı işlevleri çağırır; kuralı başka yerde yeniden yazma.
- **Rekor tek kural (v99):** `prRefresh(ex)` (= `woPr` + yıldız); `s.pr`'yi başka yerde hesaplama. ✓, kilo / tekrar düzeltme, silme, geri alma, tür ve "Hareketi düzenle" sonrası çağrılır; satır sırasına göre sayar, "Antrenmanı düzelt" (`recalcLogSummary`) ile aynı.
- **Günü uygulama değiştiriyorsa `setDayIdx(i)` (v99, `50-kisayol.js`):** açık hareket menüsü, seçici, plaka aracı, düzenleme penceresi ve soru kapanır; hepsi ekrandaki günün sırasına bağlıdır. `state.activeWorkoutDayIdx`'e kendiliğinden yazan yeni kod bunu kullanır.
