// ---------------------------------------------------------------------------
// ARAMALI SEÇİCİ
// ---------------------------------------------------------------------------
let picker = null;

function openPicker(title, groups, onPick, extra, opts) {
  // v73: opts (isteğe bağlı) = { equips: [[anahtar, ad]], allEquipLabel, equipTest(it, e), fav: { has(ad), toggle(ad) } }; grupların isteğe bağlı key / pseudo alanı
  // v103: opts.multi = { note(ids), btn(n), done(ids) } → birden çok seçilir, alttaki düğmeyle eklenir
  picker = { groups, onPick, extra: extra || null, cat: "all", flat: [], opts: opts || {}, eq: "all", sel: [] };
  $("pickerTitle").textContent = title;
  $("pickerSearch").value = "";
  $("pickerSearch").placeholder = t("Ara...");
  pickerFoot();
  renderPickerChips();
  renderPickerList();
  openModal("pickerModal");
  $("pickerList").scrollTop = 0;
}

function pickerFoot() {
  const m = picker.opts.multi, n = picker.sel.length;
  $("pickerExtraWrap").classList.toggle("hidden", !picker.extra && !n);
  $("pickerMultiNote").classList.toggle("hidden", !n);
  $("pickerExtraBtn").classList.toggle("pk-go", !!n);
  if (n) { $("pickerMultiNote").textContent = m.note(picker.sel); $("pickerExtraBtn").textContent = m.btn(n); }
  else if (picker.extra) $("pickerExtraBtn").textContent = picker.extra.label;
}
function pickerToggle(id) {
  const i = picker.sel.indexOf(id);
  if (i >= 0) picker.sel.splice(i, 1); else picker.sel.push(id);
  // liste yeniden çizilmez (kaydırma ve arama kutusu yerinde kalır); aynı hareket iki bölümde olabilir
  document.querySelectorAll("#pickerList [data-pick]").forEach(el => pickerMark(el, picker.sel.indexOf(picker.flat[+el.dataset.pick].id)));
  pickerFoot();
}
function pickerMark(el, i) {
  el.classList.toggle("on", i >= 0);
  el.querySelector("button").setAttribute("aria-pressed", i >= 0);
  el.querySelector(".pk-no").textContent = i >= 0 ? i + 1 : "";
}
function renderPickerChips() {
  const chip = (key, label) => {
    const on = picker.cat === key;
    return `<button onclick="setPickerCat(${esc(JSON.stringify(key))})" aria-pressed="${on}" class="shrink-0 min-h-[44px] min-w-[44px] text-[13px] px-3.5 rounded-full border ${on ? "bg-[var(--w-text)] text-[var(--w-sheet)] border-transparent font-bold" : "bg-[var(--w-elev)] border-[var(--w-line)] text-[var(--w-text1)] font-semibold"}">${esc(label)}</button>`;
  };
  $("pickerChips").innerHTML = chip("all", t("Tümü")) + picker.groups.map((g, i) => chip(pickerKey(g, i), g.short || g.label)).join("");
  const eqs = picker.opts.equips;   // v73: ekipman süzgeci
  $("pickerEquip").classList.toggle("hidden", !eqs);
  if (eqs) {
    const ec = (key, label) => `<button onclick="setPickerEq('${key}')" aria-pressed="${picker.eq === key}" data-pick-eq="${key}" class="shrink-0 min-h-[44px] min-w-[44px] text-[13px] px-3.5 rounded-full border ${picker.eq === key ? "bg-[var(--w-text)] text-[var(--w-sheet)] border-transparent font-bold" : "bg-[var(--w-elev)] border-[var(--w-line)] text-[var(--w-text1)] font-semibold"}">${esc(label)}</button>`;
    $("pickerEquip").innerHTML = ec("all", picker.opts.allEquipLabel || t("Tümü")) + eqs.map(([k, l]) => ec(k, l)).join("");
  }
}
function pickerKey(g, i) { return g.key != null ? "k:" + g.key : String(i); }
function setPickerCat(key) { picker.cat = key; renderPickerChips(); renderPickerList(); if (typeof animListIn === "function") animListIn("pickerList"); }   /* v80 ANİM: liste geçişi */
function setPickerEq(key) { picker.eq = key; renderPickerChips(); renderPickerList(); if (typeof animListIn === "function") animListIn("pickerList"); }   /* v80 ANİM: liste geçişi */
function pickerFav(idx) {
  const it = picker && picker.flat[idx], f = picker && picker.opts.fav;
  if (!it || !f) return;
  const top = $("pickerList").scrollTop;
  f.toggle(it.fav);
  if (!picker.groups.some((g, i) => pickerKey(g, i) === picker.cat)) picker.cat = "all";
  renderPickerChips(); renderPickerList();
  $("pickerList").scrollTop = top;
  if (typeof animStarPop === "function") animStarPop(exKey(it.fav));   /* v80 ANİM: yıldız */
}

