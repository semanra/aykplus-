// ============================================================================
// v96 — SET GİRİŞİ: silik eski değer, kilonun sonraki setlere geçmesi, sola kaydırıp silme, set türleri,
// "Önceki"ye dokununca doldurma, ısınma setlerini ekleme, bağımsız sayaç.
// Set türü: s.tp = "w" ısınma · "f" tükeniş · "d" drop set (01-temel.js SET_TYPES; alan yoksa normal). Geçmişte ısınma setleri
// sess.warm = [{kg, reps}] içinde ayrı durur; sess.sets yalnız çalışma setleridir (grafik, rekor, öneri, kas, paylaşım değişmez).
// Satır: .sw-wrap[data-set-row="e-i"] > .sw-act (Sil) + .sw-row (içerik). Kurallar .claude/rules/antrenman.md "Set girişi (v96)".
// ============================================================================
const SET_COLS = "var(--set-cols)";   // markup.html; dar ekranda kutular küçülür
const SET_TYPE_ICON = { w: "flame", f: "bolt", d: "down" };
function setTypeL(tp) { return tp === "w" ? t("Isınma") : tp === "f" ? t("Tükeniş") : tp === "d" ? t("Drop set") : t("Normal"); }
// Geçmişe yazılan set (ısınma hariç): zorluk ve tür yalnız varsa
function histSet(s) {
  const o = { kg: num(s.kg), reps: num(s.reps) };
  if (EFFORT_LABELS[s.e]) o.e = s.e;
  if (s.tp === "f" || s.tp === "d") o.tp = s.tp;
  return o;
}
// 0 KG'IN ANLAMI (v96). Kayıt hep sayı (kg: 0); yalnız gösterim ve ✓ değişir:
//  - ağırlıksız yapılabilen harekette (şınav, barfiks, split squat, lunge…) 0 → kutuda "Vücut"
//  - yapılamayanda kutu boşsa geçen seferki kilo silik görünür, ✓'ye basınca o yazılır; elle 0 yazılırsa (s.z) 0 kalır
const BW_NO = /machine|makine|smith|cable|kablo|assisted|leg press|seated calf|belt squat/;
const BW_YES = /split squat|lunge|step-?up|cossack|sissy|pistol|bodyweight|vücut a[ğg][ıi]rl[ıi][ğg][ıi]|single-leg (romanian|dumbbell calf)|calf raise|topuk|tibialis|glute bridge|köprü|crunch|mekik|sit-?up|leg raise|knee raise|russian twist|glute-ham|ab wheel|bench dips|air squat/;
function bwName(name) { const k = exKey(name); return !BW_NO.test(k) && (autoEquip(name) === "bodyweight" || BW_YES.test(k)); }
function canBodyweight(ex) { return ex.kind === "weight" && (ex.equip === "bodyweight" || bwName(ex.name)); }
function kgTxt(kg, bw) { return bw && !(num(kg) > 0) ? t("Vücut") : fmtWNum(num(kg)); }
function setKgFill(ex, i) {   // boş kutuya önerilen geçen seferki kilo (yoksa 0)
  const s = ex.sets[i];
  if (ex.kind !== "weight" || !s || num(s.kg) > 0 || s.z || s.done || canBodyweight(ex)) return 0;
  const h = historyFor(ex), last = h[h.length - 1], p = prevSetOf(ex, last, i);
  if (p) return Math.max(0, num(p.kg));
  if (isWarmSet(s) || !isObj(last) || last.kind !== "weight" || !Array.isArray(last.sets) || !last.sets.length) return 0;
  return Math.max(0, num((last.sets[last.sets.length - 1] || {}).kg));   // geçen seferkinden fazla set
}
// v103: kilo geçen seferden geliyorsa tekrar da oradan gelir (110 kg'ın yanında programdaki 6 yazmasın); elle yazılmışsa dokunulmaz
function setRepsFill(ex, i) {
  const s = ex.sets[i];
  if (!(setKgFill(ex, i) > 0) || s.vt) return 0;
  const h = historyFor(ex), p = prevSetOf(ex, h[h.length - 1], i);
  return p ? Math.max(0, Math.round(num(p.reps))) : 0;
}
// Silik tekrar önerisi kilo yazılınca düşer; ekranda görünen sayı kayda geçsin diye önce okunur (repsFillAll), sonra yazılır.
function repsFillAll(ex) { return ex.kind === "weight" ? ex.sets.map((_, j) => setRepsFill(ex, j)) : []; }
function repsFillKeep(ex, was) {   // önerisi düşen setlerin sırası döner
  const out = [];
  was.forEach((r, j) => { const s = ex.sets[j]; if (r > 0 && !s.done && !(setRepsFill(ex, j) > 0)) { s.reps = r; out.push(j); } });
  return out;
}
function repsBoxSync(exIdx, i) {
  const el = document.querySelector(`#gymRoot [data-fk="w-${exIdx}-${i}-reps"]`), ex = activeDay().exercises[exIdx], f = setRepsFill(ex, i);
  if (!el) return;
  el.classList.toggle("kg-son", f > 0);
  const v = f ? "" : String(num(ex.sets[i].reps));
  if (ghost.el === el) { ghost.old = v; ghost.ph = f ? String(f) : null; if (document.activeElement === el && !ghost.typed) { el.placeholder = v || f; return; } }
  el.value = v; el.placeholder = f || "";
}
function kgBox(ex, i) {
  const s = ex.sets[i];
  if (num(s.kg) > 0) return { v: fmtWNum(num(s.kg)), ph: "", cls: "" };
  if (canBodyweight(ex)) return { v: "", ph: t("Vücut"), cls: "kg-bw" };
  const f = setKgFill(ex, i);
  return f > 0 ? { v: "", ph: fmtWNum(f), cls: "kg-son" } : { v: "0", ph: "", cls: "" };
}
function kgBoxSync(exIdx, i) {
  const el = document.querySelector(`#gymRoot [data-fk="w-${exIdx}-${i}-kg"]`), b = el && kgBox(activeDay().exercises[exIdx], i);
  if (!el) return null;
  el.classList.toggle("kg-bw", b.cls === "kg-bw"); el.classList.toggle("kg-son", b.cls === "kg-son");
  if (ghost.el === el) { ghost.old = b.v; ghost.ph = b.ph || null; if (document.activeElement === el && !ghost.typed) { el.placeholder = b.v || b.ph; return el; } }
  el.value = b.v; el.placeholder = b.ph;
  return el;
}
// Numara: ısınma setleri kendi içinde, çalışma setleri kendi içinde sayılır
function setNo(ex, i) {
  const w = ex.kind === "weight" && isWarmSet(ex.sets[i]);
  let n = 0;
  for (let j = 0; j <= i && j < ex.sets.length; j++) if (ex.kind !== "weight" || isWarmSet(ex.sets[j]) === w) n++;
  return n;
}
function setNameL(ex, i) { return isWarmSet(ex.sets[i]) ? t("Isınma {n}", { n: setNo(ex, i) }) : t("{n}. set", { n: setNo(ex, i) }); }
function syncTargetCount(ex) {
  if (ex.kind !== "cardio" && typeof ex.targetInfo === "string") ex.targetInfo = ex.targetInfo.replace(/^\d+x/, Math.max(1, workSets(ex).length) + "x");
}
function prevSetOf(ex, last, i) {
  if (!last || last.kind !== "weight" || ex.kind !== "weight") return null;
  const list = isWarmSet(ex.sets[i]) ? last.warm : last.sets;
  const p = Array.isArray(list) ? list[setNo(ex, i) - 1] : null;
  return isObj(p) ? p : null;
}

