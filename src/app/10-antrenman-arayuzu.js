// ============================================================================
// v10 — EKİPMAN & KADEMELER, YENİ ANTRENMAN ARAYÜZÜ, ÖĞÜN SIRALAMA,
//        ÖZEL BESİN DÜZENLEME
// ============================================================================

// ---------------------------------------------------------------------------
// EKİPMAN TİPİ & KİLO KADEMELERİ
// ---------------------------------------------------------------------------
const EQUIP_LABEL = { plates: "Plakalı (bar / plaka)", stack: "Ağırlık yığını (makine / kablo)", dumbbell: "Dambıl", bodyweight: "Vücut ağırlığı" };
const isEquip = v => typeof v === "string" && Object.prototype.hasOwnProperty.call(EQUIP_LABEL, v);   // v94: "constructor" gibi değerler geçmesin
const EQUIP_SHORT = { plates: "Plakalı", stack: "Makine", dumbbell: "Dambıl", bodyweight: "Vücut ağ." };

function autoEquip(name) {
  const k = exKey(name);
  if (/dumbbell|damb[ıi]l|\bdb\b/.test(k)) return "dumbbell";
  if (/pull-?up|chin-?up|barfiks|push-?up|ş[ıi]nav|\bdips?\b|hanging|inverted row|nordic|sissy|back extension|hyperextension/.test(k)) return "bodyweight";
  if (/cable|kablo|pulldown|pushdown|pec deck|leg extension|leg curl|crossover|machine|makine|chest press|abduction|adduction|crunch machine|seated row|face pull|assisted|rope/.test(k)) return "stack";
  return "plates";
}
function equipOf(ex) {
  if (ex.kind !== "weight") return null;
  return isEquip(ex.equip) ? ex.equip : autoEquip(ex.name);
}
function usesLevels(ex) { const e = equipOf(ex); return e === "stack" || e === "dumbbell"; }

// Tanımlı kademelerden sıralı kilo listesi üretir
function levelsToList(L) {
  if (!L) return null;
  // v53: imperial'de lb'de girilmiş kademeler 3 ondalık kg; adım birikmesin diye her kademe start + i × step
  const imp = isImperial(), rr = imp ? round3 : round2;
  let base = [];
  if (L.mode === "list") base = (L.list || []).map(v => rr(num(v, -1))).filter(v => v >= 0);
  else {
    const st = num(L.start, 0), sp = num(L.step, 0);
    if (sp > 0 && imp) for (let i = 0, v = st; v <= 500 && base.length < 250; v = rr(st + ++i * sp)) base.push(rr(v));
    else if (sp > 0) for (let v = st; v <= 500 && base.length < 250; v = round2(v + sp)) base.push(round2(v));
  }
  const add = num(L.addon, 0);
  let all = base.slice();
  if (add > 0) base.forEach(v => all.push(rr(v + add)));
  all = [...new Set(all)].sort((a, b) => a - b);
  return all.length >= 2 ? all : null;
}

// Geçmişte girilen kilolardan makinenin kademe aralığını tahmin eder
function inferLevels(ex) {
  if (!usesLevels(ex)) return null;
  // v53: imperial'de gösterim biriminde (lb) çıkarım; kg yuvarlama kalıntısı (4,53 / 0,06) oluşmasın
  const imp = isImperial(), toD = v => imp ? num(kgToDisp(v)) : round2(num(v)), fromD = v => imp ? dispToKg(v) : v;
  const lo = imp ? 2 : 1, hi = imp ? 55 : 25;
  const vals = new Set();
  historyFor(ex.name).forEach(h => (h.sets || []).forEach(s => { const v = toD(s.kg); if (v > 0) vals.add(v); }));
  ex.sets.forEach(s => { const v = toD(s.kg); if (v > 0) vals.add(v); });
  const arr = [...vals].sort((a, b) => a - b);
  if (arr.length < 3) return null;
  const diffs = arr.slice(1).map((v, i) => round2(v - arr[i]));
  const d = Math.min(...diffs);
  if (d < lo || d > hi) return null;
  if (!diffs.every(x => Math.abs(x / d - Math.round(x / d)) < 0.02)) return null;
  let start = round2(arr[0] - Math.floor(arr[0] / d + 1e-9) * d);
  if (start <= 0) start = d;
  return { mode: "step", start: fromD(start), step: fromD(d), addon: 0 };
}
function levelListOf(ex) {
  if (!usesLevels(ex)) return null;
  return levelsToList(ex.levels) || levelsToList(inferLevels(ex));
}
// v53: imperial'de artış lb'de: gösterilen lb ± incDisp (5 lb gibi) → kg (3 ondalık)
function nextLevel(ex, kg) {
  const list = levelListOf(ex);
  if (list) { const n = list.find(v => v > kg + 0.01); if (n != null) return n; }
  if (isImperial()) return dispToKg(num(kgToDisp(kg)) + incDisp(incOf(ex)));
  return round2(kg + incOf(ex));
}
function prevLevel(ex, kg) {
  const list = levelListOf(ex);
  if (list) { const p = list.filter(v => v < kg - 0.01).pop(); if (p != null) return p; }
  if (isImperial()) return Math.max(0, dispToKg(num(kgToDisp(kg)) - incDisp(incOf(ex))));
  return Math.max(0, round2(kg - incOf(ex)));
}
// Kullanıcının yazdığı kademe listesinin dışında kilo önerilmez
function levelAtEnd(ex, kg, up) { const l = isObj(ex.levels) && ex.levels.mode === "list" ? levelListOf(ex) : null; return !!l && l.length > 0 && !l.some(v => up ? v > kg + 0.01 : v < kg - 0.01); }
function nearestLevelBelow(list, kg) {
  const p = list.filter(v => v <= kg + 0.01).pop();
  return p != null ? p : list[0];
}
function levelsSummary(ex) {
  const L = ex.levels;
  if (L && L.mode === "step" && num(L.step) > 0) return num(L.addon) > 0 ? wTxt(t("{step} kg arayla (+{add} ek plaka)", { step: fmtWNum(num(L.step)), add: fmtWNum(num(L.addon)) })) : wTxt(t("{step} kg arayla", { step: fmtWNum(num(L.step)) }));
  if (L && L.mode === "list") { const cnt = (L.list || []).length; return num(L.addon) > 0 ? wTxt(tn(cnt, "{n} kademe (+{add} ek)", { add: fmtWNum(num(L.addon)) })) : tn(cnt, "{n} kademe"); }
  return "";
}

// "Bu makinenin kademeleri ... mi?" bandı
function levelsAskHtml(ex, exIdx) {
  if (!usesLevels(ex) || ex.levels || ex.levelsAskDismiss) return "";
  const inf = inferLevels(ex);
  if (!inf) return "";
  const list = levelsToList(inf);
  const around = list.filter(v => v >= num(ex.sets[0] && ex.sets[0].kg) - inf.step * 2).slice(0, 5).map(v => fmtWNum(v)).join(" · ");
  return `
    <div class="t-panel rounded-2xl px-3 py-2.5 text-[13px] space-y-2">
      <div class="text-[var(--t-text2)]">${equipOf(ex) === "dumbbell"
        ? wTxt(t("Bu dambılların kademeleri <b class=\"text-[var(--t-text)]\">{step} kg</b> arayla mı gidiyor? <span class=\"t-dim\">({around} …)</span>", { step: fmtWNum(inf.step), around }))
        : wTxt(t("Bu makinenin kademeleri <b class=\"text-[var(--t-text)]\">{step} kg</b> arayla mı gidiyor? <span class=\"t-dim\">({around} …)</span>", { step: fmtWNum(inf.step), around }))}</div>
      <div class="flex gap-2">
        <button onclick="confirmInferredLevels(${exIdx})" class="t-btn h-11 px-4 rounded-xl text-[13px]">${t("Evet, kaydet")}</button>
        <button onclick="openEditExercise(${exIdx})" class="t-btn-ghost h-11 px-4 rounded-xl text-[13px]">${t("Düzenle")}</button>
        <button onclick="dismissLevelsAsk(${exIdx})" class="t-btn-ghost h-11 w-11 rounded-xl" aria-label="${t("Kapat")}">&times;</button>
      </div>
    </div>`;
}
function confirmInferredLevels(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const inf = inferLevels(ex);
  if (!inf) return;
  ex.levels = inf;
  toast(wTxt(t("Kademeler kaydedildi: {step} kg arayla", { step: fmtWNum(inf.step) })));
  renderAll();
}
function dismissLevelsAsk(exIdx) { activeDay().exercises[exIdx].levelsAskDismiss = true; renderAll(); }

// ---------------------------------------------------------------------------
// HAREKET MODALI: EKİPMAN & KADEMELER
// ---------------------------------------------------------------------------
let exLevelsMode = "step";
function setExLevelsMode(m) {
  exLevelsMode = m === "list" ? "list" : "step";
  $("exLvModeStep").classList.toggle("on", exLevelsMode === "step");
  $("exLvModeList").classList.toggle("on", exLevelsMode === "list");
  $("exLvStepWrap").classList.toggle("hidden", exLevelsMode !== "step");
  $("exLvStepWrap").classList.toggle("grid", exLevelsMode === "step");
  $("exLvListWrap").classList.toggle("hidden", exLevelsMode !== "list");
}
function updateExEquipUI() {
  const kind = exModal.kind;
  const sel = $("exEquip").value;
  const eq = sel === "auto" ? autoEquip($("exName").value) : sel;
  $("exEquip").options[0].textContent = t("Otomatik ({e})", { e: equipL(autoEquip($("exName").value), true) });
  const lv = kind === "weight" && (eq === "stack" || eq === "dumbbell");
  $("exEquipWrap").classList.toggle("hidden", kind !== "weight");
  $("exLevelsWrap").classList.toggle("hidden", !lv);
  $("exIncWrap").classList.toggle("hidden", !(kind === "weight" && !lv));
  const incShown = kind === "weight" && !lv;
  $("exExtraWrap").classList.toggle("grid-cols-2", incShown);
  $("exExtraWrap").classList.toggle("grid-cols-1", !incShown);
  $("exLvTitle").textContent = eq === "dumbbell" ? t("Salonundaki dambıl kiloları") : t("Makinenin kilo kademeleri");
}
function fillExLevels(v) {
  $("exEquip").value = isEquip(v.equip) ? v.equip : "auto";
  const L = v.levels || null;
  $("exLvStart").value = L && L.mode === "step" ? fmtWNum(num(L.start)) : "";
  $("exLvStep").value = L && L.mode === "step" ? fmtWNum(num(L.step)) : "";
  $("exLvList").value = L && L.mode === "list" ? (L.list || []).map(v => fmtWNum(v)).join("; ") : "";
  $("exLvAddon").value = L && num(L.addon) > 0 ? fmtWNum(num(L.addon)) : "";
  setExLevelsMode(L && L.mode === "list" ? "list" : "step");
  updateExEquipUI();
}

