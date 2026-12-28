// ---------------------------------------------------------------------------
// BİLDİRİM (TOAST)
// ---------------------------------------------------------------------------
function toast(msg, type = "ok", action = null) {
  const wrap = $("toastWrap");
  const el = document.createElement("div");
  // v33: bildirim metinleri kaynakta emojisiz; renkler tema değişkenleriyle (Beslenme'de .n-toast)
  const nm = !trainCtx() && nutriCtx();
  const color = type === "error" ? "bg-[var(--t-danger-bg)] border-[var(--t-danger)] text-[var(--t-danger-text)]"
    : type === "pr" ? "bg-[var(--t-warn-bg)] border-[var(--t-warn-icon)] text-[var(--t-warn-hi)]"
    : nm ? "n-toast" : "bg-[var(--t-surface)] border-[var(--t-panel-line)] text-[var(--t-text)]";
  el.className = "toast max-w-sm w-full text-center text-sm font-semibold border px-4 py-2.5 shadow-2xl rounded-2xl " + color;
  el.dataset.kind = type;
  el.textContent = msg;
  if (action) {
    el.textContent = "";
    el.classList.remove("text-center");
    el.classList.add("flex", "items-center", "justify-between", "gap-3", "text-left");
    el.style.pointerEvents = "auto";
    const sp = document.createElement("span");
    sp.textContent = msg;
    let body = sp;
    if (action.note) {   // v96: kesilmeyen ikinci satır
      body = document.createElement("div");
      body.className = "min-w-0";
      const nt = document.createElement("div");
      nt.className = "toast-note text-[12px] font-medium mt-0.5";
      nt.textContent = action.note;
      body.append(sp, nt);
    }
    const b = document.createElement("button");
    b.textContent = action.label;
    b.className = nm ? "n-btn shrink-0 h-11 px-4 rounded-full text-[13px]" : "t-btn shrink-0 h-11 px-4 rounded-xl text-[13px]";
    b.onclick = () => { toastDrop(el); action.fn(); };   // toastDrop dokunmayı hemen kapatır: ikinci dokunuş ikinci kez geri almaz
    el.append(body, b);
  }
  // v21: bildirimler üst üste yığılıp başlığı kapatmasın: aynı mesaj tekrarlanmaz, en fazla 2 tane görünür
  toastFlip(() => {
    [...wrap.children].forEach(c => { if (c.textContent === el.textContent || c.dataset.out) c.remove(); });
    while (wrap.children.length >= 2) ([...wrap.children].find(c => !c.querySelector("button")) || wrap.firstElementChild).remove();   // "Geri al" düğmeli olan en son silinir
    wrap.appendChild(el);
  });
  if (action && action.undo) el.dataset.undo = action.undo;   // v96
  toastPlace();
  toastIn(el);
  const life = action ? 6000 : type === "pr" ? 3500 : 2400;
  setTimeout(() => toastDrop(el), life);
}

// v91: bir pencere (alttan açılan sayfa / onay penceresi) açıkken bildirim üste alınır; altta pencerenin Kaydet / Vazgeç düğmelerinin üstüne biniyordu
function toastOverlayOpen() { return [...document.querySelectorAll('.fixed.inset-0[class*="bg-black/"]')].some(m => !m.classList.contains("hidden")); }
function toastPlace() { const w = $("toastWrap"), top = toastOverlayOpen(); if (w && w.classList.contains("toast-top") !== top) toastFlip(() => w.classList.toggle("toast-top", top)); }

window.addEventListener("error", e => { toast(t("Hata: {m}", { m: e.message || t("bilinmeyen") }), "error"); });

