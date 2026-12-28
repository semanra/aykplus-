// ============================================================================
// v99 — APPLE WATCH: saatten gelen işlemler (tasarım: docs/PLAN-watch.md §4). Asıl kayıt telefondadır; saat "şu set şu
// değerle, şu saatte yapıldı" diye haber verir. Saat uygulaması yoksa (AykWatch eklentisi) bu dosya hiçbir şey yapmaz.
//  • Her işlem sıra numarası (n) taşır ve BİR kez işlenir (state.watch.seen). Kayıt diske yazılmadan saate "aldım" denmez.
//  • Her antrenmanın kimliği (sid) vardır; bir sid en çok BİR kayıt üretir (done). Silinen antrenman geri gelmez.
//  • Yeri bulunamayan set silinmez, yanlış yere yazılmaz: Antrenman'daki "Saatten gelenler" kartında kullanıcıya sorulur (box).
//  • Telefonda başka gün sürüyorsa saatin antrenmanı programa ✓ koymaz, kendi köşesinde bekler (wait), bitince ayrı kayıt olur.
// state.watch = { ep: kayıt kimliği (yedekten dönünce yenilenir), seen: [{ w, n }], open: { sid, al, day, st, fin } | null,
//   done: [{ sid, al, id: kayıt, v: [[set, değer, değer anı, kayıttaki sırası, işaret anı]] }], wait: [{ sid, day, dn, st, end, old, sets }], box: [set + sid, day, dn, log, was],
//   hw: antrenman Apple Sağlık'a yazılsın mı (yok = saatte henüz sorulmadı), perm: 0 = saatte izin kapalı, last: saatten son haberin anı,
//   same: [[birleşen kimlik, asıl kimlik]]: iki cihazda ayrı başlatılıp birleşen antrenman; istek girişte asıl kimliğe çevrilir,
//   no: [[set, işaret anı]]: kullanıcının sildiği / ✓'sini kaldırdığı İŞARETİN kendisi. Yalnız o işaret geri gelmez; aynı setin başka işareti
//   (yeniden yapıldı, başka antrenman, henüz görülmemiş) gelir ya da sorulur. Telefonun saatiyle karşılaştırılmaz. }
// Set bilgisi: { s: set kimliği, x: hareket kimliği, ex: ad, kd: tür, kg, reps | sec | min, km, z, tp, e, d: 1 yapıldı / 0 geri alındı,
//   at: işaretin anı, vt: değerin anı (saatte dokunulmadıysa saatin gördüğü planın anı) }
// ============================================================================
function watchIdOk(v) { return typeof v === "string" && /^[a-z0-9]{1,24}$/i.test(v); }
function watchNewId() { return (Math.random().toString(36).slice(2, 12) + "0000000000").slice(0, 10); }
function watchTs(v) { const n = Math.round(num(v, 0)); return n > MIN_TS ? Math.min(n, Date.now()) : 0; }
function watchTxt(v, n) { return typeof v === "string" || typeof v === "number" ? String(v).trim().slice(0, n) : ""; }
function watchPlugin() { const p = isNative() ? capPlugin("AykWatch") : null; return p && p.take && p.ack ? p : null; }

// Set bilgisini temizler (saatten veya kayıttan); okunamayan için null. Değeri eksik / bozuksa vt = -1: işaret geçerli, değer değil.
function watchItem(o) {
  if (!isObj(o) || !watchIdOk(o.s)) return null;
  const kd = ["time", "cardio"].includes(o.kd) ? o.kd : "weight", ex = watchTxt(o.ex, 500);   // telefonda ad uzunluğu sınırsız: kısaltılan ad setin yerini ve geçmişini koparır
  if (!ex) return null;
  const r = { s: o.s, ex, kd, at: watchTs(o.at), vt: watchTs(o.vt) || watchTs(o.at) }, lim = (v, a) => Math.min(a, Math.max(0, num(v, 0)));
  const ok = k => isFinite(num(o[k], NaN));
  if (watchIdOk(o.x)) r.x = o.x;
  if (kd === "weight") {
    r.kg = lim(o.kg, 9999); r.reps = Math.round(lim(o.reps, 9999));
    if (!ok("kg") || !ok("reps")) r.vt = -1;
    if (o.z === 1 && !r.kg) r.z = 1;
    if (SET_TYPES.includes(o.tp)) r.tp = o.tp;
  } else if (kd === "time") { r.sec = Math.round(lim(o.sec, 36000)); if (!ok("sec")) r.vt = -1; }
  else { r.min = round1(lim(o.min, 1000)); if (ok("km") && num(o.km) > 0) r.km = Math.round(lim(o.km, 1000) * 100) / 100; if (!ok("min")) r.vt = -1; }
  if (EFFORT_LABELS[o.e]) r.e = num(o.e);
  if (o.d === 1 || o.d === 0) r.d = o.d;
  if (r.d === 0 && watchTs(o.ma)) r.ma = watchTs(o.ma);
  return r;
}
// Geri alma yalnız saatin gördüğü işareti (ma: o işaretin anı) kaldırır; telefonda sonradan konan ✓ ve sorusu durur
function watchSaw(it, at) { return it.d !== 0 || !it.ma || at <= it.ma; }
// Bekleyen setin iki bildirimi (b: yeni gelen): işareti sonra olan ✓, sonra yazılan değer geçerlidir (iki saatin paketleri sıra değiştirebilir)
function watchNewer(a, b) {
  const m = b.d === undefined || b.at < a.at || !watchSaw(b, a.at) ? a : b, v = b.vt >= a.vt ? b : a, e = b.e || a.e;
  return { ...v, ...(e ? { e } : {}), d: m.d, at: m.at };
}
// normalizeState: yalnız doğrular; bozuk parça atılır, hiç yoksa alan açılmaz
function normWatch(w) {
  if (!isObj(w)) return undefined;
  const ids = (v, n) => Array.isArray(v) ? [...new Set(v.filter(watchIdOk))].slice(-n) : [], arr = v => Array.isArray(v) ? v.filter(isObj) : [];
  const items = v => arr(v).map(watchItem).filter(Boolean).slice(0, 200), o = w.open;
  const out = { ep: watchIdOk(w.ep) ? w.ep : "", seen: [], open: null, done: [], wait: [], box: [], no: [] };
  (Array.isArray(w.no) ? w.no : []).forEach(x => { if (Array.isArray(x) && watchIdOk(x[0]) && watchTs(x[1])) out.no.push([x[0], watchTs(x[1])]); });
  out.no = out.no.slice(-400);
  arr(w.seen).forEach(x => { const n = Math.floor(num(x.n, -1)); if (watchIdOk(x.w) && n >= 0 && !out.seen.some(y => y.w === x.w)) out.seen.push({ w: x.w, n }); });
  out.seen = out.seen.slice(-8);
  if (isObj(o) && watchIdOk(o.sid) && watchTxt(o.day, 80)) {
    out.open = { sid: o.sid, al: ids(o.al, 8), day: watchTxt(o.day, 80), st: watchTs(o.st) };
    if (watchTs(o.fin)) out.open.fin = watchTs(o.fin);
  }
  arr(w.done).forEach(x => {
    if (!watchIdOk(x.sid)) return;
    const d = { sid: x.sid, al: ids(x.al, 8), id: watchTxt(x.id, 40) };
    if (Array.isArray(x.v)) d.v = x.v.filter(y => Array.isArray(y) && watchIdOk(y[0]) && typeof y[1] === "string").map(y => [y[0], y[1].slice(0, 40), num(y[2], 0), Math.floor(num(y[3], -1)), watchTs(y[4])]).slice(0, 300);
    out.done.push(d);
  });
  out.done = out.done.slice(-60);
  arr(w.wait).forEach(x => {
    if (!watchIdOk(x.sid)) return;
    const y = { sid: x.sid, day: watchTxt(x.day, 80), dn: watchTxt(x.dn, 60), st: watchTs(x.st), sets: items(x.sets) };
    if (watchTs(x.end)) y.end = watchTs(x.end);
    if (x.old === 1) y.old = 1;
    out.wait.push(y);
  });
  arr(w.box).forEach(x => {
    const y = watchItem(x);
    if (!y || !watchIdOk(x.sid)) return;
    y.sid = x.sid; y.day = watchTxt(x.day, 80); y.dn = watchTxt(x.dn, 60);
    if (watchTxt(x.log, 40)) y.log = watchTxt(x.log, 40);
    if (typeof x.was === "string") y.was = x.was.slice(0, 40);
    out.box.push(y);
  });
  const same = (Array.isArray(w.same) ? w.same : []).filter(x => Array.isArray(x) && watchIdOk(x[0]) && watchIdOk(x[1]) && x[0] !== x[1]).map(x => [x[0], x[1]]).slice(-40);
  if (same.length) out.same = same;
  if (typeof w.hw === "boolean") out.hw = w.hw;
  if (w.perm === 0) out.perm = 0;
  if (watchTs(w.last)) out.last = watchTs(w.last);
  if (watchTs(w.rst)) out.rst = watchTs(w.rst);
  out.wait = out.wait.slice(-30); out.box = out.box.slice(-300);
  return out;
}
function watchSt() {
  const W = state.watch || (state.watch = { ep: "", seen: [], open: null, done: [], wait: [], box: [], no: [] });
  if (!W.ep) W.ep = watchNewId();
  return W;
}
// Yedekten dönüldü / sıfırlandı: saatteki eski işlemler bu kayda kendiliğinden yazılmaz, karta düşer
function watchNewEpoch() { if (state.watch) state.watch.ep = watchNewId(); }