// ---------------------------------------------------------------------------
// YENİ ANTRENMAN ARAYÜZÜ
// ---------------------------------------------------------------------------
// v48: ekipman görünen adı (kayıt anahtarı plates|stack|dumbbell|bodyweight)
function equipL(eq, short) { return t((short ? EQUIP_SHORT : EQUIP_LABEL)[eq] || ""); }
const GYM_VIEWS = [["today", "Bugün"], ["program", "Programım"], ["library", "Hareketler"], ["history", "Geçmiş"]];
const ICON = {
  watch: "M8.5 6.5h7A2.5 2.5 0 0 1 18 9v6a2.5 2.5 0 0 1-2.5 2.5h-7A2.5 2.5 0 0 1 6 15V9a2.5 2.5 0 0 1 2.5-2.5zM8.8 6.5l.7-4h5l.7 4M8.8 17.5l.7 4h5l.7-4M20.3 10.5v3",
  cal: "M4 6h16v14H4zM4 10h16M8 3v4M16 3v4",
  link: "M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1",
  unlink: "M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1M4 4l16 16",
  talk: "M4 5h16v11H9l-5 4V5zM8 9.5h8M8 12.5h5",
  undo: "M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5", vol: "M11 5L6 9H3v6h3l5 4V5zM15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13",
  volOff: "M11 5L6 9H3v6h3l5 4V5zM16 9.5l5 5M21 9.5l-5 5",
  chevL: "M15 6l-6 6 6 6", chevR: "M9 6l6 6-6 6", check: "M5 12.5l4.5 4.5L19 7.5", plus: "M12 5v14M5 12h14",
  chart: "M4 20V11M10 20V5M16 20v-6M2 20h20", calc: "M5 3h14v18H5zM8 7h8M8 11h2M12 11h2M8 15h2M12 15h2M16 11v4",
  edit: "M4 20h4L19 9l-4-4L4 16v4zM13.5 6.5l4 4", up: "M12 19V5M5 12l7-7 7 7", down: "M12 5v14M19 12l-7 7-7-7",
  minus: "M5 12h14", trash: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13", play: "M7 4.5v15l12.5-7.5z", share: "M12 3v12M7 8l5-5 5 5M5 14v6h14v-6",
  search: "M11 4.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM20 20l-4-4",
  flame: "M12 3c.8 3.4 5 5.4 5 10.2A5 5 0 0 1 12 18.5a5 5 0 0 1-5-5.2c0-1.9.9-3.1 1.9-4.2.2 1.3.8 2 1.6 2.4C10.2 8.3 10.7 5.3 12 3z", bolt: "M13 3L5.5 13.5H11L10 21l8-11h-5.6z", timer: "M12 9v4.5l2.8 1.7M12 21a7.5 7.5 0 1 0 0-15 7.5 7.5 0 0 0 0 15zM9.5 2.5h5",
  grip: "M9 6h.01M15 6h.01M9 12h.01M15 12h.01M9 18h.01M15 18h.01", user: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20.5c1.2-3.6 4.1-5.5 7.5-5.5s6.3 1.9 7.5 5.5",
  x: "M6 6l12 12M18 6L6 18", pause: "M9 6v12M15 6v12", copy: "M9 9h11v11H9zM15 9V4H4v11h5", chevD: "M6 9l6 6 6-6",
  // v15
  star: "M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z",
  cart: "M3 4h2.2l2.3 10.5h10.3l2.1-7.5H6.4M9.5 20a1.2 1.2 0 1 0 0-2.4 1.2 1.2 0 0 0 0 2.4zM17 20a1.2 1.2 0 1 0 0-2.4 1.2 1.2 0 0 0 0 2.4z",
  pot: "M4 10h16v5.5a4.5 4.5 0 0 1-4.5 4.5h-7A4.5 4.5 0 0 1 4 15.5zM2 10h20M9 6.5c0-1.2 1.2-1.3 1.2-2.5M14 6.5c0-1.2 1.2-1.3 1.2-2.5",
  repeat: "M17 2.5l3 3-3 3M4 11.5v-2a4 4 0 0 1 4-4h12M7 21.5l-3-3 3-3M20 12.5v2a4 4 0 0 1-4 4H4",
  sun: "M12 2.5v2M12 19.5v2M4.6 4.6L6 6M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4M12 7.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9z",
  zap: "M13 2.5L4.5 13.5H11l-1 8 8.5-11H12z",
  moon: "M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z",
  clock: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7.5V12l3 2",
  // v97
  bell: "M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15zM10 21h4", bellOff: "M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15zM10 21h4M4 3.5l16.5 17",
  dumbbell: "M6.5 7v10M17.5 7v10M3.5 9.5v5M20.5 9.5v5M6.5 12h11", drop: "M12 3.5c3 3.8 5.8 6.9 5.8 10.4a5.8 5.8 0 0 1-11.6 0c0-3.5 2.8-6.6 5.8-10.4z",
  scale: "M5 4h14a1.5 1.5 0 0 1 1.5 1.5v13A1.5 1.5 0 0 1 19 20H5a1.5 1.5 0 0 1-1.5-1.5v-13A1.5 1.5 0 0 1 5 4zM7.5 9.5a6.4 6.4 0 0 1 9 0M12 11.5l1.6-2.4",
  list: "M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01", import: "M12 3v12M7 10l5 5 5-5M5 14v6h14v-6"
};
function svgI(name, size = 20, sw = 2) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICON[name]}"></path></svg>`;
}

function setGymView(v) {
  const prev = state.gymView;
  state.gymView = GYM_VIEWS.some(x => x[0] === v) ? v : "today";
  if (prev !== state.gymView && state.gymView === "library" && typeof animBodyMapArmNext === "function") animBodyMapArmNext();   /* v80 ANİM: kas haritası */
  window.scrollTo(0, 0);
  animNavLine(renderAll);   // v103 ANİM: alt sekme çizgisi
  if (prev !== state.gymView && typeof animGymViewIn === "function") animGymViewIn();   // v57 ANİM: sekme geçişi
}
function startWorkout() {
  state.gymActive = true;
  state.gymView = "today";
  { const i = state.workoutDays.indexOf(workoutDay()); if (workoutInProgress() && i >= 0) state.activeWorkoutDayIdx = i; }   // Programım'da başka gün seçilmişse de süren antrenman açılır
  // v98: başlatılıp hiç set yapılmadan bırakılmış eski antrenmanın saati kalmasın (süre "26:10:00" görünüyordu)
  if (!state.workoutStartedAt || (!workoutInProgress() && Date.now() - state.workoutStartedAt > MAX_WORKOUT_MIN * 60000)) state.workoutStartedAt = Date.now();
  window.scrollTo(0, 0);
  renderAll();
  animGymPush(1);
}
// v103 ANİM: antrenmana giriş / çıkış. Üstte sabit duran satır kaymaz, yalnız içerik kayar
function animGymPush(dir) { animPush([...$("gymRoot").children].filter(c => c.tagName !== "NAV" && getComputedStyle(c).position !== "sticky"), dir); }
function dayChipName(name) { const a = name.split(":")[0], m = name.match(/ \(\d+\)$/); return m && !a.endsWith(m[0]) ? a + m[0] : a; }   // v97: "1. GÜN: Üst (2)" → "1. GÜN (2)", iki aynı düğme olmasın
function exitActiveWorkout() { state.gymActive = false; window.scrollTo(0, 0); renderAll(); animGymPush(-1); }

function gymSubNav() {
  return `<nav class="gym-subnav flex gap-6 border-b border-[var(--t-line)] -mx-0.5 px-0.5 overflow-x-auto no-scrollbar" aria-label="${t("Antrenman bölümleri")}">
    ${GYM_VIEWS.map(([k, l]) => `<button onclick="setGymView('${k}')" ${state.gymView === k ? 'aria-current="page"' : ""} class="shrink-0 h-11 min-w-[44px] text-[15px] ${state.gymView === k ? "font-extrabold text-[var(--t-text)] border-b-2 border-[var(--t-acc-text)] -mb-px" : "font-medium t-muted"}">${t(l)}</button>`).join("")}
  </nav>`;
}

function estimateMinutes(day) {
  if (!day.exercises.length) return 0;
  let sec = 0;
  day.exercises.forEach(ex => {
    if (ex.kind === "cardio") ex.sets.forEach(r => { sec += num(r.min) * 60; });
    else ex.sets.forEach(s => { const r = num(ex.rest ?? state.settings.restSec, 90); sec += isWarmSet(s) ? 30 + Math.min(r, 60) : (ex.kind === "time" ? num(s.sec, 40) : 40) + r; });
  });
  return Math.max(5, Math.round(sec / 60 / 5) * 5);
}

// v103: hareketsiz gün. Örnek program yalnız hiçbir günde hareket yokken önerilir (var olan programın yerine geçmez).
function noExercisesYet() { return state.workoutDays.every(d => !d.exercises.length); }
function emptyDayHtml() {
  const sample = noExercisesYet();
  return `<div data-empty-day class="space-y-3">
      <p class="text-[14px] t-muted leading-snug">${t(sample ? "Bu günde henüz hareket yok. Kendi hareketlerini seç ya da hazır bir örnekle başla." : "Bu günde henüz hareket yok.")}</p>
      <button onclick="openExercisePicker()" class="t-btn w-full h-14 rounded-2xl text-[17px] flex items-center justify-center gap-2">${svgI("plus", 20, 2.6)}${t("İlk hareketini ekle")}</button>
      ${sample ? `<button onclick="startSampleProgram()" data-sample-prog class="t-btn-outline w-full min-h-[48px] rounded-2xl text-[15px]">${t("Örnek programla başla")}</button>
      <p class="text-[13px] t-dim text-center [text-wrap:balance]">${t("3 gün, tüm vücut. İstediğin gibi değiştirirsin.")}</p>` : ""}</div>`;
}
function startSampleProgram() {
  if (!noExercisesYet() || workoutInProgress()) return;
  snapshot();
  state.workoutDays = samplePrograms("new");
  state.activeWorkoutDayIdx = 0;
  renderAll();
  offerUndo(t("3 günlük örnek program eklendi"));
}
function gymTodayHtml() {
  const day = workoutInProgress() ? workoutDay() : activeDay();
  const nIdx = nextDayIdx();
  const ws = weekStart();
  const tKey = todayStr();
  const doneDays = {};
  state.workoutLogs.forEach(l => { if (l.ts) doneDays[todayStr(new Date(l.ts))] = true; });
  const names = [t("PZT|gün"), t("SAL|gün"), t("ÇAR|gün"), t("PER|gün"), t("CUM|gün"), t("CMT|gün"), t("PAZ|gün")];
  const strip = names.map((n, i) => {
    const d = new Date(ws + i * DAY_MS + 12 * 3600000);
    const k = todayStr(d), today = k === tKey, done = doneDays[k];
    return `<div class="h-16 rounded-2xl flex flex-col items-center justify-center gap-0.5 ${today ? "bg-[var(--t-acc)] text-[var(--t-on-acc)]" : "bg-[var(--t-surface)] " + (done ? "text-[var(--t-text)]" : "t-muted")}">
      <span class="text-[12px] font-semibold tracking-wide">${n}</span>
      <span class="t-display text-xl leading-none">${d.getDate()}</span>
      <span class="w-1.5 h-1.5 rounded-full ${today ? (done ? "bg-[var(--t-on-acc)]" : "") : (done ? "bg-[var(--t-acc)]" : "")}"></span>
    </div>`;
  }).join("");

  const sets = day.exercises.reduce((a, e) => a + workSets(e).length, 0);
  const muscles = [...new Set(day.exercises.map(muscleOf).filter(Boolean))].slice(0, 4);
  const inProg = workoutInProgress();
  const weekLogs = state.workoutLogs.filter(l => l.ts && l.ts >= ws);
  const wVol = weekLogs.reduce((a, l) => a + num(l.volume), 0);
  const wMin = weekLogs.reduce((a, l) => a + num(l.durationMin), 0);
  const last = state.workoutLogs[state.workoutLogs.length - 1];
  const dayChips = state.workoutDays.map((d, i) => `<button onclick="selectWorkoutDay(${i})" class="shrink-0 h-11 px-3.5 rounded-full text-[13px] ${i === state.activeWorkoutDayIdx ? "bg-[var(--t-text)] text-[var(--t-bg)] font-bold" : "bg-[var(--t-elev)] text-[var(--t-text2)] font-semibold"}">${esc(dayChipName(d.name))}${i === nIdx ? ' <span class="t-accent">•</span>' : ""}</button>`).join("");

  return `
    <div class="grid grid-cols-7 gap-1.5">${strip}</div>
    ${watchCardHtml()}
    <div class="t-card rounded-[22px] p-5 space-y-3.5">
      <div class="t-label ${inProg ? "" : "t-accent"}" style="${inProg ? "" : "color:var(--t-acc-text)"}">${inProg ? t("DEVAM EDEN ANTRENMAN") : state.activeWorkoutDayIdx === nIdx ? t("SIRADAKİ ANTRENMAN") : t("SEÇİLİ ANTRENMAN")}</div>
      <div class="t-display text-[34px] leading-none uppercase">${esc(day.name)}</div>
      ${day.exercises.length ? `<div class="flex gap-4 t-muted text-sm">
        <span><b class="text-[var(--t-text)]">${day.exercises.length}</b> ${tn(day.exercises.length, "hareket|antrenman")}</span><span><b class="text-[var(--t-text)]">${sets}</b> ${tn(sets, "set|sayı")}</span><span>~<b class="text-[var(--t-text)]">${estimateMinutes(day)}</b> ${t("dk")}</span>
      </div>` : ""}
      ${muscles.length ? `<div class="flex flex-wrap gap-1.5">${muscles.map(m => `<span class="t-chip">${esc(muscleL(m))}</span>`).join("")}</div>` : ""}
      ${state.workoutDays.length > 1 && !inProg ? `<div class="flex gap-1.5 overflow-x-auto no-scrollbar -mx-1 px-1">${dayChips}</div>` : ""}
      ${day.exercises.length ? `<button onclick="startWorkout()" class="t-btn w-full h-14 rounded-2xl text-[17px] flex items-center justify-center gap-2.5">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="${ICON.play}"></path></svg>${inProg ? t("Antrenmana Devam Et") : t("Antrenmanı Başlat")}
      </button>` : emptyDayHtml()}
    </div>
    ${warmupCardHtml(day, inProg)}
    <div class="space-y-2.5">
      <div class="t-label">${t("BU HAFTA")}</div>
      <div class="grid grid-cols-3 gap-2">
        <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Antrenman|sayı")}</div><div class="t-display text-[26px]">${weekLogs.length}<span class="t-dim text-lg">/${state.workoutDays.length}</span></div></div>
        <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Tonaj")}</div><div class="t-display text-[26px]">${fmtNum(wRaw(wVol) / 1000)}<span class="t-dim text-lg"> ${isImperial() ? t("bin lb") : t("t|ton")}</span></div></div>
        <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Süre")}</div><div class="t-display text-[26px]">${Math.floor(wMin / 60)}:${String(Math.round(wMin % 60)).padStart(2, "0")}<span class="t-dim text-lg"> ${t("sa")}</span></div></div>
      </div>
      ${last ? `<button onclick="setGymView('history')" class="t-card-flat w-full min-h-[60px] rounded-2xl px-3.5 flex items-center justify-between text-left">
        <span class="flex flex-col gap-0.5"><span class="text-xs t-muted">${t("Son antrenman · {date}", { date: esc(last.ts ? fmtDate(last.ts) : last.date) })}</span><span class="text-[15px] font-semibold">${esc(last.dayName)}${num(last.durationMin) ? " · " + fmtMinutes(num(last.durationMin)) : ""}</span></span>
        <span class="t-dim">${svgI("chevR")}</span></button>` : ""}
    </div>`;
}