// --- satır parçaları ---
const SET_STAR = `<span class="set-star" aria-hidden="true">★</span>`;   // rekor (prRefresh de kullanır)
function setBadgeHtml(ex, exIdx, s, i, lit, effLbl) {
  const tp = SET_TYPES.includes(s.tp) ? s.tp : "";
  const star = s.pr ? SET_STAR : "";
  return `<button onclick="openSetSheet(${exIdx}, ${i})" data-set-no="${exIdx}-${i}" aria-label="${esc(t("{set}, türü {tur}. Değiştir", { set: setNameL(ex, i), tur: setTypeL(tp) }))}" class="w-11 h-14 flex flex-col items-center justify-center">
      <span class="set-no ${tp ? "tp-" + tp : ""} t-display ${lit ? "text-[var(--t-text)]" : "t-dim"}">${tp ? svgI(SET_TYPE_ICON[tp], 17, 2.3) : setNo(ex, i)}${star}<span class="set-car" aria-hidden="true">${svgI("chevD", 9, 3.4)}</span></span>${effLbl}</button>`;
}
function prevCellHtml(exIdx, s, i, p, nm, bw) {
  if (!p) return `<span class="text-[13px] t-dim">—</span>`;
  const pk = kgTxt(p.kg, bw), txt = `${pk}×${num(p.reps)}`, two = `<span class="pv">${pk}</span><span class="pv">×${num(p.reps)}</span>`;   // dar ekranda iki satır
  if (s.done || (num(p.kg) === num(s.kg) && num(p.reps) === num(s.reps))) return `<span class="text-[13px] t-dim truncate">${two}</span>`;
  return `<button onclick="fillPrevSet(${exIdx}, ${i})" data-prev="${exIdx}-${i}" aria-label="${esc(t("{set}: önceki değeri yaz, {v}", { set: nm, v: txt }))}" class="pv-btn h-11 min-w-0 -ml-1 px-1 text-left text-[13px] t-muted truncate"><span class="set-prev">${two}</span></button>`;
}
function swipeRowHtml(ex, exIdx, i, html) {
  return `<div class="sw-wrap" data-set-row="${exIdx}-${i}"><button class="sw-act" tabindex="-1" aria-hidden="true" onclick="deleteSetAnim(${exIdx}, ${i})"><span>${svgI("trash", 18, 2)}${t("Sil")}</span></button>${html}</div>`;
}
function setRowEl(exIdx, sIdx) { return document.querySelector(`#gymRoot [data-set-row="${exIdx}-${sIdx}"]`); }