// Kalıcı kimlikler: eksik veya kopyayla çift olmuş hareket / set kimliği yenilenir (yapılmış set, yoksa ilk olan kendisininkini korur)
function woIds() {
  const seen = new Set(), miss = [], look = o => { if (!watchIdOk(o.id) || seen.has(o.id)) miss.push(o); else seen.add(o.id); };
  const all = state.workoutDays.flatMap(d => d.exercises.flatMap(ex => [ex, ...ex.sets]));
  all.filter(x => x.done).forEach(look); all.filter(x => !x.done).forEach(look);
  if (!miss.length) return;
  undoKeep(() => miss.forEach(o => { o.id = watchNewId(); }));
  saveState();
}
// "Geri al" eski kaydı getirince süren antrenmanın kimliği kaybolmasın (kimlik, kopya alındıktan sonra verilmiş olabilir)
function watchUndo(w) {
  if (!w) return;
  if (!state.watch) { state.watch = w; return; }
  if (w.ep === state.watch.ep) ["hw", "perm", "last"].forEach(k => { if (w[k] === undefined) delete state.watch[k]; else state.watch[k] = w[k]; });   // saat ayarı antrenman değildir, geri alınmaz (yedeğe dönüş geri alınıyorsa asıl kaydınki kalır)
  w.seen.forEach(x => { const y = state.watch.seen.find(z => z.w === x.w); if (!y) state.watch.seen.push(x); else y.n = Math.max(y.n, x.n); });   // işlenen istek yeniden işlenmez
  if (!state.watch.open && w.open && w.ep === state.watch.ep && !watchDone(w.open.sid)) state.watch.open = w.open;
}
// Kullanıcının sildiği işaretler ([set, işaret anı]) saat bitirince geri gelmez
function watchNoAdd(list, back) {
  if (!state.watch) return;
  const no = state.watch.no.filter(x => !list.some(y => y[0] === x[0] && y[1] === x[1]));
  state.watch.no = back ? no : [...no, ...list.filter(y => watchIdOk(y[0]) && y[1] > 0)].slice(-400);
}
function watchNo(it) { return !!state.watch && state.watch.no.some(x => x[0] === it.s && x[1] === it.at); }
// Telefonda silinen veya ✓'si kaldırılan YAPILMIŞ setler (back: silme geri alındı)
function watchForget(sets, back) {
  const W = state.watch, done = sets.filter(s => s.done), o = back && done.length && watchOpen();
  watchNoAdd(done.map(s => [s.id, num(s.at)]), back);
  if (o) W.box = W.box.filter(b => b.log || !watchHas(o, b.sid) || !done.some(s => s.id === b.s && watchVal(b.kd, s) === watchVal(b.kd, b)));   // set aynı değerle geri geldi: bu arada sorulmuşsa soru kalmaz
}

// Antrenman kaydı silindi: soruları da kalkar, içindeki setler geri gelmez (saat sürdürüyorsa yeni setleri yeni kayıt olur)
function watchLogGone(id) {
  const W = state.watch, D = W && W.done.find(d => d.id === id);
  if (!W) return;
  watchNoAdd([...((D && D.v) || []).map(v => [v[0], num(v[4])]), ...W.box.filter(b => b.log === id).map(b => [b.s, b.at])]);
  W.box = W.box.filter(b => b.log !== id);
}

// ---- antrenman oturumu -----------------------------------------------------
function dayBusy(d) { return !!d && d.exercises.some(e => e.sets.some(s => s.done)); }
function watchDayOf(id) { return state.workoutDays.find(d => String(d.id) === id) || null; }
function watchHas(o, sid) { return o.sid === sid || (o.al || []).includes(sid); }
// Birleşen antrenmanın asıl kimliği. Açık antrenman kapansa da eşleşme durur (yoksa aynı setler iki ayrı kayda girerdi)
function watchRoot(sid) {
  for (let i = 0, m; i < 5 && (m = (watchSt().same || []).find(x => x[0] === sid)); i++) sid = m[1];
  return sid;
}
// İki kimlik birleşti: karttaki soru da asıl kimliğe geçer (yoksa aynı set iki kez sorulurdu); aynı set iki kez varsa işareti sonra olan kalır
function watchBoxMove(from, to) {
  const W = state.watch;
  W.box.filter(b => b.sid === from).forEach(b => {
    const y = W.box.find(x => x !== b && x.s === b.s && x.sid === to && !x.log === !b.log);
    if (!y) b.sid = to; else if (y.at < b.at) { b.sid = to; W.box = W.box.filter(x => x !== y); } else W.box = W.box.filter(x => x !== b);
  });
}
function watchJoin(o, sid) {
  const W = watchSt();
  o.al.push(sid);
  watchBoxMove(sid, o.sid);
  W.same = [...(W.same || []).filter(x => x[0] !== sid), [sid, o.sid]].slice(-40);
}
function watchDone(sid) { return state.watch ? state.watch.done.find(d => watchHas(d, sid)) : null; }
const watchFar = (a, b) => Math.abs(num(a) - num(b)) > MAX_WORKOUT_MIN * 60000;
// Şu an açık antrenmanın kimliği. Bütün ✓'ler kalkıp antrenman sonra yeniden başladıysa eski kimlik geçmez.
function watchOpen() {
  const o = state.watch && state.watch.open;
  if (!o) return null;
  const day = watchDayOf(o.day), st = num(state.workoutStartedAt, 0);
  if (day && (dayBusy(day) ? !st || !watchFar(st, o.st) : !watchFar(Date.now(), o.st))) return o;
  state.watch.open = null;
  return null;
}
// Telefonda süren antrenmana kimlik verir (saate giden planla birlikte)
function watchOpenEnsure() {
  const o = watchOpen();
  if (o || !(workoutInProgress() || (state.gymActive && state.workoutStartedAt))) return o;
  return (watchSt().open = { sid: watchNewId(), al: [], day: String(workoutDay().id), st: num(state.workoutStartedAt, 0) || Date.now() });
}
// Telefonda bitirilen antrenmanın kimliği. Saat kullanılıyorsa kimliği henüz yoksa da verilir: kayda giren işaretler not edilir, saatin eski paketi onları yeniden sormaz
function watchOpenFor(day) { const o = watchOpen(); return o && o.day === String(day.id) ? o : state.watch ? { sid: watchNewId(), al: [] } : null; }
// Bu işaretin (set + an) girdiği kayıt
function watchSaved(it) { return it.at > 0 && state.watch.done.find(d => d.v && d.v.some(v => v[0] === it.s && num(v[4]) === it.at) && state.workoutLogs.some(l => l.id === d.id)); }
function watchVal(kd, s) { return kd === "weight" ? round2(num(s.kg)) + "|" + num(s.reps) : kd === "time" ? String(num(s.sec)) : String(num(s.min)); }
// woFinish çağırır: kimlik "bitti" olur; kayda giren setler not edilir ki sonradan gelen aynı set ikinci kez yazılmasın.
// Karttaki cevapsız sorular ve (yedekten dönünce) bekleyene düşmüş setler: kayda aynı değerle girdiyse kalkar, yoksa kayda bağlanıp sorulur.
function watchClose(o, logId, day) {
  const W = watchSt(), v = [];
  day.exercises.forEach(ex => {
    const n = [0, 0];   // çalışma, ısınma: geçmişte ayrı listelerde dururlar
    ex.sets.forEach(s => { if (!s.done) return; const i = n[ex.kind === "weight" && isWarmSet(s) ? 1 : 0]++; if (s.id) v.push([s.id, watchVal(ex.kind, s), num(s.vt), i, num(s.at)]); });
  });
  const D = { sid: o.sid, al: o.al || [], id: logId, v };
  W.done = W.done.filter(d => d.sid !== o.sid); W.done.push(D);
  W.done = W.done.slice(-60);
  W.done.slice(0, -20).forEach(d => { delete d.v; });
  const mine = x => watchHas(o, x.sid), ask = [...W.box.filter(b => mine(b) && !b.log), ...W.wait.filter(mine).flatMap(x => x.sets.filter(it => it.d === 1))];
  W.box = W.box.filter(b => !mine(b) || b.log);
  W.wait = W.wait.filter(x => !mine(x));
  ask.sort((a, b) => a.at - b.at).forEach(it => watchLate(D, it, true));
  W.wait.forEach(x => {   // yedekten önceki hâlin bekleyenlerinde aynı işaret varsa artık kayıttadır (sonradan düzeltildiyse kayda sorulur)
    x.sets = x.sets.filter(it => { if (it.d !== 1 || !v.some(q => q[0] === it.s && q[4] === it.at)) return true; watchLate(D, it); return false; });
  });
  W.wait = W.wait.filter(x => x.sets.some(it => it.d === 1) || !x.end);
  if (W.open && W.open.sid === o.sid) W.open = null;
}