function renderPickerList() {
  if (!picker) return;
  const q = normSearch($("pickerSearch").value).trim();
  const words = q.split(/\s+/).filter(Boolean);
  picker.flat = [];
  let html = "";
  let shown = 0, hidden = 0;
  const eq = picker.eq !== "all" && picker.opts.equipTest ? picker.eq : null;
  const fav = picker.opts.fav;
  picker.groups.forEach((g, gi) => {
    if (picker.cat !== "all" && picker.cat !== pickerKey(g, gi)) return;
    if (g.pseudo && words.length && picker.cat === "all") return;   // v73: aramada favori/son grupları tekrar etmez
    const items = g.items.filter(it => {
      if (eq && !picker.opts.equipTest(it, eq)) return false;
      if (!words.length) return true;
      const hay = normSearch(it.label + " " + (it.sub || "") + " " + g.label);
      return words.every(w => hay.includes(w));
    });
    if (!items.length) return;
    // v18: çok uzun listede (binlerce besin) ilk 150 sonuç; gerisi için arama daraltılır
    if (shown >= 150) { hidden += items.length; return; }
    html += `<div class="text-[12px] font-bold text-[var(--w-dim)] tracking-wide pt-2">${esc(g.label)}</div>`;
    items.forEach(it => {
      if (shown >= 150) { hidden++; return; }
      shown++;
      const idx = picker.flat.push(it) - 1;
      const thumb = it.img ? exThumbHtml(it.img, "w-[64px] h-[36px]") : "";   // v63: hareket görseli (yoksa boş)
      const multi = !!picker.opts.multi, at = multi ? picker.sel.indexOf(it.id) : -1, row = thumb || multi;
      const main = `<button onclick="pickerChoose(${idx})" ${multi ? `aria-pressed="${at >= 0}"` : ""} class="flex-1 min-w-0 text-left px-3 py-2.5 ${row ? "flex items-center gap-3" : ""}">
        ${multi ? `<span class="pk-no t-display" aria-hidden="true">${at >= 0 ? at + 1 : ""}</span>` : ""}${thumb}${row ? `<span class="flex-1 min-w-0">` : ""}
        <div class="text-sm font-medium text-[var(--w-text1)]">${esc(it.label)}</div>
        ${it.sub ? `<div class="text-[12px] text-[var(--w-muted)] mt-0.5">${esc(it.sub)}</div>` : ""}
        ${row ? `</span>` : ""}
      </button>`;
      const star = fav && it.fav ? (on => `<button onclick="pickerFav(${idx})" data-fav data-fav-key="${esc(exKey(it.fav))}" aria-pressed="${on}" aria-label="${esc(on ? t("Favorilerden çıkar") : t("Favorilere ekle"))}" class="w-11 shrink-0 flex items-center justify-center ${on ? "text-[var(--w-warn-text)]" : "text-[var(--w-dim)]"}"><svg width="20" height="20" viewBox="0 0 24 24" fill="${on ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="${ICON.star}"/></svg></button>`)(fav.has(it.fav)) : "";
      html += `<div ${multi ? `data-pick="${idx}"` : ""} class="pk-row ${at >= 0 ? "on" : ""} bg-[var(--w-elev)] border border-[var(--w-line)] rounded-xl active:bg-[var(--w-elev2)] flex">${main}${star}</div>`;
    });
  });
  if (hidden) html += `<div class="text-[12px] text-[var(--w-dim)] text-center py-3">${tn(hidden, "{n} sonuç daha var; aramayı daralt.")}</div>`;
  $("pickerList").innerHTML = html || `<div class="text-sm text-[var(--w-dim)] text-center py-8">${t("Sonuç bulunamadı.")}</div>`;
}

function pickerChoose(idx) {
  const it = picker && picker.flat[idx];
  if (!it) return;
  if (picker.opts.multi) { pickerToggle(it.id); return; }
  const cb = picker.onPick;
  closeModal("pickerModal");
  cb(it);
}
function pickerExtra() {
  const ex = picker && picker.extra, ids = picker ? picker.sel.slice() : [], m = picker && picker.opts.multi;
  closeModal("pickerModal");
  if (ids.length) m.done(ids); else if (ex) ex.onClick();
}


// v73: openExercisePicker → 33-kutuphane.js

// ---------------------------------------------------------------------------
// HAREKET EKLE / DÜZENLE MODALI
// ---------------------------------------------------------------------------
let exModal = { mode: "add", idx: -1, kind: "weight", orig: null };

function setExModalKind(kind) {
  exModal.kind = kind;
  ["weight", "cardio", "time"].forEach(k => {
    const on = k === kind;
    $("exKind_" + k).classList.toggle("on", on);
    $("exKind_" + k).setAttribute("aria-pressed", on ? "true" : "false");
    $("exSec_" + k).classList.toggle("hidden", !on);
    $("exSec_" + k).classList.toggle("grid", on);
  });
  $("exRestWrap").classList.toggle("hidden", kind === "cardio");
  $("exExtraWrap").classList.toggle("hidden", kind === "cardio");
  $("exIncWrap").classList.toggle("hidden", kind !== "weight");
  updateExMuscleAuto();
  updateExEquipUI();
  $("exEditHint").classList.toggle("hidden", !(exModal.mode === "edit" && exModal.orig && kind !== exModal.orig.kind));
}

function fillExModalFields(v) {
  $("exName").value = v.name || "";
  $("exSetCount").value = v.count ?? 3;
  $("exRepRange").value = v.target ?? "8–12";
  $("exStartKg").value = fmtWNum(v.kg ?? 0);
  $("exTimeSetCount").value = v.tcount ?? 3;
  $("exTimeSec").value = v.sec ?? 45;
  $("exCardioMin").value = v.min ?? 30;
  $("exCardioKm").value = v.km ?? "";
  $("exCardioLvl").value = v.lvl ?? "";
  $("exRest").value = v.rest ?? state.settings.restSec;
  $("exMuscle").value = v.muscle && MUSCLES.includes(v.muscle) ? v.muscle : "auto";
  $("exInc").value = v.inc ? fmtKg(incDisp(v.inc)) : "";
  // v53: imperial'de etiketlerde "kg" → "lb" (metrikte metin aynen kalır, DOM'a dokunulmaz)
  ["exStartKg", "exInc", "exLvStart", "exLvStep", "exLvAddon"].forEach(id => {
    const lb = document.querySelector(`label[for="${id}"]`);
    if (lb && lb.dataset.t) { const v2 = wTxt(t(lb.dataset.t)); if (lb.textContent !== v2) lb.textContent = v2; }
  });
  updateExMuscleAuto();
  fillExLevels(v);
}

function updateExMuscleAuto() {
  const name = $("exName").value;
  const g = autoMuscle(name);
  $("exMuscle").options[0].textContent = g ? t("Otomatik ({e})", { e: muscleL(g) }) : t("Otomatik (belirlenemedi)");
  for (let i = 1; i < $("exMuscle").options.length; i++) $("exMuscle").options[i].textContent = muscleL($("exMuscle").options[i].value);   // v48: değer Türkçe kalır
  $("exInc").placeholder = t("{n} (otomatik)", { n: fmtNum(incDisp(autoInc(name))) });
}

function openExerciseModal(opts) {
  // v60: bu hareket daha önce yapıldıysa başlangıç kilosu geçmişteki son çalışma kilosuyla dolar (kutuda görünür, değiştirilebilir)
  const prefKg = opts.name ? lastWorkKg(opts.name) : 0;
  exModal = { mode: "add", idx: -1, kind: opts.kind || "weight", orig: null, prefKg, day: state.activeWorkoutDayIdx };
  $("exModalTitle").textContent = t("Hareket Ekle");
  fillExModalFields({ name: opts.name || "", kg: prefKg });
  setExModalKind(exModal.kind);
  openModal("exerciseModal");
  exDayPaint();
}
// v98: hareketin ekleneceği gün pencerede seçilir (başta açık olan gün; tek gün varsa sorulmaz). Seçim yalnız bu eklemeye aittir.
function exDayPaint() {
  const show = exModal.mode === "add" && state.workoutDays.length > 1, box = $("exDays");
  $("exDayBox").classList.toggle("hidden", !show);
  box.innerHTML = !show ? "" : state.workoutDays.map((d, i) => `<button type="button" onclick="exDayPick(${i})" aria-pressed="${i === exModal.day}" class="ex-day ${exDayCls(i)}">${esc(d.name)}</button>`).join("");
  const on = box.querySelector('[aria-pressed="true"]');
  if (on) box.scrollLeft = on.offsetLeft - (box.clientWidth - on.offsetWidth) / 2;
}
function exDayCls(i) {
  return "shrink-0 h-11 px-4 rounded-full border text-[13px] font-semibold " + (i === exModal.day ? "bg-[var(--t-text)] text-[var(--t-bg)] border-transparent" : "bg-[var(--t-surface)] border-[var(--t-line)] text-[var(--t-text2)]");
}
function exDayPick(i) {
  exModal.day = i;
  [...$("exDays").children].forEach((b, k) => { b.className = "ex-day " + exDayCls(k); b.setAttribute("aria-pressed", k === i); });
  $("exDays").children[i].scrollIntoView({ inline: "center", block: "nearest", behavior: animOK() ? "smooth" : "auto" });
}

