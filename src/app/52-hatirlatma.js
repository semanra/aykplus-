// ============================================================================
// v97 — HATIRLATMALAR (yalnız iPhone uygulaması): antrenman günü, tartılma, takviye (sabah / gün içi / akşam), su.
// Hepsi kapalı başlar; ayar ekranı 54-hatirlatma-ekrani.js (Profil → Hatırlatmalar).
// Haftalık tekrar yerine tek tek bildirim kurulur; böylece o gün iş yapıldıysa bildirim gelmez ve yazısı güncel olur
// (sıradaki gün adı, alınmamış takviyeler, içilen su). iOS en çok 64 bekleyen bildirim tutar: burada en çok REM_MAX
// (dinlenme sayacı 7001 ayrı); su en çok REM_WATER_KEEP kadar yer alır ki uygulama günlerce açılmasa da ötekiler sürsün.
// Uygulama her açıldığında ve kayıt değiştiğinde plan yeniden hesaplanır, yalnız değişen bildirimler kurulur
// (yaz saati ve saat dilimi de böylece düzelir). Ayarın kaydı ve doğrulaması: normReminders (01-temel.js).
// ============================================================================
const REM_ID0 = 7100, REM_MAX = 56, REM_DAYS = 60, REM_WATER_KEEP = 20;
let remSent = null, remWait = 0, remQueue = Promise.resolve(), remPerm = "";   // remSent: kurulu bildirimlerin imzaları; remPerm: "granted" | "denied" | "prompt" | ""