// ---- işlemler --------------------------------------------------------------
// Kimliği taşıyan set. Hareketin adı telefonda değiştiyse: o harekette yapılmış set varsa aynı harekettir; yoksa null (kartta sorulur)
function watchFind(it, dayId) {
  const p = watchById(it.s);
  return p && String(p.day.id) === dayId && p.ex.kind === it.kd && (exKey(p.ex.name) === exKey(it.ex) || p.ex.sets.some(s => s.done)) ? p : null;
}
function watchById(id) {
  if (id) for (const day of state.workoutDays) for (const ex of day.exercises) {
    const i = ex.sets.findIndex(s => s.id === id);
    if (i >= 0) return { day, ex, i, s: ex.sets[i] };
  }
  return id && trimHas(id) ? watchById(id) : null;   // v104: "vaktim az" ile çıkarılmış set saatte yapıldı
}
function watchBoxPut(it, sid, day, dn, more) {
  const W = watchSt(), i = W.box.findIndex(b => b.s === it.s && b.sid === sid);
  if (i >= 0) W.box.splice(i, 1);
  W.box.push({ ...it, sid, day, dn, ...(more || {}) });
}
// Açık antrenmanın setini saatin söylediği hâle getirir. Değer ve ✓ ayrı zamanlanır: hangisi yeniyse o kalır.
// Telefonda bu işaretten SONRA kaldırılmış bir ✓ varsa sorulur (kaldırılan işaretin kendisi ise watchNo zaten eler).
function watchSet(it, o, carry) {
  if (it.d === 1 && watchNo(it)) return;
  const p = watchFind(it, o.day), W = watchSt(), old = W.box.find(b => b.s === it.s && watchHas(o, b.sid));
  if (!p || (it.d === 1 && !p.s.done && it.at < num(p.s.at))) {
    if (it.d === 1) watchBoxPut(it, o.sid, o.day, (watchDayOf(o.day) || {}).name || "");
    else if (old && it.d === 0) { if (watchSaw(it, old.at)) W.box = W.box.filter(b => b !== old); }
    else if (old) Object.assign(old, it, { d: 1, at: old.at });
    return;
  }
  if (it.d === 1) watchWaitDrop(it);
  if (it.d === 0 && p.s.done && !watchSaw(it, num(p.s.at))) return;
  if (old && (it.d !== undefined || p.s.done) && watchSaw(it, old.at)) W.box = W.box.filter(b => b !== old);   // saat bu seti yeniden bildirdi: eski sorusu kalmaz
  else if (old) Object.assign(old, it, { d: 1, at: old.at });
  const { day, ex, i, s } = p;
  if (it.vt >= num(s.vt) && it.vt > 0) {
    const kg0 = s.kg, was = watchVal(ex.kind, s) + (s.z ? "z" : "");
    if (ex.kind === "weight") { if (round2(num(s.kg)) !== round2(it.kg)) s.kg = it.kg; s.reps = it.reps; if (it.z) s.z = 1; else delete s.z; }
    else if (ex.kind === "time") s.sec = it.sec;
    else { s.min = it.min; if (it.km) s.km = it.km; }
    if (was !== watchVal(ex.kind, s) + (s.z ? "z" : "")) s.vt = it.vt;
    if (carry && ex.kind === "weight") woCarry(ex, i, kg0, ex.sets.filter(x => num(x.vt) > it.vt));
  }
  if ((it.d === 1) !== !!s.done && it.d !== undefined && it.at >= num(s.at)) woSetDone(day, ex, i, it.d === 1, it.at);
  if (s.done && it.e) s.e = it.e;
  if (s.done && !state.workoutStartedAt) state.workoutStartedAt = o.st;   // telefonda bütün ✓'ler kaldırılınca sıfırlanmıştı
  woPr(ex);
}
// Kaydedilmiş antrenmana sonradan gelen set: geçmiş sessizce değişmez, kartta sorulur. ask: soru zaten vardı (kayıttaki değer daha yeni olsa da durur)
function watchLate(D, it, ask) {
  const log = state.workoutLogs.find(l => l.id === D.id), v = D.v && D.v.find(x => x[0] === it.s), val = watchVal(it.kd, it);
  const W = watchSt(), old = !ask && W.box.find(b => b.s === it.s && watchHas(D, b.sid));
  if (log && old && it.d !== 1) {   // kartta bekleyen set saatte düzeltildi / geri alındı
    if (it.d === undefined) Object.assign(old, it, { d: 1, at: old.at });
    if (it.d === 0 ? watchSaw(it, old.at) : v && v[1] === val) W.box = W.box.filter(b => b !== old);
    return;
  }
  if (!log || it.d === 0 || (it.d === undefined ? !v : !ask && watchNo(it))) return;   // silinen antrenman geri gelmez
  if (v && (v[1] === val || (!ask && it.vt < v[2]))) return;
  // çok eski kayıt: set notları silinmiş, kayıttaki değere bakılır
  if (!D.v && (exHist(exKey(it.ex)) || []).some(h => h.logId === D.id && [...h.sets, ...(Array.isArray(h.warm) ? h.warm : [])].some(s => watchVal(it.kd, s) === val))) return;
  watchBoxPut(it, D.sid, String(log.dayId || ""), String(log.dayName || ""), { log: D.id, ...(v ? { was: v[1] } : {}) });
}
function watchAdd(op, o) {   // saatte "+ Set" / "+ Isınma"
  trimHas(op.x);
  const day = watchDayOf(o.day), ex = day && day.exercises.find(e => e.id === op.x);
  if (!ex || !watchIdOk(op.s) || state.workoutDays.some(d => d.exercises.some(e => e.sets.some(s => s.id === op.s)))) return;
  const warm = op.tp === "w" && ex.kind === "weight", src = warm ? ex.sets.filter(isWarmSet).pop() : ex.sets[ex.sets.length - 1], it = watchItem({ ...op, ex: ex.name, kd: ex.kind });
  const back = warm ? null : trimTake(day, ex);   // v104: kısaltılmış harekette çıkarılmış set geri gelir (yoksa bitince fazladan set kalırdı)
  const s = { ...(back || (src ? clone(src) : ex.kind === "weight" ? { kg: 0, reps: 10, target: (workSets(ex)[0] || {}).target || "8–12" } : {})), done: false, id: op.s };
  ["pr", "e", "at", "vt", "z", "tp"].forEach(k => delete s[k]);
  if (it.vt > 0) { if (ex.kind === "weight") { s.kg = it.kg; s.reps = it.reps; } else if (ex.kind === "time") s.sec = it.sec; else s.min = it.min; }
  if (warm) { s.tp = "w"; ex.sets.splice(ex.sets.filter(isWarmSet).length ? ex.sets.lastIndexOf(src) + 1 : 0, 0, s); } else ex.sets.push(s);
  syncTargetCount(ex);
}
// Saat km ve eğimi bilmez: kardiyo seti kayda giderken programdaki aynı setten alınır
function watchCardio(it) {
  const p = it.kd === "cardio" ? watchById(it.s) : null, s = p && p.ex.kind === "cardio" && exKey(p.ex.name) === exKey(it.ex) ? p.s : {};
  return { km: num(it.km) || num(s.km), lvl: s.lvl || "" };
}
// Saatin set listesinden (programa dokunmadan) antrenman günü: aynı adlı hareketler birleşir. base: programın o günkü hareketleri
function watchDayFrom(day, dn, list, base) {
  const exs = (base || []).map(ex => ({ ...ex, sets: ex.sets.slice() })), touched = new Set();
  list.forEach(it => {
    let ex = exs.find(e => e.kind === it.kd && exKey(e.name) === exKey(it.ex));
    if (!ex) {
      const src = day && day.exercises.find(e => exKey(e.name) === exKey(it.ex));
      exs.push(ex = { name: it.ex, kind: it.kd, sets: [], ...(src && src.muscle ? { muscle: src.muscle } : {}) });
    }
    const s = { id: it.s, done: true, pr: false, vt: it.vt };
    ["kg", "reps", "sec", "min", "km", "tp", "e"].forEach(k => { if (it[k] !== undefined) s[k] = it[k]; });
    if (it.kd === "cardio") Object.assign(s, watchCardio(it));
    ex.sets.push(s); touched.add(ex);
  });
  touched.forEach(ex => woPr(ex));
  return { id: day ? day.id : "", name: dn || (day && day.name) || t("Antrenman"), exercises: exs };
}
// Bekleyen antrenmanı ayrı kayıt yapar. Dönen: kayıt sırası, yazılacak çalışma seti yoksa -1
function watchLogWait(x) {
  const list = x.sets.filter(it => it.d === 1), day = watchDayFrom(watchDayOf(x.day), x.dn, list);
  if (!woTotals(day).sets) return -1;
  const last = Math.max(...list.map(it => it.at)), end = x.end || last;
  day.lastAt = last;
  return woFinish(day, { ts: workoutEndTs(day, end), startedAt: x.st, keep: [], o: { sid: x.sid, al: [] } }).li;
}
// Yedekten dönünce "iki cihazdaki antrenman birleşti" bilgisi (same) kaybolmuş olabilir: aynı işaret (set + an) iki bekleyende de varsa aynı antrenmandır
function watchWaitMerge(w, y) {
  const W = state.watch, o = watchOpen(), [alt, root] = o && watchHas(o, y.sid) ? [w.sid, y.sid] : [y.sid, w.sid];
  W.wait = W.wait.filter(v => v !== y);
  w.sid = root;
  w.st = Math.min(w.st, y.st);
  if (y.end) w.end = Math.max(num(w.end), y.end);
  if (y.old) w.old = 1;
  y.sets.forEach(q => {
    const i = w.sets.findIndex(z => z.s === q.s), z = w.sets[i];
    if (!z) { w.sets.push(q); return; }
    const mark = q.at > z.at ? q : z;
    w.sets[i] = { ...(num(q.vt) > num(z.vt) ? q : z), d: mark.d, at: mark.at };
  });
  w.sets.sort((a, b) => a.at - b.at);
  watchBoxMove(alt, root);
  W.same = [...(W.same || []).filter(x => x[0] !== alt && x[0] !== root), [alt, root]].slice(-40);
}
// Bekleyen antrenmanın seti. Yedekten dönünce programda aynı işaretle (aynı an) duran set ikinci kez beklemez; yalnız değeri değiştiyse sorulur.
function watchWaitSet(w, it) {
  const D = it.d === 1 && watchSaved(it);
  if (D) { watchLate(D, it); return; }
  const y = state.watch.wait.find(v => v !== w && v.sets.some(q => q.s === it.s && q.d === 1 && q.at === it.at));
  if (y) watchWaitMerge(w, y);
  const i = w.sets.findIndex(y => y.s === it.s), was = i >= 0 ? w.sets[i] : null, p = watchById(it.s);
  if (was) { w.sets[i] = watchNewer(was, it); return; }
  const W = state.watch, b = W.box.find(x => x.s === it.s && x.sid === w.sid && !x.log);   // bu set kartta zaten soruluyor: soru buraya taşınır, iki kez sorulmaz
  if (b && watchSaw(it, b.at)) {
    W.box = W.box.filter(x => x !== b);
    if (it.d === 0) return;
    const { sid, day, dn, ...v } = b, at = it.d === undefined ? b.at : it.at;
    it = { ...(it.vt < b.vt ? v : it), d: 1, at };
  }
  if (it.d === 0 || (it.d === undefined && !(p && p.s.done))) return;
  const o = watchOpen(), same = p && p.s.done && o && watchHas(o, w.sid) && it.vt > 0 && num(p.s.vt) === it.vt;   // iki cihazda ayrı işaretlenmiş ama değeri aynı anda yazılmış: aynı set
  if (p && p.s.done && (it.d === undefined || same || num(p.s.at) === it.at)) {
    if (watchVal(it.kd, it) === watchVal(p.ex.kind, p.s) || it.vt < num(p.s.vt)) return;
    it = { ...it, d: 1, at: num(p.s.at) || it.at };
  }
  w.sets.push(it);
}
// Aynı işaret programa kondu: yedekten önceki hâlin bekleyenlerinde ikinci kez sorulmaz
function watchWaitDrop(it) {
  const W = state.watch, same = q => q.s === it.s && q.d === 1 && q.at === it.at;
  if (!W.wait.some(w => w.sets.some(same))) return;
  W.wait.forEach(w => { w.sets = w.sets.filter(q => !same(q)); });
  W.wait = W.wait.filter(w => w.sets.some(q => q.d === 1) || !w.end);
}
function watchFinish(op, r) {
  const list = op.items;
  if (r.D) { list.forEach(it => watchLate(r.D, it)); return -1; }
  if (r.w) {
    list.forEach(it => watchWaitSet(r.w, it));
    r.w.end = op.at;
    const li = r.w.old ? -1 : watchLogWait(r.w);
    if (li >= 0 && !workoutInProgress() && !state.gymActive) autoSelectNextDay();
    return li;
  }
  const o = r.o, day = watchDayOf(o.day), ids = new Set(list.map(it => it.s)), extra = [], has = it => { const p = watchById(it.s); return !!p && p.day === day && p.s.done; };
  list.forEach(it => { if (watchFind(it, o.day)) watchSet(it, o); else if (!has(it)) extra.push(it); });
  // saat bitirdikten sonra telefonda set yapıldıysa kendiliğinden kapanmaz: kartta "Bitir" durur
  if (day.exercises.some(ex => ex.sets.some(s => s.done && num(s.at) > op.at && !ids.has(s.id)))) {
    o.fin = op.at; extra.forEach(it => watchBoxPut(it, o.sid, o.day, day.name));
    return -1;
  }
  const rec = extra.length ? watchDayFrom(day, day.name, extra, day.exercises) : day;
  if (!woTotals(rec).sets) return -1;
  quickCloseGym();
  const cur = activeDay() === day, li = woFinish(day, { ts: workoutEndTs(day, op.at), startedAt: Math.min(o.st || op.st, op.st || o.st), keep: [], o, rec }).li;
  if (cur) state.gymActive = false;
  if (!workoutInProgress()) { state.workoutStartedAt = 0; state.gymActive = false; autoSelectNextDay(); }
  dropUndo(); undoSnap = null;
  if (timer.running) stopTimer();
  return li;
}
// İşlem hangi antrenmanın? { D: bitmiş } | { o: açık } | { w: bekleyen } | {}: hiçbiri
function watchRoute(op) {
  const W = watchSt(), D = watchDone(op.sid);
  if (D) {
    if (state.workoutLogs.some(l => l.id === D.id) || !(op.k === "finish" ? op.items.length : op.k === "set" && op.d === 1)) return { D };
    W.done = W.done.filter(d => d !== D);   // kaydı silinmişti, saatte yeni set yapıldı: antrenman yeniden açılır, sonraki düzeltmeler de ona gider
  }
  const opens = ["start", "set", "add", "finish"].includes(op.k);   // dinlenme, atlama ve "bırak" antrenman başlatmaz
  const wait = old => {
    let w = W.wait.find(x => x.sid === op.sid);
    if (!w && (!opens || op.k === "add")) return {};
    if (!w) W.wait.push(w = { sid: op.sid, day: op.day, dn: op.dn, st: op.st, sets: [], ...(old ? { old: 1 } : {}) });
    else if (old) w.old = 1;
    return { w };
  };
  if (op.ep !== W.ep) return wait(true);
  const o = watchOpen(), day = watchDayOf(op.day);
  if (o && watchHas(o, op.sid)) return { o };
  if (!day || !opens || W.wait.some(x => x.sid === op.sid)) return wait();
  if (!workoutInProgress()) {
    if (watchFar(Date.now(), op.st)) return wait();   // günler önceki antrenman programa ✓ koymaz: bitmişse kaydolur, yarımsa kartta sorulur
    if (o && o.day === op.day) { watchJoin(o, op.sid); o.st = Math.min(o.st, op.st); return { o }; }
    return { o: watchBegin({ sid: op.sid, al: [], day: op.day, st: op.st }) };
  }
  // iki cihazda aynı gün, birbirinden habersiz başlatıldı: tek antrenman
  if (dayBusy(day) && (!o || o.day === op.day) && !watchFar(o ? o.st : num(state.workoutStartedAt, 0) || Date.now(), op.st)) {
    const p = o || watchOpenEnsure();
    if (p.day === op.day) {
      watchJoin(p, op.sid); p.st = Math.min(p.st, op.st);
      state.workoutStartedAt = Math.min(num(state.workoutStartedAt, 0) || p.st, p.st);
      return { o: p };
    }
  }
  return wait();
}
// Telefon saatin gününe geçer (✓'li başka gün yokken)
function watchBegin(o) {
  watchSt().open = o;
  const day = watchDayOf(o.day);
  day.exercises.forEach(ex => ex.sets.forEach(s => { delete s.at; }));   // kaldırılmış eski işaretler başka antrenmandandı
  setDayIdx(state.workoutDays.indexOf(day));
  state.workoutStartedAt = o.st; state.gymActive = true;
  if (state.activeTab !== "gym") state.gymView = "today";
  return o;
}
// Telefondaki antrenman bitti: saatte süren (bekleyen) antrenman programa yerleşir
function watchPromote() {
  const W = state.watch;
  if (!W || !W.wait.length || workoutInProgress() || watchOpen()) return;
  const x = W.wait.find(y => !y.old && !y.end && watchDayOf(y.day) && !watchFar(Date.now(), y.st));
  if (!x) return;
  W.wait = W.wait.filter(y => y !== x);
  const o = watchBegin({ sid: x.sid, al: [], day: x.day, st: x.st });
  x.sets.forEach(it => watchSet(it, o));
}
// Hiç set yapılmadan bırakılan antrenman telefonda açık kalmaz
function watchIdle(r) {
  const W = state.watch;
  if (r.w && !r.w.sets.length) W.wait = W.wait.filter(x => x !== r.w);
  if (!r.o || dayBusy(watchDayOf(r.o.day)) || W.box.some(b => watchHas(r.o, b.sid))) return;
  W.open = null;
  if (!workoutInProgress()) { state.workoutStartedAt = 0; state.gymActive = false; }
}
function watchOne(op) {   // kaydedilen antrenmanın sırası veya -1
  const isSet = op.k === "set" || op.k === "effort", it = isSet ? watchItem(op.k === "effort" ? { ...op, d: 1, vt: 1 } : op) : null;
  if (isSet ? !it : !["start", "add", "skip", "rest", "finish", "leave"].includes(op.k)) { diagLog("saat", new Error("okunamayan istek: " + op.k.slice(0, 20))); return -1; }   // antrenman da açmaz
  if (isSet && it.d === 1 && op.k === "set" && watchNo(it)) return -1;
  if (op.k === "finish") op.items = (Array.isArray(op.list) ? op.list : []).slice(0, 300).map(x => watchItem(isObj(x) ? { ...x, d: 1 } : x)).filter(x => x && !watchNo(x));
  const r = watchRoute(op);
  if (op.k === "finish") { const li = watchFinish(op, r); if (li < 0) watchIdle(r); return li; }
  if (op.k === "leave") { watchIdle(r); return -1; }
  if (op.k === "add") { if (r.o) watchAdd(op, r.o); return -1; }
  if (!isSet) return -1;   // start: watchRoute açtı · skip: yalnız saatin sırası · rest: watchApply
  if (op.k === "effort") {
    const p = r.o && watchFind(it, r.o.day), y = p ? p.s : r.w && r.w.sets.find(z => z.s === it.s);
    if (y && it.e && (y.done || y.d === 1)) y.e = it.e;
  }
  else if (r.D) watchLate(r.D, it);
  else if (r.o) watchSet(it, r.o, op.ok !== undefined);
  else if (r.w) watchWaitSet(r.w, it);
  return -1;
}
// list: [{ w, ep, first, n, k, sid, day, dn, st, at, … }]. Aynı işlem ikinci kez gelirse atlanır; arada eksik varsa beklenir.
function watchApply(list) {
  const W = watchSt(), box0 = W.box.length + W.wait.length;
  let any = false, rest = null, buzz = 0, hush = true, li = -1;   // hush false: saat artık haber veremiyor (söyledi veya antrenmandan çıktı), telefon devralır
  watchPromote();
  list.forEach(e => {
    if (!isObj(e) || !watchIdOk(e.w)) return;
    const n = Math.floor(num(e.n, 0)), first = Math.floor(num(e.first, 0));
    let q = W.seen.find(x => x.w === e.w);
    if (!q) { W.seen.push(q = { w: e.w, n: 0 }); W.seen = W.seen.slice(-8); }
    if (n <= q.n) return;
    if (first > q.n + 1) q.n = Math.min(first, n) - 1;    // kuyruğun başı ileride: aradaki eksikler zaten işlenmişti (yedekten dönüş), artık gelmez
    if (n !== q.n + 1) return;                            // eksik paket: saat hepsini yeniden gönderir
    // eski bir "Geri al" saatten gelen seti silmesin; dinlenme / atlama kaydı değiştirmez, düğme durur
    const quiet = ["rest", "skip", "buzz", "health"].includes(e.k), when = watchTs(e.at);
    if (quiet) undoKeep(() => { q.n = n; if (when > num(W.last)) W.last = when; if (e.k === "health") watchHealthOp(e); }); else { undoForget(); q.n = n; if (when > num(W.last)) W.last = when; }
    any = true;
    if (e.k === "health") return;
    if (e.k === "mob") { try { watchMob(e); } catch (err) { diagLog("saat", err); } return; }   // v100: antrenman değildir, antrenman açmaz
    if (e.k === "buzz") { hush = e.d !== 0; buzz = hush ? num(e.ends, 0) : 0; return; }
    const at = watchTs(e.at) || Date.now(), op = { ...e, k: String(e.k), at, st: Math.min(watchTs(e.st) || at, at), day: watchTxt(e.day, 80), dn: watchTxt(e.dn, 60) };
    if (!watchIdOk(op.sid)) return;
    op.sid = watchRoot(op.sid);
    try {
      const r = watchOne(op);
      if (r >= 0) li = r;
      if ((op.k === "set" && op.d !== undefined) || op.k === "rest") { rest = op; hush = true; buzz = 0; }
      if (op.k === "leave") { hush = false; buzz = 0; }
    } catch (err) {   // bir bozuk işlem kuyruğu kilitlemesin; yapılan set yine de kaybolmaz
      diagLog("saat", err);
      const it = op.k === "set" ? watchItem(op) : null;
      if (it && it.d === 1) watchBoxPut(it, op.sid, op.day, op.dn);
    }
  });
  if (!any) return;
  W.wait = W.wait.filter(x => x.sets.length || (!x.old && !x.end && !watchFar(Date.now(), x.st)));
  const o = watchOpen();
  if (rest && o && watchHas(o, rest.sid)) {   // dinlenme saatte başladı: telefon aynı anı gösterir
    const ends = num(rest.ends, 0), p = watchFind(watchItem(rest) || {}, o.day);
    if (ends > Date.now() && ends - Date.now() <= 3600000) timerAdopt(ends, p ? "Dinlenme • " + p.ex.name : String(timer.label || "Dinlenme"), rest.vb === 1);
    else if (timer.running && String(timer.label).startsWith("Dinlenme")) stopTimer();
  }
  if (buzz && timer.running && Math.abs(timer.endAt - buzz) < 1500) { timer.watch = true; timerPersist(); }   // dinlenme telefonda başlamıştı, saat "ben titreyeceğim" dedi
  if (!hush && timer.watch) { timer.watch = false; timerPersist(); }
  watchDraw();
  healthUI();
  const log = li >= 0 && state.workoutLogs[li];
  if (log) toast(t("Saatte yaptığın antrenman kaydedildi: {x}", { x: dayNameOnly(log.dayName) + " · " + tn(num(log.sets), "{n} set") }));
  else if (W.box.length + W.wait.filter(x => x.old).length > box0) toast(t("Saatten gelen bir setin yeri bulunamadı. Antrenman sekmesinde seni bekliyor."));
}
// ---- v100: saatte yapılan esneme -------------------------------------------
// { k: "mob", ex: hareketin kayıttaki adı, s: rutindeki kimliği (öneride ""), x: rutin, at: bittiği an }. Yalnız "bu hareket o gün yapıldı"
// yazılır; mobilityLog her adı günde bir kez tutar, çift gelse de değişmez. Gün, bitiş anının mantıksal günüdür (telefon sonradan açılsa da).
function watchMob(op) {
  const ex = watchTxt(op.ex, 80), at = watchTs(op.at);
  if (!ex || !at) { diagLog("saat", new Error("okunamayan esneme isteği")); return; }
  if (at <= num(state.watch && state.watch.rst, 0)) return;   // fabrika ayarına dönmeden önce yapılmış esneme yeni kayda yazılmaz
  const d = new Date(at), h = dayStartHour();
  if (h && d.getHours() < h) d.setDate(d.getDate() - 1);
  const key = todayStr(d), r = mobRoutine(String(op.x || ""));
  if (state.today && key > state.today && checkNewDay()) { autoSelectNextDay(); autoSnapshot(); }   // uygulama gece açık kaldı: tik eski güne yazılmasın
  const it = r && r.items.find(i => i.id === op.s && mobNorm(i.name) === mobNorm(ex));
  if (it && key === state.today) { it.done = true; return; }   // gece arşivi günlüğe kendisi yazar
  const cur = Array.isArray(state.mobilityLog[key]) ? state.mobilityLog[key] : [];
  if (!cur.includes(ex)) state.mobilityLog[key] = [...cur, ex];
  if (!r) return;
  const rl = Array.isArray(state.mobilityRoutineLog[key]) ? state.mobilityRoutineLog[key] : [];
  if (!rl.includes(r.id)) state.mobilityRoutineLog[key] = [...rl, r.id];
}
// Saate giden esneme bilgisi: hareket adı, süre / tekrar, set, taraf. Not, bölge ve anlatım gitmez (düzenleme telefonda).
function watchMobItem(it, id) {
  const l = mobNameL(it.name);
  return { i: id, ex: it.name, ...(l !== it.name ? { l } : {}), ...(it.mode === "time" ? { sec: it.sec } : { reps: it.reps }), sets: it.sets, sides: it.sides };
}
function watchSuggest(d) {   // kaslara göre öneri; kimliği yoktur, biten hareket günlüğe adıyla yazılır
  if (!d) return null;
  return { id: "", ad: t("Esneme önerisi"), dk: mobSuggestMin(d), og: 1, hr: d.libs.map(x => watchMobItem(mobSuggestNewItem(x), "")) };
}
function watchMobPlan() {
  const g = watchSuggest(mobSuggestData());
  const rs = mobRoutines().filter(r => r.items.length).slice(0, 20).map(r => ({ id: r.id, ad: r.name.slice(0, 60), dk: mobRoutineMin(r), hr: r.items.slice(0, 60).map(i => watchMobItem(i, i.id)) }));
  const l = g ? [g, ...rs] : rs;
  while (l.length > 1 && JSON.stringify(l).length > 24000) l.pop();   // paketin boyu sınırlı: çok fazla rutinde sondakiler saate gitmez
  return l;
}
// "Bu hafta 3. gün · 4 gün üst üste": son = bu sayıların geçerli olduğu mantıksal günün bitişi (eski plan yarın yanlış sayı göstermesin)
function watchMobWeek() {
  const w = mobWeekStats(), e = logicalNow();
  e.setDate(e.getDate() + 1); e.setHours(dayStartHour(), 0, 0, 0);
  return { n: w.count, sr: w.streak, bu: w.days[w.dow] ? 1 : 0, son: e.getTime() };
}
// Yazılan kutu bozulmaz: kullanıcı yazarken ekran çizilmez, kutudan çıkınca çizilir
function watchTyping() { const a = document.activeElement; return document.visibilityState === "visible" && !!a && a.matches && a.matches("input:not([type=checkbox]), textarea"); }
function watchDraw() {
  if (!watchTyping()) { renderAll(); return; }
  saveState(); nativeTimerNext(); widgetSoon();
  document.activeElement.addEventListener("blur", () => setTimeout(renderAll, 0), { once: true });
}
// Antrenmanda bir değer yazılırken veya hareket penceresi açıkken saatin işlemleri bekler (set sırası kaymasın); telefon kilitliyken beklemez
function watchBusy() {
  const open = id => { const m = $(id); return !!m && !m.classList.contains("hidden"); };
  if (open("editLogModal")) return true;
  if (document.visibilityState !== "visible") return false;
  return !!uiDlg || ["exerciseModal", "pickerModal", "chartModal", "exSheet"].some(open) || (watchTyping() && !!$("gymRoot") && $("gymRoot").contains(document.activeElement));
}