// --- kilo: aynı eski kilodaki, aynı türdeki, yapılmamış SONRAKİ setlere de geçer ---
// Aynı kutu yeniden düzeltilirse (60 → 70 → 60) yalnız ilk seferde taşınan setler izler: başından farklı olan sete dokunulmaz.
let carryMem = { s: null, skip: [] };
function carrySetKg(exIdx, sIdx, oldKg) {
  const ex = activeDay().exercises[exIdx], s = ex.sets[sIdx];
  if (carryMem.s !== s) carryMem = { s, skip: ex.sets.filter((o, j) => j > sIdx && num(o.kg) !== num(oldKg)) };
  woCarry(ex, sIdx, oldKg, carryMem.skip).forEach(j => {
    const el = kgBoxSync(exIdx, j);
    if (el) animValue(el);
  });
}
function fillPrevSet(exIdx, sIdx) {
  const ex = activeDay().exercises[exIdx], s = ex && ex.sets[sIdx];
  const h = ex ? historyFor(ex) : [];
  const p = s && prevSetOf(ex, h[h.length - 1], sIdx);
  if (!p || s.done) return;
  delete s.z;
  s.kg = Math.max(0, num(p.kg)); s.reps = Math.max(0, num(p.reps)); s.vt = Date.now();   // v99
  renderAll();
  ["kg", "reps"].forEach(f => animValue(document.querySelector(`#gymRoot [data-fk="w-${exIdx}-${sIdx}-${f}"]`)));
}

// --- "Set nasıl geçti?" (v103): dinlenme çubuğunun içinde; dinlenme başlamayan sette (süperset, drop, son set) çubuk sayaçsız açılır ---
let effAsk = null;   // { day, ex, s } son ✓'lenen çalışma seti (kaydedilmez)
function effAskIdx() {
  const a = effAsk;
  if (!a || state.activeTab !== "gym" || state.gymView !== "today" || !state.gymActive || activeDay() !== a.day || !a.s.done || EFFORT_LABELS[a.s.e]) return null;
  const e = a.day.exercises.indexOf(a.ex), i = e < 0 ? -1 : a.ex.sets.indexOf(a.s);
  return i < 0 || isWarmSet(a.s) ? null : { e, i };
}
function effAskPaint(byTimer) {
  const box = $("restAsk"), pill = $("restPill"), row = $("restRow"), p = effAskIdx(), timed = !row.classList.contains("hidden");
  const was = !pill.classList.contains("hidden"), asked = !box.classList.contains("hidden"), g = was && !p && !timed && !byTimer ? animPillGhost() : null;
  const key = p ? `${p.e}-${p.i}-${timed}-${curLang()}` : "";
  if (p && box.dataset.k !== key) box.innerHTML = effortRowHtml(p.e, effAsk.s, p.i, setNo(effAsk.ex, p.i),
    timed ? "" : `<button onclick="effAskClose()" aria-label="${t("Kapat")}" class="w-11 h-11 -my-3 -mr-1.5 shrink-0 flex items-center justify-center t-muted">${svgI("x", 18, 2.2)}</button>`);
  if (!p) box.innerHTML = "";
  box.dataset.k = key;
  box.classList.toggle("hidden", !p);
  pill.classList.toggle("ask-only", !!p && !timed);
  pill.classList.toggle("hidden", !p && !timed);
  // bildirimler ve sayfanın sonu, uzayan çubuğun üstünde kalsın
  const x = p ? Math.max(0, $("restPillInner").offsetHeight - 66) : 0;
  // yalnız iki öğeye yazılır: <html>'e yazılan değişken bütün sayfanın stilini yeniden hesaplatıyordu (set işaretlemede en pahalı iş)
  if (effAskPaint.x !== x) { effAskPaint.x = x; $("toastWrap").style.setProperty("--pill-x", x + "px"); $("gymRoot").style.paddingBottom = x ? x + "px" : ""; }
  /* v103 ANİM: bildirim ve dinlenme çubuğu çıkışı */
  if (!was && (p || timed)) animPillIn(); else if (p && !asked) animAskIn();
  animPillOut(g);
}
function effAskClose() { effAsk = null; effAskPaint(); }
function restSkip() { effAsk = null; stopTimer(); }   // "Atla": çubuk bütünüyle kapanır