function openEditExercise(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const ws = workSets(ex), s0 = ws[0] || ex.sets[0] || {};   // v96: ısınma setleri sayıya ve başlangıç kilosuna girmez
  const vals = {
    name: ex.name, count: ex.kind === "weight" ? Math.max(1, ws.length) : 3, target: ex.kind === "weight" ? (s0.target || "8–12") : "8–12",
    kg: ex.kind === "weight" ? num(s0.kg) : 0, tcount: ex.kind === "time" ? ex.sets.length : 3, sec: ex.kind === "time" ? num(s0.sec, 45) : 45,
    min: ex.kind === "cardio" ? num(s0.min, 30) : 30, km: ex.kind === "cardio" ? (s0.km ?? "") : "", lvl: ex.kind === "cardio" ? (s0.lvl ?? "") : "",
    rest: ex.rest ?? state.settings.restSec,
    muscle: ex.muscle || "", inc: num(ex.inc, 0) > 0 ? num(ex.inc) : "",
    equip: ex.equip || "", levels: ex.levels ? clone(ex.levels) : null
  };
  exModal = { mode: "edit", idx: exIdx, kind: ex.kind, orig: { ...vals, kind: ex.kind } };
  $("exModalTitle").textContent = t("Hareketi Düzenle");
  fillExModalFields(vals);
  setExModalKind(ex.kind);
  exDayPaint();
  openModal("exerciseModal");
}

// v53: kutudaki kilo → kayıt kg. Metrikte round2 (eskisi gibi); imperial'de lb → kg. Gösterilen değer aynen
// yeniden yazıldıysa eski kg korunur (düzenleme penceresi açıp kaydetmek kaydı kaydırmaz; lb'de girilmiş
// 3 ondalıklı kg metrikte de 2 ondalığa yuvarlanmaz).
function sameKgOrig(orig) { return orig !== undefined && orig !== null && orig !== "" && isFinite(num(orig, NaN)); }
function exKgIn(val, orig, def) {
  const n = num(val, def);
  if (n < 0) return round2(n);
  if (isImperial()) return keepKg(n, orig);
  const r = round2(n);
  return sameKgOrig(orig) && round2(num(orig)) === r ? num(orig) : r;
}
function readExLevels() {
  const sel = $("exEquip").value;
  const equip = isEquip(sel) ? sel : "";
  const oL = (exModal.orig && exModal.orig.levels) || {};
  const addon = Math.max(0, exKgIn($("exLvAddon").value, oL.addon, 0));
  let levels = null;
  if (exLevelsMode === "step") {
    const step = exKgIn($("exLvStep").value, oL.mode === "step" ? oL.step : null, 0);
    const start = exKgIn($("exLvStart").value, oL.mode === "step" ? oL.start : null, 0);
    if (step > 0) levels = { mode: "step", start: start > 0 ? start : step, step, addon };
  } else {
    const oList = oL.mode === "list" && Array.isArray(oL.list) ? oL.list : [];
    const listIn = tok => {
      const n = num(tok, -1);
      if (n < 0) return round2(n);
      const o = oList.find(v => (isImperial() ? num(kgToDisp(num(v))) === n : round2(num(v)) === round2(n)));
      return o !== undefined ? num(o) : isImperial() ? dispToKg(n) : round2(n);
    };
    const list = String($("exLvList").value).split(/[;\s]+/).filter(Boolean).map(tok => listIn(tok.trim())).filter(v => v >= 0);
    const uniq = [...new Set(list)].sort((a, b) => a - b);
    if (uniq.length >= 2) levels = { mode: "list", list: uniq, addon };
  }
  return { equip, levels };
}
// Kütüphaneden seçilen hareketi varsayılan set, tekrar ve dinlenmeyle hazırlar; kilo geçmişteki son çalışma kilosu (v103)
function exFromLibrary(name) {
  const kind = detectKind(name), v = { name, count: 3, target: "8–12", kg: kind === "weight" ? lastWorkKg(name) : 0, tcount: 3, sec: 45, min: 30, km: "", lvl: "" };
  const ex = { name, kind, targetInfo: targetInfoFor(kind, v, null), note: "", sets: buildSets(kind, v) };
  if (kind !== "cardio") ex.rest = state.settings.restSec;
  return ex;
}
function addPickedExercises(ids) {
  snapshot();
  const list = activeDay().exercises, at = list.length;
  list.push(...ids.map(exFromLibrary));
  renderAll();
  offerUndo(tn(ids.length, "{n} hareket eklendi"));
  const row = state.gymView === "program" ? document.querySelector(`[data-ex-row="${at}"]`) : null;   // uzun günde eklenenler listenin sonunda kalır: ekrana getir
  if (row) row.scrollIntoView({ block: "center" });
  if (typeof animFlashEx === "function") animFlashEx(ids.map((x, i) => at + i));
}
function readExModal() {
  return {
    name: $("exName").value.trim(),
    count: Math.max(1, Math.min(Math.max(12, exModal.orig ? num(exModal.orig.count) : 0), Math.round(num($("exSetCount").value, 3)))),   // 12'den çok seti olan hareket, adı düzeltilince set kaybetmez
    target: $("exRepRange").value.trim().replace(/-/g, "–") || "8–12",
    kg: Math.max(0, exKgIn($("exStartKg").value, exModal.orig ? exModal.orig.kg : (exModal.prefKg || null), 0)),
    tcount: Math.max(1, Math.min(Math.max(12, exModal.orig ? num(exModal.orig.tcount) : 0), Math.round(num($("exTimeSetCount").value, 3)))),
    sec: Math.max(5, Math.round(num($("exTimeSec").value, 45))),
    min: Math.max(0, round1(num($("exCardioMin").value, 30))),
    km: $("exCardioKm").value.trim() === "" ? "" : Math.max(0, Math.round(num($("exCardioKm").value, 0) * 100) / 100),
    lvl: $("exCardioLvl").value.trim(),
    rest: Math.max(0, Math.min(900, Math.round(num($("exRest").value, state.settings.restSec)))),
    muscle: MUSCLES.includes($("exMuscle").value) ? $("exMuscle").value : "",
    inc: $("exInc").value.trim() === "" ? 0 : Math.max(0, Math.min(50, exIncIn($("exInc").value))),
    ...readExLevels()
  };
}

