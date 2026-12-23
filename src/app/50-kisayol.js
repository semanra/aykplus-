// ============================================================================
// v97 — SİMGE KISAYOLLARI (yalnız iPhone uygulaması): ana ekrandaki simgeye basılı tutunca
// "Antrenmanı başlat", "Besin ekle", "Su ekle". Swift karşılığı: ios/App/App/AykEntryPlugin.swift.
// Swift gelen isteği SAKLAR ve yalnız haber verir; JS take() ile bir kez alır (kapalıyken açılış ve arka plandan dönüş
// aynı yoldan geçer, aynı istek iki kez işlenmez). Kısayol adları uygulamanın dilindedir, kurulum bitmeden kısayol olmaz.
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
  if (uiDlg) uiDialogDone(false);
  if (mobT) mobTimerClose();
  const own = { barcodeModal: closeBarcode, shareModal: closeShare, docModal: closeDocPage };
  document.querySelectorAll('[id$="Modal"].flex, #exSheet.flex').forEach(m => { if (own[m.id]) own[m.id](); else closeModal(m.id); });
  if (profileIsOpen()) closeProfile();
}
function quickRun(type) {
  if (state.settings.onboarded === false) return;
  if (type !== "water" && quickBlocked()) return;
  if (checkNewDay()) { autoSelectNextDay(); renderAll(); autoSnapshot(); }   // gece yarısından sonra: dünün gününe yazılmasın
  if (type === "water") {
    const day = state.today;
    addWater(QUICK_WATER);
    offerUndo(t("250 ml su eklendi. Bugün {n} L", { n: fmtKg(state.waterLiters) }), () => { if (state.today === day) { addWater(-QUICK_WATER); toast(t("Geri alındı")); } });
    if (typeof nativeHaptic === "function") nativeHaptic("set");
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
async function quickTake() {
  const p = quickPlugin();
  if (!p || !p.take || !window.aykBooted) return;
  let r = null;
  try { r = await p.take(); } catch (e) { return; }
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
