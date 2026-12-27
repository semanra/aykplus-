// ============================================================================
// v98 — KİLİT EKRANI VE ADA DÜĞMELERİ (yalnız iPhone uygulaması): antrenman boyunca açık kart; "Seti tamamla",
// "+15 sn", "Atla", geri al oku. Swift: AykLiveCore.swift (kayıt + kart), AykLiveIntents.swift (düğmeler).
// Düğmeye basılınca bu kod ÇALIŞMIYOR olabilir (telefon kilitli, uygulama kapalı). O yüzden:
//  • livePlan() antrenmanın KALAN bütün setlerini karta baştan verir; Swift sıradakine kendisi geçer.
//  • Swift her basışı sıra numarasıyla SAKLAR; liveTake() alır, liveApply() state'e işler, kayıt DİSKE YAZILINCA ack() ile
//    sildirir. Arada uygulama kapanırsa aynı istek yeniden gelir: set zaten o hâldeyse dokunulmaz, iki kez işlenmez.
//  • İşlenmemiş istek varken Swift yeni planı kabul etmez ({ pending: true }): eski bilgi yenisini ezmez.
// Set kimliği (v99): #kalıcı set kimliği~hareket; v98'in kartından gelen eski biçim (gün~hareket sırası~set sırası~set sayısı~hareket) de okunur. Tam tutmayan istek YANLIŞ sete yazılmaz, kullanıcıya söylenir.
// ============================================================================
const LIVE_MAX = 40;
let liveBusy = false, liveAgain = false, liveReady = false, liveHold = false, liveApplying = false;
let liveSig = "", liveUndo = "", liveErrAt = 0;

function livePlugin() { const p = isNative() ? capPlugin("AykLive") : null; return p && p.take && p.ack ? p : null; }
// İstekler alınmadan uygulamanın eski sayaç bilgisi bildirimi / kartı değiştirmesin
function liveWait() { return !!livePlugin() && (!liveReady || liveApplying); }
function liveHeld() { return liveHold || liveWait(); }

function liveSetId(day, e, s) { const ex = day.exercises[e]; return ex.sets[s].id ? "#" + ex.sets[s].id + "~" + exKey(ex.name) : [day.id, e, s, ex.sets.length, exKey(ex.name)].join("~"); }
function liveFind(id) {
  const k = /^#([a-z0-9]+)~([\s\S]*)$/i.exec(String(id || ""));
  if (k) {
    for (let d = 0; d < state.workoutDays.length; d++) for (let e = 0; e < state.workoutDays[d].exercises.length; e++) {
      const ex = state.workoutDays[d].exercises[e], s = ex.sets.findIndex(x => x.id === k[1]);
      if (s >= 0) return exKey(ex.name) === k[2] ? { d, e, s } : null;
    }
    return null;
  }
  const m = /^(.*?)~(\d+)~(\d+)~(\d+)~([\s\S]*)$/.exec(String(id || ""));
  if (!m) return null;
  const d = state.workoutDays.findIndex(x => String(x.id) === m[1]), e = +m[2], s = +m[3], ex = d >= 0 ? state.workoutDays[d].exercises[e] : null;
  return ex && exKey(ex.name) === m[5] && ex.sets.length === +m[4] && ex.sets[s] ? { d, e, s } : null;
}
// "102,5 kg × 12" · "12 tekrar" · "45 sn" · "10 dk" (kilo boşsa kutuda silik görünen geçen seferki)
function setValL(ex, i) {
  const s = ex.sets[i];
  if (ex.kind === "time") return t("{n} sn", { n: String(num(s.sec)) });
  if (ex.kind !== "weight") return t("{n} dk", { n: fmtNum(num(s.min)) });
  const kg = num(s.kg) || setKgFill(ex, i);
  // kilo hiç girilmemişse "0 kg" görünür ki eksik olduğu anlaşılsın; vücut ağırlığıyla yapılabilen harekette yalnız tekrar
  return kg > 0 || !canBodyweight(ex) ? `${fmtW(kg)} × ${setRepsFill(ex, i) || num(s.reps)}` : tn(num(s.reps), "{n} tekrar");
}
function liveSetCount(ex, i) {   // "2/4": ısınma ve çalışma setleri ayrı sayılır
  const w = ex.kind === "weight" && isWarmSet(ex.sets[i]);
  return setNo(ex, i) + "/" + ex.sets.filter(x => ex.kind !== "weight" || isWarmSet(x) === w).length;
}
function liveSetL(ex, i) {
  const c = liveSetCount(ex, i);
  return ex.kind === "cardio" ? t("Kardiyo") + (ex.sets.length > 1 ? " " + c : "") : isWarmSet(ex.sets[i]) ? t("Isınma {n}", { n: c }) : t("Set {n}", { n: c });
}
// Antrenman sürerken başka güne bakılsa da kart ve bildirim ✓'li günde kalır (yoksa öteki günün setine ✓ konurdu)
function workoutDay() {
  const busy = d => d.exercises.some(e => e.sets.some(s => s.done)), a = activeDay();
  return a && busy(a) ? a : state.workoutDays.find(busy) || a;
}
// Süren antrenman yoksa null. Unutulmuş antrenman (5 saatten eski) kart açmaz.
function livePlan() {
  if (!state || state.settings.onboarded === false) return null;
  const day = workoutDay(), since = num(state.workoutStartedAt, 0);
  if (!day || !day.exercises.length || !(state.gymActive || workoutInProgress()) || !since || Date.now() - since > MAX_WORKOUT_MIN * 60000) return null;
  woIds();   // v99: kimlik set sırasına bağlı değil (set silinip eklenince ✓ yanlış sete yazılıyordu)
  const d = clone(day), steps = [];
  let prev = null, prevName = "";
  while (steps.length < LIVE_MAX) {
    const p = nextSetPtr(d);
    if (!p) break;
    const ex = d.exercises[p.e], val = setValL(ex, p.s), fill = setKgFill(ex, p.s), fillR = setRepsFill(ex, p.s);
    if (prev) prev.nb = t("Sıradaki: {x}", { x: [prevName === ex.name ? "" : exNameL(ex.name), ex.kind === "cardio" ? "" : setNameL(ex, p.s), val].filter(Boolean).join(" · ") }).slice(0, 60);
    const st = { id: liveSetId(d, p.e, p.s), ex: exNameL(ex.name).slice(0, 60), set: liveSetL(ex, p.s), n: liveSetCount(ex, p.s), val: val.slice(0, 30), rest: 0, lb: "Dinlenme • " + ex.name, nt: "", nb: "" };
    st.nt = t("{ad} bitti!", { ad: timerLabelText(st.lb) }).slice(0, 80);
    if (fill > 0) ex.sets[p.s].kg = fill;
    if (fillR > 0) ex.sets[p.s].reps = fillR;
    ex.sets[p.s].done = true;
    st.rest = Math.max(0, restAfterSet(d, p.e, p.s));
    steps.push(st); prev = st; prevName = ex.name;
  }
  const total = day.exercises.reduce((a, e) => a + workSets(e).length, 0);
  return { since, steps, doneHead: t("Bütün setler tamam"), doneTitle: dayNameOnly(day.name).slice(0, 60), doneLine: tn(total, "{n} set · Bitirmek için dokun") };
}
function liveLabels() { return { complete: t("Seti tamamla"), plus: t("+15 sn"), skip: t("Atla"), skipLong: t("Dinlenmeyi atla"), undo: t("Geri al") }; }

