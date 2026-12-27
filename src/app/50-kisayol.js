// ============================================================================
// v97 — SİMGE KISAYOLLARI (yalnız iPhone uygulaması): ana ekrandaki simgeye basılı tutunca
// "Antrenmanı başlat", "Besin ekle", "Su ekle". Swift karşılığı: ios/App/App/AykEntryPlugin.swift.
// Swift gelen isteği SAKLAR ve yalnız haber verir; JS take() ile bir kez alır (kapalıyken açılış ve arka plandan dönüş
// aynı yoldan geçer, aynı istek iki kez işlenmez). Kısayol adları uygulamanın dilindedir, kurulum bitmeden kısayol olmaz.
// v98: Siri / Kısayollar / Denetim Merkezi'nden eklenen su da buradan gelir (uygulama açılmadan eklenir, sonra işlenir);
// widget'a veya kilit ekranı kartına dokununca açılacak sekme de ("nutrition" / "gym").
// ============================================================================
const QUICK_WATER = 0.25;
let quickSig = "";
function quickPlugin() { return isNative() ? capPlugin("AykEntry") : null; }
function quickItems() {
  if (state.settings.onboarded === false) return [];
  return [
    { type: "workout", title: t("Antrenmanı başlat"), icon: "play.fill" },
    { type: "food", title: t("Besin ekle"), icon: "fork.knife" },
    { type: "water", title: t("Su ekle"), subtitle: "+250 ml", icon: "drop.fill" }
  ];
}
// renderAll'dan çağrılır; yalnız liste değişince (dil, kurulum) Swift'e gider
function quickSync() {
  if (progPending) progRetry();   // kurulum veya soru bitti: bekleyen program dosyası
  const p = quickPlugin();
  if (!p || !p.setItems) return;
  const items = quickItems(), sig = JSON.stringify(items);
  if (sig === quickSig) return;
  quickSig = sig;
  Promise.resolve(p.setItems({ items })).catch(() => { quickSig = ""; });
}
// Cevap bekleyen zorunlu soru ("Programda da kalsın mı?") açıkken ekran değişmez; kapatmak kullanıcı adına cevap vermek olurdu
function quickBlocked() { return !!uiDlg && uiDlg.dismissable === false; }
function quickCloseWindows() {
  const a = document.activeElement;
  if (a && a.blur && a !== document.body) a.blur();   // yazılmakta olan değer önce kaydedilsin
  closeAra();   // v100
  if (uiDlg) uiDialogDone(false);
  if (mobT) mobTimerClose();
  const own = { barcodeModal: closeBarcode, shareModal: closeShare, docModal: closeDocPage };
  document.querySelectorAll('[id$="Modal"].flex, #exSheet.flex').forEach(m => { if (own[m.id]) own[m.id](); else closeModal(m.id); });
  if (profileIsOpen()) closeProfile();
  if (obIsOpen() && obLate) closeOnboarding();   // v100
}
// v99: günü kullanıcı değil UYGULAMA değiştiriyor (kilit ekranı, widget, gece yarısı): açık menü, seçici, plaka aracı ve soru ekrandaki
// günün hareketine bağlıdır, açık kalsa "Hareketi kaldır" yeni günden silerdi. "Hareket ekle" kendi gününü bilir, açık kalır.
function setDayIdx(i) {
  if (i !== state.activeWorkoutDayIdx) quickCloseGym();
  state.activeWorkoutDayIdx = i;
}
function quickCloseGym() {
  if (state.activeTab !== "gym" || profileIsOpen()) return;   // Profil'de yazılan ölçü kaybolmasın
  if (uiDlg) uiDialogDone(false);
  ["exSheet", "pickerModal", "chartModal", "exerciseModal"].forEach(m => {
    if (m === "exerciseModal" && exModal.mode === "add") return;
    if (!$(m).classList.contains("hidden")) closeModal(m);
  });
}
function quickRun(type) {
  if (state.settings.onboarded === false) return;
  if (type !== "water" && quickBlocked()) return;
  commitActiveInput();   // v98: yazılmakta olan değer, ekran yeniden çizilmeden kaydedilsin
  if (checkNewDay()) { autoSelectNextDay(); renderAll(); autoSnapshot(); }   // gece yarısından sonra: dünün gününe yazılmasın
  if (type === "water") {
    const day = state.today;
    addWater(QUICK_WATER);
    offerUndo(t("250 ml su eklendi. Bugün {n} L", { n: fmtKg(state.waterLiters) }), () => { if (state.today === day) { addWater(-QUICK_WATER); toast(t("Geri alındı")); } });
    if (typeof nativeHaptic === "function") nativeHaptic("set");
  } else if (type === "nutrition") {   // v98: widget
    quickCloseWindows();
    switchTab("nutrition");
  } else if (type === "gym" || type === "finish") {
    quickGym(type === "finish");
  } else if (type === "food") {
    quickCloseWindows();
    switchTab("nutrition");
    foodUI.kind = "food";
    goAddFood(null, "day");   // öğün: sıradaki yenmemiş öğün (foodTargetIdx)
  } else if (type === "workout") {
    quickCloseWindows();
    switchTab("gym");
    const day = activeDay();
    if (workoutInProgress() || (day && day.exercises.length)) startWorkout();
    else setGymView("today");   // program boş: ekran ne yapılacağını kendisi söyler
  }
}
// v98: widget veya kilit ekranı kartına dokunuldu. Süren antrenmanda sıradaki set ekranın ortasına gelir (kilo değiştirmek için
// aramak gerekmesin). finish: kartta "Bütün setler tamam · Bitirmek için dokun" yazıyordu → kaydetme sorusu açılır.
function quickGym(finish) {
  const day = workoutDay(), on = !!day && (state.gymActive || workoutInProgress());
  if (state.activeTab !== "gym" || uiDlg || profileIsOpen()) { quickCloseWindows(); switchTab("gym"); }
  if (!on) return;
  const d = state.workoutDays.indexOf(day);
  if (!state.gymActive || state.gymView !== "today" || state.activeWorkoutDayIdx !== d) {
    setDayIdx(d); state.gymActive = true; state.gymView = "today";
    renderAll();
  }
  const p = nextSetPtr(day);
  if (p) requestAnimationFrame(() => { const el = setRowEl(p.e, p.s) || $("exCard_" + p.e); if (el) el.scrollIntoView({ behavior: "smooth", block: "center" }); });
  else if (finish && workoutInProgress()) finishAndLogWorkout();
}
// v98: uygulama kapalıyken eklenen sular. Her biri eklendiği GÜNE yazılır (dün eklenen dünün özetine; uygulamanın hiç
// açılmadığı güne yalnız sulu bir kayıt açılır, dayHasFood onu öğün ekranlarından ayırır). quickSeen aynı kayıtta
// durur: silme isteği ulaşmadan uygulama kapanırsa aynı su ikinci kez sayılmaz.
function quickWaterApply(list) {
  const today = [], seen = new Set(state.quickSeen);
  list.forEach(w => {
    const id = String(w.id || "").slice(0, 40), at = num(w.at);
    if (!id || seen.has(id) || !(at > 0)) return;
    seen.add(id); state.quickSeen.push(id);
    const day = remDayOf(at);
    if (day >= state.today) { today.push(id); return; }
    const log = state.dailyLogs[day] = isObj(state.dailyLogs[day]) ? state.dailyLogs[day] : {};
    log.water = round2(num(log.water) + QUICK_WATER);
    markPartDirty("dailyLogs");
  });
  state.quickSeen = state.quickSeen.slice(-200);
  if (today.length) {
    const day = state.today, L = round2(today.length * QUICK_WATER);
    addWater(L);
    offerUndo(t("{ml} ml su eklendi. Bugün {n} L", { ml: fmtInt(L * 1000), n: fmtKg(state.waterLiters) }), () => { if (state.today === day) { addWater(-L); toast(t("Geri alındı")); } });
  } else renderAll();
}
let quickBusy = false, quickAgain = false;
async function quickTake() {
  if (quickBusy) { quickAgain = true; return; }
  quickBusy = true;
  try { do { quickAgain = false; await quickTakeNow(); } while (quickAgain); } finally { quickBusy = false; }
}
async function quickTakeNow() {
  const p = quickPlugin();
  if (!p || !p.take || !window.aykBooted) return;
  let r = null;
  try { r = await p.take(); } catch (e) { return; }
  if (r && Array.isArray(r.water) && r.water.length && state.settings.onboarded !== false && !storeReadOnly) {
    const list = r.water.filter(isObj).slice(0, 200);
    commitActiveInput();
    if (checkNewDay()) { autoSelectNextDay(); autoSnapshot(); }   // dünün suyu dünün özetine yazılabilsin
    quickWaterApply(list);
    try { if (!(await saveSettled())) throw new Error("kayıt yazılamadı"); await p.ackWater({ ids: list.map(w => String(w.id || "")) }); } catch (e) { diagLog("su", e); }
  }
  if (r && (r.type === "gym" || r.type === "finish")) await liveIdle();   // önce kilit ekranında yapılan setler işlensin
  if (r && r.type) quickRun(String(r.type));
  if (r && r.program) progTake(r.program);   // dokunulan .aykprogram dosyası (55-program-ekrani.js)
}
// bootApp'in sonunda
function quickBoot() {
  const p = quickPlugin();
  if (!p) return;
  try { if (p.addListener) p.addListener("entry", quickTake); } catch (e) { /* yoksay */ }
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") quickTake(); });
  quickTake();
}
