// ============================================================================
// v97 — HATIRLATMALAR (yalnız iPhone uygulaması): antrenman günü, tartılma, takviye. Hepsi kapalı başlar.
// Haftalık tekrar yerine tek tek bildirim kurulur; böylece o gün iş yapıldıysa bildirim gelmez. iOS en çok 64 bekleyen
// bildirim tutar: burada en çok REM_MAX (dinlenme sayacı 7001 ayrı). Uygulama her açıldığında ve kayıt değiştiğinde
// plan yeniden hesaplanır, yalnız değiştiyse kurulur (yaz saati ve saat dilimi de böylece düzelir).
// Ayarın kaydı ve doğrulaması: normReminders (01-temel.js), settings.reminders = { workout|weigh|supp: { on, days (1 = Pzt … 7), at "SS:DD" } }
// ============================================================================
const REM_ID0 = 7100, REM_MAX = 56, REM_DAYS = 60;
let remSig = null, remWait = 0, remQueue = Promise.resolve(), remPerm = "";   // remPerm: "granted" | "denied" | "prompt" | ""

function remTexts(key) {
  return key === "workout" ? [t("Bugün antrenman günü"), t("Hazır olduğunda başlayabilirsin.")]
    : key === "weigh" ? [t("Tartılma zamanı"), t("Kilonu İlerleme'den ekleyebilirsin.")]
    : [t("Takviye zamanı"), t("Bugünkü takviyelerini işaretleyebilirsin.")];
}
function remDayOf(ts) { const d = new Date(ts), h = dayStartHour(); if (h && d.getHours() < h) d.setDate(d.getDate() - 1); return todayStr(d); }
// Bugünkü (mantıksal gün) iş yapıldı mı
function remDone(key) {
  // Antrenman başladığı güne sayılır (kayıttaki ts bitiştir): gece yarısını geçen antrenman yeni günün hatırlatmasını silmez
  const day = logicalToday(), has = list => (list || []).slice(-20).some(x => isObj(x) && x.ts && remDayOf(x.ts - num(x.durationMin, 0) * 60000) === day);
  if (key === "workout") return (workoutInProgress() && remDayOf(num(state.workoutStartedAt, 0)) === day) || has(state.workoutLogs);   // günler önce unutulan işaret sayılmaz
  if (key === "weigh") return has(state.weightLogs);
  const arch = state.dailyLogs[day];   // bugün "Yeni gün" düğmesiyle arşivlendiyse tikler sıfırlanmıştır, sayı özette durur
  return (state.today === day && state.supplementList.every(x => state.supplements && state.supplements[x.id])) || (isObj(arch) && num(arch.supps, 0) >= state.supplementList.length);
}
// Kurulacak bildirimler, zaman sırasıyla: [{ key, at }]
function remPlan(now = Date.now()) {
  if (state.settings.onboarded === false) return [];
  const out = [], base = new Date(now), today = logicalToday();
  REM_KEYS.forEach(key => {
    const r = state.settings.reminders[key];
    if (!r.on || (key === "supp" && !state.supplementList.length)) return;
    const [hh, mm] = r.at.split(":").map(Number), done = remDone(key);
    for (let i = 0; i <= REM_DAYS; i++) {
      const d = new Date(base.getFullYear(), base.getMonth(), base.getDate() + i, hh, mm);
      if (!r.days.includes((d.getDay() + 6) % 7 + 1) || d.getTime() <= now + 5000) continue;
      if (done && remDayOf(d.getTime()) === today) continue;
      out.push({ key, at: d.getTime() });
    }
  });
  return out.sort((a, b) => a.at - b.at || REM_KEYS.indexOf(a.key) - REM_KEYS.indexOf(b.key)).slice(0, REM_MAX);
}
function remSyncSoon() {   // renderAll'dan; art arda değişiklikler tek kuruluma iner
  if (!isNative() || !window.aykBooted) return;
  clearTimeout(remWait);
  remWait = setTimeout(() => { remSync(); }, 700);
}
function remSync() { remQueue = remQueue.then(remSyncNow, remSyncNow); return remQueue; }
async function remSyncNow() {
  const P = ntPlugins(), LN = P && P.LN;
  if (!LN) return;
  const plan = remPlan(), sig = curLang() + "|" + plan.map(x => x.key[0] + x.at).join(",");
  if (sig === remSig) return;
  try {
    if (plan.length && (await remReadPerm()) !== "granted") return;   // izin gelince (remAskPerm / geri dönüş) yeniden denenir
    // Önce yenisi kurulur (aynı kimlik eskisinin yerine geçer), sonra fazlası silinir: arada kapanırsa hatırlatmasız kalınmaz
    if (plan.length) await LN.schedule({ notifications: plan.map((x, i) => {
      const [title, body] = remTexts(x.key);
      return { id: REM_ID0 + i, title, body, schedule: { at: new Date(x.at), allowWhileIdle: true }, sound: "default", extra: { rem: x.key } };
    }) });
    const rest = Array.from({ length: REM_MAX - plan.length }, (x, i) => ({ id: REM_ID0 + plan.length + i }));
    if (rest.length) await LN.cancel({ notifications: rest });   // eklenti boş listeyi reddeder
    remSig = sig;
  } catch (e) { remSig = null; diagLog("hatirlatma", e); }
}
async function remReadPerm() {
  const P = ntPlugins();
  if (!P || !P.LN) return remPerm = "";
  try { const p = await P.LN.checkPermissions(); remPerm = p && (p.display === "granted" || p.display === "denied") ? p.display : "prompt"; } catch (e) { diagLog("bildirim-izin", e); }
  return remPerm;
}
// Yalnız kullanıcı hatırlatma açarken: iOS penceresi en çok bir kez çıkar
async function remAskPerm() {
  const P = ntPlugins();
  if (!P || !P.LN) return "";
  if ((await remReadPerm()) === "prompt") {
    try { const p = await P.LN.requestPermissions(); remPerm = p && p.display === "granted" ? "granted" : "denied"; } catch (e) { diagLog("bildirim-izin", e); }
  }
  remSig = null; remSync();
  return remPerm;
}
// Bildirime dokununca ilgili ekran
function remOpen(key) {
  if (!REM_KEYS.includes(key) || state.settings.onboarded === false || quickBlocked()) return;
  if (checkNewDay()) { autoSelectNextDay(); renderAll(); autoSnapshot(); }
  quickCloseWindows();
  if (key === "workout") { state.gymView = "today"; switchTab("gym"); }
  else if (key === "weigh") { state.progressView = "kilo"; switchTab("progress"); }
  else { state.nutriView = "today"; switchTab("nutrition"); }
  window.scrollTo(0, 0);
}
// bootApp'in sonunda
function remBoot() {
  const P = ntPlugins();
  if (!P || !P.LN) return;
  try { if (P.LN.addListener) P.LN.addListener("localNotificationActionPerformed", e => { const x = e && e.notification && e.notification.extra; if (x && x.rem) remOpen(String(x.rem)); }); } catch (e) { /* yoksay */ }
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") remSyncSoon();
    else { clearTimeout(remWait); remSync(); }   // işi yapıp hemen kilitleyince 700 ms beklenmez
  });
  remSyncSoon();
}