// v53: artış adımı kutusu. Imperial'de gösterilen adım (incDisp) aynen yazıldıysa eski kayıt korunur.
function exIncIn(val) {
  const n = num(val, 0), o = exModal.orig ? exModal.orig.inc : "";
  if (!isImperial()) return num(o, 0) > 0 && round2(num(o)) === round2(n) ? num(o) : round2(n);
  if (num(o, 0) > 0 && incDisp(num(o)) === n) return num(o);
  return dispToKg(n);
}

function applyExExtras(ex, v) {
  if (ex.kind !== "cardio" && v.muscle) ex.muscle = v.muscle; else delete ex.muscle;
  if (ex.kind === "weight" && v.inc > 0) ex.inc = v.inc; else delete ex.inc;
  if (ex.kind === "weight" && v.equip) ex.equip = v.equip; else delete ex.equip;
  const eq = ex.kind === "weight" ? (v.equip || autoEquip(ex.name)) : null;
  if ((eq === "stack" || eq === "dumbbell") && v.levels) { ex.levels = v.levels; delete ex.levelsAskDismiss; } else delete ex.levels;
}

function targetInfoFor(kind, v, ex) {
  if (kind === "weight") return `${ex ? Math.max(1, workSets(ex).length) : v.count}x${v.target}`;
  if (kind === "time") return `${ex ? ex.sets.length : v.tcount}x${v.sec} sn`;
  return `${fmtNumTr(v.min)} dk` + (v.km !== "" && v.km > 0 ? ` • ${String(round2(v.km)).replace(".", ",")} km` : "");
}

function buildSets(kind, v) {
  if (kind === "weight") return makeWeightSets(v.count, v.target, v.kg, Math.max(1, parseInt(v.target, 10) || 10));
  if (kind === "time") return makeTimeSets(v.tcount, v.sec);
  return [makeCardioRow(v.min, v.km, v.lvl)];
}

function resize(arr, n, makeNew) {
  while (arr.length > n) watchForget([arr.pop()]);
  while (arr.length < n) arr.push(makeNew(arr[arr.length - 1]));
}

// v96: çalışma seti sayısını değiştirir; ısınma setleri yerinde kalır
function resizeWorkSets(ex, n, makeNew) {
  let w = workSets(ex);
  while (w.length > n) { const s = w.pop(); ex.sets.splice(ex.sets.lastIndexOf(s), 1); watchForget([s]); }
  while (w.length < n) { const s = makeNew(w[w.length - 1]); ex.sets.push(s); w.push(s); }
}

function saveExerciseModal() {
  const v = readExModal();
  if (!v.name) { uiAlert(t("Hareket adı eksik"), t("Lütfen hareket adını yaz.")); return; }
  const kind = exModal.kind;

  if (exModal.mode === "add") {
    const ex = { name: v.name, kind, targetInfo: "", note: "", sets: buildSets(kind, v) };
    if (kind !== "cardio") ex.rest = v.rest;
    applyExExtras(ex, v);
    ex.targetInfo = targetInfoFor(kind, v, null);
    const day = state.workoutDays[exModal.day];
    if (day && day !== activeDay()) {   // başka güne eklendi: açık gün ve süren antrenman değişmez
      day.exercises.push(ex);
      closeModal("exerciseModal");
      toast(t("{name} eklendi: {gun}", { name: v.name, gun: day.name }));
      renderAll();
      return;
    }
    activeDay().exercises.push(ex);
    closeModal("exerciseModal");
    toast(t("{name} eklendi", { name: v.name }));
    renderAll();
    if (typeof animFlashEx === "function") animFlashEx(activeDay().exercises.length - 1);   /* v80 ANİM: vurgu */
    if (state.gymActive) setTimeout(() => { const el = $("exCard_" + (activeDay().exercises.length - 1)); if (el) el.scrollIntoView({ behavior: "smooth", block: "start" }); }, 60);
    return;
  }

  const ex = activeDay().exercises[exModal.idx];
  const o = exModal.orig, gymWas = kind === o.kind && gymSplit(ex) ? gymTake(ex) : null;   // v104
  if (kind !== o.kind || (kind === "weight" && v.count !== o.count) || (kind === "time" && v.tcount !== o.tcount)) trimForget(activeDay(), ex);   // v104
  else { const c = trimCutOf(activeDay(), ex); if (c) { c.n = v.name; if (kind === "weight") c.s.forEach(s => { s.target = v.target; }); else if (kind === "time" && v.sec !== o.sec) c.s.forEach(s => { s.sec = v.sec; s.target = v.sec + " sn"; }); } }
  ex.name = v.name;
  if (kind !== o.kind) {
    ex.kind = kind;
    watchForget(ex.sets);   // v99: silinen setler saatten geri gelmez
    ex.sets = buildSets(kind, v);
  } else if (kind === "weight") {
    resizeWorkSets(ex, v.count, last => ({ kg: last ? last.kg : v.kg, reps: last ? last.reps : 10, target: v.target, done: false }));
    ex.sets.forEach(s => { s.target = v.target; if (v.kg !== o.kg && s.tp !== "w" && s.tp !== "d") { s.kg = v.kg; s.vt = Date.now(); if (v.kg > 0) delete s.z; else s.z = 1; } });   // z: bilerek 0 yazıldı
  } else if (kind === "time") {
    resize(ex.sets, v.tcount, last => ({ sec: last ? last.sec : v.sec, target: v.sec + " sn", done: false }));
    if (v.sec !== o.sec) ex.sets.forEach(s => { s.sec = v.sec; s.target = v.sec + " sn"; s.vt = Date.now(); });
  } else {
    const r = ex.sets[0];
    if (v.min !== o.min) { r.min = v.min; r.vt = Date.now(); }
    if (String(v.km) !== String(o.km)) r.km = v.km;
    if (v.lvl !== o.lvl) r.lvl = v.lvl;
  }
  if (kind !== "cardio") ex.rest = v.rest; else delete ex.rest;
  applyExExtras(ex, v);
  if (!(kind === "cardio" && kind === o.kind && v.min === o.min && String(v.km) === String(o.km) && ex.targetInfo)) ex.targetInfo = targetInfoFor(kind, v, kind === "cardio" ? null : ex);   // kutularda son yapılan değer var: dokunulmadıysa hedef değişmez
  if (kind === o.kind) gymEquip(ex, gymWas, v.kg !== o.kg);   // v104
  prRefresh(ex);   // v99
  closeModal("exerciseModal");
  toast(t("Hareket güncellendi"));
  renderAll();
}

