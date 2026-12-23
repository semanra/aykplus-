// ============================================================================
// v98 — ANA EKRAN WIDGET'I (yalnız iPhone uygulaması). Swift: AykWidgetPlugin.swift (yazar), AykSayac/AykHomeWidget.swift (çizer).
// Widget kayda ulaşmaz: burada HAZIRLANMIŞ birkaç yazı (kalan kalori, protein, sıradaki gün) telefondaki ortak alana yazılır.
// today = şu anki gün, fresh = gün dönünce görünecek boş gün (flip: günün döneceği an; uygulama açılmasa da widget kendisi geçer).
// Yazılar uygulamanın dilinde; sayılar "yenen"e göredir (Beslenme'deki Plan / Yenen seçiminden bağımsız).
// ============================================================================
let widgetSig = null, widgetT = 0;
function widgetPlugin() { const p = isNative() ? capPlugin("AykWidget") : null; return p && p.set ? p : null; }
// "1. GÜN: Üst Vücut A" → "Üst Vücut A" (kilit ekranı kartı), "ÜST VÜCUT A" (widget)
function dayNameOnly(name) { const s = String(name || ""), i = s.indexOf(":"); return ((i >= 0 && s.slice(i + 1).trim()) || s).trim(); }
function widgetDayName(name) {
  return dayNameOnly(name).slice(0, 40).toLocaleUpperCase(curLang() === "en" ? "en" : "tr");
}
function widgetFood(kcal, p, tg) {
  const left = Math.round(tg.calTarget) - Math.round(kcal), pl = Math.round(tg.proTarget) - Math.round(p), ratio = (a, b) => (b > 0 ? Math.max(0, Math.min(1, round2(a / b))) : 0);
  return {
    label: t(left < 0 ? "Aşım" : "Kalan"), over: left < 0, kcal: (left < 0 ? "+" : "") + fmtInt(Math.abs(left)), kcalBar: ratio(kcal, tg.calTarget),
    // hedef dolunca: ✓ ve yenen protein
    pro: pl > 0 ? t("{n} g kaldı", { n: fmtInt(pl) }) : fmtInt(p) + " g", proDone: pl <= 0 && tg.proTarget > 0, proBar: ratio(p, tg.proTarget)
  };
}
function widgetGym(done) {
  const n = nextDayIdx(), day = !workoutInProgress() && n != null ? state.workoutDays[n] : workoutDay();   // süren antrenmanın günü (başka güne bakılsa da)
  const kind = done ? "done" : state.dayType === "rest" ? "rest" : "next", c = day ? day.exercises.length : 0;
  return {
    kind, label: t(kind === "done" ? "Bugün tamam" : kind === "rest" ? "Dinlenme günü" : "Sıradaki"), next: kind === "next" ? "" : t("Sıradaki"),
    name: day ? widgetDayName(day.name) : "", sub: kind === "next" && c ? tn(c, "{n} hareket · ~{min} dk", { min: estimateMinutes(day) }) : ""
  };
}
function widgetData() {
  if (!state || state.settings.onboarded === false) return null;
  const tg = getTargets(), e = eatenTotals(), today = state.today || logicalToday();
  const flip = logicalNow(); flip.setDate(flip.getDate() + 1); flip.setHours(dayStartHour(), 0, 0, 0);
  const done = state.workoutLogs.slice(-5).some(l => l.ts && todayStr(new Date(l.ts)) === todayStr()) && !workoutInProgress();
  return {
    v: 1, day: today, flip: flip.getTime(), unit: "kcal", protein: t("Protein"),
    today: { food: widgetFood(e.cal, e.p, tg), gym: widgetGym(done) },
    fresh: { food: widgetFood(0, 0, tg), gym: widgetGym(false) }
  };
}
// renderAll'dan çağrılır; yalnız içerik değişince Swift'e gider
function widgetSoon() {
  if (!widgetPlugin()) return;
  clearTimeout(widgetT);
  widgetT = setTimeout(widgetSync, 700);
}
function widgetSync() {
  clearTimeout(widgetT); widgetT = 0;
  const p = widgetPlugin();
  if (!p || !window.aykBooted) return;
  const d = widgetData(), json = d ? JSON.stringify(d) : "";
  if (json === widgetSig) return;
  widgetSig = json;
  Promise.resolve(p.set({ json })).catch(e => { widgetSig = null; diagLog("widget", e); });
}
function widgetFlush() { if (widgetT) widgetSync(); }