// ---------------------------------------------------------------------------
// MODAL YÖNETİMİ
// ---------------------------------------------------------------------------
// Antrenman sekmesinden, Profil ekranından veya ilk açılış kurulumundan (v44) açılan ortak pencereler yeni (siyah) temada görünür.
function trainCtx() { try { return obIsOpen() || state.activeTab === "gym" || state.activeTab === "mobility" || state.activeTab === "progress" || profileIsOpen(); } catch (e) { return false; } }
// Beslenme sekmesinden a\u00E7\u0131lan ortak pencereler beslenme temas\u0131nda (.nm) g\u00F6r\u00FCn\u00FCr.
function nutriCtx() { try { return !trainCtx() && state.activeTab === "nutrition"; } catch (e) { return false; } }
const EMOJI_LEAD = /^(?:[\p{Extended_Pictographic}\u2190-\u21FF\u2700-\u27BF\uFE0F\u200D]+\s*)+/u;
function openModal(id) {
  const m = $(id);
  const tm = trainCtx();
  const nm = !tm && nutriCtx();
  m.classList.toggle("tm", tm);
  m.classList.toggle("nm", nm);
  const wasHidden = m.classList.contains("hidden");
  overlayShow(m);
  if (wasHidden && typeof animSheetIn === "function") animSheetIn(m);   // v57 ANİM: pencereler
  toastPlace();
}
function closeModal(id) { overlayHide($(id)); toastPlace(); if (progPending) progRetry(); }
document.addEventListener("click", e => {
  const el = e.target;
  if (el && el.id && ["customFoodModal", "pickerModal", "exerciseModal", "chartModal", "calModal", "recapModal", "exSheet", "mealModal", "shopModal", "finishModal", "programModal", "exInfoModal", "yzModal", "flexModal"].includes(el.id)) closeModal(el.id);
  if (el && el.id === "docModal") closeDocPage();   // v93
});

// Temalı onay / metin penceresi. Sonuç: onay → true (veya yazılan metin), vazgeç → null.
let uiDlg = null;
function uiAsk({ title, message = "", input = null, ok = t("Tamam"), cancel = t("Vazgeç"), danger = false, dismissable = true }) {
  if (uiDlg) uiDialogDone(false);
  return new Promise(resolve => {
    uiDlg = { resolve, input: !!input, dismissable };
    $("uiDlgTitle").textContent = title;
    $("uiDlgMsg").textContent = message;
    $("uiDlgMsg").classList.toggle("hidden", !message);
    const inp = $("uiDlgInput");
    inp.classList.toggle("hidden", !input);
    inp.value = input ? (input.value || "") : "";
    inp.placeholder = input ? (input.placeholder || "") : "";
    inp.inputMode = input && input.number ? "decimal" : "text";   // v96: tartı gibi sayılarda sayı klavyesi + silik eski değer
    if (input && input.number) inp.setAttribute("data-ghost", "uyar"); else inp.removeAttribute("data-ghost");   // "uyar": yanlış yazı silinmez, soran yer uyarır
    $("uiDlgOk").textContent = ok;
    // v21: beslenme ekranında beslenme temasında (koyu/gündüz), diğer yerlerde antrenman temasında
    const nd = !trainCtx() && nutriCtx();
    $("uiDialog").classList.toggle("nd", nd);
    inp.className = (nd ? "n-in" : "t-in") + (input ? "" : " hidden");
    $("uiDlgCancel").className = nd ? "n-btn-ghost h-[52px] rounded-full text-[15px]" : "t-btn-ghost h-[52px] rounded-2xl text-[15px]";
    $("uiDlgOk").className = danger
      ? (nd ? "h-[52px] rounded-full text-[15px] font-extrabold n-danger-btn" : "h-[52px] rounded-2xl text-[15px] font-extrabold bg-[var(--t-danger)] text-white")
      : (nd ? "n-btn h-[52px] rounded-full text-[15px]" : "t-btn h-[52px] rounded-2xl text-[15px]");
    $("uiDlgCancel").textContent = cancel || "";
    $("uiDlgCancel").classList.toggle("hidden", !cancel);
    $("uiDlgBtns").className = cancel ? "grid grid-cols-2 gap-2" : "grid grid-cols-1 gap-2";
    const m = $("uiDialog");
    const wasHidden = m.classList.contains("hidden");
    overlayShow(m);
    if (wasHidden && typeof animSheetIn === "function") animSheetIn(m);   // v57 ANİM: pencereler
    toastPlace();
    if (input) { inp.focus(); try { inp.setSelectionRange(inp.value.length, inp.value.length); } catch (e) { /* yoksay */ } }
  });
}
function uiDialogDone(okPressed) {
  if (!uiDlg) return;
  const d = uiDlg;
  uiDlg = null;
  overlayHide($("uiDialog"));
  toastPlace();
  const inp = $("uiDlgInput");
  inp.blur();   // v96: yazılmadıysa silik eski değer geri gelir
  d.resolve(okPressed ? (d.input ? inp.value : true) : null);
}
function uiAlert(title, message) { return uiAsk({ title, message, ok: t("Tamam"), cancel: null }); }
// Bağlama göre uyarı: antrenman/profil ekranında temalı pencere, diğer yerlerde sistem kutusu.
function sayAlert(title, message) { if (trainCtx() || nutriCtx()) return uiAlert(title, message); alert(message); return Promise.resolve(true); }
// v21: metin sorma (temalı; mobilite gibi eski temalı yerlerde sistem kutusu). Sonuç: yazılan metin veya null.
async function askText(title, value = "", placeholder = "", message = "", ok = t("Kaydet"), number = false) {
  if (trainCtx() || nutriCtx()) return uiAsk({ title, message, input: { value, placeholder, number }, ok });
  return prompt(message ? title + "\n" + message : title, value);
}

