// ============================================================================
// v104 — İKİ SALON (ev / spor salonu). Makine ve kablo (equipOf = "stack") kiloları salona göre ayrı; bar, plaka ve dambıl ortak.
// state.gyms = [] (özellik kapalı) | [{ id: "main", name }, { id: "g…", name }, …] · state.gymId = şu anki salon.
// İlk salon hep "main"dir ve silinemez: salonsuz bütün eski kayıtlar onundur. Öteki salonun kaydı: sess.g / log.g = salon kimliği.
// Şu anki salonun kilosu ve kademesi harekette yaşar (s.kg, ex.levels); ötekilerinki ex.gy[salon] = { k, r: çalışma setleri, w, wr: ısınma, lv: kademeler, ld }
// historyFor(ex) hareketin bu salondaki geçmişini verir; "geçen sefer", öneri, rekor ve kademe tahmini kendiliğinden salona göredir.
// ============================================================================
ICON.pin = "M12 21s6.5-6 6.5-11a6.5 6.5 0 0 0-13 0c0 5 6.5 11 6.5 11zM12 12.3a2.3 2.3 0 1 0 0-4.6 2.3 2.3 0 0 0 0 4.6z";
const GYM_MAX = 5, GYM_ID = /^(?:main|g[a-z0-9]{1,23})$/;
function gymsOn() { return state.gyms.length > 1; }
function gymName(id) { const g = state.gyms.find(x => x.id === (id || "main")); return g ? g.name : ""; }
function gymSplit(ex) { return ex.kind === "weight" && equipOf(ex) === "stack"; }
function gymKeyOf(ex) { return state.gyms.length && state.gymId !== "main" && gymSplit(ex) ? state.gymId : ""; }
// ex (nesne): yalnız bu salondakiler. Ad (metin; grafik, liste): bu salondakiler, hiç yoksa ilk salonunkiler, o da yoksa en son yapılan salonunkiler (kayıt varken asla boş dönmez).
function gymHist(x, all) {
  if (!state.gyms.length) return all;
  if (typeof x !== "string") { if (!gymSplit(x)) return all; const k = gymKeyOf(x); return all.filter(h => (h.g || "") === k); }
  if (!all.some(h => h.g)) return all;
  const k = state.gymId === "main" ? "" : state.gymId, mine = all.filter(h => (h.g || "") === k);
  if (mine.length) return mine;
  const main = all.filter(h => !h.g);
  return main.length ? main : all.filter(h => h.g === all[all.length - 1].g);
}
// Grafiğin hangi salona ait olduğu (o hareketin iki salonda da kaydı varsa)
function gymCapHtml(name) {
  const all = exHist(exKey(name)) || [], h = historyFor(name);
  return gymsOn() && h.length && (all.length > h.length || (h[h.length - 1].g || "main") !== state.gymId) ? `<div data-gym-cap class="text-[12px] text-[var(--t-muted)]">${esc(t("Salon: {ad}", { ad: gymName(h[h.length - 1].g) }))}</div>` : "";
}