// v23: Set zorluğu (isteğe bağlı). 1 Kolay · 2 Orta · 3 Zor · 4 Tükeniş (son tekrarda başka tekrar kalmadı)
function setEffort(exIdx, sIdx, v) {
  const ex = activeDay().exercises[exIdx];
  const s = ex && ex.sets[sIdx];
  if (!s || !s.done || !EFFORT_LABELS[v]) return;
  if (s.e === v) delete s.e; else s.e = v;
  tapGuardArm();   // soru kapanınca aynı yere "Atla" geliyor; çift dokunuş dinlenmeyi kapatmasın
  renderAll();
  animEffLabel(exIdx, sIdx);   // v103 ANİM
}
// v103: soru dinlenme çubuğunda (46-set-girisi.js effAskPaint) ve set penceresinde; satır arasına girip ✓ düğmelerini kaydırmaz
function effortRowHtml(exIdx, s, i, no, close) {
  return `<div class="space-y-1.5" data-effort-row="${exIdx}-${i}">
      <div class="flex items-center justify-between gap-2 min-h-[20px]"><div class="text-[13px] t-muted">${t("{n}. set nasıl geçti? <span class=\"t-dim\">(isteğe bağlı)</span>", { n: no })}</div>${close || ""}</div>
      <div class="grid grid-cols-4 gap-1.5" role="group" aria-label="${t("{n}. set zorluğu", { n: no })}">
        ${[1, 2, 3, 4].map(v => `<button onclick="setEffort(${exIdx}, ${i}, ${v})" aria-pressed="${s.e === v}" class="eff-btn h-11 rounded-xl text-[13px] ${s.e === v ? "font-extrabold text-black" : "font-semibold bg-[var(--t-elev)] text-[var(--t-text2)]"}" ${s.e === v ? `style="background:${EFFORT_COLORS[v]}"` : ""}>${effortL(v)}</button>`).join("")}
      </div>
    </div>`;
}
// Set satırları
function setRowHtml(ex, exIdx, s, i, ptr, prev) {
  const isNext = ptr && ptr.e === exIdx && ptr.s === i;
  const swipe = html => swipeRowHtml(ex, exIdx, i, html);   // v96: sola kaydırınca Sil
  const rowCls = s.done ? "bg-[var(--t-panel)]" : isNext ? "bg-[var(--t-elev0)] ring-[1.5px] ring-[var(--t-acc-text)] ring-inset" : "";
  const check = `<button onclick="toggleSetDone(${exIdx}, ${i})" aria-pressed="${!!s.done}" aria-label="${t("Seti tamamla")}" class="w-11 h-11 rounded-xl flex items-center justify-center ${s.done ? "bg-[var(--t-acc)] text-[var(--t-on-acc)]" : "border-[1.5px] border-[var(--t-faint)] t-muted"}">${svgI("check", 22, 2.6)}</button>`;
  if (ex.kind === "cardio") {
    return swipe(`<div class="sw-row rounded-2xl p-2.5 space-y-2 ${rowCls}">
      <div class="flex items-center justify-between"><span class="text-xs font-bold t-muted">${ex.sets.length > 1 ? t("{n}. BÖLÜM", { n: i + 1 }) : t("KARDİYO")}</span>${check}</div>
      <div class="grid grid-cols-3 gap-2">
        <label class="block"><span class="block text-[12px] t-muted mb-1">${t("Süre (dk)")}</span><input type="text" inputmode="decimal" data-ghost data-fk="c-${exIdx}-${i}-min" value="${esc(s.min === "" ? "" : fmtNum(num(s.min)))}" onchange="updateSetData(${exIdx}, ${i}, 'min', this.value)" class="t-input w-full" /></label>
        <label class="block"><span class="block text-[12px] t-muted mb-1">${t("Mesafe (km)")}</span><input type="text" inputmode="decimal" placeholder="—" data-fk="c-${exIdx}-${i}-km" value="${esc(s.km === "" || s.km == null ? "" : fmtKg(num(s.km)))}" onchange="updateSetData(${exIdx}, ${i}, 'km', this.value)" class="t-input w-full" /></label>
        <label class="block"><span class="block text-[12px] t-muted mb-1">${t("Eğim/Seviye")}</span><input type="text" placeholder="—" data-fk="c-${exIdx}-${i}-lvl" value="${esc(s.lvl || "")}" onchange="updateSetData(${exIdx}, ${i}, 'lvl', this.value)" class="t-input w-full" /></label>
      </div>
    </div>`);
  }
  if (ex.kind === "time") {
    return swipe(`<div class="sw-row grid items-center gap-2 h-14 px-1 rounded-2xl ${rowCls}" style="grid-template-columns: 40px minmax(0,1fr) 84px 44px">
      <span class="t-display text-[22px] text-center ${s.done || isNext ? "text-[var(--t-text)]" : "t-dim"}">${i + 1}</span>
      <span class="flex items-center gap-1.5"><input type="text" inputmode="numeric" data-ghost data-fk="t-${exIdx}-${i}" aria-label="${esc(t("Set {n}", { n: String(i + 1) }) + ", " + t("sn"))}" value="${num(s.sec)}" onchange="updateSetData(${exIdx}, ${i}, 'sec', this.value)" class="t-input w-20" /><span class="text-xs t-muted">${t("sn")}</span></span>
      <button onclick="startSetTimer(${exIdx}, ${i})" class="t-btn-ghost h-11 rounded-xl text-[13px] flex items-center justify-center gap-1">${svgI("play", 14)}${t("Başlat")}</button>
      ${check}
    </div>`);
  }
  const effLbl = s.done && EFFORT_LABELS[s.e] ? `<span data-eff class="block font-sans text-[11px] font-bold leading-none mt-0.5" style="color:var(--eff-${s.e})">${effortL(s.e)}</span>` : "";
  const nm = setNameL(ex, i), kb0 = kgBox(ex, i), rf = setRepsFill(ex, i);
  return swipe(`<div class="sw-row rounded-2xl ${rowCls}"><div class="grid items-center gap-1.5 h-14 px-1" style="grid-template-columns: ${SET_COLS}">
    ${setBadgeHtml(ex, exIdx, s, i, s.done || isNext, effLbl)}
    ${prevCellHtml(exIdx, s, i, prev, nm, canBodyweight(ex))}
    <input type="text" inputmode="decimal" aria-label="${esc(t("{set}: kilo", { set: nm }))}" data-ghost data-fk="w-${exIdx}-${i}-kg" value="${esc(kb0.v)}" placeholder="${esc(kb0.ph)}" onchange="updateSetData(${exIdx}, ${i}, 'kg', this.value)" class="t-input w-full ${kb0.cls}" />
    <input type="text" inputmode="numeric" aria-label="${esc(t("{set}: tekrar", { set: nm }))}" data-ghost data-fk="w-${exIdx}-${i}-reps" value="${rf ? "" : num(s.reps)}" placeholder="${rf || ""}" onchange="updateSetData(${exIdx}, ${i}, 'reps', this.value)" class="t-input w-full ${rf ? "kg-son" : ""}" />
    ${check}
  </div></div>`);
}