// --- silme ---
function deleteSet(exIdx, sIdx) {
  const ex = activeDay().exercises[exIdx];
  if (!ex || !ex.sets[sIdx]) return false;
  if (ex.sets.length <= 1) { toast(t("Son set silinemez. Hareketi ⋯ menüsünden kaldırabilirsin."), "error"); return false; }
  const name = setNameL(ex, sIdx), day = activeDay(), startedAt = state.workoutStartedAt;
  const gone = ex.sets.splice(sIdx, 1)[0];
  watchForget([gone]);
  syncTargetCount(ex);
  prRefresh(ex);
  if (!workoutInProgress()) state.workoutStartedAt = 0;
  renderAll();
  offerUndo(ex.kind === "cardio" ? t("Bölüm silindi") : t("{set} silindi", { set: name }), () => {
    // yalnız bu set geri gelir; arada yazılanlar ve işaretler durur
    const d = state.workoutDays.find(x => x === day), i = d ? d.exercises.indexOf(ex) : -1;
    if (i < 0) { toast(t("Geri alınamadı: hareket değişmiş"), "error"); return; }
    ex.sets.splice(Math.min(sIdx, ex.sets.length), 0, gone);
    watchForget([gone], true);
    if (gone.done && !state.workoutStartedAt) state.workoutStartedAt = startedAt;
    syncTargetCount(ex);
    prRefresh(ex);
    renderAll();
    const w = d === activeDay() ? setRowEl(i, ex.sets.indexOf(gone)) : null;
    if (w && animOK()) animPlay(w, [{ opacity: 0, transform: "translateX(-40%)" }, { opacity: 1, transform: "none" }], { duration: 240, easing: ANIM_EASE });
    toast(t("Geri alındı"));
  });
  return true;
}
// ✓ sonrası: aynı hareketin sıradaki seti dinlenme sayacının / sekmelerin arkasında kaldıysa görünür yere kayar
function nextSetReveal(exIdx) {
  requestAnimationFrame(() => {
    const p = nextSetPtr(activeDay()), row = p && p.e === exIdx ? setRowEl(p.e, p.s) : null;
    if (!row) return;
    const pill = $("restPill").classList.contains("hidden") ? null : $("restPillInner"), nav = document.querySelector(".bottom-nav");
    const hi = Math.min(...[pill, nav].filter(Boolean).map(x => x.getBoundingClientRect().top).filter(y => y > 0), window.innerHeight) - 12;
    const d = row.getBoundingClientRect().bottom - hi;
    if (d > 0) window.scrollBy({ top: d, behavior: animOK() ? "smooth" : "auto" });
  });
}
function startSetTimer(exIdx, sIdx) {   // süreli set: süre dokunma anında okunur (kutuya yeni yazılmış olabilir)
  const ex = activeDay().exercises[exIdx], s = ex && ex.sets[sIdx];
  if (s) startTimer(num(s.sec), ex.name.slice(0, 40));
}
let setDelBusy = false;
function deleteSetAnim(exIdx, sIdx) {
  if (setDelBusy) return;
  const wrap = setRowEl(exIdx, sIdx), ex = activeDay().exercises[exIdx], gone = ex && ex.sets[sIdx];
  setSw.open = null;
  if (!wrap || !animOK() || !ex || ex.sets.length <= 1) { if (!deleteSet(exIdx, sIdx) && wrap) swClose(wrap); return; }
  const H = wrap.offsetHeight + 6, row = wrap.querySelector(".sw-row");
  setDelBusy = true;
  const done = () => {
    if (!setDelBusy) return;
    setDelBusy = false;
    if (activeDay().exercises[exIdx] !== ex || ex.sets[sIdx] !== gone) { renderAll(); return; }   // bu arada sıra değişti: başka set silinmesin
    if (!deleteSet(exIdx, sIdx)) return;
    // boşluk yumuşakça kapanır: alttaki satırlar ve kartlar eski yerinden yenisine kayar
    const els = [];
    for (let j = sIdx; j < ex.sets.length; j++) els.push(setRowEl(exIdx, j));
    els.push(document.querySelector(`#gymRoot button[onclick="addSetToExercise(${exIdx})"]`));
    for (let c = exIdx + 1; c < Math.min(exIdx + 3, activeDay().exercises.length); c++) els.push($("exCard_" + c));
    els.forEach(el => animPlay(el, [{ transform: `translateY(${H}px)` }, { transform: "none" }], { duration: 240, easing: ANIM_EASE }));
  };
  const from = getComputedStyle(row).transform;
  const a = animPlay(row, [{ transform: from === "none" ? "translateX(0)" : from }, { transform: "translateX(-105%)" }], { duration: 170, easing: "ease-in", fill: "forwards" });
  if (a) a.onfinish = done;
  setTimeout(done, a ? 260 : 0);   // güvenlik: animasyon olayı gelmese de silinir
}