// ---------------------------------------------------------------------------
// SES, EKRAN AÇIK TUTMA
// ---------------------------------------------------------------------------
let audioCtx = null;
function unlockAudio() {
  try {
    if (!audioCtx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      audioCtx = new AC();
    }
    if (audioCtx.state === "suspended") audioCtx.resume();
  } catch (e) { /* ses desteklenmiyor */ }
}
document.addEventListener("pointerdown", unlockAudio, { passive: true });

// force: Mobilite sayacı kendi ses ayarını (settings.mobSound) kullanır
function beep(force) {
  if ((!force && !state.settings.sound) || !audioCtx) return;
  try {
    const t0 = audioCtx.currentTime + 0.02;
    [0, 0.28, 0.56].forEach((d, i) => {
      const o = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      o.type = "sine";
      o.frequency.value = i === 2 ? 1320 : 880;
      g.gain.setValueAtTime(0.0001, t0 + d);
      g.gain.exponentialRampToValueAtTime(0.5, t0 + d + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + d + 0.22);
      o.connect(g); g.connect(audioCtx.destination);
      o.start(t0 + d); o.stop(t0 + d + 0.24);
    });
  } catch (e) { /* yoksay */ }
}

let wakeLock = null, wakeBusy = false;
async function updateWakeLock() {
  if (!("wakeLock" in navigator) || wakeBusy) return;
  const want = state.settings.keepAwake && (state.activeTab === "gym" || !!(mobT && !mobT.hold)) && document.visibilityState === "visible";
  wakeBusy = true;
  try {
    if (want && !wakeLock) {
      wakeLock = await navigator.wakeLock.request("screen");
      wakeLock.addEventListener("release", () => { wakeLock = null; });
    } else if (!want && wakeLock) {
      await wakeLock.release();
      wakeLock = null;
    }
  } catch (e) { wakeLock = null; }
  wakeBusy = false;
}

// ---------------------------------------------------------------------------
// SAYAÇ (Zaman damgası tabanlı: uygulama arka plana geçse de doğru kalır)
// ---------------------------------------------------------------------------
const timer = { endAt: 0, label: "Dinlenme", running: false, iv: null, finishedAt: 0, watch: false };   // watch (v99): bu dinlenmenin sonunda saat titreyecek, telefon susar
// v36: çalışan sayaç ayrı bir küçük kayıtta tutulur; iOS arka plandaki uygulamayı kapatırsa açılışta kaldığı yerden sürer
const TIMER_KEY = "ayk_timer";
function timerPersist() {
  try { if (timer.running) localStorage.setItem(TIMER_KEY, JSON.stringify({ endAt: timer.endAt, label: timer.label, ...(timer.watch ? { watch: 1 } : {}) })); else localStorage.removeItem(TIMER_KEY); } catch (e) { /* yok sayılır */ }
}
function resumeTimer() {
  let sv = null;
  try { sv = JSON.parse(localStorage.getItem(TIMER_KEY) || "null"); } catch (e) { sv = null; }
  const left = sv ? num(sv.endAt, 0) - Date.now() : 0;
  if (left <= 0 || left > 3600000) { timer.running = false; timerPersist(); return; }
  timer.endAt = num(sv.endAt, 0); timer.label = typeof sv.label === "string" ? sv.label.slice(0, 40) : "Dinlenme";
  timer.running = true; timer.finishedAt = 0; timer.watch = sv.watch === 1;
  clearInterval(timer.iv); timer.iv = setInterval(tickTimer, 250);
  tickTimer();
  if (typeof nativeTimerSync === "function") nativeTimerSync();   // v89: bildirim / kilit ekranı sayacı
}