// ---------------------------------------------------------------------------
// ANTRENMAN GEÇMİŞİ / REKOR HESAPLARI
// ---------------------------------------------------------------------------
function e1rm(kg, reps) {
  kg = num(kg); reps = num(reps);
  if (kg <= 0 || reps <= 0) return 0;
  return reps === 1 ? kg : kg * (1 + reps / 30);
}
// x: hareketin kendisi (yalnız seçili salondaki geçmişi, 70-salon.js) ya da adı (grafik, liste)
function historyFor(x) { return gymHist(x, exHist(exKey(typeof x === "string" ? x : x.name)) || []); }
// v60: geçmişte bu hareketle kaldırılan son çalışma kilosu (en son ağırlık seansının en büyük kilosu; yoksa 0)
function lastWorkKg(x) {
  const h = historyFor(typeof x === "string" ? { name: x, kind: "weight" } : x);
  for (let i = h.length - 1; i >= 0; i--) {
    const s = h[i];
    if (!isObj(s) || s.kind === "cardio" || s.kind === "time" || !Array.isArray(s.sets)) continue;
    const m = Math.max(0, ...s.sets.map(x => num(x && x.kg, 0)));
    if (m > 0) return m;
  }
  return 0;
}
function bestHistE1RM(ex) {
  let best = 0;
  historyFor(ex).forEach(s => (s.sets || []).forEach(x => { const v = e1rm(x.kg, x.reps); if (v > best) best = v; }));
  return best;
}
function cardioTotals(sets, onlyDone) {
  let min = 0, km = 0;
  sets.forEach(r => { if (onlyDone && !r.done) return; min += num(r.min); km += num(r.km); });
  return { min, km };
}
function paceText(min, km) {
  if (!(min > 0 && km > 0)) return "";
  const speed = km / (min / 60);
  const pace = min / km;
  const tot = Math.round(pace * 60), pm = Math.floor(tot / 60), ps = tot % 60;   // v82: 5:59,8 → 6:00 (eskiden 5:59)
  return t("{speed} km/s • {pm}:{ps} /km", { speed, pm: String(pm), ps: String(ps).padStart(2, "0") });
}
function sessionSummary(sess, bw = bwName(sess.name || "")) {
  const sets = sess.sets || [];
  if (sess.kind === "cardio") {
    const ct = cardioTotals(sets, false);
    return t("{n} dk", { n: ct.min }) + (ct.km > 0 ? ` • ${fmtKg(ct.km)} km` : "");
  }
  if (sess.kind === "time") return sets.map(s => t("{n} sn", { n: String(num(s.sec)) })).join(" · ");
  return sets.map(s => `${kgTxt(s.kg, bw)}×${num(s.reps)}`).join(" · ");
}

// ---------------------------------------------------------------------------
// ANTRENMAN RENDER
// ---------------------------------------------------------------------------


function selectWorkoutDay(idx) {
  const other = idx !== state.activeWorkoutDayIdx;
  state.activeWorkoutDayIdx = idx; renderAll();   // gün düğmeleri satırı yerini korur, seçilen görünür (dayChipsPlace)
  if (other) animListIn(state.gymView === "program" ? "progExList" : "");   // v103 ANİM
}

function updateSetData(exIdx, sIdx, field, val) {
  const s = activeDay().exercises[exIdx].sets[sIdx];
  if (!s) return;
  const oldKg = s.kg, was = s[field], exNow = activeDay().exercises[exIdx], fills = field === "kg" ? repsFillAll(exNow) : null, hadFill = field === "reps" && setRepsFill(exNow, sIdx) > 0;
  if (field === "lvl") s.lvl = String(val).trim();
  else if (field === "km") s.km = String(val).trim() === "" ? "" : Math.max(0, Math.round(num(val) * 100) / 100);
  else if (field === "reps" || field === "sec") s[field] = Math.max(0, Math.round(num(val)));
  else if (field === "kg") s.kg = Math.max(0, exKgIn(val, s.kg, 0));   // v53: lb girişi; gösterilen değer yeniden yazılınca kayıt kaymaz
  else s[field] = Math.max(0, round1(num(val)));
  if (s[field] !== was || hadFill) s.vt = Date.now();   // hadFill: silik önerinin üstüne programdaki sayının aynısı yazıldı, yine de elle yazılmıştır
  if (hadFill) repsBoxSync(exIdx, sIdx);   // v99: değer anı (saatle aynı sete yazılırsa yeni olan kalır)
  if (field === "kg") {   // v96
    const xs = activeDay().exercises[exIdx].sets;
    if (num(s.kg) > 0 || !String(val).trim()) delete s.z;
    else { s.z = 1; xs.forEach((o, j) => { if (j > sIdx && !o.done && !(num(o.kg) > 0) && isWarmSet(o) === isWarmSet(s) && !o.z) { o.z = 1; kgBoxSync(exIdx, j); } }); }   // bilerek 0 yazdı
    carrySetKg(exIdx, sIdx, oldKg);   // yeni kilo sonraki setlere
    kgBoxSync(exIdx, sIdx);
    repsFillKeep(exNow, fills).forEach(j => repsBoxSync(exIdx, j));   // v103: ekranda görünen tekrar kayda geçer
  }
  const ex = activeDay().exercises[exIdx];
  if (s.done && (field === "kg" || field === "reps")) prRefresh(ex);
  const rEl = $("exRight_" + exIdx);
  if (rEl) rEl.textContent = exRightText(ex);
  updateActiveProgress();
  saveState();
  if (typeof nativeTimerNext === "function") nativeTimerNext();   // v96: kilit ekranındaki "Sıradaki"
}

// v99: REKOR TEK KURAL: set, geçmişteki en iyiden ve bugün kendinden ÖNCEKİ satırlardan iyiyse rekordur ("Antrenmanı düzelt" gibi;
// aynı hareket günde iki kez varsa burada her biri kendi içinde sayılır).
// ✓, düzeltme, silme, geri al ve tür değişince hareketin bütün işaretleri yeniden hesaplanır; sonuç dokunma sırasına bağlı değildir.
// Ekran yeniden çizilmez (klavye açık olabilir), yalnız yıldız değişir.
function prRefresh(ex) {
  const e = activeDay().exercises.indexOf(ex);
  woPr(ex).forEach(i => {
    const no = document.querySelector(`#gymRoot [data-set-no="${e}-${i}"] .set-no`), star = no && no.querySelector(".set-star"), car = no && no.querySelector(".set-car");
    if (star) star.remove();
    if (car && ex.sets[i].pr) car.insertAdjacentHTML("beforebegin", SET_STAR);
  });
}