// --- sola kaydırma ---
const SW_OPEN = 80;
const setSw = { pend: false, on: false, wrap: null, row: null, x0: 0, y0: 0, base: 0, dx: 0, open: null, far: false, swallow: 0, id: null };
function swSet(row, x, anim) {
  row.style.transition = anim && animOK() ? "transform .22s cubic-bezier(.22, 1, .36, 1)" : "none";
  row.style.transform = x ? `translateX(${x}px)` : "";
}
function swClose(wrap) {
  if (!wrap) return;
  const row = wrap.querySelector(".sw-row");
  if (setSw.open === wrap) setSw.open = null;
  if (!row) return;
  swSet(row, 0, true);
  setTimeout(() => { if (setSw.open !== wrap && !(setSw.on && setSw.wrap === wrap)) { wrap.classList.remove("sw-on", "sw-far"); row.style.transition = ""; } }, 230);
}
document.addEventListener("pointerdown", e => {
  setSw.pend = false;
  const tg = e.target instanceof Element ? e.target : null;
  if (setSw.open && !(tg && setSw.open.contains(tg))) swClose(setSw.open);
  const row = tg && tg.closest("#gymRoot .sw-row");
  if (!row || setSw.on || setDelBusy || e.isPrimary === false || (e.pointerType === "mouse" && e.button !== 0)) return;
  if (tg === document.activeElement && tg.matches("input")) return;   // yazılan kutuda imleç kaydırma serbest
  Object.assign(setSw, { pend: true, id: e.pointerId, wrap: row.parentElement, row, x0: e.clientX, y0: e.clientY, base: setSw.open === row.parentElement ? -SW_OPEN : 0, dx: 0, far: false });
}, { passive: true });
document.addEventListener("pointermove", e => {
  if ((!setSw.pend && !setSw.on) || e.pointerId !== setSw.id) return;
  if (!setSw.row.isConnected) { setSw.pend = setSw.on = false; return; }   // bu arada ekran yeniden çizildi
  const dx = e.clientX - setSw.x0, dy = e.clientY - setSw.y0;
  if (setSw.pend) {
    if (Math.abs(dy) > 10 && Math.abs(dy) >= Math.abs(dx)) { setSw.pend = false; return; }
    if (Math.abs(dx) < 10 || Math.abs(dx) < 1.3 * Math.abs(dy)) return;
    if (dx > 0 && !setSw.base) { setSw.pend = false; return; }
    setSw.pend = false; setSw.on = true;
    pendingFocus = { key: "", at: 0 };   // kaydırılan satırdaki kutu, silinince sonraki sette klavyeyi açmasın
    commitActiveInput();
    if (!setSw.row.isConnected) { setSw.on = false; return; }
    setSw.wrap.classList.add("sw-on");
  }
  const w = setSw.wrap.offsetWidth || 320, only = setSw.wrap.parentElement.querySelectorAll(".sw-wrap").length <= 1;
  let x = Math.min(0, setSw.base + dx);
  if (only) x = Math.max(-28, x / 4);   // tek set: silinemez, lastik gibi direnir
  setSw.dx = x;
  const far = !only && x < -Math.min(190, w * 0.55);
  if (far !== setSw.far) {
    setSw.far = far; setSw.wrap.classList.toggle("sw-far", far);
    if (far && typeof nativeHaptic === "function") nativeHaptic("set");
  }
  swSet(setSw.row, x, false);
}, { passive: true });
function swEnd(e) {
  if (e.pointerId !== setSw.id) return;   // ikinci parmak
  setSw.pend = false;
  if (!setSw.on) return;
  setSw.on = false;
  setSw.swallow = Date.now() + 350;   // kaydırmanın sonundaki tıklama kutuyu / düğmeyi açmasın
  const { wrap, row, dx, far } = setSw;
  if (!wrap.isConnected) return;
  if (e.type === "pointercancel") { swClose(wrap); return; }
  if (far) { const [a, b] = wrap.dataset.setRow.split("-").map(Number); deleteSetAnim(a, b); return; }
  if (dx < -SW_OPEN / 2) { setSw.open = wrap; swSet(row, -SW_OPEN, true); }
  else swClose(wrap);
}
document.addEventListener("pointerup", swEnd);
document.addEventListener("pointercancel", swEnd);
document.addEventListener("click", e => {
  if (!setSw.swallow) return;
  const hit = Date.now() < setSw.swallow;
  setSw.swallow = 0;
  if (hit && e.target instanceof Element && e.target.closest(".sw-wrap") && !e.target.closest(".sw-act")) { e.preventDefault(); e.stopPropagation(); }
}, true);
// İlk antrenmanda bir kez: ilk satır hafifçe sola çekilip döner (silmenin orada olduğunu gösterir)
function swipeHintOnce() {
  if (state.settings.swipeHint || !animOK()) return;
  const wrap = document.querySelector("#gymRoot .sw-wrap"), row = wrap && wrap.querySelector(".sw-row");
  if (!row || wrap.parentElement.querySelectorAll(".sw-wrap").length < 2) return;
  state.settings.swipeHint = true;
  saveState();
  setTimeout(() => {
    if (!wrap.isConnected || setSw.on) return;
    wrap.classList.add("sw-on");
    const a = animPlay(row, [{ transform: "none" }, { transform: `translateX(-${SW_OPEN}px)`, offset: 0.35 }, { transform: `translateX(-${SW_OPEN}px)`, offset: 0.65 }, { transform: "none" }], { duration: 1300, easing: "ease-in-out" });
    const off = () => { if (setSw.open !== wrap && !setSw.on) wrap.classList.remove("sw-on"); };
    if (a) a.onfinish = off; else off();
  }, 900);
}