// Sayaç etiketi kayıtta Türkçe ("Dinlenme" / "Dinlenme • hareket adı"); yalnızca gösterirken çevrilir
function timerLabelText(label) {
  const L = String(label == null ? "" : label);
  if (L === "Dinlenme") return t("Dinlenme");
  if (L === "Sayac") return t("Sayaç");   // v96: bağımsız sayaç
  if (L.startsWith("Dinlenme • ")) return t("Dinlenme • {ad}", { ad: exNameL(L.slice(11)) });
  return exNameL(L);   // v51: süreli hareket sayacı ham adı saklar, gösterimde çevrilir
}
function startTimer(sec, label = "Dinlenme") {
  sec = Math.round(num(sec, 0));
  if (sec <= 0) return;
  unlockAudio();
  timer.endAt = Date.now() + sec * 1000;
  timer.label = label;
  timer.running = true;
  timer.watch = false;
  timer.finishedAt = 0;
  clearInterval(timer.iv);
  timer.iv = setInterval(tickTimer, 250);
  timerPersist();
  $("restPillInner").classList.remove("timer-flash");
  tickTimer();
  if (typeof nativeTimerSync === "function") nativeTimerSync();   // v89: bildirim / kilit ekranı sayacı
}

// v98: kilit ekranında başlayan / uzayan dinlenme (ses ve bildirim izni istenmez)
function timerAdopt(endAt, label, watch = false) {
  timer.watch = watch;
  timer.endAt = endAt; timer.label = String(label || "Dinlenme").slice(0, 80); timer.running = true; timer.finishedAt = 0;
  clearInterval(timer.iv); timer.iv = setInterval(tickTimer, 250);
  timerPersist();
  $("restPillInner").classList.remove("timer-flash");
  tickTimer();
}
function tickTimer() {
  if (!timer.running) return;
  const rem = Math.ceil((timer.endAt - Date.now()) / 1000);
  if (rem <= 0) { if (!liveHeld()) finishTimer(); return; }   // v98: önce kilit ekranındaki istekler (süre uzatılmış / atlanmış olabilir)
  renderTimerUI(rem);
}

function finishTimer() {
  timer.running = false;
  clearInterval(timer.iv);
  timer.finishedAt = Date.now();
  timerPersist();
  const late = typeof nativeTimerLate === "function" && nativeTimerLate();   // v89: uygulamaya geç dönüldüyse ses/titreşim yok (bildirim zaten çaldı)
  if (!late) beep();
  try { if (navigator.vibrate) navigator.vibrate([300, 150, 300]); } catch (e) { /* yoksay */ }
  $("restPillTime").textContent = t("BİTTİ!");
  $("restPillTime").className = "t-display text-[30px] leading-none tabular-nums text-[var(--d-over)]";
  $("restPillInner").classList.add("timer-flash");
  $("restMinus").disabled = true;
  animPlay($("restPillTime"), [{ transform: "scale(.8)" }, { transform: "scale(1.12)", offset: 0.55 }, { transform: "none" }], { duration: 320, easing: "ease-out" });   // v103 ANİM
  if (typeof animRestPulse === "function") animRestPulse(0);   // v55 ANİM: dinlenme nabzı (0'da durur)
  toast(t("{ad} bitti!", { ad: timerLabelText(timer.label) }));
  const ask = effAsk;
  setTimeout(() => { if (timer.running) return; if (effAsk === ask) effAsk = null; resetTimerUI(); }, 4500);
  if (typeof nativeTimerSync === "function") nativeTimerSync();   // v89: bildirim / kilit ekranı sayacı
  if (!late && !timer.watch && typeof nativeHaptic === "function") nativeHaptic("done");
}

function adjustTimer(delta) {
  if (!timer.running) {   // v103: "BİTTİ!" dururken +15 yeni süre başlatır (eskiden hiçbir şey yapmıyordu)
    if (delta > 0 && timer.finishedAt && !$("restRow").classList.contains("hidden")) startTimer(delta, timer.label);
    return;
  }
  timer.endAt += delta * 1000;
  timer.watch = false;   // v99: saatin sözü eski bitiş içindi; yeni süreyi duyunca yeniden üstlenir
  timerPersist();
  tickTimer();
  if (typeof nativeTimerSync === "function") nativeTimerSync();   // v89: bildirim / kilit ekranı sayacı
}

function stopTimer() {
  timer.running = false;
  clearInterval(timer.iv);
  timerPersist();
  resetTimerUI();
  if (typeof nativeTimerSync === "function") nativeTimerSync();   // v89: bildirim / kilit ekranı sayacı
}