// Hareketin şu anki kilo ve kademeleri → ex.gy kaydı
function gymTake(ex) {
  const wk = workSets(ex), wm = ex.sets.filter(isWarmSet);
  return { k: wk.map(s => num(s.done && s.gk !== undefined ? s.gk : s.kg)),   // gk: yapılmış set salon değişince kendi kilosunu korur, bu salonun eski kilosu burada bekler
    r: wk.map(s => num(s.reps)), w: wm.map(s => num(s.kg)), wr: wm.map(s => num(s.reps)), ...(ex.levels ? { lv: ex.levels } : {}), ...(ex.levelsAskDismiss ? { ld: 1 } : {}) };
}
function gymSwap(ex, from, to) {
  if (!gymSplit(ex)) return;
  const gy = isObj(ex.gy) ? ex.gy : {}; gy[from] = gymTake(ex);
  const o = gy[to]; delete gy[to]; ex.gy = gy;
  gymPut(ex, o);
}
// Ekipman makineden bara çevrilince makinenin kilosu bu salonun kaydında bekler, geri çevrilince döner (was: çevirmeden önceki gymTake, makine değildiyse null; kgSet: kilo elle yazıldı)
function gymEquip(ex, was, kgSet) {
  if (!state.gyms.length || !!was === gymSplit(ex)) return;
  const id = state.gymId;
  if (was) { ex.gy = { ...(isObj(ex.gy) ? ex.gy : {}), [id]: was }; return; }
  const o = isObj(ex.gy) ? ex.gy[id] : null; if (!o) return;
  delete ex.gy[id];
  if (!kgSet) gymPut(ex, ex.levels ? { ...o, lv: ex.levels } : o);
}
function gymPut(ex, o) {
  const wk = workSets(ex), wm = ex.sets.filter(isWarmSet);
  const put = (list, kg, reps) => list.forEach((s, i) => {
    if (s.done) { if (kg && kg.length) s.gk = kg[Math.min(i, kg.length - 1)]; else delete s.gk; return; }   // yapılmış set o an kaldırılan kilodur
    delete s.gk;
    s.kg = kg && kg.length ? kg[Math.min(i, kg.length - 1)] : 0;   // burada ilk kez: kutu boş (geçmişi varsa silik gelir)
    if (reps && reps.length && s.kg > 0) s.reps = reps[Math.min(i, reps.length - 1)];
    delete s.z; if (s.kg > 0) s.vt = Date.now(); else delete s.vt;   // vt: saatten geç gelen eski kilo yeni salona yazılmasın
  });
  put(wk, o && o.k, o && o.r); put(wm, o && o.w, o && o.wr);
  if (o && o.lv) ex.levels = o.lv; else delete ex.levels;
  if (o && o.ld) ex.levelsAskDismiss = true; else delete ex.levelsAskDismiss;
  delete ex.sugDismiss;
}
// Programdaki, bugünlük değiştirilen / atlanan ve saklanan önceki programlardaki bütün hareketler
function gymAllEx() {
  return [...state.workoutDays, ...(state.oldPrograms || []).flatMap(p => p.days)].flatMap(d => [...d.exercises, ...(d.swaps || []).map(x => x.org), ...(d.trim ? d.trim.out.map(o => o.ex) : [])]);
}
function gymSet(id) {
  if (id === state.gymId || !state.gyms.some(g => g.id === id)) return;
  const from = state.gymId;
  // kısaltmayla çıkarılan setler de salon değiştirir: bir anlığına hareketine döner (yoksa kendi kiloları kaybolurdu)
  const cut = state.workoutDays.flatMap(d => d.trim ? d.trim.cut.map(c => ({ c, ex: [...d.exercises, ...(d.swaps || []).map(x => x.org)].find(x => x.tr === c.p && !x.swR && x.kind === c.k && exKey(x.name) === exKey(c.n)) })) : []).filter(x => x.ex);
  cut.forEach(({ c, ex }) => ex.sets.push(...c.s));
  gymAllEx().forEach(ex => gymSwap(ex, from, id));
  cut.forEach(({ c, ex }) => { ex.sets = ex.sets.filter(s => !c.s.includes(s)); const l = workSets(ex).slice(-1)[0]; if (c.g !== undefined && l) c.g = num(l.kg); });
  state.gymId = id;
  state.workoutDays.forEach(d => d.exercises.forEach(woPr));   // yapılmış setin rekoru bu salonun geçmişine göre
}

