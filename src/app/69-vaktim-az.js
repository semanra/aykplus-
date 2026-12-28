// ============================================================================
// v104 — BUGÜN VAKTİM AZ: günün antrenmanını 45 / 30 dakikaya kısaltır. Program DEĞİŞMEZ: çıkarılan setler ve hareketler
// day.trim'de durur, antrenman bitince / gün değişince / "Tam hâline dön"e basınca yerine döner.
// day.trim = { d: hangi gün (YYYY-AA-GG), min, out: [{ p, ex }] atlanan hareketler, cut: [{ p, n: ad, k: tür, ti: eski hedef yazısı, g: kalan son setin o anki kilosu, s: çıkarılan setler }] }
// Kısaltma sürerken her harekette ex.tr = p (kısaltmadan önceki sırası); "hareketi değiştir" yeni harekete de geçirir.
// Geri koyma TEK yerde: trimRestore. swapSettle(day, …) (bitirme, kopyalama, gönderme, yapay zekâ) onu kendisi çağırır.
// ============================================================================
const TRIM_OPTS = [45, 30];
// Çok eklemli hareketler kısaltırken en son dokunulanlardır
const TRIM_BIG = /press|push-?up|şinav|\bdips?\b|pulldown|pull-?up|chin-?up|barfiks|\brow|kürek|deadlift|\brdl\b|good morning|squat|lunge|step-?up|hip thrust|glute bridge|clean|snatch|swing|thruster|itiş|çekiş/;
const TRIM_SMALL = /calf|jm press|pallof|upright|wrist|face pull|straight-arm|scap|pulse|crunch|french|svend|sissy|triceps itiş/;
const TRIM_MAJOR = ["Göğüs", "Sırt", "Ön Bacak", "Arka Bacak & Kalça"];   // o günkü son hareketi kolay kolay atlanmaz
function trimBig(ex) { const k = exKey(ex.name); return ex.kind === "weight" && TRIM_BIG.test(k) && !TRIM_SMALL.test(k); }

// Tahmini saniye (estimateMinutes de bunu kullanır). l = [{ ex, sets }]; dinlenme restAfterSet kuralıyla: süperset turunun sonunda bir kez, drop sete geçerken yok
function daySec(l) {
  let sum = 0;
  for (let i = 0, j; i < l.length; i = j) {
    for (j = i + 1; j < l.length && l[i].ex.ss && l[j].ex.ss === l[i].ex.ss;) j++;
    const g = l.slice(i, j).filter(x => x.sets.length), rest = x => num(x.ex.rest ?? state.settings.restSec, 90);
    if (!g.length) continue;
    const end = rest(g[g.length - 1]); let rounds = 0;
    g.forEach(({ ex, sets }) => {
      if (ex.kind === "cardio") { sum += sets.reduce((a, r) => a + num(r.min) * 60, 0); return; }
      let n = 0;
      sets.forEach((s, k) => {
        const warm = ex.kind === "weight" && isWarmSet(s), drop = sets[k + 1] && sets[k + 1].tp === "d";
        sum += warm ? 30 + Math.min(end, 60) : ex.kind === "time" ? num(s.sec, 40) : 40;
        if (!warm && !drop) n++;
      });
      rounds = Math.max(rounds, n);
    });
    sum += rounds * end;
  }
  return sum;
}
function minRound(sec) { return Math.max(5, Math.round(sec / 60 / 5) * 5); }
// İlk n çalışma seti (ve ısınmalar) kalır; n = 0: hiçbiri
function trimKeep(ex, n) { let c = 0; return n ? ex.sets.filter(s => (ex.kind === "weight" && isWarmSet(s)) || c++ < n) : []; }
function trimWorkN(ex) { return ex.kind === "cardio" ? ex.sets.length : workSets(ex).length; }