// ---- "Saatten gelenler" kartı (Antrenman) ----------------------------------
function watchWhen(ts) {
  const d = new Date(ts), saat = d.toLocaleTimeString(locale(), { hour: "2-digit", minute: "2-digit" }), y = new Date(); y.setDate(y.getDate() - 1);
  const k = todayStr(d);
  return k === todayStr() ? t("bugün {saat}", { saat }) : k === todayStr(y) ? t("dün {saat}", { saat }) : fmtDay(ts, { day: "numeric", month: "short" }) + " " + saat;
}
function watchValL(it) { return setValL({ name: it.ex, kind: it.kd, sets: [{ ...it, done: true }] }, 0); }
// Karttaki setin yeri başka değerle dolu mu: kayıttaki veya süren antrenmandaki değer ("" = boş)
function watchWas(b) {
  if (b.log) return b.was || "";
  const o = watchOpen(), p = o && watchHas(o, b.sid) ? watchById(b.s) : null;
  return p && p.s.done && String(p.day.id) === o.day && p.ex.kind === b.kd && exKey(p.ex.name) === exKey(b.ex) ? watchVal(b.kd, p.s) : "";
}
function watchWasL(b, was) { const a = String(was).split("|"); return watchValL({ ex: b.ex, kd: b.kd, kg: a[0], reps: a[1], sec: a[0], min: a[0] }); }
function watchCardHtml() {
  const W = state.watch;
  if (!W) return "";
  const o = watchOpen(), rows = [];
  const row = (a, b, btns) => `<div class="flex flex-wrap items-center py-3 border-t border-[var(--t-line)] gap-x-3 gap-y-2.5"><span class="flex-1 min-w-[150px]"><b class="block text-[15px] font-semibold leading-snug text-[var(--t-text)]">${esc(a)}</b><small class="block text-[13px] text-[var(--t-dim)] mt-0.5">${b.filter(Boolean).map(esc).join("<br>")}</small></span>${btns}</div>`;
  const pair = (fn, ok) => `<span class="ml-auto flex gap-2"><button onclick="${fn}, false)" class="t-btn-ghost h-11 px-3 min-w-[60px] rounded-xl text-[14px]">${t("Sil")}</button><button onclick="${fn}, true)" class="t-btn h-11 px-3 min-w-[68px] rounded-xl text-[14px]">${ok || t("Ekle")}</button></span>`;
  if (o && o.fin) rows.push(row(t("Antrenmanı saatte bitirdin"), [t("Sonra telefonda set yaptın. Kaydetmek için antrenmanı bitir.")], `<button onclick="watchFinishHere()" class="t-btn ml-auto h-11 px-3 min-w-[68px] rounded-xl text-[14px]">${t("Bitir")}</button>`));
  W.wait.forEach(x => {
    const n = x.sets.filter(it => it.d === 1 && !(it.kd === "weight" && it.tp === "w")).length, name = dayNameOnly(x.dn), live = !x.old && !x.end && !watchFar(Date.now(), x.st);
    if (live) { rows.push(row(t("Saatte sürüyor: {x}", { x: name || t("Antrenman") }), [n ? tn(n, "{n} set") : "", t("Bitince ayrı kaydedilir")], "")); return; }
    const end = x.end || Math.max(x.st, ...x.sets.map(it => it.at)), dk = Math.round((end - x.st) / 60000);
    rows.push(row(name ? t("{x} antrenmanı", { x: name }) : t("Antrenman"), [[tn(n, "{n} set"), dk > 0 && dk <= MAX_WORKOUT_MIN ? fmtMinutes(dk) : "", watchWhen(end)].filter(Boolean).join(" · ")], pair(`watchWaitDo('${x.sid}'`)));
  });
  const box = W.box.map(b => [b, watchWas(b)]).filter(([b, was]) => was !== watchVal(b.kd, b));   // telefonda aynı değerle yapıldıysa sorulacak bir şey yok
  box.forEach(([b, was]) => rows.push(row(exNameL(b.ex), b.log ? [watchValL(b) + (was ? " " + t("(kayıtta {x})", { x: watchWasL(b, was) }) : ""), dayNameOnly(b.dn) + " · " + watchWhen(b.at)]
    : was ? [watchValL(b) + " " + t("(telefonda {x})", { x: watchWasL(b, was) }), watchWhen(b.at)] : [watchValL(b) + " · " + watchWhen(b.at)], pair(`watchBoxDo('${b.s}', '${b.sid}'`, was ? t("Düzelt") : ""))));
  if (!rows.length) return "";
  return `<div id="watchCard" class="t-card rounded-[22px] px-5 pt-4 pb-1.5"><div class="flex items-start gap-3 pb-2"><span class="pf-ic" style="color:var(--t-acc-text)">${svgI("watch", 25, 1.8)}</span><span class="min-w-0 flex-1"><b class="block text-[17px] font-bold text-[var(--t-text)]">${t("Saatten gelenler")}</b>${box.length || W.wait.some(x => x.old || x.end) ? `<span class="block text-[13px] leading-snug text-[var(--t-muted)] mt-0.5">${t("Programda yeri olmayan veya antrenmandan sonra gelen kayıtlar. Sen seçene kadar burada durur.")}</span>` : ""}</span></div>${rows.join("")}</div>`;
}
function watchFinishHere() {
  const o = watchOpen(), i = o ? state.workoutDays.indexOf(watchDayOf(o.day)) : -1;
  if (i < 0) { renderAll(); return; }
  setDayIdx(i); renderAll();
  finishAndLogWorkout();
}
function watchWaitDo(sid, add) {
  const W = watchSt(), x = W.wait.find(y => y.sid === sid);
  if (!x) { renderAll(); return; }
  // yedekten dönünce aynı antrenman hem programda (✓'leriyle) hem burada olabilir: ayrı kayıt açılmaz, programdakine katılır
  const snap = JSON.stringify(state), o = watchOpen(), name = dayNameOnly(x.dn);
  const join = add && o && (watchHas(o, sid) || x.sets.some(it => { const p = it.d === 1 && watchById(it.s); return p && p.s.done && num(p.s.at) === it.at && String(p.day.id) === o.day; }));
  const li = add && !join ? watchLogWait(x) : -1;
  if (join) {
    x.sets.forEach(it => { if (it.d !== 1) return; const p = watchFind(it, o.day); if (p && p.s.done) watchSet(it, o); else watchBoxDay(it, o); });
    if (x.end) o.fin = x.end;
    if (!watchHas(o, sid)) watchJoin(o, sid);
  }
  else if (add && li < 0) { uiAlert(t("Yalnız ısınma setleri tamamlandı"), t("Isınma setleri kayda sayılmaz. Kaydetmek için en az 1 çalışma setini işaretle.")); return; }
  undoSnap = snap;
  W.wait = W.wait.filter(y => y !== x);
  if (!add) watchNoAdd(x.sets.map(it => [it.s, it.at]));   // karttaki setler geri gelmez; saat sürdürürse yeni setleri gelir
  renderAll();
  offerUndo(join ? t("{name} eklendi", { name: name ? t("{x} antrenmanı", { x: name }) : t("Antrenman") }) : li >= 0 ? t("Antrenman kaydedildi") : t("Saatten gelen kayıt silindi"));
}
function watchBoxDo(s, sid, add) {
  const W = watchSt(), b = W.box.find(x => x.s === s && x.sid === sid);
  if (!b) { renderAll(); return; }
  const snap = JSON.stringify(state), o = watchOpen(), mine = o && watchHas(o, sid) ? o : null, D = watchDone(sid), w = W.wait.find(x => x.sid === sid), log = b.log || (!mine && D && D.id), was = watchWas(b);
  if (!add) watchNoAdd([[s, b.at]]);
  else if (log) { if (!watchBoxLog(b, D, log)) { uiAlert(t("Kayıt değişmiş"), t("Bu antrenmanın kaydı sonradan değişmiş. Bir şey eklenmedi. Gerekiyorsa antrenmanı Geçmiş'ten düzeltebilirsin.")); return; } }
  else if (mine) watchBoxDay(b, mine);
  else {   // antrenmanı artık açık değil: bekleyen hâline katılır, o da yoksa kendi kaydı olur
    const it = { ...watchItem(b), d: 1 };
    if (w) { w.sets = w.sets.filter(x => x.s !== s).concat(it); }
    else if (watchLogWait({ sid, day: b.day, dn: b.dn, st: b.at, sets: [it] }) < 0) { uiAlert(t("Yalnız ısınma setleri tamamlandı"), t("Isınma setleri kayda sayılmaz. Kaydetmek için en az 1 çalışma setini işaretle.")); return; }
  }
  undoSnap = snap;
  W.box = W.box.filter(x => x !== b);
  renderAll();
  offerUndo(add ? was ? t("Antrenman düzeltildi") : t("{name} eklendi", { name: exNameL(b.ex) }) : t("Saatten gelen kayıt silindi"));
}
// Süren antrenmana: set programdaysa işaretlenir; değilse yalnız BUGÜNLÜK set / hareket eklenir (tmp: bitince woTmpClean kaldırır)
function watchBoxDay(b, o) {
  if (!state.workoutStartedAt) state.workoutStartedAt = o.st;
  const day = watchDayOf(o.day), p = watchById(b.s);
  if (p && p.day === day && p.ex.kind === b.kd && exKey(p.ex.name) === exKey(b.ex)) {   // yapılmışsa değeri düzeltilir; başka hareketin setine dokunulmaz
    ["kg", "reps", "sec", "min", "km", "z"].forEach(k => { if (b[k] !== undefined) p.s[k] = b[k]; else if (k === "z") delete p.s.z; });
    p.s.vt = Math.max(num(p.s.vt), b.vt > 0 ? b.vt : b.at);
    if (!p.s.done) woSetDone(day, p.ex, p.i, true, b.at);
    if (b.e) p.s.e = b.e;
    woPr(p.ex);
    return;
  }
  // hareketin adı değişmiş ya da asıl hareket bugünlük değiştirilmiş: bu kimlik artık saatte yapılan setindir
  state.workoutDays.forEach(d => [...d.exercises, ...(d.swaps || []).map(x => x.org)].forEach(ex => ex.sets.forEach(q => { if (q.id === b.s) q.id = watchNewId(); })));
  let ex = day.exercises.find(e => e.id === b.x && exKey(e.name) === exKey(b.ex) && e.kind === b.kd) || day.exercises.find(e => exKey(e.name) === exKey(b.ex) && e.kind === b.kd);
  const s = { id: b.s, done: false, tmp: 1, vt: b.vt > 0 ? b.vt : b.at }, last = ex && workSets(ex).slice(-1)[0];
  ["kg", "reps", "sec", "min", "km", "z", "tp"].forEach(k => { if (b[k] !== undefined) s[k] = b[k]; });
  if (b.kd === "weight") s.target = (last && last.target) || "8–12"; else if (b.kd === "time") s.target = (last && last.target) || num(b.sec) + " sn"; else { s.km = b.km || ""; s.lvl = ""; }
  if (!ex) { day.exercises.push(ex = { id: watchNewId(), tmp: 1, name: b.ex, kind: b.kd, targetInfo: b.kd === "cardio" ? num(b.min) + " dk" : b.kd === "time" ? "1x" + num(b.sec) + " sn" : "1x 8–12", note: "", sets: [], ...(b.kd === "cardio" ? {} : { rest: state.settings.restSec }) }); }
  const at = b.tp === "w" ? ex.sets.filter(isWarmSet).length : ex.sets.length;
  ex.sets.splice(at, 0, s);
  if (b.kd !== "cardio") syncTargetCount(ex);
  woSetDone(day, ex, at, true, b.at);
  if (b.e) s.e = b.e;
  woPr(ex);
}
// Kaydedilmiş antrenmana: set eklenir veya (was) düzeltilir, özet yeniden hesaplanır. false: kayıt silinmiş ya da set artık eski değerinde
// değil (kullanıcı Geçmiş'ten düzeltmiş); tahminle başka sete yazılmaz.
function watchBoxLog(b, D, logId) {
  const log = state.workoutLogs.find(l => l.id === logId), warm = b.kd === "weight" && b.tp === "w", lst = x => (warm ? (Array.isArray(x.warm) ? x.warm : []) : x.sets);
  if (!log) return false;
  const key = exKey(b.ex), set = b.kd === "cardio" ? { min: num(b.min), ...watchCardio(b) } : b.kd === "time" ? { sec: num(b.sec) } : histSet(b);
  const v = D && D.v && D.v.find(x => x[0] === b.s), all = (exHist(key) || []).filter(x => x.logId === log.id && (x.kind || "weight") === b.kd);
  let at = v ? v[3] : -1, ses = b.was ? all.find(x => lst(x)[at] && watchVal(b.kd, lst(x)[at]) === b.was) : all[0];
  if (b.was && !ses) return false;
  if (!ses) {
    ses = { ts: log.ts, logId: log.id, kind: b.kd, name: b.ex, sets: [] };
    if (log.g && gymSplit({ name: b.ex, kind: b.kd })) ses.g = log.g;   // v104: iki salon
    const mg = muscleOf({ name: b.ex, kind: b.kd });
    if (mg) ses.muscle = mg;
    pushByTs(exHist(key, true), ses, "exerciseHistory");
  }
  if (warm && !Array.isArray(ses.warm)) ses.warm = [];
  const a = lst(ses), nw = warm ? { kg: num(b.kg), reps: num(b.reps) } : set;
  if (b.was) a[at] = { ...a[at], ...nw, ...(b.kd === "cardio" ? { km: num(b.km) || num(a[at].km), lvl: a[at].lvl || "" } : {}) }; else at = a.push(nw) - 1;
  recalcLogSummary(log);
  markPartDirty("exerciseHistory"); markPartDirty("workoutLogs");
  if (D && D.v) { D.v = D.v.filter(x => x[0] !== b.s); D.v.push([b.s, watchVal(b.kd, b), b.vt, at]); }
  return true;
}