function renderTimerUI(rem) {
  if ($("restRow").classList.contains("hidden")) { $("restRow").classList.remove("hidden"); effAskPaint(); }
  $("restPillLabel").textContent = timerLabelText(timer.label);
  $("restPillTime").textContent = fmtClock(rem);
  $("restMinus").disabled = false;
  $("restPillTime").className = "t-display text-[30px] leading-none tabular-nums " + (rem <= 10 ? "text-[var(--d-over)]" : "text-[var(--t-acc-text)]");
  if (typeof animRestPulse === "function") animRestPulse(rem);   // v55 ANİM: dinlenme nabzı
}

function resetTimerUI() {
  const g = animPillGhost();   // v103 ANİM
  $("restRow").classList.add("hidden");
  $("restPillInner").classList.remove("timer-flash");
  effAskPaint(true);   // v103: cevaplanmamış "Set nasıl geçti?" sayaçsız da görünür
  if (typeof animRestPulse === "function") animRestPulse(0);   // v55
  animPillOut(g);
}

// ---------------------------------------------------------------------------
// GÜN DÖNÜMÜ (Gece yarısından sonra otomatik yeni gün + günlük arşiv)
// ---------------------------------------------------------------------------
// meals verilmezse bugünün planı (bugüne özel kopya varsa o) kullanılır
function nutritionTotals(meals) {
  let p = 0, c = 0, f = 0, cal = 0;
  (meals || dayMeals()).forEach(m => m.items.forEach(i => { const x = calcItemMacros(i); p += x.p; c += x.c; f += x.f; cal += x.cal; }));
  return { p, c, f, cal };
}

function archiveDay(dateKey) {
  if (!dateKey) return;
  markPartDirty("dailyLogs");   // v85: hızlı kayıt — eski günlerin öğün içerikleri de silinir
  // v27: o gün yapılan mobilite hareketleri sessizce saklanır (boş gün yazılmaz, kayıt silinmez)
  const mobDone = [...new Set(mobAllItems().filter(i => i.done).map(i => i.name))];
  const prevMob = Array.isArray(state.mobilityLog[dateKey]) ? state.mobilityLog[dateKey] : [];
  if (mobDone.length) state.mobilityLog[dateKey] = [...new Set([...prevMob, ...mobDone])];
  const rDone = mobRoutines().filter(r => r.items.some(i => i.done)).map(r => r.id);   // v40
  if (rDone.length) state.mobilityRoutineLog[dateKey] = [...new Set([...(state.mobilityRoutineLog[dateKey] || []), ...rDone])];
  const tt = nutritionTotals();
  const e = eatenTotals();
  const sup = state.supplements || {};
  const dm = dayMeals();
  const log = {
    kcal: Math.round(tt.cal), p: Math.round(tt.p), c: Math.round(tt.c), f: Math.round(tt.f),
    eatenKcal: Math.round(e.cal), eatenP: Math.round(e.p),
    water: state.waterLiters || 0,
    mealsDone: dm.filter(m => m.done).length, mealsTotal: dm.length,
    supps: state.supplementList.filter(x => sup[x.id]).length, dayType: state.dayType,
    calTarget: getTargets().calTarget, proTarget: getTargets().proTarget,
    // v15: "Dünkü öğünü tekrarla" için öğünlerin içeriği (yalnızca son 7 gün saklanır)
    meals: dm.map(m => ({ id: m.id, title: m.title, items: clone(m.items) }))
  };
  // v36: aynı gün "Yeni gün" düğmesiyle daha önce arşivlendiyse (manual) yeni özet eskisini EZMEZ: her sayaçta büyük olan
  // tutulur (çift sayım yok, kayıp yok). Eskiden gün içinde düğmeye basınca gece yarısı günün özeti sıfırlarla eziliyordu.
  const old = state.dailyLogs[dateKey], cur = state.dailyLogs[dateKey] = log;
  if (old && old.manual && old.split) {
    // v90: "Yeni gün" düğmesinden sonra tikler sıfırlandı; bu özetteki yenen/su/öğün YENİ yapılanlardır → eskisinin ÜSTÜNE
    // eklenir (eskiden büyük olan tutuluyordu: 1.298 + 499 kcal → 1.298, 499 kcal kayboluyordu). Takviye listesi aynı olduğu
    // için orada büyük olan tutulur. Birleşen özet tekrar "split" sayılmaz (aynı gün yeniden arşivlenirse ikinci kez eklenmez).
    const oa = Array.isArray(old.added) ? pdSum(old.added) : { k: 0, p: 0 };
    cur.eatenKcal = Math.max(0, num(old.eatenKcal, 0) - oa.k) + num(cur.eatenKcal, 0);
    cur.eatenP = Math.max(0, num(old.eatenP, 0) - oa.p) + num(cur.eatenP, 0);
    cur.water = round1(num(old.water, 0) + num(cur.water, 0));
    cur.mealsDone = num(old.mealsDone, 0) + num(cur.mealsDone, 0);
    cur.mealsTotal = num(old.mealsTotal, 0) + num(cur.mealsTotal, 0);
    cur.supps = Math.max(num(old.supps, 0), num(cur.supps, 0));
    if (num(old.mealsDone, 0) > dm.filter(m => m.done).length && Array.isArray(old.meals)) cur.meals = old.meals;   // v36 kuralı aynı
    cur.manual = true;
  } else if (old && old.manual) {
    const oa = Array.isArray(old.added) ? pdSum(old.added) : { k: 0, p: 0 };   // v85: sonradan eklenenler aşağıda yeniden eklenir
    ["eatenKcal", "eatenP", "water", "mealsDone", "supps"].forEach(k => { cur[k] = Math.max(num(old[k], 0) - (k === "eatenKcal" ? oa.k : k === "eatenP" ? oa.p : 0), num(cur[k], 0)); });
    if (num(old.mealsDone, 0) > dm.filter(m => m.done).length && Array.isArray(old.meals)) cur.meals = old.meals;
    cur.manual = true;
  }
  // v85: bu güne Geçmiş'ten sonradan eklenenler korunur (eski özetteki değerleri zaten içeriyordu; yeni özete yeniden eklenir)
  if (old && Array.isArray(old.added) && old.added.length) {
    cur.added = old.added;
    cur.added.forEach(e => pdApply(cur, e, 1));
  }
  const keys = Object.keys(state.dailyLogs).filter(k => state.dailyLogs[k] && state.dailyLogs[k].meals).sort();   // v98: yalnız sulu günler sayılmaz
  // v25: günlük özetler hiç silinmez (eskiden 180 günden eskiler siliniyordu)
  keys.slice(0, Math.max(0, keys.length - 7)).forEach(k => { if (state.dailyLogs[k]) delete state.dailyLogs[k].meals; });
}