function gymActiveHtml() {
  const day = activeDay();
  const ptr = nextSetPtr(day);
  const total = day.exercises.length;
  const ssI = ssInfo(day);   // v75
  const cards = day.exercises.map((ex, exIdx) => {
    const ssg = ssI[exIdx];
    const hist = historyFor(ex.name);
    const last = hist[hist.length - 1];
    const eq = equipOf(ex);
    const allDone = ex.sets.length && ex.sets.every(s => s.done);
    const prevOf = i => prevSetOf(ex, last, i);   // v96: ısınma ısınmayla, çalışma seti çalışma setiyle
    const head = ex.kind === "weight"
      ? `<div class="grid gap-1.5 px-1 text-[12px] font-bold tracking-wider t-dim" style="grid-template-columns: ${SET_COLS}"><span class="text-center">${t("SET")}</span><span class="set-prev-h truncate">${t("ÖNCEKİ")}</span><span class="text-center">${isImperial() ? "LB" : t("KG")}</span><span class="text-center">${t("TEKRAR")}</span><span></span></div>`
      : ex.kind === "time" ? `<div class="grid gap-2 px-1 text-[12px] font-bold tracking-wider t-dim" style="grid-template-columns: 40px minmax(0,1fr) 84px 44px"><span class="text-center">${t("SET")}</span><span>${t("SÜRE")}</span><span></span><span></span></div>` : "";
    return `
      <div id="exCard_${exIdx}" class="t-card rounded-[22px] p-4 space-y-3" style="scroll-margin-top: 9rem;${ssg ? " box-shadow: inset 4px 0 0 var(--t-acc);" : ""}"${ssg ? ` data-ss="${ssg.letter}"` : ""}>
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0 space-y-1.5">
            ${ssg ? `<div data-ss-label class="text-[12px] font-bold tracking-wider" style="color:var(--t-acc-text)">${ssLabel(ssg)} · ${ssg.pos + 1}/${ssg.size}</div><div data-ss-next class="text-[12px] t-muted line-clamp-2">${ssg.pos + 1 < ssg.size ? t("Sonra dinlenmeden: {ad}", { ad: esc(exNameL(day.exercises[exIdx + 1].name)) }) : t("Sonra dinlen")}</div>` : ""}
            <div class="t-label">${t("HAREKET {n} / {total}", { n: exIdx + 1, total })}${allDone ? ` <span class="t-accent" data-ex-done>· ${t("TAMAMLANDI")}</span>` : ""}</div>
            <div class="text-[21px] font-bold leading-tight">${esc(exNameL(ex.name))}</div>
            <div class="flex flex-wrap gap-1.5">
              ${ex.targetInfo ? `<span class="t-chip-accent">${esc(targetL(ex.targetInfo))}</span>` : ""}
              ${muscleOf(ex) ? `<span class="t-chip">${esc(muscleL(muscleOf(ex)))}</span>` : ""}
              ${eq && eq !== "plates" ? `<span class="t-chip">${equipL(eq, true)}</span>` : ""}
              ${ex.kind !== "weight" ? `<span class="t-chip">${ex.kind === "cardio" ? t("Kardiyo") : t("Süreli")}</span>` : ""}
            </div>
          </div>
          ${exImgSrc(ex.name) ? `<button data-ex-img data-ex-thumb="${exIdx}" onclick="openExSheet(+this.dataset.exThumb)" aria-label="${esc(t("{ad} görseli", { ad: exNameL(ex.name) }))}" class="ex-thumb shrink-0 w-[78px] h-11 -mr-1">${exImgTag(ex.name, "w-full h-full object-contain")}</button>` : ""}
          <button onclick="openExSheet(${exIdx})" aria-label="${t("Hareket seçenekleri")}" class="w-11 h-11 shrink-0 rounded-[14px] bg-[var(--t-elev)] flex items-center justify-center">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="5" cy="12" r="1.9"></circle><circle cx="12" cy="12" r="1.9"></circle><circle cx="19" cy="12" r="1.9"></circle></svg>
          </button>
        </div>
        ${last ? `<div class="text-[13px] t-muted">${t("Geçen sefer ({date}):", { date: fmtDate(last.ts) })} <span class="text-[var(--t-text2)] font-semibold">${esc(sessionSummary(last, canBodyweight(ex)))}</span></div>` : ""}
        <div id="exRight_${exIdx}" class="text-[12px] t-dim" style="min-height:1.5em">${esc(exRightText(ex))}</div>
        ${(ptr && ptr.e === exIdx) || ex.sets.some(s => s.done) ? levelsAskHtml(ex, exIdx) : ""}
        ${suggestionHtml(ex, exIdx)}
        <input type="text" value="${esc(exNote(ex.name))}" maxlength="300" aria-label="${t("Hareket notu")}" placeholder="${t("Not ekle (koltuk ayarı, tutuş...)")}" onchange="updateExerciseNote(${exIdx}, this.value)" class="t-note w-full text-[13px]" />
        ${head}
        <div class="space-y-1.5">${ex.sets.map((s, i) => setRowHtml(ex, exIdx, s, i, ptr, prevOf(i))).join("")}</div>
        <div class="flex gap-2">
          <button onclick="addSetToExercise(${exIdx})" class="flex-1 min-w-0 h-11 rounded-[14px] border-[1.5px] border-dashed border-[var(--t-line)] t-muted text-sm font-semibold">${ex.kind === "cardio" ? t("+ Bölüm ekle") : t("+ Set ekle")}</button>
          ${ex.kind === "weight" && !workSets(ex).some(s => s.done) ? `<button onclick="quickWarmup(${exIdx})" data-warm-add="${exIdx}" class="flex-1 min-w-0 h-11 rounded-[14px] border-[1.5px] border-dashed border-[var(--t-line)] t-muted text-sm font-semibold flex items-center justify-center gap-1.5"><span class="text-[var(--t-warn-icon)]">${svgI("flame", 16, 2.2)}</span>${t("+ Isınma")}</button>` : ""}
        </div>
      </div>`;
  }).join("");

  return `
    <div class="flex items-center justify-between gap-2">
      <button onclick="exitActiveWorkout()" aria-label="${t("Antrenman özetine dön")}" class="w-11 h-11 rounded-full bg-[var(--t-surface)] flex items-center justify-center">${svgI("chevL", 22)}</button>
      <div class="flex flex-col items-center min-w-0">
        <div class="t-display text-xl leading-none uppercase truncate max-w-[220px]">${esc(day.name)}</div>
        <div class="text-xs t-muted tabular-nums mt-1"><span id="gymElapsed">00:00</span> · <span id="gymProgText">${tn(0, "{d}/{n} set", { d: 0 })}</span></div>
      </div>
      <button onclick="finishAndLogWorkout()" class="t-btn-outline h-11 px-4 rounded-full text-sm">${t("Bitir")}</button>
    </div>
    <div class="h-1 rounded-full bg-[var(--t-elev)] overflow-hidden"><div id="gymProgBar" class="h-full bg-[var(--t-acc)]" style="width:0%"></div></div>
    ${watchCardHtml()}
    ${cards || `<div class="t-card rounded-[22px] p-6 text-center text-sm t-muted">${t("Bu günde hareket yok. {prog} sekmesinden ekleyebilirsin.", { prog: `<button onclick="exitActiveWorkout(); setGymView('program')" class="t-accent font-semibold underline" style="color:var(--t-acc-text)">${t("Programım")}</button>` })}</div>`}
    <button onclick="finishAndLogWorkout()" class="t-btn w-full min-h-[56px] py-2 px-3 leading-tight rounded-2xl text-[16px]">${t("✓ Antrenmanı Bitir ve Kaydet")}</button>
    <button onclick="uncheckAllSets()" class="t-btn-ghost w-full h-11 rounded-xl text-sm">${t("Tikleri sıfırla")}</button>`;
}
function exRightText(ex) {
  if (ex.kind === "cardio") {
    const ct = cardioTotals(ex.sets, false);
    const pace = paceText(ct.min, ct.km);
    return `${t("Toplam {n} dk", { n: ct.min })}${ct.km > 0 ? " · " + fmtKg(ct.km) + " km" : ""}${pace ? " · " + pace : ""}`;
  }
  if (ex.kind === "time") return `${t("Toplam {n} sn", { n: String(ex.sets.reduce((a, s) => a + num(s.sec), 0)) })}${ex.rest ? " · " + t("dinlenme {n} sn", { n: String(ex.rest) }) : ""}`;
  let vol = 0, best = 0;
  workSets(ex).forEach(s => { vol += num(s.kg) * num(s.reps); best = Math.max(best, e1rm(s.kg, s.reps)); });
  const lv = usesLevels(ex) ? levelsSummary(ex) : "";
  if (best <= 0 && vol <= 0) return lv ? t("Kademe: {lv}", { lv }) : "";   // v32: kilo girilmeden "~0 kg" gösterme
  return `${wTxt(t("Tahmini 1RM ~{best} kg · Tonaj {vol} kg", { best: String(Math.round(wRaw(best))), vol: Math.round(wRaw(vol)).toLocaleString(locale()) }))}${lv ? " · " + t("Kademe: {lv}", { lv }) : ""}`;
}

function gymProgramHtml() {
  const day = activeDay();
  const nIdx = nextDayIdx();
  const chips = state.workoutDays.map((d, i) => `<button onclick="selectWorkoutDay(${i})" data-day-chip="${i}" class="shrink-0 h-11 px-4 rounded-full text-[13px] ${i === state.activeWorkoutDayIdx ? "bg-[var(--t-text)] text-[var(--t-bg)] font-bold" : "bg-[var(--t-surface)] border border-[var(--t-line)] text-[var(--t-text2)] font-semibold"}">${esc(d.name)}${i === nIdx ? ` <span class="text-[11px] font-bold" style="${i === state.activeWorkoutDayIdx ? "color:inherit;opacity:.8" : "color:var(--t-acc-text)"}">${t("SIRADA")}</span>` : ""}</button>`).join("");
  const ssI = ssInfo(day);   // v75
  const rows = day.exercises.map((ex, i) => {
    const eq = equipOf(ex);
    const ssg = ssI[i];
    const meta = [targetL(ex.targetInfo), muscleL(muscleOf(ex)), eq ? equipL(eq, true) : (ex.kind === "cardio" ? t("Kardiyo") : t("Süreli"))].filter(Boolean).join(" · ");
    const lvWarn = usesLevels(ex) && !ex.levels ? `<span class="text-[12px] text-[var(--t-warn-mid)]">${t("Kademe tanımlı değil")}</span>` : usesLevels(ex) ? `<span class="text-[12px] t-dim">${t("Kademe: {lv}", { lv: esc(levelsSummary(ex)) })}</span>` : "";
    return `<div data-ex-row="${i}" class="t-card-flat rounded-2xl min-h-[64px] pl-1 pr-1.5 py-2 flex items-center gap-2"${ssg ? ` data-ss="${ssg.letter}" style="box-shadow: inset 4px 0 0 var(--t-acc)"` : ""}>
      ${day.exercises.length > 1 ? `<button class="drag-handle w-11 h-11 shrink-0 rounded-xl flex items-center justify-center t-dim" data-exidx="${i}" aria-label="${t("{name} hareketini sürükleyerek taşı", { name: esc(exNameL(ex.name)) })}" style="touch-action: none; cursor: grab;">${svgI("grip", 22, 2.4)}</button>` : `<span class="w-3"></span>`}
      <span class="t-display text-xl t-dim w-6 text-center">${i + 1}</span>
      <span class="flex-1 min-w-0 flex flex-col gap-0.5">${ssg ? `<span data-ss-label class="text-[11px] font-bold tracking-wider" style="color:var(--t-acc-text)">${ssLabel(ssg)} · ${ssg.pos + 1}/${ssg.size}</span>` : ""}<span class="text-[15px] font-semibold line-clamp-2 leading-snug">${esc(exNameL(ex.name))}</span><span class="text-xs t-muted truncate">${esc(meta)}</span>${exNoteLine(ex.name)}${lvWarn}</span>
      <button onclick="openExSheet(${i})" aria-label="${t("{name} seçenekleri", { name: esc(exNameL(ex.name)) })}" class="w-11 h-11 shrink-0 rounded-xl flex items-center justify-center t-muted">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="5" cy="12" r="1.9"></circle><circle cx="12" cy="12" r="1.9"></circle><circle cx="19" cy="12" r="1.9"></circle></svg>
      </button>
    </div>`;
  }).join("");
  return `
    <div class="flex gap-2 overflow-x-auto no-scrollbar -mx-1 px-1">${chips}</div>
    <div class="grid grid-cols-2 gap-2">
      <button onclick="addWorkoutDay()" class="t-btn-ghost h-11 rounded-xl text-[13px]">${t("+ Yeni gün")}</button>
      <button onclick="copyWorkoutDay()" data-copy-day class="t-btn-ghost h-11 rounded-xl text-[13px]">${t("Günü kopyala")}</button>
      <button onclick="renameWorkoutDay()" class="t-btn-ghost h-11 rounded-xl text-[13px]">${t("Adlandır")}</button>
      <button onclick="deleteWorkoutDay()" class="t-btn-ghost h-11 rounded-xl text-[13px]" style="color:var(--t-danger-text)">${t("Günü sil")}</button>
    </div>
    <div class="space-y-2">
      <div class="flex items-baseline justify-between"><span class="t-label">${t("HAREKETLER")}</span><span class="text-xs t-dim">${day.exercises.length ? tn(day.exercises.length, "{n} hareket · ~{min} dk", { min: estimateMinutes(day) }) : tn(0, "{n} hareket")}</span></div>
      ${day.exercises.length > 1 ? `<div class="text-xs t-dim">${t("Sırayı değiştirmek için soldaki tutamacı basılı tutup sürükle.")}</div>` : ""}
      <div id="progExList" class="space-y-2">${rows || `<div class="t-card-flat rounded-2xl p-6 text-center text-sm t-muted">${t("Bu günde henüz hareket yok.")}</div>`}</div>
    </div>
    <div class="grid grid-cols-2 gap-2">
      <button onclick="openExercisePicker()" class="t-btn min-h-[48px] px-2 py-1.5 leading-tight rounded-xl text-[14px]">${t("+ Kütüphaneden ekle")}</button>
      <button onclick="openExerciseModal({ name: '', kind: 'weight' })" class="t-btn-outline min-h-[48px] px-2 py-1.5 leading-tight rounded-xl text-[14px]">${t("Özel hareket")}</button>
    </div>
    ${day.exercises.length ? `<button onclick="startWorkout()" class="t-btn-ghost w-full h-12 rounded-xl text-[14px] flex items-center justify-center gap-2">${svgI("play", 16)} ${t("Bu antrenmanı başlat")}</button>` : ""}
    ${progEndHtml()}`;
}