// ---- Profil → Veri ve yedekleme: saat ve Apple Sağlık satırları -------------
// Saatin haberi: d = saatte verilen cevap, iz = 0 saatte Sağlık izni kapalı. Ölçülen hiçbir sayı gelmez.
function watchHealthOp(e) {
  const W = watchSt();
  if (e.d === 0 || e.d === 1) W.hw = e.d === 1;
  if (e.iz === 0) W.perm = 0; else if (e.iz === 1) delete W.perm;
}
function watchHealthSet(on) {
  undoKeep(() => { const W = watchSt(); W.hw = on === true; });   // izin bilgisi kalır: yeniden açılınca uyarı da gelir
  saveState(); healthUI(); watchSoon();
}
function watchHealthUI() {
  const W = state.watch || {}, on = watchOn && W.hw === true;
  $("pfWatchRow").classList.toggle("hidden", !watchOn);
  $("pfWatchHealth").classList.toggle("hidden", !watchOn);
  $("pfWatchInfo").textContent = t("Saatte yüklü") + (W.last ? " · " + t("son bilgi {x}", { x: watchWhen(W.last) }) : "");
  $("setWatchHealth").checked = on;
  $("pfWatchNote").classList.toggle("hidden", !on);
  $("pfWatchPerm").classList.toggle("hidden", !(on && W.perm === 0));
}