function resetDaily() {
  state.waterLiters = 0;
  state.supplements = {};
  state.dayPlan = null;   // bugüne özel değişiklikler arşivlendi; yeni gün menüden temiz başlar
  state.meals.forEach(m => { m.done = false; });
  state.restMeals.forEach(m => { m.done = false; });
  mobAllItems().forEach(i => { i.done = false; });
  trimExpire();   // v104: dünkü "vaktim az" bugüne kalmaz
}

function checkNewDay() {
  const td = logicalToday();
  if (!state.today) { state.today = td; return false; }
  // v44: kurulum bitmeden (yer tutucu hedeflerle) gün arşivlenmez; yalnızca tarih güncellenir. Bitince normal sürer.
  if (state.settings.onboarded === false) { if (state.today !== td) state.today = td; return false; }
  // v35: telefonun saati ileri alınmışken kaydedilen tarih bugünden en az 2 gün ilerideyse bugüne çekilir (tikler silinmez,
  // arşiv yazılmaz); eskiden gün geçişi o tarihe kadar hiç çalışmıyordu. 1 günlük geri gidiş meşrudur (Gün geçişi saati
  // ileri alınınca mantıksal gün bir gün geri gider) — o durumda dokunulmaz, yoksa dünün arşivi bugünün verisiyle ezilirdi.
  if (state.today > td && (Date.parse(state.today) - Date.parse(td)) / DAY_MS >= 2) {
    state.today = td;
    if (state.dailyLogs[td]) { state.dailyLogs[td].manual = true; markPartDirty("dailyLogs"); }   // v36: saat ileriyken bugün zaten arşivlendiyse o özet ezilmesin
    return true;   // v36: çağıran yeniden çizip kaydetsin (eskiden düzeltme bir sonraki dokunuşa kadar kaydedilmiyordu)
  }
  if (td > state.today) {   // yalnızca ileri gidince (gün geçişi saati ileri alınınca aynı gün tekrar arşivlenmez)
    archiveDay(state.today);
    resetDaily();
    state.today = td;
    toast(t("Yeni gün! Su, takviye, öğün ve mobilite tikleri sıfırlandı."));
    return true;
  }
  return false;
}