// --- Vücut haritası ---
// v68: 3D harita (32-kas-harita.js) canvas'ı. Eski BODY_POLYS / anatomy.jpg kaldırıldı.
function libMapOpts() {
  const range = state.libRange === "today" || state.libRange === "program" ? state.libRange : "week";
  return { theme: themeIsLight() ? "light" : "dark", scale: range === "today" ? "session" : "week", selected: MUSCLES.includes(state.libMuscle) ? state.libMuscle : null };
}
let bodyMapGen = 0;
async function drawBodyMap(counts) {
  const gen = ++bodyMapGen;
  let map = null;
  try { map = await paintMuscleMap3d(counts, libMapOpts()); } catch (e) { map = null; }   // v72: çizim hatası ekranı bozmasın
  const cv = document.getElementById("bodyMapCv");
  if (gen !== bodyMapGen || !cv) return;   // bu arada yeniden çizildi / ekran değişti
  const box = cv.closest(".t-bodymap");
  if (!map) {   // görsel yüklenemedi (çevrimdışı ilk açılış): harita ve lejant gizli, listeler çalışır
    if (box) box.parentElement.classList.add("hidden");
    const lg = document.querySelector("[data-map-legend]"); if (lg) lg.classList.add("hidden");
    return;
  }
  if (box) box.style.aspectRatio = map.width + " / " + map.height;
  cv.width = map.width; cv.height = map.height;
  /* v80 ANİM: kas haritası — görünüme girince / aralık değişince kaslar sırayla yanar (seçili kas yokken) */
  const arm = typeof animBodyMapArm !== "undefined" && animBodyMapArm && !state.libMuscle;
  if (typeof animBodyMapArm !== "undefined") animBodyMapArm = false;
  try { if (arm && typeof animFinishMap === "function" && await animFinishMap(counts, libMapOpts().theme, cv, map)) return; } catch (e) { /* son hâl aşağıda */ }
  try { cv.getContext("2d").drawImage(map, 0, 0); } catch (e) { /* tuval belleği: harita boş kalır, listeler çalışır */ }
}
function bodyMapTap(ev) {
  const cv = ev.currentTarget, M = muscleMapData;
  if (!M || !cv) return;
  const r = cv.getBoundingClientRect();
  if (!r.width) return;
  const k = M.w / r.width;
  const m = muscleAt(M, (ev.clientX - r.left) * k, (ev.clientY - r.top) * k, 22 * k);   // 22 CSS px: küçük kaslar da parmakla seçilsin
  if (m) selectMuscle(m);
}
function todayMuscleSets() {
  const counts = {};
  MUSCLES.forEach(m => { counts[m] = 0; });
  const t0 = new Date(); t0.setHours(0, 0, 0, 0);
  const fromHist = weeklyMuscleSets(t0.getTime());
  MUSCLES.forEach(m => { counts[m] += fromHist[m] || 0; });
  activeDay().exercises.forEach(ex => addMuscleSets(counts, muscleOf(ex), ex.name, workSets(ex).filter(s => s.done).length));   // v72: yardımcı kaslar yarım
  return counts;
}
// Programın haftalık etkisi: tüm antrenman günlerindeki planlanan setler (her gün haftada bir kez yapılır varsayımıyla).
function programMuscleSets() {
  const counts = {};
  MUSCLES.forEach(m => { counts[m] = 0; });
  state.workoutDays.forEach(d => d.exercises.forEach(ex => {
    if (ex.kind === "cardio") return;
    addMuscleSets(counts, muscleOf(ex), ex.name, workSets(ex).length);   // v72: yardımcı kaslar yarım
  }));
  return counts;
}
function selectMuscle(m) { state.libMuscle = MUSCLES.includes(m) ? m : null; libSearchQ = ""; renderAll(); }
function setLibRange(r) { state.libRange = r === "today" || r === "program" ? r : "week"; if (typeof animBodyMapArmNext === "function") animBodyMapArmNext(); renderAll(); }   /* v80 ANİM: kas haritası */
let libSearchQ = "";

// v73: kütüphane listesi (bölümler, ekipman, favoriler) → 33-kutuphane.js
function onLibSearch(v) { libSearchQ = v; $("libList").innerHTML = libListHtml(); }

function gymLibraryHtml() {
  const range = state.libRange === "today" || state.libRange === "program" ? state.libRange : "week";
  const counts = range === "today" ? todayMuscleSets() : range === "program" ? programMuscleSets() : weeklyMuscleSets(weekStart());
  const sel = MUSCLES.includes(state.libMuscle) ? state.libMuscle : null;
  const minor = m => MINOR_MUSCLES.includes(m);
  // v61/v68: VoiceOver her kası bir kez okur (görsel olarak gizli düğmeler; harita canvas'ı role=img)
  const a11yBtns = MUSCLES.map(m => `<button data-muscle-btn onclick="selectMuscle(${esc(JSON.stringify(m))})" aria-label="${esc(muscleL(m))}" aria-pressed="${m === sel}"></button>`).join("");
  const n = sel ? counts[sel] || 0 : 0;
  // v68: küçük kaslarda ve Bugün görünümünde 10–20 set yorumu yok (yalnız sayı)
  const tag = n === 0 ? t("henüz çalışılmadı") : minor(sel) || range === "today" ? "" : n < 10 ? t("az|yük") : n <= 20 ? t("ideal aralıkta") : t("yüksek hacim");
  const selTag = range === "program" && n === 0 ? t("programında yok") : tag;
  const selLine = (range === "today" ? tn(n, "Bugün <b class=\"text-[var(--t-text)]\">{n} set</b> · {tag}", { tag: selTag })
    : range === "program" ? tn(n, "Programında haftada <b class=\"text-[var(--t-text)]\">{n} set</b> · {tag}", { tag: selTag })
    : tn(n, "Bu hafta <b class=\"text-[var(--t-text)]\">{n} set</b> · {tag}", { tag: selTag })).replace(/ · $/, "");
  const rangeBtn = (k, l) => `<button onclick="setLibRange('${k}')" aria-pressed="${range === k}" class="h-11 rounded-[11px] text-[13px] ${range === k ? "bg-[var(--t-text)] text-[var(--t-bg)] font-bold" : "t-muted font-semibold"}">${l}</button>`;
  const rangeTxt = range === "today" ? t("Bugünkü set sayısına göre") : range === "program" ? t("Programının bir haftada verdiği set sayısı") : t("Bu haftaki set sayısına göre");
  const pTotal = range !== "today" ? Object.values(counts).reduce((a, b) => a + b, 0) : 0;
  // v68: küçük kaslar yalnız set > 0 ise, yorumsuz; Bugün görünümünde yalnız çalışılan kaslar (yorumsuz)
  const rowMuscles = MUSCLES.filter(m => range === "today" ? (counts[m] || 0) > 0 : !minor(m) || (counts[m] || 0) > 0);
  const pRows = rowMuscles.map(m => {
    const c = counts[m] || 0;
    const tg = minor(m) || range === "today" ? "" : c === 0 ? t("yok|yük") : c < 10 ? t("az|yük") : c <= 20 ? t("ideal|yük") : t("yüksek|yük");
    const col = c === 0 ? "#3A3A40" : range === "today" ? "#14D9C6" : c < 10 ? "#3E8F88" : c <= 20 ? "#14D9C6" : "#00FFE5";
    return `<button onclick="selectMuscle(${esc(JSON.stringify(m))})" class="w-full min-h-[44px] flex items-center gap-2.5 text-left">
      <span class="w-[132px] shrink-0 text-[13px] ${m === sel ? "text-[var(--t-text)] font-bold" : "text-[var(--t-text2)]"} ${curLang() === "en" ? "line-clamp-2 leading-tight" : "truncate"}">${esc(muscleL(m))}</span>
      <span class="relative flex-1 h-2.5 rounded-full bg-[var(--t-elev)] overflow-hidden"><span class="absolute inset-y-0 left-0 rounded-full" style="width:${Math.min(100, c / (range === "today" ? 8 : 24) * 100)}%;background:${col}"></span></span>
      <span class="w-[68px] shrink-0 text-right text-[13px]"><b class="text-[var(--t-text)]">${fmtNum(c)}</b>${tg ? ` <span class="t-dim text-[12px]">${tg}</span>` : ""}</span>
    </button>`;
  }).join("");
  // v72: VoiceOver haritayı resim olarak okur: hangi kasların çalıştığını söyler (seçim aşağıdaki gizli kas düğmeleriyle)
  const worked = MUSCLES.filter(m => (counts[m] || 0) > 0).sort((a, b) => counts[b] - counts[a]).map(muscleL);
  const mapAria = worked.length ? t("Kas haritası. Çalışan kaslar: {m}", { m: worked.join(", ") }) : t("Kas haritası. Henüz çalışılan kas yok");
  // v68: lejant haritanın renklerinden (boşta, az, orta, çok)
  const MT = MAP_THEMES[themeIsLight() ? "light" : "dark"], mix = v => "rgb(" + MT.lo.map((x, i) => Math.round(x + (MT.hi[i] - x) * v)).join(",") + ")";
  const legTxt = range === "today" ? ["0", "1–3", "4–7", t("8+ set")] : ["0", "1–9", "10–20", t("20+ set")];
  const legCol = ["rgb(" + MT.idle.join(",") + ")", mix(0), mix(0.5), mix(1)];
  const legend = legTxt.map((x, i) => `<span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-sm" style="background:${legCol[i]}"></span>${x}</span>`).join("");
  return `
    <div class="flex items-center justify-between">
      <div class="flex flex-col"><span class="t-label">${t("KAS YÜKÜ")}</span><span class="text-[13px] text-[var(--t-text2)]">${rangeTxt}</span></div>
    </div>
    <div class="grid grid-cols-3 gap-0.5 bg-[var(--t-surface)] border border-[var(--t-line)] rounded-[14px] p-0.5">${rangeBtn("week", t("Bu hafta"))}${rangeBtn("today", t("Bugün"))}${rangeBtn("program", t("Programım"))}</div>
    <div class="flex justify-center">
      <div class="relative t-bodymap" style="width: min(100%, 340px); aspect-ratio: ${(1 / muscleMapRatio).toFixed(4)};">
        <canvas id="bodyMapCv" onclick="bodyMapTap(event)" class="absolute inset-0 w-full h-full select-none" style="cursor:pointer" role="img" aria-label="${esc(mapAria)}"></canvas>
        <span class="absolute left-2 top-1.5 text-[12px] font-bold tracking-widest t-muted">${t("ÖN")}</span>
        <span class="absolute right-2 top-1.5 text-[12px] font-bold tracking-widest t-muted">${t("ARKA")}</span>
      </div>
    </div>
    <div class="sr-only">${a11yBtns}</div>
    <div data-map-legend class="flex items-center justify-center gap-3.5 text-[12px] t-muted">${legend}</div>
    ${range === "program" ? `<div class="t-card rounded-[18px] px-4 py-3 space-y-0.5">
      <div class="flex items-baseline justify-between pb-1"><span class="t-label">${t("PROGRAMIN HAFTALIK ETKİSİ")}</span><span class="text-xs t-dim">${tn(state.workoutDays.length, "{n} gün")} · ${tn(pTotal, "{n} set")}</span></div>
      ${pRows}
      <p class="text-[12px] t-dim pt-1.5">${t("Her gün haftada bir kez yapılırsa. Kas gelişimi için genel öneri haftada 10–20 set. Her set hareketin ana kasına 1, yardımcı kaslarına yarım sayılır.")}</p>
    </div>` : range === "today" && pRows ? `<div class="t-card rounded-[18px] px-4 py-3 space-y-0.5" data-today-muscles>
      <div class="flex items-baseline justify-between pb-1"><span class="t-label">${t("BUGÜN · KAS BAŞINA SET")}</span></div>
      ${pRows}
    </div>` : range === "week" && pTotal ? `<div class="t-card rounded-[18px] px-4 py-3 space-y-0.5" data-week-muscles>
      <div class="flex items-baseline justify-between pb-1"><span class="t-label">${t("BU HAFTA · KAS BAŞINA SET")}</span><span class="text-xs t-dim">${tn(pTotal, "{n} set")}</span></div>
      ${pRows}
      <p class="text-[12px] t-dim pt-1.5">${t("Pazartesiden bu yana kaydedilen setler; yardımcı kaslara yarım set sayılır. Kas gelişimi için genel öneri haftada 10–20 set.")}</p>
    </div>` : ""}
    ${sel ? `<div class="t-card rounded-[18px] min-h-[64px] px-4 flex items-center justify-between gap-2">
      <span class="flex flex-col gap-0.5"><span class="text-base font-bold">${esc(muscleL(sel))}</span><span class="text-[13px] t-muted">${selLine}</span></span>
      <button onclick="selectMuscle(null)" class="t-btn-ghost h-11 px-3 rounded-xl text-[13px]">${t("Temizle")}</button>
    </div>` : ""}
    <label class="flex items-center gap-2.5 h-12 rounded-[14px] bg-[var(--t-surface)] border border-[var(--t-line)] px-3.5 t-muted">
      ${svgI("search", 18)}
      <span class="sr-only">${t("Hareket ara")}</span>
      <input type="text" data-kb-search enterkeyhint="search" autocorrect="off" autocapitalize="none" spellcheck="false" value="${esc(libSearchQ)}" oninput="onLibSearch(this.value)" placeholder="${t("{n} hareket içinde ara", { n: libAllNames().length })}" class="t-search flex-1 min-w-0" />
    </label>
    <div id="libBrowse" class="space-y-2.5">${libBrowseHtml()}</div>`;
}