// ---- köprü: saate giden plan -----------------------------------------------
// Bütün günler ve esneme rutinleri gider ki telefonsuz da yapılabilsin. Besin, vücut kilosu, ölçü ve Sağlık bilgisi GİTMEZ;
// geçmişten yalnız her setin bir önceki değeri gider. Boş alan yazılmaz (saatte hepsi isteğe bağlıdır, SaatPlan.swift).
// Apple Sağlık'taki antrenman türü (saat karar verir: SaatCekirdek.saglikTuru). Bilinmeyen kardiyo boş kalır, "karışık kardiyo" olur
const WATCH_CARDIO = [["walk", /walk|yürüyüş|yürüme/], ["bike", /bike|bisiklet|cycl|spinning/], ["row", /\brow|kürek/], ["elliptical", /ellipt|eliptik/], ["stairs", /stair|merdiven|step ?mill/], ["rope", /\brope|ip atlama/], ["run", /run|koşu|treadmill|jog/]];
function watchType(ex) {
  if (ex.kind !== "cardio") return muscleOf(ex) === "Karın" ? "core" : "";
  const n = String(ex.name || "").toLocaleLowerCase("tr").replace(/ı/g, "i"), k = WATCH_CARDIO.find(([, re]) => re.test(n));
  return k ? k[0] : "";
}
function watchExInfo(ex) {
  const o = {}, nt = exNote(ex.name).split("\n")[0].trim().slice(0, 80);
  if (nt) o.nt = nt;
  const tu = watchType(ex);
  if (tu) o.tu = tu;
  if (ex.kind !== "weight") return o;
  const r = parseRepRange(ex), lv = levelListOf(ex), sg = overloadSuggestion(ex);
  if (r && r.hi > 0) o.gl = r.lo === r.hi ? String(r.lo) : r.lo + "–" + r.hi;
  o.st = isImperial() ? 5 : equipOf(ex) === "dumbbell" ? 2 : 2.5;   // koçun artış adımı değil (PLAN-watch §3.4)
  if (lv) {   // bütün liste 250 değere çıkabilir: programdaki kiloların çevresi yeter, dışında saat o.st ile gider
    const top = Math.max(...ex.sets.map(s => num(s.kg))), i = Math.max(0, lv.findIndex(v => v >= top - 0.01) - 20);
    o.lv = lv.slice(i, i + 40);
  }
  if (sg && sg.type !== "hold" && sg.kg > 0) o.sg = { kg: sg.kg, reps: sg.reps };
  if (canBodyweight(ex)) o.bw = 1;
  if (historyFor(ex).length) o.e1 = round2(bestHistE1RM(ex));   // saatin özetindeki rekor (kural: woPr); geçmişi olmayan harekette rekor yok
  return o;
}
function watchPrev(ex, last, i) {   // geçen seferki, ekranda yazacağı gibi
  if (!last || last.kind !== ex.kind) return "";
  if (ex.kind === "weight") { const p = prevSetOf(ex, last, i); return p ? kgTxt(p.kg, canBodyweight(ex)) + " × " + num(p.reps) : ""; }
  const p = Array.isArray(last.sets) ? last.sets[i] : null;
  return !isObj(p) ? "" : ex.kind === "time" ? (num(p.sec) > 0 ? targetL(num(p.sec) + " sn") : "") : num(p.min) > 0 ? targetL(fmtNum(num(p.min)) + " dk") : "";
}
function watchDaySuggest(d) {   // antrenman biter bitmez, telefon yanında olmasa da saatte "Esneme" düğmesi çıksın
  const counts = {};
  d.exercises.forEach(ex => { if (ex.kind !== "cardio") addMuscleSets(counts, muscleOf(ex), ex.name, workSets(ex).length); });
  const es = watchSuggest(mobSuggestData(counts));
  return es ? { es } : {};
}
function watchPlan() {
  woIds();
  undoKeep(() => { watchSt(); watchOpenEnsure(); });
  const o = watchOpen(), W = watchSt(), next = nextDayIdx();
  const p = {
    v: 1, ep: W.ep, at: Date.now(), ack: W.seen.map(x => ({ w: x.w, n: x.n })), lang: curLang(), lb: isImperial(), ...(typeof W.hw === "boolean" ? { hw: W.hw } : {}), ...(W.perm === 0 ? { hp: 0 } : {}),
    next: String((state.workoutDays[next == null ? state.activeWorkoutDayIdx : next] || {}).id || ""),
    open: o ? { sid: o.sid, al: o.al, day: o.day, st: o.st, ends: timer.running && String(timer.label).startsWith("Dinlenme") ? timer.endAt : 0 } : null,
    done: W.done.slice(-20).map(d => [d.sid, ...d.al]),
    mob: watchMobPlan(), mh: watchMobWeek(),
    days: state.workoutDays.map(d => ({ id: String(d.id), dn: d.name.slice(0, 60), ...watchDaySuggest(d), ex: d.exercises.map(ex => { const last = historyFor(ex).slice(-1)[0]; return {
      x: ex.id, ex: ex.name, l: exNameL(ex.name), kd: ex.kind, rest: num(ex.rest ?? state.settings.restSec, 90), ...(ex.ss ? { ss: ex.ss } : {}), ...watchExInfo(ex),
      sets: ex.sets.map((s, i) => { const pv = watchPrev(ex, last, i); return { s: s.id, d: s.done ? 1 : 0, ...(pv ? { pv } : {}), ...(s.at ? { at: s.at } : {}), ...(s.vt ? { vt: s.vt } : {}), ...(s.tp ? { tp: s.tp } : {}), ...(ex.kind === "weight" ? { kg: num(s.kg) || setKgFill(ex, i), reps: setRepsFill(ex, i) || num(s.reps), ...(s.z ? { z: 1 } : {}) } : ex.kind === "time" ? { sec: num(s.sec) } : { min: num(s.min) }) }; })
    }; }) }))
  };
  // Saate giden paketin boyu sınırlı: çok büyük programda, sırada veya sürmekte olmayan günlerin yalnız ek bilgileri çıkar; setler hep gider
  if (JSON.stringify(p).length > 40000) p.days.forEach(d => {
    if (d.id === p.next || (o && d.id === o.day)) return;
    delete d.es;
    d.ex.forEach(x => { delete x.lv; delete x.nt; x.sets.forEach(s => { delete s.pv; }); });
  });
  return p;
}
let watchOn = false, watchSig = "", watchT = 0, watchHoldT = 0;
function watchSoon() { if (!watchOn) return; clearTimeout(watchT); watchT = setTimeout(watchSend, 400); }
async function watchSend() {
  const P = watchPlugin();
  if (!P || !P.plan || !watchOn || !window.aykBooted || storeReadOnly || state.settings.onboarded === false) return;
  const o = watchPlan(), sig = JSON.stringify({ ...o, at: 0 });
  if (sig === watchSig) return;
  try { if (!(await saveSettled())) return; await P.plan({ json: JSON.stringify(o) }); watchSig = sig; } catch (e) { diagLog("saat-plan", e); }   // kimlikler önce diske
}
// Fabrika ayarlarından sonra: kurulum bitene kadar plan gitmez, o yüzden saatteki eski program ve kilolar hemen boşaltılır.
// Yalnız sıfırlamada: yeni kurulan telefon, saatte duran antrenmanı silmemeli.
async function watchWipe() {
  const P = watchPlugin();
  if (!P || !P.plan || !watchOn || storeReadOnly) return;
  try { if (!(await saveSettled())) return; await P.plan({ json: JSON.stringify({ ...watchPlan(), next: "", open: null, done: [], days: [], mob: [], mh: undefined }) }); watchSig = ""; } catch (e) { diagLog("saat-plan", e); }
}
// liveTake çağırır: bekleyen işlemler ([] = yok ya da telefonda bir şey yazılıyor, birazdan yeniden bakılır)
async function watchPull() {
  const P = watchPlugin();
  if (!P) return [];
  clearTimeout(watchHoldT);
  try {
    const r = await P.take(), ev = r && Array.isArray(r.events) ? r.events.filter(isObj) : [];
    if (ev.length && watchBusy()) { watchHoldT = setTimeout(liveTake, 1500); return []; }
    const by = new Map();   // saat başına n sırası
    ev.forEach(e => { const k = String(e.w); if (!by.has(k)) by.set(k, []); by.get(k).push(e); });
    return [...by.values()].flatMap(a => {   // kuyruğun en ileri başı bütün pakete yazılır: yedekten dönünce kutuda kalmış eski işlem "eksik var" diye beklerken atlanmasın
      const first = Math.max(0, ...a.map(e => num(e.first) <= num(e.n) ? num(e.first) : 0));
      return a.map(e => ({ ...e, first })).sort((x, y) => num(x.n) - num(y.n));
    });
  } catch (e) { diagLog("saat", e); return []; }
}
function watchAcks(list) { return [...new Set(list.map(e => e.w))].filter(watchIdOk).map(w => ({ w, n: ((state.watch && state.watch.seen.find(x => x.w === w)) || { n: 0 }).n })); }
async function watchInit() {
  const P = watchPlugin();
  if (!P) return;
  const look = async () => { try { const r = P.status ? await P.status() : null; watchOn = !!(r && r.installed); } catch (e) { watchOn = false; } healthUI(); if (watchOn) watchSoon(); };
  try { if (P.addListener) P.addListener("watch", () => { look(); liveTake(); }); } catch (e) { /* yoksay */ }
  await look();
}