async function manualNewDay() {
  if (!(await askConfirm(t("Yeni güne geçilsin mi?"), t("Su, takviye, öğün ve mobilite tikleri sıfırlanır. Bugünün özeti Beslenme → Geçmiş'e kaydedilir."), t("Yeni güne geç")))) return;
  const key = state.today || logicalToday(), prev = state.dailyLogs[key];
  const took = [...new Set([...(prev && Array.isArray(prev.suppIds) ? prev.suppIds : []), ...state.supplementList.filter(x => state.supplements[x.id]).map(x => x.id)])];   // v97: alınan takviye aynı gün yeniden hatırlatılmaz
  archiveDay(key);
  if (state.dailyLogs[key]) { state.dailyLogs[key].manual = true; state.dailyLogs[key].split = true; state.dailyLogs[key].suppIds = took; markPartDirty("dailyLogs"); }   // v36: gece yarısı bu özet ezilmesin; v90: sonradan yenenler üstüne eklenir (archiveDay)
  resetDaily();
  state.today = logicalToday();
  renderAll();
}

// ---------------------------------------------------------------------------
// SEKME GEÇİŞİ
// ---------------------------------------------------------------------------
const TAB_TITLES = { nutrition: "Beslenme", gym: "Antrenman", mobility: "Mobilite", progress: "İlerleme" };
function switchTab(tab) {
  if (!TABS.includes(tab)) tab = "nutrition";
  const changed = tab !== state.activeTab;
  if (changed) {
    state.activeTab = tab;
    window.scrollTo(0, 0);
    if (tab === "mobility") { mobUI.view = "home"; mobUI.rid = null; mobUI.edit = false; }   // v39: mobilite her girişte ana ekranla açılır
  }
  if (changed && tab === "progress" && typeof animChartReset === "function") animChartReset();   // v57 ANİM: grafikler (ilk açılışta çizilir)
  renderAll();
  if (changed && typeof animTabIn === "function") animTabIn(tab);   // v57 ANİM: sekme geçişi
  updateWakeLock();
}

// v103: alt menüde açık sekmeye yeniden dokununca sayfa başa döner (yalnız menüden; kodun çağırdığı switchTab kaydırmaz)
function navTap(tab) {
  if (tab !== state.activeTab) { switchTab(tab); return; }
  if (window.scrollY > 0) window.scrollTo({ top: 0, behavior: animOK() ? "smooth" : "auto" });
}

function applyTabVisibility() {
  const map = {
    nutrition: ["tabNutrition", "nutritionHeaderBar", "navBtnNutrition", "block"],
    gym: ["tabGym", null, "navBtnGym", "grid"],
    mobility: ["tabMobility", null, "navBtnMobility", "grid"],
    progress: ["tabProgress", "progressHeaderBar", "navBtnProgress", "block"]
  };
  const activeCls = "nav-btn flex flex-col items-center justify-center gap-1 h-14 font-bold text-[12px] " + (state.activeTab === "gym" ? "text-[var(--t-acc-text)]" : state.activeTab === "nutrition" ? "text-[#22C55E]" : state.activeTab === "mobility" ? "text-[var(--t-acc-text)]" : "text-[var(--t-text1)]");
  const idleCls = "nav-btn flex flex-col items-center justify-center gap-1 h-14 font-semibold text-[12px] text-[var(--t-dim)]";
  document.body.classList.toggle("theme-train", state.activeTab === "gym");
  document.body.classList.toggle("theme-mob", state.activeTab === "mobility");
  document.body.classList.toggle("theme-prog", state.activeTab === "progress");
  const nutri = state.activeTab === "nutrition";
  document.body.classList.toggle("theme-nutri", nutri);
  applyTheme();
  applyTextSize();   // v61
  // v31: güneş/ay düğmesi her sekmede; tüm uygulamanın temasını değiştirir
  const tb = $("nutriThemeBtn");
  tb.classList.remove("hidden"); tb.classList.add("flex");
  const light = themeIsLight();
  const want = light ? "moon" : "sun";
  if (tb.dataset.icon !== want) {
    tb.dataset.icon = want;
    tb.innerHTML = light
      ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"></path></svg>'
      : '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"></path></svg>';
    if (typeof animThemeIcon === "function") animThemeIcon(tb);   // v55 ANİM: tema geçişi (simge döner)
  }
  tb.setAttribute("aria-label", light ? t("Koyu temaya geç") : t("Aydınlık temaya geç"));
  const tt = $("tabTitle");
  const title = t(TAB_TITLES[state.activeTab] || "AYK+");
  if (tt.textContent !== title) tt.textContent = title;
  Object.keys(map).forEach(k => {
    const [tabId, headId, btnId, disp] = map[k];
    const on = k === state.activeTab;
    $(tabId).classList.toggle("hidden", !on);
    if (headId) { $(headId).classList.toggle("hidden", !on); $(headId).classList.toggle(disp, on); }
    $(btnId).className = on ? activeCls : idleCls;
    if (on) $(btnId).setAttribute("aria-current", "page"); else $(btnId).removeAttribute("aria-current");   // v61: VoiceOver seçili sekmeyi söyler
  });
}