// ✓'den sonraki dinlenme (set "yapıldı" işaretliyken sorulur): sn · 0 = yok · -1 = drop sete geçiliyor, çalışan dinlenme durur
function restAfterSet(day, exIdx, sIdx) {
  const ex = day.exercises[exIdx];
  if (ex.kind === "cardio") return 0;
  // v75: süperset/devre içinde tur bitmediyse dinlenme yok; tur sonunda grubun son hareketinin dinlenmesi
  // v99: sıra GRUBUN içinden sorulur; önceki bir hareket yarımken A1'den sonra dinlenme başlıyordu
  const g = ssInfo(day)[exIdx], p = g ? ssPick(day, exIdx) : null;
  if (p && p.e > exIdx) return 0;
  const nx = ex.sets[sIdx + 1];
  if (nx && nx.tp === "d" && !nx.done) return -1;   // v96: drop sete dinlenmeden geçilir; ısınmada en çok 60 sn
  const left = o => o.sets.some(x => !x.done);
  // v99: öndeki bir hareket yarım kaldıysa da dinlenme başlar (kullanıcı kararı); orada yalnız ısınma seti kaldıysa başlamaz
  if (!left(ex) && !day.exercises.some((o, i) => i !== exIdx && (i > exIdx || (g && i >= g.first) ? left(o) : workSets(o).some(x => !x.done)))) return 0;
  const rest = num((g ? day.exercises[g.last] : ex).rest ?? state.settings.restSec, 90);
  return isWarmSet(ex.sets[sIdx]) ? Math.min(rest, 60) : rest;
}
// Setin işaretini çevirir (kayıt + rekor). live: kilit ekranından (57-kilit-ekrani.js); sayacı ve çizimi o yapar, at = basıldığı an.
function markSetDone(exIdx, sIdx, live, at) {
  const day = activeDay(), ex = day.exercises[exIdx];
  const s = ex.sets[sIdx];
  dropUndo("state");   // v96: eski bir "Geri al" bu işareti geri almasın
  woSetDone(day, ex, sIdx, !s.done, at);
  if (s.done && !state.workoutStartedAt) state.workoutStartedAt = Date.now();
  if (!s.done && !live && !workoutInProgress()) state.workoutStartedAt = 0;
  if (s.done) effAsk = ex.kind === "weight" && !isWarmSet(s) && !EFFORT_LABELS[s.e] ? { day, ex, s } : null;   // v103
  if (s.done) {
    if (!live && typeof nativeHaptic === "function") nativeHaptic("set");   // v89: iPhone uygulamasında hafif titreşim
  }
  prRefresh(ex);
  // ters sırayla işaretlemede (önce 100, sonra 90) hafif set için bildirim çıkmaz
  if (s.done && s.pr && !ex.sets.some(o => o !== s && o.done && !isWarmSet(o) && e1rm(o.kg, o.reps) >= e1rm(s.kg, s.reps))) toast(trFill(wTxt(t("YENİ REKOR! {name}: {kg} kg × {reps} (1RM ~{rm} kg)", { kg: fmtWNum(num(s.kg)), reps: String(num(s.reps)), rm: String(Math.round(wRaw(e1rm(s.kg, s.reps)))) })), { name: exNameL(ex.name) }), "pr");
}
// Yeniden çizimde üstteki içerik uzar/kısalırsa (öneri kartı kalkar, "Tahmini 1RM" gelir) sel öğesi parmağın altında kalır (v103)
function keepPlace(sel, draw) {
  const a = document.querySelector(sel), y0 = a ? a.getBoundingClientRect().top : 0;
  draw();
  const b = a && document.querySelector(sel), d = b ? b.getBoundingClientRect().top - y0 : 0;
  if (Math.abs(d) > 1) window.scrollBy(0, d);
}
function toggleSetDone(exIdx, sIdx) {
  const ex = activeDay().exercises[exIdx], s = ex.sets[sIdx];
  liveUndo = "";   // v98: kilit ekranındaki geri al oku yalnız oradan basılan SON seti alır
  markSetDone(exIdx, sIdx);
  const ssG = ex.kind !== "cardio" ? ssInfo(activeDay())[exIdx] : null;
  if (s.done) {
    const rest = restAfterSet(activeDay(), exIdx, sIdx);
    if (rest > 0) startTimer(rest, "Dinlenme • " + ex.name);
    else if (rest < 0 && timer.running && String(timer.label).startsWith("Dinlenme")) stopTimer();
  }
  keepPlace(`#gymRoot [data-set-row="${exIdx}-${sIdx}"]`, renderAll);
  if (s.done && typeof animSetTick === "function") animSetTick(exIdx, sIdx, !!s.pr);   // v55 ANİM: set tiki (+ rekor parıltısı)
  if (s.done && ex.sets.every(x => x.done) && typeof animExDone === "function") animExDone(exIdx);   // v57 ANİM: hareket tamam
  if (s.done && ssG) {   // v75: grupta sıradaki harekete kaydır
    const p = ssPick(activeDay(), exIdx) || nextSetPtr(activeDay());
    if (p && p.e !== exIdx && p.e >= ssG.first && p.e <= ssG.last) gymGoNext(p.e, s.pr);   /* v80 ANİM: hareket kartı geçişi */
    else if (ex.sets.every(x => x.done) && p && p.e !== exIdx) gymGoNext(p.e, s.pr);
  } else if (s.done && ex.sets.every(x => x.done)) {
    const day = activeDay();
    const j = day.exercises.findIndex((o, i) => i > exIdx && o.sets.some(x => !x.done));
    if (j >= 0) gymGoNext(j, s.pr);   /* v80 ANİM: hareket kartı geçişi */
  } else if (s.done) nextSetReveal(exIdx);   // v96
}

function updateExerciseNote(exIdx, val) {   // v78: not harekete bağlı (bütün günlerde aynı)
  const ex = activeDay().exercises[exIdx];
  if (!ex) return;
  setExNote(ex.name, val);
  saveState();
}

function addSetToExercise(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const last = ex.sets[ex.sets.length - 1], back = trimTake(activeDay(), ex);
  if (back) ex.sets.push(back);
  else if (ex.kind === "cardio") ex.sets.push(makeCardioRow(last ? last.min : 10, "", last ? last.lvl : ""));
  else if (ex.kind === "time") ex.sets.push({ sec: last ? last.sec : 45, target: (last ? last.sec : 45) + " sn", done: false });
  else ex.sets.push({ kg: last ? last.kg : 0, reps: last ? last.reps : 10, target: last ? last.target : "8–12", done: false });
  syncTargetCount(ex);
  renderAll();
  if (typeof animNewSet === "function") animNewSet(exIdx);   /* v80 ANİM: vurgu (yeni set) */
}