// --- set türü penceresi (numaraya dokununca) ---
const SET_TYPE_INFO = {
  "": "Çalışma seti", w: "Tonaja, rekora ve set sayısına girmez", f: "Son tekrara kadar gittin", d: "Kiloyu düşürüp dinlenmeden devam"
};
// Pencere seti nesnesiyle hatırlar: açıkken sıra değişirse (Geri al) işlem yine doğru sete gider, set yoksa hiçbir şey yapılmaz
let sheetSet = null;
function sheetSetDo(fn) {
  const h = sheetSet;
  sheetSet = null;
  closeModal("exSheet");
  const e = h ? activeDay().exercises.indexOf(h.ex) : -1, i = e < 0 ? -1 : h.ex.sets.indexOf(h.s);
  if (i >= 0) fn(e, i);
}
function openSetSheet(exIdx, sIdx) {
  const ex = activeDay().exercises[exIdx], s = ex && ex.sets[sIdx];
  if (!s || ex.kind !== "weight" || setDelBusy) return;
  sheetSet = { ex, s };
  const cur = SET_TYPES.includes(s.tp) ? s.tp : "";
  const opt = tp => `<button onclick="sheetSetDo((e, i) => setSetType(e, i, '${tp}'))" data-set-type="${tp || "n"}" aria-pressed="${cur === tp}" class="w-full min-h-[60px] rounded-2xl px-2.5 py-2 flex items-center gap-3.5 bg-[var(--t-elev0)] text-left ${cur === tp ? "ring-[1.5px] ring-inset ring-[var(--t-acc-text)]" : ""}">
      <span class="w-10 h-10 shrink-0 flex items-center justify-center"><span class="set-no ${tp ? "tp-" + tp : ""} t-display">${tp ? svgI(SET_TYPE_ICON[tp], 17, 2.3) : isWarmSet(s) ? "1" : setNo(ex, sIdx)}</span></span>
      <span class="flex-1 min-w-0 flex flex-col gap-0.5"><span class="text-[15px] font-semibold">${setTypeL(tp)}</span><span class="text-xs t-muted">${t(SET_TYPE_INFO[tp])}</span></span>
      ${cur === tp ? `<span class="t-accent">${svgI("check", 20, 2.6)}</span>` : ""}</button>`;
  $("exSheetBody").innerHTML = `
    <div class="px-1 pb-2"><div class="text-xl font-bold">${esc(setNameL(ex, sIdx))}</div><div class="text-[13px] t-muted">${esc(exNameL(ex.name))}</div></div>
    ${s.done && !isWarmSet(s) ? `<div class="px-1 pb-3">${effortRowHtml(exIdx, s, sIdx, setNo(ex, sIdx)).replace(/onclick="setEffort\(\d+, \d+, (\d)\)"/g, 'onclick="sheetSetDo((e, i) => setEffort(e, i, $1))"')}</div>` : ""}
    ${["w", "", "f", "d"].map(opt).join("")}
    ${ex.sets.length > 1 ? `<button onclick="sheetSetDo(deleteSetAnim)" data-set-del class="w-full min-h-[60px] rounded-2xl px-2.5 py-2 flex items-center gap-3.5 bg-[var(--t-elev0)] text-left text-[var(--t-danger-text)]">
      <span class="w-10 h-10 shrink-0 rounded-xl bg-[var(--t-danger-bg)] flex items-center justify-center">${svgI("trash", 20, 1.9)}</span><span class="text-[15px] font-semibold">${t("Seti sil")}</span></button>` : ""}
    <button onclick="closeModal('exSheet')" class="w-full h-[52px] rounded-2xl bg-[var(--t-elev2)] font-bold text-[15px] mt-2">${t("Kapat")}</button>`;
  exSheetName(); openModal("exSheet");
}
function setSetType(exIdx, sIdx, tp) {
  const ex = activeDay().exercises[exIdx], s = ex && ex.sets[sIdx];
  closeModal("exSheet");
  if (!s || ex.kind !== "weight") return;
  if (s.tp === "f" && tp !== "f" && s.e === 4) delete s.e;   // türün kendiliğinden yazdığı zorluk da gider
  if (SET_TYPES.includes(tp)) s.tp = tp; else delete s.tp;
  if (tp === "w") { s.pr = false; delete s.e; }
  if (tp === "f" && s.done && !s.e) s.e = 4;
  syncTargetCount(ex);
  prRefresh(ex);
  renderAll();
  const el = document.querySelector(`#gymRoot [data-set-no="${exIdx}-${sIdx}"] .set-no`);
  if (animOK()) animPlay(el, [{ transform: "scale(.5)" }, { transform: "scale(1.25)", offset: 0.55 }, { transform: "none" }], { duration: 320, easing: "ease-out" });
}