// Sıra: tek eklemlilerden bir set (sondan) → kardiyo → tek eklemliler (sondan) → çok eklemlilerden set → bir büyük kasın günkü son hareketi → çok eklemliler.
// Günün ilk çok eklemli hareketi hep kalır (yoksa kardiyo olmayan ilk hareket); baştaki en çok 10 dk kardiyo ısınma sayılır, o da kalır.
// Süperset birlikte azalır, birlikte atlanır. [{ ex, n: normal, to: bugün }]
function trimPlan(day, min) {
  const rows = day.exercises.map(ex => ({ ex, n: trimWorkN(ex), to: trimWorkN(ex) })), units = [];
  rows.forEach((r, i) => { const p = rows[i - 1]; if (r.ex.ss && p && p.ex.ss === r.ex.ss) units[units.length - 1].push(r); else units.push([r]); });
  const sec = () => trimSec(rows), lim = min * 60 + 149, isCar = u => u.every(r => r.ex.kind === "cardio");
  const head = units.find(u => u.some(r => trimBig(r.ex))) || units.find(u => !isCar(u)) || units[0];
  const keep = u => u === head || (u === units[0] && isCar(u) && daySec(u.map(r => ({ ex: r.ex, sets: r.ex.sets }))) <= 600);
  const big = u => u === head || u.some(r => trimBig(r.ex)), back = units.slice().reverse(), small = back.filter(u => !big(u) && !isCar(u)), bigs = back.filter(big);
  const less = u => u.forEach(r => { if (r.to > 2 && r.ex.kind !== "cardio") r.to--; }), skip = u => u.forEach(r => { r.to = 0; });
  const only = u => u.some(r => { const m = muscleOf(r.ex); return r.to && TRIM_MAJOR.includes(m) && !rows.some(x => x.to && !u.includes(x) && muscleOf(x.ex) === m); });   // kasın bugünkü son hareketi
  const run = (list, fn, not) => { for (const u of list) { if (sec() <= lim) return; if (!keep(u) || fn === less) if (!not || !not(u)) fn(u); } };
  run(small, less); run(back.filter(isCar), skip); run(small, skip, only);
  for (let k = 0; k < 20 && sec() > lim && bigs.some(u => u.some(r => r.to > 2 && r.ex.kind !== "cardio")); k++) run(bigs, less);
  run(bigs, skip, only); run(small, skip); run(bigs, skip);
  // atlanan hareket yer açtıysa seti azalanlara baştan geri ver
  units.forEach(u => { if (!u.some(r => r.to && r.to < r.n)) return; const was = u.map(r => r.to); u.forEach(r => { if (r.to < r.n) r.to++; }); if (sec() > lim) u.forEach((r, i) => { r.to = was[i]; }); });
  return rows;
}
function trimSec(rows) { return daySec(rows.map(r => ({ ex: r.ex, sets: trimKeep(r.ex, r.to) }))); }
function trimSum(rows) {
  return { ex: rows.filter(r => r.to).length, set: rows.reduce((a, r) => a + r.to, 0), less: rows.filter(r => r.to && r.to < r.n).length, skip: rows.filter(r => !r.to).length,
    min: minRound(trimSec(rows)) };
}
function trimOpts(day) { const m = estimateMinutes(day); return TRIM_OPTS.filter(o => m > o && trimSum(trimPlan(day, o)).min < m); }

