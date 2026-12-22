---
paths:
  - "src/app/05-*.js"
  - "src/app/09-*.js"
  - "src/app/10-*.js"
  - "src/app/21-*.js"
  - "src/app/3[0-9]-*.js"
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