// --- plaka / kademe aracındaki ısınma setlerini antrenmana ekler (yapılmamış eski ısınma setlerinin yerine) ---
let warmAddList = [];
function warmAddBtnHtml(list) {   // list: [{ kg (gösterim biriminde), reps }]
  const ex = plateCtx && activeDay().exercises[plateCtx.exIdx];
  warmAddList = list.map(w => ({ kg: isImperial() ? dispToKg(w.kg) : round2(w.kg), reps: w.reps }));
  if (!ex || ex.kind !== "weight" || !list.length || workSets(ex).some(s => s.done)) return "";
  return `<button onclick="addWarmupSets()" id="warmAddBtn" class="w-full w-btn min-h-[48px] rounded-2xl text-[14px] font-bold mt-3 flex items-center justify-center gap-2">${svgI("flame", 18, 2.2)}${tn(list.length, "{n} ısınma setini antrenmana ekle")}</button>`;
}
// Setlerin altındaki "+ Isınma": hiç ısınma yoksa çalışma kilosuna göre önerilen setler, öneri yoksa (kilo boş / hafif,
// kademe tanımsız) tek boş ısınma seti; ısınma varsa bir tane daha.
function quickWarmup(exIdx) {
  const ex = activeDay().exercises[exIdx];
  if (!ex || ex.kind !== "weight") return;
  const warm = ex.sets.filter(isWarmSet), w0 = workSets(ex)[0];
  const W = w0 ? num(kgToDisp(num(w0.kg) || setKgFill(ex, ex.sets.indexOf(w0)))) : 0;
  let list = [];
  if (!warm.length && W > 0) {
    if (usesLevels(ex)) { const lv = levelListOf(ex); if (lv) list = warmupLevels(lv.map(v => num(kgToDisp(v))), W); }
    else if (equipOf(ex) !== "bodyweight") list = warmupSets(W, barDisp());
  }
  if (list.length) {
    plateCtx = { name: ex.name, exIdx };
    warmAddList = list.map(w => ({ kg: isImperial() ? dispToKg(w.kg) : round2(w.kg), reps: w.reps }));
    addWarmupSets();
    return;
  }
  const last = warm[warm.length - 1], at = last ? ex.sets.indexOf(last) + 1 : 0;
  ex.sets.splice(at, 0, { kg: last ? last.kg : 0, reps: last ? last.reps : 10, target: (workSets(ex)[0] || {}).target || "8–12", done: false, tp: "w" });
  syncTargetCount(ex);
  renderAll();
  const el = setRowEl(exIdx, at);
  if (el && animOK()) animPlay(el, [{ opacity: 0, transform: "translateY(-8px)" }, { opacity: 1, transform: "none" }], { duration: 240, easing: "ease-out" });
}
function addWarmupSets() {
  const exIdx = plateCtx.exIdx, ex = activeDay().exercises[exIdx];
  if (!ex || ex.kind !== "weight" || !warmAddList.length) return;
  const had = ex.sets.some(isWarmSet);
  snapshot();
  const target = (workSets(ex)[0] || ex.sets[0] || {}).target || "8–12";
  const keep = ex.sets.filter(s => !isWarmSet(s) || s.done);
  const at = keep.filter(isWarmSet).length;
  keep.splice(at, 0, ...warmAddList.map(w => ({ kg: w.kg, reps: w.reps, target, done: false, tp: "w" })));
  ex.sets = keep;
  syncTargetCount(ex);
  closeModal("chartModal");
  renderAll();
  warmAddList.forEach((w, k) => {
    const el = setRowEl(exIdx, at + k);
    if (el && animOK()) animPlay(el, [{ opacity: 0, transform: "translateY(-8px)" }, { opacity: 1, transform: "none" }], { duration: 240, delay: k * 50, easing: "ease-out", fill: "backwards" });
  });
  offerUndo(had ? t("Isınma setleri yenilendi") : t("Isınma setleri eklendi"));
}

// --- bağımsız sayaç (antrenman sürerken üst çubukta) ---
const QUICK_TIMES = [30, 60, 90, 120, 180, 300];
function syncGymTimerBtn() {
  const b = $("gymTimerBtn");
  if (!b) return;
  const on = state.activeTab === "gym" && !!state.gymActive;
  b.classList.toggle("hidden", !on); b.classList.toggle("flex", on);
  if (on) $("brandTag").classList.add("hidden");   // üç düğmeyle logo sığmıyor; açılış logosu geri açılmaz (animasyonu baştan oynardı)
}
function openQuickTimer() {
  $("exSheetBody").innerHTML = `
    <div class="px-1 pb-2"><div class="text-xl font-bold">${t("Sayaç")}</div><div class="text-[13px] t-muted">${t("Setlerden bağımsız; süreyi seç, hemen başlar.")}</div></div>
    <div class="grid grid-cols-3 gap-2" id="quickTimes">${QUICK_TIMES.map(s => `<button onclick="closeModal('exSheet'); startTimer(${s}, 'Sayac')" data-quick-sec="${s}" class="h-16 rounded-2xl bg-[var(--t-elev0)] t-display text-[24px] tabular-nums">${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}</button>`).join("")}</div>
    <button onclick="closeModal('exSheet')" class="w-full h-[52px] rounded-2xl bg-[var(--t-elev2)] font-bold text-[15px] mt-2">${t("Kapat")}</button>`;
  exSheetName(); openModal("exSheet");
  if (animOK()) document.querySelectorAll("#quickTimes button").forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "scale(.85)" }, { opacity: 1, transform: "none" }], { duration: 220, delay: 80 + i * 30, easing: "ease-out", fill: "backwards" }));
}