// normalizeState
function gymClean(s) {
  const seen = new Set();
  s.gyms = (Array.isArray(s.gyms) ? s.gyms : []).filter(g => isObj(g) && typeof g.id === "string" && GYM_ID.test(g.id) && !seen.has(g.id) && seen.add(g.id))
    .map(g => ({ id: g.id, name: (typeof g.name === "string" ? g.name.trim().slice(0, 24) : "") || repairName("Salon|onarım") }));
  if (s.gyms.length && !seen.has("main")) s.gyms.unshift({ id: "main", name: repairName("Spor salonu|salon") });
  s.gyms.sort((a, b) => (b.id === "main") - (a.id === "main"));
  if (!s.gyms.some(g => g.id === s.gymId)) s.gymId = "main";
}
function gymCleanEx(ex) {
  if (ex.gy === undefined) return;
  const nums = a => (Array.isArray(a) ? a : []).slice(0, 60).map(v => Math.max(0, num(v, 0) || 0)), out = {};
  if (isObj(ex.gy)) Object.keys(ex.gy).filter(k => GYM_ID.test(k) && isObj(ex.gy[k])).slice(0, GYM_MAX * 2).forEach(k => {
    const g = ex.gy[k];
    out[k] = { k: nums(g.k), r: nums(g.r), w: nums(g.w), wr: nums(g.wr), ...(isObj(g.lv) && (g.lv.mode === "step" || g.lv.mode === "list" && Array.isArray(g.lv.list)) ? { lv: g.lv } : {}), ...(g.ld === 1 ? { ld: 1 } : {}) };
  });
  if (Object.keys(out).length) ex.gy = out; else delete ex.gy;
}

// ---- Ekran
function gymPillHtml() {
  return gymsOn() ? `<button data-gym-pill onclick="openGymPick()" aria-haspopup="dialog" aria-label="${esc(t("Salon: {ad}", { ad: gymName(state.gymId) }))}" class="tm-hit"><span class="tm-pill">${svgI("pin", 15, 2.1)}<span class="truncate">${esc(gymName(state.gymId))}</span>${svgI("chevD", 14, 2.4)}</span></button>` : "";
}
function gymChipHtml(ex, eq) {
  const l = equipL(eq, true);
  return gymsOn() && gymSplit(ex) ? `<span data-gym-chip class="t-chip tm-chip">${svgI("pin", 13, 2.2)}${esc(t("{ekipman} · {salon}", { ekipman: l, salon: gymName(state.gymId) }))}</span>` : `<span class="t-chip">${l}</span>`;
}
// Bu salonda hiç yapılmamış makinede öteki salondaki son kilo yalnız bilgi olarak yazar
function gymFirstHtml(ex) {
  if (!gymsOn() || !gymSplit(ex)) return "";
  const last = (exHist(exKey(ex.name)) || []).filter(h => h.kind === "weight" && Array.isArray(h.sets) && gymName(h.g)).slice(-1)[0];
  const kg = last ? Math.max(0, ...last.sets.map(s => num(s && s.kg))) : 0;
  return kg > 0 ? `<div data-gym-first class="text-[13px] t-muted">${t("Burada ilk kez.")} <span class="text-[var(--t-text2)] font-semibold">${esc(gymName(last.g))}: ${fmtW(kg)}</span></div>` : "";
}
function gymLast(id) { const l = state.workoutLogs.slice().reverse().find(x => x.ts && (x.g || "main") === id); return l ? t("Son antrenman {date}", { date: fmtDate(l.ts) }) : t("Henüz antrenman yok"); }
function openGymPick() {
  $("exSheetBody").innerHTML = `<div class="px-1 pb-2"><div class="text-xl font-bold">${t("Nerede çalışıyorsun?")}</div></div>
    ${state.gyms.map(g => `<button data-gym="${g.id}" onclick="gymPick('${g.id}')" aria-pressed="${g.id === state.gymId}" class="gy-row"><span class="gy-ic">${svgI("pin", 20, 1.9)}</span><span class="flex-1 min-w-0"><b class="truncate">${esc(g.name)}</b><small>${gymLast(g.id)}</small></span>${g.id === state.gymId ? `<span class="t-accent">${svgI("check", 22, 2.6)}</span>` : ""}</button>`).join("")}
    <p class="text-[13px] t-muted px-1 pt-2 leading-snug">${t("Makine ve kablo kiloların her salonda ayrı tutulur. Bar ve dambıl kiloların ortaktır.")}</p>
    <button onclick="closeModal('exSheet'); openProfile(); pfOpen('train')" class="t-btn-ghost w-full min-h-[52px] rounded-2xl text-[15px] !mt-3">${t("Salonları düzenle")}</button>`;
  exSheetName(t("Nerede çalışıyorsun?")); openModal("exSheet");
}
async function gymPick(id) {
  closeModal("exSheet");
  if (id === state.gymId) return;
  // yapılmış set varken: seans tek salona yazılır, yanlış salonda başlamış olabilir → sor
  if (state.workoutDays.some(dayBusy) && !(await askConfirm(t("Salon değişsin mi?"), t("Bugün yaptığın setler {ad} salonuna yazılır.", { ad: gymName(id) }), t("Değiştir"))) || !state.gyms.some(g => g.id === id)) return;
  dropUndo(); gymSet(id); renderAll();
}