// ---------------------------------------------------------------------------
// PROFİL FOTOĞRAFI (v12: eski "uygulama içi logo" alanı state.customIconDataUrl profil fotoğrafı oldu)
// ---------------------------------------------------------------------------
function applyCustomIcon() {
  const src = state.customIconDataUrl || "";
  [["profileAvatar", "profileIcon"], ["pfAvatar", "pfAvatarIcon"]].forEach(([imgId, icoId]) => {
    const img = $(imgId), ico = $(icoId);
    if (!img) return;
    if (src) { if (img.getAttribute("src") !== src) img.setAttribute("src", src); }
    else img.removeAttribute("src");
    img.classList.toggle("hidden", !src);
    if (imgId === "pfAvatar") img.setAttribute("alt", t("Profil fotoğrafı"));
    ico.classList.toggle("hidden", !!src);
  });
  if ($("pfPhotoRemove")) {
    $("pfPhotoRemove").classList.toggle("hidden", !src);
    $("pfPhotoBtnText").textContent = src ? t("Değiştir") : t("Fotoğraf seç");
  }
}
// Telefondan seçilen fotoğraf (birkaç MB olabilir) ortadan kare kırpılıp 320×320 JPEG'e küçültülür;
// böylece telefondaki kayıt alanı dolmaz.
// v37: dosya yerine kayıtlı fotoğrafın metni (data:image...) de verilebilir.
function shrinkPhoto(file) {
  return new Promise((resolve, reject) => {
    const isUrl = typeof file === "string";
    const url = isUrl ? file : URL.createObjectURL(file);
    const done = () => { if (!isUrl) URL.revokeObjectURL(url); };
    const img = new Image();
    img.onload = () => {
      try {
        const S = 320, side = Math.min(img.naturalWidth, img.naturalHeight);
        if (!side) throw new Error("boş görsel");
        const cv = document.createElement("canvas");
        cv.width = S; cv.height = S;
        const ctx = cv.getContext("2d");
        ctx.fillStyle = "#141416"; ctx.fillRect(0, 0, S, S);
        ctx.drawImage(img, (img.naturalWidth - side) / 2, (img.naturalHeight - side) / 2, side, side, 0, 0, S, S);
        resolve(cv.toDataURL("image/jpeg", 0.85));
      } catch (e) { reject(e); } finally { done(); }
    };
    img.onerror = () => { done(); reject(new Error("okunamadı")); };
    img.src = url;
  });
}
async function handleIconUpload(event) {
  const file = event.target.files && event.target.files[0];
  event.target.value = "";
  if (!file) return;
  try {
    state.customIconDataUrl = await shrinkPhoto(file);
    renderAll();
    toast(t("Profil fotoğrafı güncellendi"));
  } catch (e) {
    sayAlert(t("Fotoğraf yüklenemedi"), t("Bu fotoğraf açılamadı. Başka bir fotoğraf seçmeyi dene."));
  }
}
// v37: v12'den önce (logo alanıyken) fotoğraf küçültülmeden kaydediliyordu; telefondan seçilen tek fotoğraf
// kayıt alanının neredeyse tamamını tutabiliyordu. Açılışta ve yedek geri yüklenince büyük fotoğraf sessizce
// 320×320'ye küçültülür. Açılamazsa fotoğrafa dokunulmaz (silinmez).
const PHOTO_MAX_CHARS = 150000;
async function slimOldPhoto() {
  const src = state.customIconDataUrl;
  if (typeof src !== "string" || src.length <= PHOTO_MAX_CHARS || !src.startsWith("data:image")) return false;
  try {
    const small = await shrinkPhoto(src);
    if (state.customIconDataUrl !== src || !small || small.length >= src.length) return false;
    state.customIconDataUrl = small;
    saveState();
    applyCustomIcon();
    if ($("pfStorageTxt")) renderStorageMeter();
    return true;
  } catch (e) { return false; }
}
function removeCustomIcon() {
  if (!state.customIconDataUrl) return;
  snapshot();
  state.customIconDataUrl = "";
  renderAll();
  offerUndo(t("Profil fotoğrafı kaldırıldı"));
}