function removeLastSetFromExercise(exIdx) {
  const ex = activeDay().exercises[exIdx];
  deleteSet(exIdx, ex.sets.length - 1);   // v96: Geri al ile
}

// v103 ANİM: Programım'da satırların yeri değişince kalanlar yeni yerine kayar (sürükleyip bırakma, taşıma, kaldırma)
function exRowsAt() { return animOK() ? new Map([...document.querySelectorAll("#progExList [data-ex-row]")].filter(r => r.offsetParent).map(r => [activeDay().exercises[+r.dataset.exRow], r.getBoundingClientRect().top])) : null; }
function exRowsFlip(at) {
  if (at && at.size) document.querySelectorAll("#progExList [data-ex-row]").forEach(r => {
    const y = at.get(activeDay().exercises[+r.dataset.exRow]), d = y === undefined ? 0 : y - r.getBoundingClientRect().top;
    if (Math.abs(d) > 1) animPlay(r, [{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
  });
}
function moveExercise(exIdx, dir) {
  const arr = activeDay().exercises, at = exRowsAt();
  const j = exIdx + dir;
  if (j < 0 || j >= arr.length) return;
  [arr[exIdx], arr[j]] = [arr[j], arr[exIdx]];
  renderAll();
  exRowsFlip(at);
}

function removeExercise(exIdx) {
  const ex = activeDay().exercises[exIdx], at = exRowsAt();
  snapshot();
  const day = activeDay(), sw = ex.sw && (day.swaps || []).find(x => x.id === ex.sw);
  day.exercises.splice(exIdx, 1);
  watchForget(ex.sets);
  // v96: değiştirilen hareketin son satırı kaldırıldıysa programdaki aslı hemen yerine döner (sessizce kaybolmaz)
  const back = sw && !day.exercises.some(x => x.sw === sw.id);
  if (back) { sw.at = exIdx; swapSettle(day, [], sw.id); }
  if (!workoutInProgress()) state.workoutStartedAt = 0;
  renderAll();
  exRowsFlip(at);
  offerUndo(t("\"{name}\" kaldırıldı", { name: exNameL(ex.name) }), null, back ? t("{ad} programa geri geldi", { ad: exNameL(sw.org.name) }) : "");
}

async function addWorkoutDay() {
  const name = await uiAsk({ title: t("Yeni antrenman günü"), message: t("Günün adını yaz."), input: { value: curLang() === "en" ? `DAY ${state.workoutDays.length + 1}: ` : `${state.workoutDays.length + 1}. GÜN: `, placeholder: t("Örn: 5. GÜN: Kol") }, ok: t("Ekle") });
  if (!name || !name.trim()) return;
  state.workoutDays.push({ id: "day_" + Date.now(), name: name.trim(), exercises: [] });
  state.activeWorkoutDayIdx = state.workoutDays.length - 1;
  renderAll();
}
// v85: günü kopyala — hareketler ve set hedefleri aynı, işaretler (done/rekor/zorluk) temiz; süperset grupları yeni kimlikle
async function copyWorkoutDay() {
  const d = activeDay();
  const name = await uiAsk({ title: t("Günü kopyala"), message: t("Kopyanın adını yaz."), input: { value: t("{name} (kopya)", { name: d.name }) }, ok: t("Kopyala") });
  if (!name || !name.trim()) return;
  const cp = dayPlain(d);   // v96: bugünlük değişiklik kopyaya asıl hareketle geçer
  const exs = cp.exercises, ssMap = {};
  exs.forEach(ex => {
    (ex.sets || []).forEach(s => { s.done = false; s.pr = false; delete s.e; });
    if (typeof ex.ss === "string" && ex.ss) ex.ss = ssMap[ex.ss] || (ssMap[ex.ss] = ssNewId());
  });
  state.workoutDays.push({ id: "day_" + Date.now(), name: name.trim().slice(0, 60), exercises: exs });
  state.activeWorkoutDayIdx = state.workoutDays.length - 1;
  renderAll();
  toast(t("\"{name}\" oluşturuldu", { name: name.trim().slice(0, 60) }));
}
async function renameWorkoutDay() {
  const d = activeDay();
  const n = await uiAsk({ title: t("Günü adlandır"), message: t("Günün yeni adını yaz."), input: { value: d.name }, ok: t("Kaydet") });
  if (n && n.trim()) { d.name = n.trim(); renderAll(); }
}
async function deleteWorkoutDay() {
  if (state.workoutDays.length <= 1) { uiAlert(t("Gün silinemiyor"), t("En az bir antrenman günü kalmalı.")); return; }
  const d = activeDay();
  if (!(await uiAsk({ title: t("Gün silinsin mi?"), message: t("\"{name}\" ve içindeki tüm hareketler silinecek. 6 saniye içinde geri alabilirsin.", { name: d.name }), ok: t("Sil"), danger: true }))) return;
  if (activeDay() !== d) return;
  snapshot();
  state.workoutDays.splice(state.activeWorkoutDayIdx, 1);
  state.activeWorkoutDayIdx = Math.max(0, state.activeWorkoutDayIdx - 1);
  renderAll();
  offerUndo(t("\"{name}\" silindi", { name: d.name }));
}
function uncheckAllSets() {
  dropUndo();   // v96: silinen ✓'li set, sıfırladıktan sonra geri gelmesin
  activeDay().exercises.forEach(ex => { watchForget(ex.sets); ex.sets.forEach(s => { if (s.done) s.at = Date.now(); s.done = false; s.pr = false; delete s.e; }); });
  if (!workoutInProgress()) state.workoutStartedAt = 0;
  renderAll();
}

// v98: unutulup sonraki bir gün kaydedilen antrenman, son setin yapıldığı güne yazılır (kaydın günü ts'nin takvim günüdür).
// Aynı günse kayıt anı; son setin üstünden 20 dakikadan çok geçtiyse son setin saati (v99: 52 dakikalık antrenman akşam kaydedilince 240 dakika
// yazılıyordu). ✓ koşunun başında konmuş olabilir: ✓'li kardiyonun dakikası bu süreye eklenir. lastAt yoksa (güncellemeden önce başlamış) ve 5 saati geçtiyse başlangıç anı.
const MIN_TS = 1.5e12;   // 2017: daha eskisi bozuk saattir
const LATE_FINISH_MS = 20 * 60000;
function cardioMinOf(min) { return min <= MAX_WORKOUT_MIN ? min : 0; }   // 40 yerine 400 yazılmışsa hesaba katılmaz
function workoutEndTs(day, now = Date.now()) {   // now: "Kaydet"e basılan an (saatte olabilir)
  const st = num(state.workoutStartedAt, 0), at = num(day.lastAt, 0) || (now - st > MAX_WORKOUT_MIN * 60000 ? st : 0);
  const wait = LATE_FINISH_MS + cardioMinOf(day.exercises.reduce((a, ex) => a + (ex.kind === "cardio" ? cardioTotals(ex.sets, true).min : 0), 0)) * 60000;
  return at > MIN_TS && at < now && (now - at > wait || todayStr(new Date(at)) !== todayStr(new Date(now))) ? at : now;
}
// Tarih sırasını bozmadan ekler (araya daha yeni bir kayıt girmiş olabilir). Sona eklenmediyse parça baştan yazılır.
// İleri tarihli kaydın (saati ileri alınmış telefon) önüne geçmez: yoksa o kayıt hep "son antrenman" kalırdı.
function pushByTs(arr, x, part) {
  let i = arr.length;
  while (i > 0 && num(arr[i - 1].ts, 0) > x.ts && arr[i - 1].ts <= Date.now()) i--;
  if (i < arr.length) markPartDirty(part);
  arr.splice(i, 0, x);
  return i;
}
async function finishAndLogWorkout() {
  quickCloseWindows();   // v98: kilit ekranından bitirilirken açık kalan "Hareketi düzenle" gibi pencere, bitince sıradaki günün hareketini değiştirmesin
  const day = activeDay();
  const doneSets = woTotals(day).sets;
  const marks = () => JSON.stringify(day.exercises.map(ex => ex.sets.map(s => !!s.done))), marks0 = marks();
  if (doneSets === 0 && day.exercises.some(ex => ex.sets.some(s => s.done))) { uiAlert(t("Yalnız ısınma setleri tamamlandı"), t("Isınma setleri kayda sayılmaz. Kaydetmek için en az 1 çalışma setini işaretle.")); return; }
  if (doneSets === 0) { uiAlert(t("Henüz tamamlanan set yok"), t("Kaydetmek için en az 1 setin yanındaki onay kutusunu işaretlemelisin.")); return; }
  const end0 = workoutEndTs(day), past = todayStr(new Date(end0)) === todayStr() ? "" : ". " + t("Bu antrenmanı {date} günü yaptın; kayıt o güne yazılır.", { date: new Date(end0).toLocaleDateString(locale(), { day: "numeric", month: "long", weekday: "long" }) });
  if (!(await uiAsk({ title: t("Antrenman kaydedilsin mi?"), message: tn(doneSets, "{name} · {n} set tamamlandı", { name: day.name }) + past, ok: t("Kaydet") }))) return;
  if (activeDay() !== day) return;
  // v96: bugün değiştirilen hareket programda da kalsın mı? (kayıttan önce sorulur; uygulama kapanırsa antrenman açık kalır)
  const swapKeepIds = [];
  for (const p of swapPending(day)) {
    if (await uiAsk({ title: t("Programda da kalsın mı?"), message: t("Bu antrenmanda {a} yerine {b} seçtin.", { a: exNameL(p.a), b: exNameL(p.b) }), ok: t("Programda kalsın"), cancel: t("Sadece bugün"), dismissable: false })) swapKeepIds.push(p.id);
    if (activeDay() !== day) return;
  }
  if (marks() !== marks0) { finishAndLogWorkout(); return; }   // v98: soru açıkken kilit ekranından set tamamlandı: sayılar yeniden hesaplanır
  dropUndo(); undoSnap = null;   // v96: eski bir "Geri al" biten antrenmanı silmesin

  const { li, prList } = woFinish(day, { ts: workoutEndTs(day), startedAt: state.workoutStartedAt, keep: swapKeepIds, o: watchOpenFor(day) });
  if (!workoutInProgress()) state.workoutStartedAt = 0;
  state.gymActive = false;
  autoSelectNextDay();   // v98: "Antrenmanı başlat" (ekran, kısayol, Siri) biten günü yeniden açmasın; widget da sıradakini gösterir
  stopTimer();
  window.scrollTo(0, 0);
  renderAll();
  // v57: kısa bildirim yerine "Antrenman tamamlandı" özet penceresi (Paylaş → paylaşım kartı). finishToastText kalıpları duruyor.
  openFinishSummary(li, prList);
}

// v48: bitiş bildirimi tek cümle kalıplarıyla (süre / kardiyo / rekor var-yok birleşimleri; rekor sayısı tn)
function finishToastText(durMin, vol, cMin, prs) { return wTxt(finishToastTextKg(durMin, vol, cMin, prs)); }   // v53: imperial'de lb
function finishToastTextKg(durMin, vol, cMin, prs) {
  const v = { dur: durMin ? fmtMinutes(durMin) : "", vol: Math.round(wRaw(vol)).toLocaleString(locale()), cmin: cMin };
  if (durMin) {
    if (cMin > 0) return prs ? tn(prs, "Tebrikler! {dur}, {vol} kg tonaj, {cmin} dk kardiyo, {n} rekor kaydedildi", v) : t("Tebrikler! {dur}, {vol} kg tonaj, {cmin} dk kardiyo kaydedildi", v);
    return prs ? tn(prs, "Tebrikler! {dur}, {vol} kg tonaj, {n} rekor kaydedildi", v) : t("Tebrikler! {dur}, {vol} kg tonaj kaydedildi", v);
  }
  if (cMin > 0) return prs ? tn(prs, "Tebrikler! {vol} kg tonaj, {cmin} dk kardiyo, {n} rekor kaydedildi", v) : t("Tebrikler! {vol} kg tonaj, {cmin} dk kardiyo kaydedildi", v);
  return prs ? tn(prs, "Tebrikler! {vol} kg tonaj, {n} rekor kaydedildi", v) : t("Tebrikler! {vol} kg tonaj kaydedildi", v);
}

function deleteWorkoutLog(idx) {
  const l = state.workoutLogs[idx];
  if (!l) return;
  snapshot();
  if (l.id) {
    Object.keys(state.exerciseHistory).forEach(k => {
      state.exerciseHistory[k] = state.exerciseHistory[k].filter(s => s.logId !== l.id);
      if (!state.exerciseHistory[k].length) delete state.exerciseHistory[k];
    });
  }
  state.workoutLogs.splice(idx, 1);
  if (l.id) watchLogGone(l.id);   // v99: silinen kaydın soruları da kalkar (kimliksiz eski kayıt hiçbir soruyu silmez)
  renderAll();
  offerUndo(t("Antrenman kaydı silindi"));
}