// Profil → Antrenman ve Mobilite
function gymsUI() {
  const on = gymsOn(), box = $("pfGymsBox"), row = $("pfGymRow");
  row.classList.toggle("hidden", on);
  row.nextElementSibling.classList.toggle("!border-t-0", on);
  box.classList.toggle("hidden", !on);
  box.innerHTML = !on ? "" : `<div class="t-label mb-2.5">${t("Salonlarım")}</div><div class="t-card rounded-[22px] overflow-hidden">${state.gyms.map(g => `<div class="gy-pf" data-gym-row="${g.id}"><span class="pf-ic">${svgI("pin", 19, 1.9)}</span>
      <span class="flex-1 min-w-0"><b class="truncate">${esc(g.name)}</b><small>${t(g.id === "main" ? "Bugüne kadarki kiloların burada" : "Makine kiloların burada ayrı tutulur")}</small></span>
      <button type="button" onclick="gymRename('${g.id}')" aria-label="${esc(t("{ad}: adını değiştir", { ad: g.name }))}" class="gy-b">${svgI("edit", 19, 1.9)}</button>${g.id === "main" ? "" : `<button type="button" onclick="gymDelete('${g.id}')" aria-label="${esc(t("{ad} salonunu sil", { ad: g.name }))}" class="gy-b">${svgI("trash", 19, 1.9)}</button>`}</div>`).join("")}
      ${state.gyms.length < GYM_MAX ? `<button type="button" onclick="gymAdd()" class="gy-add">${svgI("plus", 18, 2.4)}${t("Salon ekle")}</button>` : ""}</div>`;
}
async function gymAdd() {
  if (state.gyms.length >= GYM_MAX) return;
  const n = await uiAsk({ title: t("Salon ekle"), message: t("Bu yerin adını yaz."), input: { value: "", placeholder: t("Örn: Ev") }, ok: t("Ekle") }), name = String(n || "").trim().slice(0, 24);
  if (!name) return;
  if (!state.gyms.length) state.gyms = [{ id: "main", name: t("Spor salonu|salon") }];
  state.gyms.push({ id: "g" + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), name });
  gymsUI(); renderAll();
  toast(t("{ad} eklendi. Antrenman → Bugün'de seçersin.", { ad: name }));
}
async function gymRename(id) {
  const g = state.gyms.find(x => x.id === id);
  if (!g) return;
  const n = await uiAsk({ title: t("Salonun adı"), message: "", input: { value: g.name }, ok: t("Kaydet") }), name = String(n || "").trim().slice(0, 24);
  if (!name || !state.gyms.includes(g)) return;
  g.name = name; gymsUI(); renderAll();
}
async function gymDelete(id) {
  const g = state.gyms.find(x => x.id === id);
  if (!g || id === "main") return;
  if (state.gymId === id && state.workoutDays.some(dayBusy)) { toast(t("Önce buradaki antrenmanını bitir."), "error"); return; }
  if (!(await uiAsk({ title: t("Salon silinsin mi?"), message: t("{ad} seçeneklerden kalkar. Orada yaptığın antrenmanlar Geçmiş'te durur.", { ad: g.name }), ok: t("Sil"), danger: true })) || !state.gyms.includes(g)) return;
  snapshot();
  if (state.gymId === id) gymSet("main");
  state.gyms = state.gyms.filter(x => x !== g);
  gymAllEx().forEach(ex => { if (ex.gy) { delete ex.gy[id]; if (!Object.keys(ex.gy).length) delete ex.gy; } });
  gymsUI(); renderAll();
  offerUndo(t("\"{name}\" silindi", { name: g.name }));
}