// ---- Takviye hangi vakitte: listedeki zamanı (Sabah tok / Antrenman … / Yatmadan önce); kullanıcı ekranda değiştirebilir (add / skip) ----
function remSuppSlot(s) {
  if (s.time === "bed") return "pm";
  if (s.time === "pre" || s.time === "post") return "mid";
  if (s.time !== "custom") return "am";
  const l = normSearch(s.timeLabel || "");
  return /aksam|gece|uyku|yatma|evening|night|bed|sleep/.test(l) ? "pm" : /sabah|kahvalti|morning|breakfast/.test(l) ? "am" : "mid";
}
function remSuppIn(key, s) { const r = state.settings.reminders[key]; return r.add.includes(s.id) || (remSuppSlot(s) === key && !r.skip.includes(s.id)); }
function remSuppFree(id) { REM_SUPP_KEYS.forEach(k => { const r = state.settings.reminders[k]; r.add = r.add.filter(x => x !== id); r.skip = r.skip.filter(x => x !== id); }); }   // elle seçimi siler: takviye kendi vaktine döner
function remSupps(key) { return state.supplementList.filter(s => remSuppIn(key, s)); }
// Zamanı düzenlenen takviye yeni vaktine geçer; vakti değişmediyse elle seçim, hiç hatırlatılmayan ise kapalı kalır. fn: düzenlemeyi yapan iş
function remSuppRetime(s, fn) {
  const was = remSuppSlot(s), off = !REM_SUPP_KEYS.some(k => remSuppIn(k, s));
  fn();
  const now = remSuppSlot(s);
  if (now === was) return;
  remSuppFree(s.id);
  if (off) state.settings.reminders[now].skip.push(s.id);
}
function remCut(x, max) {   // uzun ad kelime ortasından kesilmez
  const s = String(x).trim();
  if (s.length <= max) return s;
  const c = s.slice(0, max - 1), k = c.lastIndexOf(" ");
  return (k > max / 2 ? c.slice(0, k) : c).replace(/[\s+,.(&·–-]+$/, "") + "…";
}
function remListText(names) {
  const n = names.map(x => { const s = String(x).trim(); return remCut(s.replace(EMOJI_LEAD, "").trim() || s, 32); });   // cümlede baştaki emoji yazılmaz (kayda dokunulmaz)
  if (n.length <= 1) return n[0] || "";
  if (n.length > 3) return n.slice(0, 3).join(", ") + " " + tn(n.length - 3, "ve {n} takviye daha");
  return t("{a} ve {b}", { a: n.slice(0, -1).join(", "), b: n[n.length - 1] });
}

// ---- Bugün yapılanlar. "Yeni gün" düğmesi tikleri ve suyu sıfırlar; o ana kadar yapılanlar günün özetindedir (suppIds, water) ----
function remArch() { const a = state.dailyLogs[logicalToday()]; return isObj(a) ? a : null; }
function remTaken() {
  const a = remArch(), ids = new Set(a && Array.isArray(a.suppIds) ? a.suppIds : []);
  if (state.today === logicalToday()) state.supplementList.forEach(s => { if (state.supplements && state.supplements[s.id]) ids.add(s.id); });
  return ids;
}
function remWaterToday() {
  const a = remArch(), w = state.today === logicalToday() ? num(state.waterLiters, 0) : 0;
  return !a ? w : a.split ? num(a.water, 0) + w : Math.max(num(a.water, 0), w);
}

// ---- Bildirim yazıları. Çeşitler güne göre döner (aynı gün hep aynı), suda ayrıca günün kaçıncı bildirimi olduğuna göre (n):
// aynı gün aynı cümle arka arkaya gelmez. now: bugüne ait mi (bugünün sayıları yazılabilir) ----
function remTexts(key, ts, now, n = 0) {
  const d = new Date(ts), v = Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY_MS) + n, pick = l => l[v % l.length];
  if (key === "workout") {
    const i = nextDayIdx(), day = state.workoutDays[i != null ? i : state.activeWorkoutDayIdx], full = String((day && day.exercises.length && day.name) || "").trim();
    const g = full.replace(/^(\d+\s*\.?\s*(gün|day)|(gün|day)\s*\d+)\s*[:–-]\s*/i, "") || full;   // "1. GÜN: Üst Vücut A" → "Üst Vücut A" (cümle doğal okunsun)
    if (!g) return [t("Bugün antrenman günü"), t("İlk seti yap, gerisi gelir.")];
    const o = { gun: remCut(g, 42) };
    return pick([
      [t("Bugün antrenman günü"), t("Sırada {gun} var. İlk seti yap, gerisi gelir.", o)],
      [t("Antrenman zamanı"), t("{gun} seni bekliyor. Geçen seferden bir tekrar fazlası bile ilerlemedir.", o)],
      [t("Bugün antrenman günü"), t("Sırada {gun} var. Güç, aksatmadığın günlerde birikir.", o)],
      [t("Antrenman zamanı"), t("Bugünkü program: {gun}. Isınmayla başla, ritmini yakala.", o)]
    ]);
  }
  if (key === "weigh") return [t("Tartılma zamanı"), pick([
    t("Kilonu kaydet. Tek güne değil, haftalık gidişe bak."),
    t("Bir dakikanı ayır, kilonu ekle. Düzenli kayıt emeğini görünür kılar."),
    t("Kilo günden güne oynar, bu normal. Kaydet, asıl gidişi grafikte gör.")
  ])];
  if (key === "water") {
    const w = now ? remWaterToday() : 0, o = { a: fmtKg(w), b: fmtNum(waterTargetL()) };
    return [t("Su zamanı"), pick(!now ? [
      t("Kısa bir mola ver, bir bardak su iç. Günlük hedefin {b} L.", o),
      t("Bir bardak su iç ve ekle. Bardak bardak hedefe varırsın."),
      t("Kalk, bir bardak su al. Kısa bir mola da olur."),
      t("Suyun yanında mı? Bir bardak iç ve ekle."),
      t("Şişeni doldurma zamanı. Günlük hedefin {b} L.", o)
    ] : w > 0 ? [
      t("Bugün {a} / {b} L oldu. Bir bardak daha, hedefe daha yakınsın.", o),
      t("{a} L içtin, hedefin {b} L. Bir bardak daha iç ve ekle.", o),
      t("Güzel gidiyorsun: {a} / {b} L. Bir bardakla devam et.", o)
    ] : [
      t("Bugün henüz su eklemedin. Bir bardakla başla, hedefin {b} L.", o),
      t("Günün ilk bardağı seni bekliyor. İç ve ekle, hedefin {b} L.", o),
      t("Su içtiysen eklemeyi unutma. İçmediysen şimdi tam zamanı.")
    ])];
  }
  const all = remSupps(key), took = now ? remTaken() : new Set(), left = all.filter(s => !took.has(s.id)), o = { liste: remListText((left.length ? left : all).map(s => s.name)) };
  const say = (title, l) => [title, pick(l).replace("….", "…")];
  if (key === "am") return say(t("Sabah takviyeleri"), [t("{liste}. Güne düzenli başla, alınca işaretle.", o), t("{liste}. Şimdi al ve işaretle, gün içinde aklında kalmasın.", o), t("{liste}. Bir dakikalık iş: al, işaretle, güne devam et.", o)]);
  if (key === "mid") return say(t("Gün içi takviyeleri"), [t("{liste}. Alınca işaretle, düzenin bozulmasın.", o), t("{liste}. Vakti geldi; alınca işaretlemen yeter.", o), t("{liste}. Al, işaretle, gününe devam et.", o)]);
  return say(t("Akşam takviyeleri"), [t("{liste}. Uyumadan önce unutma, alınca işaretle.", o), t("{liste}. Şimdi al ve işaretle, günü rahat kapat.", o), t("{liste}. Günün son küçük işi: al ve işaretle.", o)]);
}
function remDayOf(ts) { const d = new Date(ts), h = dayStartHour(); if (h && d.getHours() < h) d.setDate(d.getDate() - 1); return todayStr(d); }
// Bugünkü (mantıksal gün) iş yapıldı mı
function remDone(key) {
  // Antrenman başladığı güne sayılır (kayıttaki ts bitiştir): gece yarısını geçen antrenman yeni günün hatırlatmasını silmez
  const day = logicalToday(), has = list => (list || []).slice(-20).some(x => isObj(x) && x.ts && remDayOf(x.ts - num(x.durationMin, 0) * 60000) === day);
  if (key === "workout") return ((workoutInProgress() || state.gymActive) && remDayOf(num(state.workoutStartedAt, 0)) === day) || has(state.workoutLogs);   // günler önce unutulan işaret sayılmaz
  if (key === "weigh") return has(state.weightLogs);
  if (key === "water") return remWaterToday() >= waterTargetL();
  const a = remArch(), took = remTaken();
  return remSupps(key).every(x => took.has(x.id)) || (!!a && !Array.isArray(a.suppIds) && num(a.supps, 0) >= state.supplementList.length);   // eski özet: yalnız sayı var
}
// O günün saatleri: ["10:00", "13:00", …]
function remTimes(key) {
  const r = state.settings.reminders[key];
  if (key !== "water") return [r.at];
  const m = x => +x.slice(0, 2) * 60 + +x.slice(3), out = [];
  for (let x = m(r.from); x <= m(r.to); x += r.every * 60) out.push(String(Math.floor(x / 60)).padStart(2, "0") + ":" + String(x % 60).padStart(2, "0"));
  return out;
}
// Kurulacak bildirimler, zaman sırasıyla: [{ key, at, title, body }]
function remPlan(now = Date.now()) {
  if (state.settings.onboarded === false) return [];
  const base = new Date(now), today = logicalToday(), water = [], rest = [];
  REM_KEYS.forEach(key => {
    const r = state.settings.reminders[key];
    if (!r.on || (REM_SUPP_KEYS.includes(key) && !remSupps(key).length)) return;
    const done = remDone(key), times = remTimes(key), out = key === "water" ? water : rest;
    for (let i = 0; i <= REM_DAYS; i++) times.forEach((tm, n) => {
      const d = new Date(base.getFullYear(), base.getMonth(), base.getDate() + i, +tm.slice(0, 2), +tm.slice(3));
      if (!r.days.includes((d.getDay() + 6) % 7 + 1) || d.getTime() <= now + 5000) return;
      const isToday = remDayOf(d.getTime()) === today;
      if (!(done && isToday)) out.push({ key, at: d.getTime(), now: isToday, n });
    });
  });
  const byTime = (a, b) => a.at - b.at || REM_KEYS.indexOf(a.key) - REM_KEYS.indexOf(b.key);
  rest.sort(byTime); water.sort(byTime);
  const nw = Math.min(water.length, Math.max(REM_WATER_KEEP, REM_MAX - rest.length));
  return rest.slice(0, REM_MAX - nw).concat(water.slice(0, nw)).sort(byTime).map(x => { const [title, body] = remTexts(x.key, x.at, x.now, x.n); return { key: x.key, at: x.at, title, body }; });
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
  const plan = remPlan(), sig = plan.map(x => x.at + "|" + x.title + "|" + x.body), old = remSent;
  if (old && old.length === sig.length && old.every((x, i) => x === sig[i])) return;
  try {
    if (plan.length && (await remReadPerm()) !== "granted") return;   // izin gelince (remAskPerm / geri dönüş) yeniden denenir
    if (plan.length && plan[0].at <= Date.now() + 1000) { remSyncSoon(); return; }   // telefon arada uyuduysa: saati geçmiş bildirim hemen gelirdi
    // Önce yenisi kurulur (aynı kimlik eskisinin yerine geçer), sonra fazlası silinir: arada kapanırsa hatırlatmasız kalınmaz
    // foreground: uygulama açıkken de görünsün (capacitor.config.json'daki boş presentationOptions dinlenme sayacı içindir)
    const pct = x => x.replace(/%/g, "\uFF05");   // iOS bildirim yazısında % biçim işareti sayılıp silinir ("%100 Whey")
    const put = plan.map((x, i) => ({ id: REM_ID0 + i, title: pct(x.title), body: pct(x.body), foreground: true, schedule: { at: new Date(x.at), allowWhileIdle: true }, sound: "default", threadIdentifier: "ayk-" + x.key, extra: { rem: x.key } }))
      .filter((x, i) => !old || old[i] !== sig[i]);
    remSent = null;
    if (put.length) await LN.schedule({ notifications: put });
    const drop = Array.from({ length: Math.max(0, (old ? old.length : REM_MAX) - plan.length) }, (x, i) => ({ id: REM_ID0 + plan.length + i }));
    if (drop.length) await LN.cancel({ notifications: drop });   // eklenti boş listeyi reddeder
    remSent = sig;
  } catch (e) { remSent = null; diagLog("hatirlatma", e); }
}
async function remReadPerm() {
  const P = ntPlugins();
  if (!P || !P.LN) return remPerm = "";
  const was = remPerm;
  try { const p = await P.LN.checkPermissions(); remPerm = p && (p.display === "granted" || p.display === "denied") ? p.display : "prompt"; } catch (e) { diagLog("bildirim-izin", e); }
  if (was && was !== "granted" && remPerm === "granted") remSent = null;   // izin geri geldi: iOS eskileri silmiş olabilir, hepsi yeniden kurulur
  return remPerm;
}
// Yalnız kullanıcı hatırlatma açarken: iOS penceresi en çok bir kez çıkar
async function remAskPerm() {
  const P = ntPlugins();
  if (!P || !P.LN) return "";
  if ((await remReadPerm()) === "prompt") {
    try { const p = await P.LN.requestPermissions(); remPerm = p && p.display === "granted" ? "granted" : "denied"; } catch (e) { diagLog("bildirim-izin", e); }
  }
  remSent = null; remSync();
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
  const el = key === "water" ? $("waterCard") : REM_SUPP_KEYS.includes(key) ? $("suppCard") : null;
  if (el) requestAnimationFrame(() => { el.scrollIntoView({ block: "center" }); if (typeof animFlash === "function") animFlash(el); });   /* v97 ANİM: vurgu */
}
// bootApp'in sonunda
function remBoot() {
  const P = ntPlugins();
  if (!P || !P.LN) return;
  try { if (P.LN.addListener) P.LN.addListener("localNotificationActionPerformed", e => { const x = e && e.notification && e.notification.extra; if (x && x.rem) remOpen(String(x.rem)); }); } catch (e) { /* yoksay */ }
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") { remReadPerm().then(remSyncSoon); remScreenBack(); }   // iPhone Ayarlar'dan dönüldüyse izin yeniden okunur
    else { clearTimeout(remWait); remSync(); }   // işi yapıp hemen kilitleyince 700 ms beklenmez
  });
  remSyncSoon();
}