let gymHistLimit = 30;   // v85: geçmiş listesi sayfalı (kaydedilmez)
function gymHistMore() { gymHistLimit += 30; renderAll(); }
function gymHistoryHtml() {
  const ws = weekStart();
  const weekLogs = state.workoutLogs.filter(l => l.ts && l.ts >= ws);
  const logs = state.workoutLogs.map((l, i) => ({ l, i })).reverse().slice(0, gymHistLimit);   // v85: "Daha fazla göster" ile +30
  const rows = logs.map(({ l, i }) => `
    <div class="t-card-flat rounded-2xl pl-3.5 pr-1.5 py-2.5 flex flex-wrap items-center gap-x-2">
      <div class="flex-1 min-w-0">
        <div class="text-xs t-muted">${esc(l.ts ? fmtDate(l.ts, true) : l.date)}</div>
        <div class="text-[15px] font-semibold line-clamp-2 leading-snug break-words">${esc(l.dayName)}</div>
      </div>
      <button onclick="openEditLog(${i})" data-edit-log aria-label="${t("Düzelt")}" class="w-11 h-11 rounded-xl flex items-center justify-center t-muted">${svgI("edit", 19)}</button>
      <button onclick="openShareCard(${i})" aria-label="${t("Paylaş")}" class="w-11 h-11 rounded-xl flex items-center justify-center t-muted">${svgI("share", 20)}</button>
      <button onclick="deleteWorkoutLog(${i})" aria-label="${t("Kaydı sil")}" class="w-11 h-11 rounded-xl flex items-center justify-center t-dim">${svgI("trash", 19)}</button>
      <div class="w-full pr-2 text-xs t-muted mt-0.5">
        <span class="whitespace-nowrap">${tn(num(l.sets), "{n} set")}</span> · <span class="whitespace-nowrap">${Math.round(wRaw(num(l.volume))).toLocaleString(locale())} ${wUnit()}</span>
        ${num(l.durationMin) ? ` · <span class="whitespace-nowrap">${fmtMinutes(num(l.durationMin))}</span>` : ""}
        ${num(l.cardioMin) ? ` · <span class="whitespace-nowrap">${t("{n} dk kardiyo", { n: num(l.cardioMin) })}</span>` : ""}
        ${num(l.prs) ? ` · <span class="whitespace-nowrap text-[var(--t-warn-mid)]">${tn(num(l.prs), "{n} rekor")}</span>` : ""}
      </div>
    </div>`).join("");
  return `
    <div class="grid grid-cols-3 gap-2">
      <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Bu hafta")}</div><div class="t-display text-[26px] leading-[1.15]">${weekLogs.length}<span class="t-dim text-lg leading-none"> ${tn(weekLogs.length, "antr.")}</span></div></div>
      <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Tonaj")}</div><div class="t-display text-[26px] leading-[1.15]">${fmtNum(wRaw(weekLogs.reduce((a, l) => a + num(l.volume), 0)) / 1000)}<span class="t-dim text-lg leading-none"> ${isImperial() ? t("bin lb") : t("t|ton")}</span></div></div>
      <div class="t-card-flat rounded-2xl px-3.5 py-3"><div class="text-xs t-muted">${t("Toplam")}</div><div class="t-display text-[26px] leading-[1.15]">${state.workoutLogs.length}<span class="t-dim text-lg leading-none"> ${tn(state.workoutLogs.length, "antr.")}</span></div></div>
    </div>
    <button onclick="openWorkoutCalendar()" data-open-cal class="t-btn-ghost w-full h-11 rounded-xl text-sm flex items-center justify-center gap-2">${svgI("cal", 18)}${t("Takvim")}</button>
    <div id="workoutHistoryList" class="space-y-2">${rows ? rows + (state.workoutLogs.length > gymHistLimit ? `<button onclick="gymHistMore()" data-hist-more class="t-btn-ghost w-full h-11 rounded-xl text-sm">${tn(state.workoutLogs.length - gymHistLimit, "Daha fazla göster ({n} kayıt daha)")}</button>` : "") : `<div class="t-card-flat rounded-2xl p-6 text-center space-y-3"><p class="text-sm t-muted">${t("Henüz kaydedilmiş antrenman yok. Antrenmanı bitirip kaydettiğinde burada listelenir.")}</p><button onclick="setGymView('today')" class="t-btn h-12 px-5 rounded-2xl text-[15px]">${t("Bugünün antrenmanına git")}</button></div>`}</div>
    <button onclick="switchTab('progress')" class="t-btn-ghost w-full min-h-11 px-4 py-2 rounded-xl text-sm">${t("Grafikler ve rekorlar: İlerleme sekmesi")}</button>`;
}

function renderGym() {
  ssCleanAll();   // v75: sıra değişince / silinince süperset grupları düzelir
  if (!GYM_VIEWS.some(x => x[0] === state.gymView)) state.gymView = "today";
  const active = state.gymView === "today" && state.gymActive;
  let html = active ? gymActiveHtml()
    : gymSubNav() + (state.gymView === "program" ? gymProgramHtml() : state.gymView === "library" ? gymLibraryHtml() : state.gymView === "history" ? gymHistoryHtml() : gymTodayHtml());
  const chips = dayChipsAt();
  $("gymRoot").innerHTML = html;
  dayChipsPlace(chips);
  if (!active && state.gymView === "library") {   // v68: 3D kas haritası (çizim asenkron; önbellekte ise aynı karede)
    const r = state.libRange;
    drawBodyMap(r === "today" ? todayMuscleSets() : r === "program" ? programMuscleSets() : weeklyMuscleSets(weekStart()));
  }
  updateActiveProgress();
  if (active) swipeHintOnce();   // v96
  if (active && typeof animSuggIn === "function") animSuggIn();   // v57 ANİM: kilo önerisi (ilk göründüğünde)
}
// v103: gün düğmeleri satırı her çizimde başa sarıyordu, seçilen gün ekranın dışında kalıyordu. Kaydırması korunur, seçili gün ortalanır.
function dayChipOn() { return document.querySelector(`#gymRoot button[onclick="selectWorkoutDay(${state.activeWorkoutDayIdx})"]`); }
function dayChipsAt() {
  const b = document.querySelector('#gymRoot button[onclick^="selectWorkoutDay("]');
  return b && b.offsetParent ? { x: b.parentElement.scrollLeft, view: $("gymRoot").dataset.chipView } : null;
}
function dayChipsPlace(was) {
  const key = state.gymView + "|" + state.activeWorkoutDayIdx + "|" + state.workoutDays.length, on = dayChipOn(), box = on && on.offsetParent ? on.parentElement : null;
  $("gymRoot").dataset.chipView = key;
  if (!box) return;
  const same = was && String(was.view).split("|")[0] === state.gymView;
  if (same) box.scrollLeft = was.x;
  if (same && was.view === key) return;
  const to = Math.max(0, on.offsetLeft - box.offsetLeft - (box.clientWidth - on.offsetWidth) / 2);
  if (same && animOK()) box.scrollTo({ left: to, behavior: "smooth" }); else box.scrollLeft = to;
}
function updateActiveProgress() {
  const progEl = $("gymProgText");
  if (!progEl) return;
  let d = 0, n = 0;
  activeDay().exercises.forEach(ex => workSets(ex).forEach(s => { n++; if (s.done) d++; }));
  progEl.textContent = tn(n, "{d}/{n} set", { d });
  const pct = n ? Math.round(d / n * 100) : 0;
  $("gymProgBar").style.width = pct + "%";
  animBar("gymProgBar", activeDay().id, pct);   // v103 ANİM: çubuk
  const el = $("gymElapsed");
  if (el) el.textContent = state.workoutStartedAt ? fmtDuration(Date.now() - state.workoutStartedAt) : "00:00";
}
setInterval(() => { if (state.activeTab === "gym" && state.gymActive && document.visibilityState === "visible") { const el = $("gymElapsed"); if (el && state.workoutStartedAt) el.textContent = fmtDuration(Date.now() - state.workoutStartedAt); } }, 1000);