function trimApply(day, min) {
  if (day.trim || dayBusy(day)) return false;
  const rows = trimPlan(day, min), T = { d: logicalToday(), min, out: [], cut: [] };
  rows.forEach(({ ex, n, to }, p) => {
    ex.tr = p;
    if (!to) { T.out.push({ p, ex }); return; }
    if (to >= n) return;
    const keep = trimKeep(ex, to);
    T.cut.push({ p, n: ex.name, k: ex.kind, ti: ex.targetInfo || "", ...(ex.kind === "weight" ? { g: num(workSets({ ...ex, sets: keep }).slice(-1)[0].kg) } : {}), s: ex.sets.filter(s => !keep.includes(s)) });
    ex.sets = keep; syncTargetCount(ex);
  });
  if (!T.out.length && !T.cut.length) { rows.forEach(r => { delete r.ex.tr; }); return false; }
  day.exercises = rows.filter(r => r.to).map(r => r.ex);
  day.trim = T;
  return true;
}
// Kilo bugün değiştiyse çıkarılan sete de geçer (kısaltma olmasa woCarry geçirirdi)
function trimKg(ex, c) {
  const l = ex.kind === "weight" && c.g !== undefined ? workSets(ex).slice(-1)[0] : null;
  if (l && num(l.kg) > 0) c.s.forEach(s => { if (!isWarmSet(s) && s.tp !== "d" && num(s.kg) === c.g) s.kg = l.kg; });
}
// Çıkarılan her şey yerine döner. Yapılmış setlere dokunmaz; bugün başka hareketle değiştirilen satır set sayısını geri alır.
function trimRestore(day) {
  const T = day.trim, orgs = (day.swaps || []).map(x => x.org);
  delete day.trim;
  if (T) {
    T.cut.forEach(c => [...day.exercises.filter(x => x.tr === c.p && !x.swR), ...orgs.filter(x => x.tr === c.p)].forEach((ex, i) => {
      const same = ex.kind === c.k && exKey(ex.name) === exKey(c.n);
      if (same) trimKg(ex, c);
      if (same) ex.sets.push(...(i ? clone(c.s) : c.s));
      else if (ex.kind !== "cardio") c.s.forEach(() => {
        const s = { ...clone(workSets(ex).slice(-1)[0] || ex.sets[ex.sets.length - 1]), done: false, pr: false };
        ["tp", "e", "id", "at", "vt", "tmp"].forEach(k => delete s[k]);
        ex.sets.push(s);
      });
      syncTargetCount(ex);
      if (same && String(c.ti).replace(/^\d+x/, "") === String(ex.targetInfo).replace(/^\d+x/, "") && trimWorkN(ex) === parseInt(c.ti, 10)) ex.targetInfo = c.ti;
    }));
    T.out.slice().sort((a, b) => a.p - b.p).forEach(({ p, ex }) => {   // kısaltmadan önceki komşusunun yanına
      ex.tr = p;
      let i = day.exercises.length;
      while (i > 0 && !(day.exercises[i - 1].tr < p)) i--;
      if (!i) { i = day.exercises.findIndex(x => x.tr > p); if (i < 0) i = day.exercises.length; }
      for (const l = day.exercises; i > 0 && l[i] && l[i - 1].ss && l[i - 1].ss === l[i].ss && l[i].ss !== ex.ss;) i++;   // kısaltılmışken bağlanan süperset bölünmez
      day.exercises.splice(i, 0, ex);
    });
  }
  [...day.exercises, ...orgs].forEach(x => { delete x.tr; });
  ssCleanDay(day);
}
// Bugünlük değişiklikleri (hareket değiştirme, kısaltma) geri alınmış kopya: programı kopyalayan / gönderen / soran kod bunu kullanır
function dayPlain(d) {
  const cp = clone({ exercises: d.exercises, swaps: d.swaps || [], ...(d.trim ? { trim: d.trim } : {}) });
  swapSettle(cp, []);
  return cp;
}
// Gün değişti: kullanılmayan kısaltma ertesi güne kalmaz. Yarım kalmış antrenman (✓ var) bitince döner.
function trimExpire() {
  const k = logicalToday();
  state.workoutDays.forEach(d => { if (!d.trim || d.trim.d === k || dayBusy(d)) return; if (d === activeDay()) quickCloseGym(); trimRestore(d); });   // açık hareket menüsü eski sıra numarasıyla başka hareketi silerdi
}
// Saat, kısaltmadan önceki programı biliyorsa çıkarılmış bir sete / harekete işlem gönderebilir: o gün tam hâline döner
function trimHas(id) {
  const d = state.workoutDays.find(x => x.trim && (x.trim.out.some(o => o.ex.id === id || o.ex.sets.some(s => s.id === id)) || x.trim.cut.some(c => c.s.some(s => s.id === id))));
  if (d) trimRestore(d);
  return !!d;
}
function trimCutOf(day, ex) { return day.trim && ex.tr != null ? day.trim.cut.find(c => c.p === ex.tr && c.s.length) : null; }
// "+ Set ekle": kısaltılmış harekette yeni set yerine çıkarılmış set geri gelir (yoksa bitince fazladan set kalırdı)
function trimTake(day, ex) { const c = trimCutOf(day, ex); if (!c || exKey(c.n) !== exKey(ex.name) || c.k !== ex.kind) return null; trimKg(ex, c); return c.s.shift(); }
// "Hareketi düzenle"de set sayısı elle yazıldı: bundan sonra o sayı geçerli
function trimForget(day, ex) { if (trimCutOf(day, ex)) day.trim.cut = day.trim.cut.filter(c => c.p !== ex.tr); }