// Kartı eşitler; aynı içerik yeniden gönderilmez
function liveCard(P, force) {
  const L = P && P.LIVE;
  if (!L || liveWait()) return;
  const run = timer.running && timer.endAt > Date.now(), on = ntSettingOn("restNotify"), plan = on ? livePlan() : null;
  if (!on || (!run && !plan)) {
    if (!force && !liveSig) return;
    liveSig = "";
    try { Promise.resolve(L.end()).then(livePending, () => {}); } catch (e) { /* yoksay */ }
    return;
  }
  const isRest = String(timer.label).startsWith("Dinlenme"), label = run ? timerLabelText(timer.label) : "";
  const o = {
    endsAt: run ? timer.endAt : 0, title: label, done: t("BİTTİ!"), next: run ? ntNextText() : "",
    head: !run ? "" : isRest ? t("Dinlenme") : label, restHead: t("Dinlenme"), lb: run ? timer.label : "",
    nt: run ? t("{ad} bitti!", { ad: label }) : "", nb: run ? ntNextText() || t("Sıradaki sete geç.") : "",
    labels: liveLabels(), undo: liveUndo, ...(plan || {})
  };
  const sig = JSON.stringify(o);
  if (!force && sig === liveSig) return;
  liveSig = sig;
  try {
    Promise.resolve(L.start(o)).then(livePending).catch(e => {
      if (/unsupported|disabled/i.test(String(e && (e.code || e.message)))) return;   // eski iOS / kullanıcı kapatmış: değişince yeniden denenir
      liveSig = "";
      diagLog("canli-sayac", e);
    });
  } catch (e) { /* yoksay */ }
}
// Bekleyen istek var: önce o alınır. Az önce hata olduysa hemen yinelenmez (sonraki çizimde / dönüşte denenir)
function livePending(r) {
  if (!r || !r.pending) return;
  liveSig = "";
  if (Date.now() - liveErrAt > 5000) liveTake();
}