// --- v57: ANTRENMAN ÖZETİ (bitişte alttan pencere; kayıt v56 ile aynı, yalnızca gösterim). Değerler kaydedilen
// workoutLogs girdisinden; tonaj birim ayarına göre (wRaw / wUnit). Animasyon kapalıyken de açılır, sayılar anında son hâlde.
function openFinishSummary(li, prList) {
  const log = state.workoutLogs[li];
  if (!log) return;
  document.querySelectorAll('#toastWrap [data-kind="pr"]').forEach(x => x.remove());   // v103: rekor özetin içinde yazıyor
  const vol = Math.round(wRaw(num(log.volume)));
  const stats = [
    { id: "finDur", label: t("Süre"), v: num(log.durationMin), txt: num(log.durationMin) ? fmtMinutes(num(log.durationMin)) : "—", fmt: v => fmtMinutes(v), unit: "" },
    { id: "finVol", label: t("Tonaj"), v: vol, txt: vol.toLocaleString(locale()), fmt: v => Math.round(v).toLocaleString(locale()), unit: wUnit() },
    { id: "finSets", label: t("Tamamlanan set"), v: num(log.sets), txt: String(num(log.sets)), fmt: v => String(Math.round(v)), unit: "" }
  ];
  if (num(log.cardioMin) > 0) stats.push({ id: "finCardio", label: t("Kardiyo"), v: num(log.cardioMin), txt: fmtNum(num(log.cardioMin)), fmt: v => fmtNum(round1(v)), unit: t("dk") });
  stats.push({ id: "finPrs", label: t("Rekor"), v: num(log.prs), txt: String(num(log.prs)), fmt: v => String(Math.round(v)), unit: "" });
  const tiles = stats.map((x, i) => `<div data-fin-stat class="rounded-2xl bg-[var(--w-elev)] px-3.5 py-3 min-w-0 ${stats.length % 2 && i === stats.length - 1 ? "col-span-2" : ""}">
      <div class="text-[12px] font-semibold text-[var(--w-muted)] truncate">${x.label}</div>
      <div class="flex items-baseline gap-1 mt-1 min-w-0"><b id="${x.id}" class="t-display text-[28px] leading-none text-[var(--w-text)] tabular-nums truncate">${esc(x.txt)}</b>${x.unit ? `<span class="text-[13px] text-[var(--w-muted)]">${esc(x.unit)}</span>` : ""}</div>
    </div>`).join("");
  const fMus = shareData(log).muscles, hasMap = Object.keys(fMus).length > 0;   // v68: bitiş özetinde 3D kas haritası
  const prs = (prList || []).map(p => `<div data-fin-pr class="flex items-center gap-2.5 min-h-[44px] border-b border-[var(--w-line)] last:border-0">
      <span data-fin-star class="text-[var(--t-warn-icon)] text-[16px] leading-none" aria-hidden="true">★</span>
      <span class="flex-1 min-w-0 truncate text-[15px] font-semibold text-[var(--w-text)]">${esc(exNameL(p.name))}</span>
      <span class="shrink-0 text-[13px] text-[var(--w-muted)] tabular-nums">${esc(fmtW(p.kg))} × ${p.reps}</span>
    </div>`).join("");
  $("finBody").innerHTML = `
    <div class="w-10 h-1.5 rounded-full bg-[var(--w-line)] mx-auto mb-3"></div>
    <div class="flex items-center gap-3">
      <span data-fin-icon class="w-12 h-12 shrink-0 rounded-full grid place-items-center bg-[rgba(var(--t-acc-rgb),0.15)] text-[var(--w-acc)]">${svgI("check", 26, 2.6)}</span>
      <div class="flex-1 min-w-0">
        <h3 id="finTitle" class="text-[21px] font-extrabold leading-tight text-[var(--w-text)]">${t("Antrenman tamamlandı")}</h3>
        <div class="text-[14px] text-[var(--w-muted)] truncate">${esc(log.dayName || "")}</div>
      </div>
      <button onclick="closeModal('finishModal')" aria-label="${t("Kapat")}" class="w-11 h-11 shrink-0 rounded-full bg-[var(--w-elev)] text-[var(--w-muted)] flex items-center justify-center">${svgI("x", 20, 2.2)}</button>
    </div>
    <div id="finStats" class="grid grid-cols-2 gap-2 mt-4">${tiles}</div>
    ${hasMap ? `<div id="finMapBox" class="mt-3 rounded-2xl bg-[var(--w-elev)] py-3 flex justify-center"><canvas id="finMap" role="img" aria-label="${esc(t("Çalışan kaslar: {m}", { m: Object.keys(fMus).map(muscleL).join(", ") }))}" style="height:200px;aspect-ratio:${(1 / muscleMapRatio).toFixed(4)}"></canvas></div>` : ""}
    ${prs ? `<div id="finPrList" class="mt-3 rounded-2xl bg-[var(--w-elev)] px-3.5 py-1"><div class="text-[12px] font-semibold text-[var(--w-muted)] pt-2.5">${t("Yeni rekorlar")}</div>${prs}</div>` : ""}
    ${typeof mobSuggestData === "function" && mobSuggestData() ? `<button id="finStretch" onclick="finStretchGo()" class="w-full min-h-[52px] mt-3 rounded-2xl bg-[var(--w-elev)] text-[var(--w-text)] text-[15px] font-semibold flex items-center justify-center gap-2"><span style="color:var(--d-lv)">${svgI("play", 16, 2.4)}</span>${t("Esneme önerisi")}</button>` : ""}
    <div class="grid grid-cols-2 gap-2.5 mt-5">
      <button id="finClose" onclick="closeModal('finishModal')" class="h-[52px] rounded-2xl bg-[var(--w-elev)] text-[var(--w-text)] text-[15px] font-bold">${t("Kapat")}</button>
      <button id="finShare" onclick="closeModal('finishModal'); openShareCard(${li}, ${esc(JSON.stringify(log.id || ""))})" class="w-btn h-[52px] rounded-2xl text-[15px]">${t("Paylaş")}</button>
    </div>`;
  openModal("finishModal");
  if (typeof animFinishIn === "function") animFinishIn(stats);   // v57 ANİM: antrenman özeti
  if (hasMap) drawFinishMap(fMus);
}
// v68: harita EKRAN çözünürlüğünde (200 CSS px yükseklik × piksel oranı) çizilir — tam boy (900 px) kare kare
// boyamak iPhone tuval belleğini doldurur. Animasyon açıksa (animFinishMap) kaslar çoktan aza sırayla yanar.
async function drawFinishMap(mus) {
  const theme = themeIsLight() ? "light" : "dark";
  let fin = null;
  try { fin = await paintMuscleMap3d(mus, { theme, scale: "session" }); } catch (e) { fin = null; }
  const cv = document.getElementById("finMap");
  if (!cv) return;
  if (!fin) { const box = document.getElementById("finMapBox"); if (box) box.remove(); return; }
  const H = Math.round(200 * Math.min(3, window.devicePixelRatio || 1)), W = Math.round(H * fin.width / fin.height);
  cv.width = W; cv.height = H;
  try { if (typeof animFinishMap === "function" && await animFinishMap(mus, theme, cv, fin)) return; } catch (e) { /* son hâl aşağıda */ }
  try { const x = cv.getContext("2d"); x.clearRect(0, 0, W, H); x.drawImage(fin, 0, 0, W, H); } catch (e) { /* tuval belleği: harita boş kalır */ }
}

// --- Hareket menüsü (alttan açılan) ---
let sheetIdx = -1;
function openExSheet(exIdx) {
  const ex = activeDay().exercises[exIdx];
  if (!ex) return;
  sheetIdx = exIdx;
  const eq = equipOf(ex);
  const last = exIdx === activeDay().exercises.length - 1;
  const W = Math.max(0, ...workSets(ex).map(s => num(s.kg)));
  let plateSub = "";
  if (ex.kind === "weight" && eq === "plates" && W > 0) {
    const Wd = num(kgToDisp(W)), r = platesFor(Wd, barDisp());   // v53: gösterim biriminde (imperial'de lb plakalar)
    plateSub = r.ok && r.list.length ? wTxt(t("{w} kg: her tarafa {list}", { w: fmtKg(Wd), list: r.list.map(fmtKg).join(" + ") })) : t("Isınma setleri ve plaka dağılımı");
  } else if (ex.kind === "weight" && usesLevels(ex)) plateSub = levelListOf(ex) ? t("Isınma setleri ve makine kademeleri") : t("Önce kademeleri tanımla");
  const item = (fn, icon, label, sub, extra = "") => `<button onclick="closeModal('exSheet'); ${fn}" class="w-full min-h-[60px] rounded-2xl px-2.5 py-2 flex items-center gap-3.5 bg-[var(--t-elev0)] text-left ${extra}">
      <span class="w-10 h-10 shrink-0 rounded-xl bg-[var(--t-elev2)] flex items-center justify-center" style="color:var(--t-acc-text)">${svgI(icon, 20, 1.9)}</span>
      <span class="flex-1 min-w-0 flex flex-col gap-0.5"><span class="text-[15px] font-semibold">${label}</span>${sub ? `<span class="text-xs t-muted truncate">${esc(sub)}</span>` : ""}</span>
      <span class="t-dim">${svgI("chevR", 18)}</span></button>`;
  $("exSheetBody").innerHTML = `
    <div class="px-1 pb-2"><div class="text-xl font-bold">${esc(exNameL(ex.name))}</div>
      <div class="text-[13px] t-muted">${esc([muscleL(muscleOf(ex)), targetL(ex.targetInfo), ex.kind !== "cardio" ? t("Dinlenme {n} sn", { n: String(ex.rest ?? state.settings.restSec) }) : ""].filter(Boolean).join(" · "))}</div></div>
    ${exImgBigHtml(ex.name, "exSheetImg", "mb-1")}
    ${exGuideRowHtml(ex.name)}
    ${item(`openExNote(${exIdx})`, "talk", exNote(ex.name) ? t("Notu düzenle") : t("Not ekle"), exNote(ex.name) || t("Koltuk ayarı, tutuş, kademe…"))}
    ${item(`openExerciseChart(${exIdx})`, "chart", t("İlerleme grafiği"), t("Tahmini 1RM ve son kayıtlar"))}
    ${ex.kind === "weight" && eq !== "bodyweight" ? item(`openPlateTool(${exIdx})`, "calc", eq === "plates" ? t("Plaka ve ısınma") : t("Kademe ve ısınma"), plateSub) : ""}
    ${item(`openEditExercise(${exIdx})`, "edit", t("Hareketi düzenle"), ex.kind === "weight" ? t("Set, tekrar, ekipman, kademeler, kas grubu") : t("Set, süre, dinlenme"))}
    ${item(`openSwapExercise(${exIdx})`, "repeat", t("Hareketi değiştir"), t("Aynı kası çalıştıran benzer hareketler"))}
    ${ssSheetItems(exIdx, item)}
    <div class="grid grid-cols-2 gap-1.5">
      <button onclick="closeModal('exSheet'); moveExercise(${exIdx}, -1)" ${exIdx === 0 ? "disabled" : ""} class="min-h-[52px] rounded-2xl bg-[var(--t-elev0)] flex items-center justify-center gap-2 text-[14px] font-semibold ${exIdx === 0 ? "opacity-30" : ""}">${svgI("up", 18)} ${t("Yukarı taşı")}</button>
      <button onclick="closeModal('exSheet'); moveExercise(${exIdx}, 1)" ${last ? "disabled" : ""} class="min-h-[52px] rounded-2xl bg-[var(--t-elev0)] flex items-center justify-center gap-2 text-[14px] font-semibold ${last ? "opacity-30" : ""}">${svgI("down", 18)} ${t("Aşağı taşı")}</button>
    </div>
    ${ex.sets.length > 1 ? item(`removeLastSetFromExercise(${exIdx})`, "minus", ex.kind === "cardio" ? t("Son bölümü sil") : t("Son seti sil"), `${ex.sets.length} → ${ex.sets.length - 1}`) : ""}
    <button onclick="closeModal('exSheet'); removeExercise(${exIdx})" class="w-full min-h-[60px] rounded-2xl px-2.5 py-2 flex items-center gap-3.5 bg-[var(--t-elev0)] text-left mt-1" style="color:var(--t-danger-text)">
      <span class="w-10 h-10 shrink-0 rounded-xl bg-[var(--t-danger-bg)] flex items-center justify-center">${svgI("trash", 20, 1.9)}</span>
      <span class="flex-1 flex flex-col gap-0.5"><span class="text-[15px] font-semibold">${t("Hareketi kaldır")}</span><span class="text-xs t-muted">${t("6 saniye içinde geri alınabilir")}</span></span></button>
    <button onclick="closeModal('exSheet')" class="w-full h-[52px] rounded-2xl bg-[var(--t-elev2)] font-bold text-[15px] mt-2">${t("Kapat")}</button>`;
  openModal("exSheet");
}