// normalizeState: bozuk kayıt hareket kaybettirmez; okunabilen her atlanmış hareket programa döner
function trimCleanDay(day) {
  const T = day.trim;
  if (T !== undefined) {
    const P = v => Math.max(0, Math.min(500, Math.round(num(v, 0)) || 0));
    if (!isObj(T)) delete day.trim;
    else {
      T.min = TRIM_OPTS.includes(T.min) ? T.min : 45;
      T.out = (Array.isArray(T.out) ? T.out : []).filter(o => isObj(o) && isObj(o.ex) && typeof o.ex.name === "string" && o.ex.name.trim()).map(o => { normalizeExercise(o.ex); return { p: P(o.p), ex: o.ex }; });
      T.cut = (Array.isArray(T.cut) ? T.cut : []).filter(c => isObj(c) && typeof c.n === "string" && ["weight", "time", "cardio"].includes(c.k) && Array.isArray(c.s)).map(c => {
        const box = { name: c.n || "x", kind: c.k, targetInfo: "", sets: c.s.filter(isObj) };   // setler hareketin kendi temizleyicisinden geçer
        if (!box.sets.length) return null;
        normalizeExercise(box);
        return { p: P(c.p), n: c.n.slice(0, 200), k: c.k, ti: typeof c.ti === "string" ? c.ti.slice(0, 200) : "", ...(typeof c.g === "number" && isFinite(c.g) ? { g: c.g } : {}), s: box.sets };
      }).filter(Boolean);
      day.exercises.forEach(ex => { if (ex.tr !== undefined) ex.tr = P(ex.tr); });
      if (typeof T.d !== "string" || !/^\d{4}-\d\d-\d\d$/.test(T.d)) trimRestore(day);
      return;
    }
  }
  day.exercises.forEach(ex => { delete ex.tr; });
}