// Kutudaki sayı kendiliğinden değişince kısa vurgu
function animValue(el) {
  if (el && animOK()) animPlay(el, [{ transform: "scale(1)", opacity: 0.35 }, { transform: "scale(1.1)", opacity: 1, offset: 0.5 }, { transform: "none", opacity: 1 }], { duration: 340, easing: "ease-out" });
}

// ---------------------------------------------------------------------------
// SİLİK ESKİ DEĞER: data-ghost'lu sayı kutusuna dokununca eski değer soluk görünür, yazınca yerini yenisi alır;
// hiçbir şey yazılmazsa (ya da sayı olmayan bir şey yazılırsa) eski değer aynen kalır. Silmek için elle temizlemek gerekmez.
// ---------------------------------------------------------------------------
const ghost = { el: null, old: "", ph: "", typed: false };
document.addEventListener("focusin", e => {
  const el = e.target;
  if (!(el instanceof HTMLInputElement) || !el.hasAttribute("data-ghost") || ghost.el === el || el.value === "") return;
  ghost.el = el; ghost.old = el.value; ghost.ph = el.getAttribute("placeholder"); ghost.typed = false;
  el.placeholder = el.value;
  el.value = "";
});
document.addEventListener("input", e => { if (e.target === ghost.el) ghost.typed = true; }, true);
function ghostRestore(el) {   // boş / okunamayan → eski değer
  if (ghost.el !== el || isFinite(num(el.value, NaN)) || (el.dataset.ghost === "uyar" && el.value.trim())) return false;
  el.value = ghost.old;
  return true;
}
document.addEventListener("change", e => { if (e.target === ghost.el) ghostRestore(e.target); }, true);
document.addEventListener("focusout", e => {
  const el = e.target;
  if (ghost.el !== el) return;
  const back = ghostRestore(el), typed = ghost.typed;
  if (ghost.ph == null) el.removeAttribute("placeholder"); else el.placeholder = ghost.ph;
  ghost.el = null;
  if (back && typed && el.hasAttribute("oninput")) el.dispatchEvent(new Event("input", { bubbles: true }));   // canlı hesaplayan kutular eski değere döner
}, true);
// iPhone'da düğmeye dokunmak kutudan çıkarmaz: yazılan değer, düğmenin işi çalışmadan önce kaydedilir (✓'ye basınca kaybolmaz)
function commitActiveInput() {
  const a = document.activeElement;
  if (a && a.matches && a.matches("input[data-ghost], input[data-fk], input[type=text][onchange], textarea[onchange]")) a.blur();
}
// Kaydetme bir besini listeden çıkardıysa (miktara 0 yazıldı) düğmedeki satır sırası eskimiştir: o dokunma başka besine
// uygulanmasın diye durdurulur. false = tıklama durduruldu.
function commitBeforeClick(e, btn) {
  const a = document.activeElement;
  if (!a || a === btn || a.contains(btn)) return true;
  const sig = () => JSON.stringify([dayMeals(), curMeals()].map(l => l.map(m => m.items.map(i => i.foodId || "")))), before = state.activeTab === "nutrition" ? sig() : "";
  commitActiveInput();
  if (!before || sig() === before || !/\(\s*\d+\s*,\s*\d+/.test(btn.getAttribute("onclick") || "")) return true;
  e.preventDefault(); e.stopImmediatePropagation();
  return false;
}
document.addEventListener("click", e => {
  const btn = e.target instanceof Element ? e.target.closest("button, [role=button], input[type=checkbox], label") : null;
  if (!btn || !state) return;
  const box = btn.matches("input") ? btn : btn.matches("label") ? btn.control : null, code = box && box.type === "checkbox" ? box.getAttribute("onchange") : "";
  if (!commitBeforeClick(e, btn) || !code || box.isConnected) return;
  // kaydetme ekranı yeniden çizdi: tik, yeni çizilen aynı kutuya uygulanır (yoksa kaybolurdu)
  e.preventDefault(); e.stopImmediatePropagation();
  const nb = [...document.querySelectorAll("input[type=checkbox]")].find(x => x.getAttribute("onchange") === code);
  if (nb) nb.click();
}, true);