// ---------------------------------------------------------------------------
// ÖĞÜNLER: SAAT, MODAL, SIRALAMA, SÜRÜKLE-BIRAK
// ---------------------------------------------------------------------------
let mealEditIdx = -1;
function openMealModal(mIdx) {
  mealEditIdx = mIdx == null ? -1 : mIdx;
  const m = mealEditIdx >= 0 ? curMeals()[mealEditIdx] : null;
  $("mealModalTitle").textContent = m ? t("Öğünü düzenle") : (state.dayType === "rest" ? t("Dinlenme Günü Menüsüne Öğün Ekle") : t("Antrenman Günü Menüsüne Öğün Ekle"));
  $("mmName").value = m ? m.title : curMeals().length ? t("{n}. Öğün: ", { n: String(curMeals().length + 1) }) : "";   // v103: ilk öğünde kutu boş, örnek yazılı
  $("mmName").placeholder = t("örn: Kahvaltı");
  $("mmTime").value = m && m.time ? m.time : "";
  $("mmNote").value = m ? (m.targetNote || "") : "";
  openModal("mealModal");
}
// Saatli öğünü, kendisinden geç saatli ilk öğünün önüne yerleştirir; diğer öğünlerin sırası korunur
function placeByTime(meals, meal) {
  const i0 = meals.indexOf(meal);
  if (i0 >= 0) meals.splice(i0, 1);
  let idx = meals.findIndex(x => x.time && x.time > meal.time);
  if (idx < 0) {
    let last = -1;
    meals.forEach((x, i) => { if (x.time && x.time <= meal.time) last = i; });
    idx = last >= 0 ? last + 1 : meals.length;
  }
  meals.splice(idx, 0, meal);
}
function saveMealModal() {
  const title = $("mmName").value.trim();
  if (!title) { sayAlert(t("Ad eksik"), t("Öğün adını yaz.")); return; }
  const time = /^\d{2}:\d{2}$/.test($("mmTime").value) ? $("mmTime").value : "";
  const note = $("mmNote").value.trim();
  const meals = curMeals();
  let target;
  if (mealEditIdx >= 0) {
    target = meals[mealEditIdx];
    target.title = title; target.targetNote = note;
    if (time) target.time = time; else delete target.time;
  } else {
    target = { id: "meal_" + Date.now(), title, targetNote: note, done: false, items: [] };
    if (time) target.time = time;
    meals.push(target);
  }
  if (time) placeByTime(meals, target);
  closeModal("mealModal");
  if (mealEditIdx < 0 && meals.length === 1) {   // v103: ilk öğün: boş kart yerine doğrudan besin arama
    goAddFood(0, "menu");
    toast(t("\"{m}\" eklendi. Şimdi besinlerini seç.", { m: title }));
    return;
  }
  renderAll();
  const idx = curMeals().indexOf(target);
  if (mealEditIdx < 0) setTimeout(() => { const el = document.querySelector(`[data-meal-card="${idx}"]`); if (el) el.scrollIntoView({ behavior: "smooth", block: "center" }); }, 60);
  toast(mealEditIdx >= 0 ? t("Öğün güncellendi") : t("\"{m}\" eklendi", { m: title }) + (time ? " (" + time + ")" : ""));
}

let mealDrag = null;
// Sürükle-bırak: öğün kartları (data-midx) ve Programım'daki hareket satırları (data-exidx) aynı mantığı kullanır.
document.addEventListener("pointerdown", e => {
  const h = e.target && e.target.closest ? e.target.closest(".drag-handle") : null;
  if (!h) return;
  const isEx = h.dataset.exidx != null, isMob = h.dataset.mobidx != null;
  const cards = [...document.querySelectorAll(isMob ? "#mobList [data-mob-row]" : isEx ? "#progExList [data-ex-row]" : "#mealsContainer [data-meal-card]")];
  const from = parseInt(isMob ? h.dataset.mobidx : isEx ? h.dataset.exidx : h.dataset.midx, 10);
  const card = cards[from];
  if (!card || cards.length < 2) return;
  e.preventDefault();
  const sy = window.scrollY;
  mealDrag = {
    kind: isMob ? "mob" : isEx ? "ex" : "meal", dayIdx: state.activeWorkoutDayIdx,
    from, to: from, card, cards, gap: isEx || isMob ? card.offsetHeight + cards[1].offsetTop - cards[0].offsetTop - cards[0].offsetHeight : 0, startX: e.clientX, startY: e.clientY + sy,
    centers: cards.map(c => { const r = c.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + sy + r.height / 2 }; })
  };
  card.style.transition = "none";
  card.style.position = "relative";
  card.style.zIndex = "30";
  card.style.boxShadow = "0 18px 40px rgba(0,0,0,.55)";
  try { h.setPointerCapture(e.pointerId); } catch (err) { /* yoksay */ }
});
document.addEventListener("pointermove", e => {
  if (!mealDrag) return;
  const sy = window.scrollY;
  if (e.clientY < 140) window.scrollBy(0, -14);
  else if (e.clientY > window.innerHeight - 150) window.scrollBy(0, 14);
  const isEx = mealDrag.kind !== "meal";
  const dx = isEx ? 0 : e.clientX - mealDrag.startX, dy = e.clientY + sy - mealDrag.startY;
  mealDrag.card.style.transform = `translate(${dx}px, ${dy}px) scale(1.02)`;
  const c0 = mealDrag.centers[mealDrag.from];
  const cx = c0.x + dx, cy = c0.y + dy;
  let best = mealDrag.from, bd = Infinity;
  mealDrag.centers.forEach((c, i) => { const d = Math.hypot(c.x - cx, c.y - cy); if (d < bd) { bd = d; best = i; } });
  if (best !== mealDrag.to) {
    const { cards, from, gap } = mealDrag;
    if (!isEx && cards[mealDrag.to] && mealDrag.to !== from) cards[mealDrag.to].style.outline = "";
    mealDrag.to = best;
    if (!isEx) { if (best !== from) cards[best].style.outline = "2px dashed var(--n-accent)"; return; }
    // v103: diğer satırlar kayarak yer açar; bırakılacak yer boş görünür
    cards.forEach((c, i) => {
      if (i === from) return;
      const m = i > from && i <= best ? -gap : i < from && i >= best ? gap : 0;
      c.style.transition = animOK() ? "transform .22s " + ANIM_EASE : "none";
      c.style.transform = m ? `translateY(${m}px)` : "";
    });
  }
});
function endMealDrag() {
  if (!mealDrag) return;
  const { from, to, card, cards, kind, dayIdx } = mealDrag;
  mealDrag = null;
  const top = card.getBoundingClientRect().top;
  card.style.zIndex = ""; card.style.boxShadow = ""; card.style.position = "";
  cards.forEach(c => { c.style.outline = ""; c.style.transform = ""; c.style.transition = ""; });
  // v103: bırakılan satır parmağın altındaki yerden yuvasına oturur
  const settle = el => {
    const d = el && el.isConnected ? top - el.getBoundingClientRect().top : 0;
    if (Math.abs(d) < 1) return;
    const a = animPlay(el, [{ transform: `translateY(${d}px) scale(1.02)` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
    if (a) { el.style.position = "relative"; el.style.zIndex = "5"; a.onfinish = a.oncancel = () => { el.style.position = ""; el.style.zIndex = ""; }; }
  };
  if (to === from) { if (kind !== "meal") settle(card); return; }
  if (kind === "mob") {
    const list = mobItems();
    if (!list[from]) { renderAll(); return; }
    const [x] = list.splice(from, 1);
    list.splice(to, 0, x);
    renderAll();
    settle(document.querySelectorAll("#mobList [data-mob-row]")[to]);
    toast(t("Hareket taşındı|mobilite"));
    return;
  }
  if (kind === "ex") {
    const day = state.workoutDays[dayIdx];
    if (!day || dayIdx !== state.activeWorkoutDayIdx) { renderAll(); return; }
    const [x] = day.exercises.splice(from, 1);
    day.exercises.splice(to, 0, x);
    renderAll();
    settle(document.querySelector(`#progExList [data-ex-row="${to}"]`));
    toast(t("Hareket taşındı"));
    return;
  }
  const meals = curMeals();
  const [m] = meals.splice(from, 1);
  meals.splice(to, 0, m);
  renderAll();
  toast(t("Öğün taşındı"));
}
document.addEventListener("pointerup", endMealDrag);
document.addEventListener("pointercancel", endMealDrag);

// ---------------------------------------------------------------------------
// ÖZEL BESİN DÜZENLE / SİL
// ---------------------------------------------------------------------------
let cfEditId = null;
function editCustomFood(id) {
  const f = state.customFoods[id];
  if (!f) return;
  if (f.recipe) { openRecipeModal(id); return; }
  closeModal("pickerModal");
  cfEditId = id;
  $("cfTitle").textContent = t("Özel besini düzenle");
  $("cfName").value = String(f.name || "").replace(/^⭐\s*/, "");
  $("cfHint").classList.add("hidden");
  const gram = f.unit === "g" || f.unit === "ml";
  const serv = gram && num(f.serv, 0) > 0;
  const base = !gram ? 1 : serv ? num(f.serv) : 100;
  $("cfUnit").value = !gram ? "1adet" : serv ? "serv" : "100g";
  $("cfDef").value = fmtNum(serv ? num(f.serv) : num(f.def, gram ? 100 : 1));
  $("cfP").value = fmtNum(f.p * base);
  $("cfC").value = fmtNum(f.c * base);
  $("cfF").value = fmtNum(f.f * base);
  $("cfK").value = f.kcal != null ? fmtNum(f.kcal * base) : "";
  cfSetKind(f.drink ? "drink" : "food");   // v66
  openModal("customFoodModal");
}
function customFoodUses(id) {
  let n = 0;
  allMealLists().forEach(ms => ms.forEach(m => m.items.forEach(i => { if (i.foodId === id) n++; })));
  (state.combos || []).forEach(c => c.items.forEach(i => { if (i.foodId === id) n++; }));
  return n;
}
async function deleteCustomFood(id) {
  const f = state.customFoods[id];
  if (!f) return;
  const uses = customFoodUses(id);
  if (uses > 0 && !(await askConfirm(t("{ad} silinsin mi?", { ad: stripEmoji(f.name).replace(/^⭐\s*/, "") }), tn(uses, "{n} öğün/komboda kullanılıyor. Silersen oralardan da çıkarılacak."), t("Sil"), true))) return;
  snapshot();
  delete state.customFoods[id];
  invalidateFoodDB();
  allMealLists().forEach(ms => ms.forEach(m => { m.items = m.items.filter(i => i.foodId !== id); }));
  state.combos.forEach(c => { c.items = c.items.filter(i => i.foodId !== id); });
  state.combos = state.combos.filter(c => c.items.length);
  state.recentFoods = state.recentFoods.filter(x => x !== id);
  state.favFoods = (state.favFoods || []).filter(x => x !== id);   // v65
  closeModal("pickerModal");
  renderAll();
  offerUndo(t("{ad} silindi", { ad: f.name }));
}