// Kilit ekranından gelen istekler. true: en az biri işlendi.
async function liveTake() {
  const L = livePlugin(), w = watchPlugin();
  if ((!L && !w) || !window.aykBooted || storeReadOnly || state.settings.onboarded === false) { liveReady = true; return false; }
  if (liveBusy) { liveAgain = true; return false; }
  liveBusy = true;
  let any = false;
  try {
    do {
      liveAgain = false;
      const r = L ? await L.take() : null, evs = r && Array.isArray(r.events) ? r.events.filter(isObj) : [], ws = await watchPull();
      if (!evs.length && !ws.length) break;
      liveMerge(evs, ws);
      any = true;
      saveState();   // ekran çizilirken hata olduysa set yalnız bellekte kalmış olabilir: onaydan önce mutlaka yazılır
      if (!(await saveSettled())) throw new Error("kayıt yazılamadı");   // istek silinmez, sonra yeniden gelir
      if (evs.length) await L.ack({ upTo: Math.max(...evs.map(x => num(x.n))) });
      if (ws.length) { await w.ack({ list: watchAcks(ws) }); watchSoon(); }
    } while (liveAgain);
  } catch (e) { liveErrAt = Date.now(); diagLog("kilit-ekrani", e); }
  liveBusy = false; liveReady = true;
  if (any) nativeTimerSync(true);
  return any;
}
// v99: kartın ve saatin istekleri tek sırada, yapıldıkları ana göre işlenir (her birinin kendi içindeki sırası bozulmaz)
function liveMerge(evs, ws) {
  let i = 0, j = 0;
  while (i < evs.length || j < ws.length) {
    const a = i, b = j;
    while (i < evs.length && (j >= ws.length || num(evs[i].at) <= num(ws[j].at))) i++;
    if (i > a) { liveApply(evs.slice(a, i)); continue; }
    while (j < ws.length && (i >= evs.length || num(ws[j].at) < num(evs[i].at))) j++;
    watchApply(ws.slice(b, j));
  }
}
// liveSeen aynı kayıtta durur: silinemeyip yeniden gelen istek ikinci kez işlenmez (antrenman bitmiş veya set elle geri alınmış olabilir)
function liveApply(all) {
  const seen = new Set(state.liveSeen), key = ev => num(ev.n) + ":" + num(ev.at), evs = all.filter(ev => !seen.has(key(ev)));
  if (!evs.length) return;
  state.liveSeen = [...state.liveSeen, ...evs.map(key)].slice(-200);
  commitActiveInput();   // yazılmakta olan kilo önce kaydedilsin
  undoForget();
  liveApplying = true;
  let miss = 0, hit = false;
  try {
    evs.forEach(ev => {
      const kind = String(ev.k), at = num(ev.at) || Date.now();
      if (kind !== "done" && kind !== "undo") return;
      const p = liveFind(ev.id);
      const busy = i => state.workoutDays[i].exercises.some(x => x.sets.some(y => y.done));
      // set artık yoksa veya başka bir günün antrenmanı sürüyorsa dokunulmaz
      if (!p || (p.d !== state.activeWorkoutDayIdx && workoutInProgress() && !busy(p.d))) { miss++; return; }
      const s = state.workoutDays[p.d].exercises[p.e].sets[p.s];
      liveUndo = kind === "done" ? String(ev.id) : "";
      if (!!s.done === (kind === "done")) return;   // aynı istek ikinci kez geldi
      setDayIdx(p.d);
      state.gymActive = true; state.gymView = "today";
      if (!state.workoutStartedAt) state.workoutStartedAt = Math.min(at, Date.now());
      markSetDone(p.e, p.s, true, at);
      hit = true;
    });
    const last = evs[evs.length - 1], ends = num(last.ends);
    if (ends > Date.now()) timerAdopt(ends, String(last.lb || timer.label));
    else if (timer.running) stopTimer();
  } finally { liveApplying = false; }
  if (hit) renderAll(); else saveState();
  if (miss) toast(t("Kilit ekranından tamamladığın bir set bulunamadı. Setlerini kontrol et."), "error");
}

// Bekleyen istekler işlenene kadar bekler (en çok 1,5 sn)
async function liveIdle() {
  liveTake();
  for (let i = 0; i < 30 && liveBusy; i++) await new Promise(r => setTimeout(r, 50));
}
// Telefon kilitlenirken: yazılmakta olan kilo kaydedilir, bekleyen kart / bildirim değişikliği hemen gider.
// Dönüşte önce kilit ekranındaki istekler işlenir, sonra sayaç kaldığı yerden sürer.
function liveInit() {
  if (!isNative()) return;
  const L = livePlugin();
  try { if (L && L.addListener) L.addListener("live", () => liveTake()); } catch (e) { /* yoksay */ }
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") { commitActiveInput(); nativeTimerFlush(); widgetFlush(); liveHold = !!livePlugin(); return; }
    if (!liveHold) return;
    const go = () => { if (!liveHold) return; liveHold = false; if (timer.running) tickTimer(); };
    liveTake().then(go, go);
    setTimeout(go, 1500);   // güvenlik: yanıt gelmese de sayaç takılmaz
  });
}