// ---- Ekran
function trimBtnHtml(day, inProg) {
  return inProg || day.trim || !trimOpts(day).length ? "" : `<button data-trim-open onclick="openTrim()" class="tm-hit"><span class="tm-pill">${svgI("clock", 15, 2.1)}${t("Vaktim az")}</span></button>`;
}
function trimStripHtml(day) {
  const T = day.trim;
  if (!T) return "";
  const cut = T.cut.filter(c => c.s.length).length, sub = [cut ? t("{n} azaldı", { n: cut }) : "", T.out.length ? t("{n} atlandı", { n: T.out.length }) : ""].filter(Boolean).join(", ");
  return `<div data-trim class="t-panel tm-strip"><button onclick="openTrim()" class="l"><span class="t-accent">${svgI("clock", 20, 2)}</span><span class="min-w-0"><b>${t("Bugün {n} dakika", { n: T.min })}</b><small>${sub}</small></span></button><button data-trim-back onclick="trimBack()" class="r">${t("Tam hâline dön")}</button></div>`;
}
function trimChipHtml(day, ex) {
  const c = trimCutOf(day, ex);
  if (!c || ex.swR) return "";
  const n = trimWorkN(ex);
  return `<span data-trim-chip class="t-chip tm-chip"><span class="t-accent">${svgI("clock", 13, 2.2)}</span>${t("Bugün {a} set, normalde {b}", { a: n, b: n + c.s.length })}</span>`;
}
// #exSheet'i hareket menüsünden başka pencereler de kullanır: VoiceOver doğru adı okusun
function exSheetName(ad) { $("exSheet").firstElementChild.setAttribute("aria-label", ad || t("Hareket seçenekleri")); }
let trimMin = 45;
function openTrim() {
  const day = activeDay();
  if (!day.trim) { const o = trimOpts(day); if (!o.length) return; if (!o.includes(trimMin)) trimMin = o[0]; }
  trimDraw();
  exSheetName(t("Bugün vaktim az")); openModal("exSheet");
}
function trimPick(m) { trimMin = m; trimDraw(); const b = document.querySelector(`[data-trim-min="${m}"]`); if (b) b.focus({ preventScroll: true }); }
function trimDraw() {
  const day = activeDay(), T = day.trim;
  const rows = T ? [...day.exercises.map(ex => { const c = trimCutOf(day, ex), n = trimWorkN(ex); return { ex, to: n, n: n + (c ? c.s.length : 0) }; }), ...T.out.map(o => ({ ex: o.ex, n: trimWorkN(o.ex), to: 0 }))] : trimPlan(day, trimMin);
  const s = trimSum(rows), opts = T ? [] : trimOpts(day);
  const li = r => `<div class="tm-li"><span class="${r.to ? "font-semibold" : "t-muted"}">${esc(exNameL(r.ex.name))}</span><span>${!r.to || r.ex.kind === "cardio" ? "" : r.to < r.n ? `${r.n} → <b>${tn(r.to, "{n} set")}</b>` : tn(r.n, "{n} set")}</span></div>`;
  const grp = (h, f) => { const l = rows.filter(f); return l.length ? `<div><div class="tm-h"><span>${h}</span><span>${l.length}</span></div><div class="tm-grp">${l.map(li).join("")}</div></div>` : ""; };
  const full = T ? "" : ` (${t("normalde ~{m} dk", { m: estimateMinutes(day) })})`;
  $("exSheetBody").innerHTML = `<div class="px-1 pb-2"><div class="text-xl font-bold">${T ? t("Bugün {n} dakika", { n: T.min }) : t("Bugün vaktim az")}</div><div class="text-[13px] t-muted">${t("Yalnız bu antrenman kısalır, programın değişmez.")}</div></div>
    ${opts.length > 1 ? `<div class="t-seg grid-cols-2">${opts.map(v => `<button data-trim-min="${v}" onclick="trimPick(${v})" aria-pressed="${v === trimMin}" class="${v === trimMin ? "on" : ""}">${v} ${t("dk")}</button>`).join("")}</div>` : ""}
    <div class="tm-sum"><span class="t-display text-[28px]">~${s.min} ${t("dk")}</span><span class="text-[13px] t-muted">${tn(s.ex, "{n} hareket")} · ${tn(s.set, "{n} set")}${full}</span></div>
    ${grp(t("Aynen kalıyor"), r => r.to === r.n)}${grp(t("Seti azalıyor"), r => r.to && r.to < r.n)}${grp(t("Bugün atlanıyor"), r => !r.to)}
    <div class="tm-foot">${T ? `<button onclick="closeModal('exSheet')" class="t-btn-ghost min-h-[52px] rounded-2xl text-[15px]">${t("Kapat")}</button><button onclick="closeModal('exSheet'); trimBack()" class="t-btn-outline min-h-[52px] rounded-2xl text-[15px]">${t("Tam hâline dön")}</button>`
    : `<button onclick="closeModal('exSheet')" class="t-btn-ghost min-h-[52px] rounded-2xl text-[15px]">${t("Vazgeç")}</button><button data-trim-go onclick="trimGo()" class="t-btn min-h-[52px] rounded-2xl text-[15px]">${t("{n} dakikaya kısalt", { n: trimMin })}</button>`}</div>`;
}
function trimGo() { closeModal("exSheet"); if (trimApply(activeDay(), trimMin)) renderAll(); }
function trimBack() {
  const day = activeDay();
  if (!day.trim) return;
  snapshot(); trimRestore(day); renderAll();
  offerUndo(t("Antrenman tam hâline döndü"));
}
