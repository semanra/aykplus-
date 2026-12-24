# Apple Watch + telefon rastgele denemesi: her yapılan setin ağırlığı BENZERSİZDİR; kaybolan veya iki kez yazılan set hemen görünür.
# Sahte saat, ios/App/AykSaatCekirdek kurallarının JS karşılığıdır: kuyruk, geç / eksik / çift paket, kaybolan onay, eski plan.
#   python tests/sim/saat_rastgele.py [deneme sayısı=200] [ilk tohum=1] [--webkit] [--iz: hatalı denemeyi adım adım yaz]
import sys, os, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "kontrol")))
from ortak import server, TEST_INIT
from playwright.sync_api import sync_playwright
N, A = [int(x) for x in ([a for a in sys.argv[1:] if a.isdigit()] + ["200", "1"][len([a for a in sys.argv[1:] if a.isdigit()]):])][:2]
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FAKE = r"""window.__g = { plan: null, inbox: [], failAck: false };
window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
  AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
  AykWatch: { addListener: () => {}, status: async () => ({ installed: true }), plan: async o => { __g.plan = o.json; return {}; }, take: async () => ({ events: JSON.parse(JSON.stringify(__g.inbox)) }),
    ack: async o => { if (__g.failAck) throw new Error('ack'); o.list.forEach(a => { __g.inbox = __g.inbox.filter(e => e.w !== a.w || e.n > a.n); }); return {}; } } } };"""
RUN = r"""async seed => {
  let x = seed * 7919 + 17; const R = () => (x = (x * 1103515245 + 12345) % 2147483648) / 2147483648, pick = a => a[Math.floor(R() * a.length)];
  const RD = window.__RD || (window.__RD = Date); let T = RD.UTC(2026, 2, 2 + seed % 20, 14, 0);
  window.Date = class extends RD { constructor(...a) { if (a.length) super(...a); else super(T); } static now() { return T; } };
  Math.random = R; window.toast = window.__t0 || (window.__t0 = window.toast); window.uiAsk = async () => true; window.uiAlert = async () => true; watchBusy = () => false; clearTimeout(watchT); watchSoon = () => {};
  const w = (kg, reps, tp) => ({ kg, reps, target: '8', done: false, ...(tp ? { tp } : {}) }), W = (name, n, warm) => ({ name, kind: 'weight', targetInfo: n + 'x 8', rest: 60, sets: [...(warm ? [w(1, 8, 'w')] : []), ...Array.from({ length: n }, () => w(1, 8))] });
  state.workoutDays = [{ id: 'd1', name: 'A', exercises: [W('Bench Press', 3, true), W('Cable Row', 2), W('Barbell Curl', 2)] }, { id: 'd2', name: 'B', exercises: [W('Squat', 3), W('Leg Curl', 2)] }];
  state.exerciseHistory = {}; state.workoutLogs = []; delete state.watch; state.activeWorkoutDayIdx = 0; state.workoutStartedAt = 0; state.gymActive = false; state.liveSeen = []; undoSnap = null; undoBase = '';
  document.querySelectorAll('#toastWrap > *').forEach(q => q.remove()); state = normalizeState(state); switchTab('gym'); __g.inbox = []; __g.plan = null; watchSig = ''; await watchSend();
  let uk = 100, kn = 0, bad = []; const uniq = () => (uk += 0.25), log = [], iz = [];
  // ---- saat (SaatCekirdek.swift karşılığı)
  const mk = id => ({ w: id, n: 0, plan: null, q: [], o: null, biten: [] });
  const saatler = seed % 4 === 0 ? [mk('sA'), mk('sB')] : [mk('sA')];   // her dört denemeden birinde iki saat
  const planTo = (S, json) => { const p = JSON.parse(json); if (S.plan && p.at < S.plan.at) return; S.plan = p; const a = p.ack.find(k => k.w === S.w); if (a) { S.q = S.q.filter(e => e.n > a.n); S.n = Math.max(S.n, a.n); }
    if (!S.o) return; if (p.done.some(d => d.includes(S.o.sid))) { S.biten.push(S.o.sid); S.o = null; return; }
    if (p.open && p.open.day === S.o.gun && (p.open.sid === S.o.sid || p.open.al.includes(S.o.sid))) { S.o.sid = p.open.sid; S.o.st = Math.min(S.o.st, p.open.st); } };
  const view = S => { const o = S.o, g = o && S.plan.days.find(d => d.id === o.gun); if (!g) return []; const ayni = S.plan.open && S.plan.open.day === o.gun && (S.plan.open.sid === o.sid || S.plan.open.al.includes(o.sid));
    return g.ex.map(h => ({ ...h, sets: [...h.sets, ...o.ek.filter(e => e.x === h.x && !h.sets.some(s => s.s === e.set.s)).map(e => e.set)].map(s0 => { const s = { ...s0 }; if (!ayni) { s.d = 0; delete s.at; delete s.vt; } const k = o.k[s.s]; if (!k) return s;
      if (k.d !== undefined && (k.d === 1 ? k.at >= (s.at || 0) : (s.at || 0) <= (k.ma || k.at))) { s.d = k.d; s.at = k.at; } if (k.vt > 0 && k.vt >= (s.vt || 0)) { s.kg = k.kg; s.reps = k.reps; s.vt = k.vt; } return s; }) })); };
  const op = (S, k, more) => { S.q.push({ n: ++S.n, w: S.w, k, ep: S.plan.ep, sid: S.o.sid, day: S.o.gun, dn: S.o.dn, st: S.o.st, at: T, ...(more || {}) }); };
  const val = (S, h, s) => ({ s: s.s, x: h.x, ex: h.ex, kd: h.kd, ...(s.tp ? { tp: s.tp } : {}), kg: s.kg, reps: s.reps });
  const saatAdim = S => { if (!S.plan) return ''; const r = R();
    if (!S.o) { const g = pick(S.plan.days), a = S.plan.open, b = S.eski; S.eski = null;
      if (b && b.gun === g.id && Math.abs(T - b.st) < 5 * 36e5 && !S.biten.includes(b.sid) && !S.plan.done.some(d => d.includes(b.sid))) { if (a && a.day === g.id && (a.sid === b.sid || a.al.includes(b.sid))) { b.sid = a.sid; b.st = Math.min(b.st, a.st); } S.o = b; return 'saat sürdür ' + g.id; }
      if (a && a.day === g.id && Math.abs(T - a.st) < 5 * 36e5 && !S.biten.includes(a.sid)) S.o = { sid: a.sid, gun: g.id, dn: g.dn, st: a.st, k: {}, ek: [] };
      else { S.o = { sid: 's' + S.w + (S.n + 1) + 'x' + seed, gun: g.id, dn: g.dn, st: T, k: {}, ek: [] }; op(S, 'start'); } return 'saat başla ' + g.id; }
    const v = view(S), all = v.flatMap(h => h.sets.map(s => ({ h, s }))), todo = all.filter(a => a.s.d !== 1), don = all.filter(a => a.s.d === 1);
    if (r < .62 && todo.length) { const { h, s } = pick(todo), kg = uniq(); S.o.k[s.s] = { d: 1, at: T, kg, reps: 8, vt: T }; op(S, 'set', { ...val(S, h, { ...s, kg, reps: 8 }), d: 1, vt: T, ends: 0 }); return 'saat ✓ ' + h.ex + ' ' + kg; }
    if (r < .70 && don.length) { const { h, s } = pick(don), kg = uniq(), k = S.o.k[s.s] || {}; S.o.k[s.s] = { ...k, kg, reps: 8, vt: T, at: k.at || 0 }; op(S, 'set', { ...val(S, h, { ...s, kg, reps: 8 }), vt: T, ok: s.kg }); return 'saat düzelt ' + s.kg + '→' + kg; }
    if (r < .76 && don.length) { const { h, s } = pick(don); S.o.k[s.s] = { ...(S.o.k[s.s] || { vt: 0 }), d: 0, at: T, ma: s.at }; op(S, 'set', { ...val(S, h, s), d: 0, ma: s.at, vt: (S.o.k[s.s] || {}).vt || S.plan.at }); return 'saat geri al ' + s.kg; }
    if (r < .80 && v.length) { const h = pick(v), id = 'e' + S.w + S.n + 'x' + seed; S.o.ek.push({ x: h.x, set: { s: id, d: 0, kg: 1, reps: 8 } }); op(S, 'add', { s: id, x: h.x, ex: h.ex, kd: h.kd, kg: 1, reps: 8 }); return 'saat +set ' + h.ex; }
    if (r < .94) { if (!don.some(a => a.s.tp !== 'w')) return ''; op(S, 'finish', { list: don.map(({ h, s }) => ({ ...val(S, h, s), at: s.at || T, vt: s.vt || S.plan.at })) }); S.biten.push(S.o.sid); S.o = null; return 'saat BİTİR'; }
    op(S, 'leave'); S.eski = S.o; S.o = null; return 'saat bırak'; };
  // ---- görünen bütün setler. Isınma kayıp sayılmaz: çalışma seti yapılmamış hareketin ısınması kayda girmez (v96)
  const isinma = new Set();
  const V = () => { const c = { hist: [], prog: [], ask: [] }; Object.values(state.exerciseHistory).forEach(a => a.forEach(h => { h.sets.forEach(s => c.hist.push(s.kg)); (h.warm || []).forEach(s => c.hist.push(s.kg)); }));
    state.workoutDays.forEach(d => d.exercises.forEach(e => e.sets.forEach(s => { if (s.done) { c.prog.push(num(s.kg)); if (s.tp === 'w') isinma.add(num(s.kg)); } }))); const W = state.watch || { box: [], wait: [] }; W.box.concat(W.wait.flatMap(y => y.sets.filter(s => s.d === 1))).forEach(b => { c.ask.push(b.kg); if (b.tp === 'w') isinma.add(b.kg); }); return c; };
  const all = c => [...c.hist, ...c.prog, ...c.ask], err = m => { if (bad.length < 3) bad.push({ m, son: log.slice(-30) }); };
  const cift = ad => { const c = V(), seen = new Set(); all(c).forEach(k => { if (k <= 1) return; if (seen.has(k)) err(ad + ': ' + k + ' iki yerde (kayıt ' + c.hist.filter(q => q === k).length + ', program ' + c.prog.filter(q => q === k).length + ', kart ' + c.ask.filter(q => q === k).length + ')'); seen.add(k); }); };
  const kayip = (a, ad, izin) => { const b = new Set(all(V())); all(a).forEach(k => { if (k > 1 && !isinma.has(k) && !b.has(k) && !(izin && izin(k))) err(ad + ': ' + k + ' kayboldu'); }); };
  const kimin = () => { const m = new Map(); state.workoutDays.forEach(d => d.exercises.forEach(e => e.sets.forEach(q => { if (q.done && q.id) m.set(num(q.kg), q.id); }))); if (state.watch) { state.watch.box.forEach(b => m.set(b.kg, b.s)); state.watch.wait.forEach(y => y.sets.forEach(q => m.set(q.kg, q.s))); } return m; };
  const teslim = async () => { const before = V(), kim = kimin(), kartta = new Set(before.ask), an = new Map(state.workoutDays.flatMap(d => d.exercises.flatMap(e => e.sets.filter(q => q.done).map(q => [q.id, [num(q.at)]])))), s0 = clone((state.watch || {}).seen || []), inb = clone(__g.inbox);
    __g.failAck = R() < .15; await liveTake(); __g.failAck = false; if (!inb.length) return;
    const done = inb.filter(e => { const p = s0.find(q => q.w === e.w), q = state.watch.seen.find(z => z.w === e.w); return e.n > (p ? p.n : 0) && q && e.n <= q.n; }), touched = new Map(); done.sort((p, q) => p.n - q.n);
    [...done].sort((p, q) => p.at - q.at).forEach(e => { if (e.k === 'finish') e.list.forEach(i => { olay.set(i.kg, i.s + '|' + i.at); not(i.s, i.at); }); if (e.k !== 'set') return; if (e.d === 1) not(e.s, e.at); if (e.d === 1) an.set(e.s, [...(an.get(e.s) || []), e.at]); else if (e.d === 0) { (an.get(e.s) || []).forEach(x => geriAlindi.add(e.s + '|' + x)); an.delete(e.s); }
      const m = (an.get(e.s) || []).slice(-1)[0]; if (e.d !== 0 && m) olay.set(e.kg, e.s + '|' + m); });   // değer hiç ekranda görünmeden kayda girebilir
    done.forEach(e => (e.k === 'set' ? [e] : e.k === 'finish' ? e.list : []).forEach(i => touched.set(i.s, { ...i, d: e.k === 'finish' ? 1 : i.d, sid: e.sid, son: e }))); const now = new Set(all(V()));
    // saatten yeniden bildirilen set ancak başka bir yerde duruyorsa (yeni değer), geri alındıysa veya kullanıcı sildiyse eski hâlini kaybedebilir
    kayip(before, 'teslim', k => { const id = kim.get(k), p = watchById(id), i = touched.get(id), W = state.watch; return degisen.has(k) || !!(p && p.s.done && kartta.has(k)) || (!!i && (i.d === 0 || silindi(i) || !!(p && p.s.done) || W.done.some(d => (d.v || []).some(q => q[0] === id)) || W.box.some(b => b.s === id) || W.wait.some(y => y.sets.some(q => q.s === id && q.d === 1)))); });
    touched.forEach(i => { if (i.d !== undefined || i.tp === 'w' || now.has(i.kg)) return; const p = watchById(i.s), o = state.watch.open, sid = watchRoot(i.sid), D = watchDone(sid), v = D && state.workoutLogs.some(l => l.id === D.id) && D.v && D.v.find(q => q[0] === i.s);
      if (p && p.s.done && o && watchHas(o, sid) && num(p.s.vt) < i.vt) err('düzeltilen değer ' + i.kg + ' hiçbir yerde yok (programda ' + p.s.kg + ')');
      if (v && v[2] < i.vt) err('kayıttaki setin düzeltmesi ' + i.kg + ' hiçbir yerde yok (kayıtta ' + v[1] + ')'); });
    // saatte geri alınan set, aynı antrenmanda telefonda da kalkar
    touched.forEach(i => { if (i.d !== 0 || i.son.ep !== state.watch.ep || saatler.length > 1) return; const p = watchById(i.s), o = state.watch.open, sid = watchRoot(i.sid);
      if ((p && p.s.done && num(p.s.at) <= (i.ma || i.at) && o && watchHas(o, sid)) || state.watch.box.concat(state.watch.wait.flatMap(y => y.sets.map(q => ({ ...q, sid: y.sid })))).some(b => b.s === i.s && b.d === 1 && b.sid === sid && !b.log && b.at <= (i.ma || i.at))) err('saatte geri alınan ' + i.kg + ' telefonda duruyor'); });
    touched.forEach(i => { if (i.d !== 1 || i.tp === 'w' || now.has(i.kg)) return; const p = watchById(i.s), D = watchDone(watchRoot(i.sid)), v = D && D.v && D.v.find(q => q[0] === i.s);
      if (p && p.s.done) return;                                        // telefonda daha yeni değer yazılmış
      if (silindi(i)) return;   // kullanıcı tam bu işareti görüp silmişti
      if (geriAlindi.has(i.s + '|' + i.at)) return;   // tam bu işaret bir saatte geri alındı; öteki saatin eski listesi onu geri getirmez
      if (v && v[2] >= i.vt) return; if (state.watch.box.some(b => b.s === i.s)) return;
      err('gelen set ' + i.ex + ' ' + i.kg + ' hiçbir yerde yok (' + i.son.k + ') ' + JSON.stringify([i.s, i.at, p && [p.ex.name, p.s.kg, p.s.done, p.s.at, p.s.vt], D && D.sid, state.watch.box.filter(b => b.s === i.s).map(b => b.kg), state.watch.wait.map(y => y.sid)])); }); cift('teslim'); };
  let yedek = '';
  const degisen = new Set(), olay = new Map(), gitti = new Set(), geriAlindi = new Set(), isaret = new Map();   // isaret: setin bütün işaretleri (aynı set iki cihazda ayrı ayrı işaretlenebilir; aynı antrenmandakiler birlikte silinir)   // saatte değeri değişen / geri alınan ağırlıklar; ağırlık → işaret (set|an); kullanıcının GÖRÜP sildiği işaretler (koddan bağımsız tutulur)
  const not = (q, m) => { if (!isaret.has(q)) isaret.set(q, new Set()); isaret.get(q).add(m); };
  const gor = () => { state.workoutDays.forEach(d => d.exercises.forEach(e => e.sets.forEach(q => { if (q.done && q.id) { olay.set(num(q.kg), q.id + '|' + num(q.at)); not(q.id, num(q.at)); } }))); const W = state.watch; if (W) W.box.concat(W.wait.flatMap(y => y.sets.filter(q => q.d === 1))).forEach(b => olay.set(b.kg, b.s + '|' + b.at)); };
  const silindi = i => gitti.has(i.s + '|' + i.at), sil = a => { const b = new Set(all(V())); all(a).forEach(k => { if (!b.has(k) && olay.has(k)) { const [q, m] = olay.get(k).split('|'); gitti.add(q + '|' + m); (isaret.get(q) || []).forEach(x => { if (Math.abs(x - m) < 5 * 36e5) gitti.add(q + '|' + x); }); } }); };
  const D = () => activeDay(), izle = ad => { if (!window.__iz || !ad) return; const o = state.watch && state.watch.open, c = V(), sa = saatler[0]; iz.push(ad + '\n      ' + new RD(T).toISOString().slice(5, 16) + ' başl ' + (state.workoutStartedAt ? new RD(state.workoutStartedAt).toISOString().slice(5, 16) : 0) + (o ? ' oturum ' + new RD(o.st).toISOString().slice(5, 16) : '') + ' kayıt ' + c.hist.join(' ') + ' | program ' + state.workoutDays.map(d => d.exercises.map(e => e.name.slice(0, 7) + ':' + e.sets.map(q => (q.done ? num(q.kg) : '-') + (q.tmp ? 't' : '')).join(',')).join(' ')).join(' / ') + ' | kart ' + c.ask.join(' ') + ' | açık ' + (o ? o.sid + '+' + o.al + '@' + o.day + (0 ? ' no' + 0 : '') + (o.fin ? ' fin' : '') : '-') + ' | saat ' + (sa.o ? sa.o.sid + '@' + sa.o.gun : '-') + ' q' + sa.q.map(e => e.n + e.k + (e.kg ? e.kg : '')).join(',')); };
  for (let i = 0; i < 70 && !bad.length; i++) {
    T += pick([5e3, 20e3, 60e3, 120e3, 300e3]); if (R() < .015) T += pick([3, 7, 26, 50]) * 36e5;
    gor(); const r = R(), S = pick(saatler), a = V(); let ad = '';
    try {
      if (r < .36) { const q0 = S.n; ad = saatAdim(S); if (S.n > q0) { const e = S.q[S.q.length - 1]; if (e.k === 'set' && e.d === 0) degisen.add(e.kg); if (e.ok !== undefined) degisen.add(e.ok); } }
      else if (r < .52) { ad = 'saat gönder'; if (S.q.length) { const part = R() < .2 ? S.q.filter(() => R() < .7) : S.q; __g.inbox = __g.inbox.filter(e => e.w !== S.w || !part.some(p => p.n === e.n)).concat(part.map(e => ({ first: S.q[0].n, ...clone(e) }))); } }
      else if (r < .66) { ad = 'telefon alır'; log.push(ad); await teslim(); izle(ad); continue; }
      else if (r < .74) { ad = 'plan gider'; watchSig = ''; await watchSend(); if (R() < .7) planTo(S, __g.plan); kayip(a, ad); }
      else {
        const e = Math.floor(R() * D().exercises.length), ex = D().exercises[e], s = ex ? Math.floor(R() * ex.sets.length) : 0, q = R(), st = ex && ex.sets[s];
        if (!ex) { ad = 'gün'; selectWorkoutDay(Math.floor(R() * state.workoutDays.length)); }
        else if (q < .34) { if (st.done) { ad = 'tel ✓ kaldır ' + st.kg; const k0 = num(st.kg); toggleSetDone(e, s); sil(a); kayip(a, ad, k => k === k0); } else { const kg = uniq(); ad = 'tel ✓ ' + ex.name + ' ' + kg; updateSetData(e, s, 'kg', String(kg).replace('.', ',')); toggleSetDone(e, s); kayip(a, ad); } }
        else if (q < .37) { const p = nextSetPtr(D()); if (p) { const kg = uniq(); updateSetData(p.e, p.s, 'kg', String(kg).replace('.', ',')); woIds(); ad = 'kilit ekranı ✓ ' + kg; liveApply([{ n: ++kn, k: 'done', id: liveSetId(D(), p.e, p.s), at: T, ends: 0, lb: '' }]); if (!all(V()).includes(kg)) err(ad + ' yazılmadı'); kayip(a, ad); } }
        else if (q < .40) { ad = 'tel değer ' + (st.done ? st.kg : ''); updateSetData(e, s, 'kg', String(uniq()).replace('.', ',')); if (st.done) degisen.add(all(a).find(k => k === st.kg)); }
        else if (q < .48) { ad = 'tel set sil ' + st.kg; const k0 = num(st.kg); deleteSet(e, s); sil(a); kayip(a, ad, k => k === k0); }
        else if (q < .52) { ad = 'tel +set'; addSetToExercise(e); kayip(a, ad); }
        else if (q < .57) { ad = 'tel ad değiş ' + ex.name; ex.name = pick(['Incline Bench Press', 'Dar Bench', 'Bench Press', 'Row X']); renderAll(); kayip(a, ad); }
        else if (q < .62) { ad = 'tel hareket değiş ' + ex.name; const sw = ex.sw && (D().swaps || []).find(z => z.id === ex.sw); swapExercise(e, sw && R() < .6 ? sw.org.name : pick(['Incline Bench Press', 'Pec Deck', 'Bench Press', 'Hack Squat'])); kayip(a, ad); }
        else if (q < .65) { ad = 'tel hareket sil ' + ex.name; const ks = ex.sets.map(z => num(z.kg)); removeExercise(e); sil(a); kayip(a, ad, k => ks.includes(k)); }
        else if (q < .69) { ad = 'tel gün seç'; selectWorkoutDay(Math.floor(R() * state.workoutDays.length)); kayip(a, ad); }
        else if (q < .79) { ad = 'tel BİTİR'; const li = state.workoutLogs.length; await finishAndLogWorkout(); if (!$('finishModal').classList.contains('hidden')) closeModal('finishModal'); if (state.workoutLogs.length > li) kayip(a, ad); }
        else if (q < .81 && state.workoutLogs.length) { ad = 'tel kayıt sil'; const li = Math.floor(R() * state.workoutLogs.length), id = state.workoutLogs[li].id, ks = Object.values(state.exerciseHistory).flat().filter(h => h.logId === id).flatMap(h => [...h.sets, ...(h.warm || [])].map(z => z.kg)).concat(state.watch ? state.watch.box.filter(b => b.log === id).map(b => b.kg) : []); deleteWorkoutLog(li); sil(a); kayip(a, ad, k => ks.includes(k)); }
        else if (q < .91 && state.watch) { const ekle = R() < .7, b = pick(state.watch.box.concat(state.watch.wait.filter(y => y.old || y.end || watchFar(T, y.st)))); if (b) { ad = 'kart ' + (ekle ? 'Ekle ' : 'Sil ') + (b.s ? b.ex + ' ' + b.kg + (b.was ? ' (' + b.was + ')' : '') + (b.log ? ' kayıt' : '') : 'antrenman'); const v0 = b.s && b.log && ((watchDone(b.sid) || {}).v || []).find(q => q[0] === b.s); if (ekle && v0 && !b.was) err(ad + ': kayıtta zaten ' + v0[1]);
          const kim = kimin(), vts = new Map(state.workoutDays.flatMap(d => d.exercises.flatMap(q => q.sets.filter(z => z.done).map(z => [z.id, num(z.vt)])))), esk = new Set((b.sets || []).filter(z => vts.has(z.s)).map(z => z.kg));   // programda da yapılmış set: yeni değer geçer
          const yer = b.s && !b.log ? watchById(b.s) : null, eski = b.log ? num(b.was) : yer && yer.s.done && yer.ex.name === b.ex ? num(yer.s.kg) : 0;   // kartın "kayıtta / telefonda X" dediği değer; yalnız aynı harekette düzeltilebilir
          if (b.s) watchBoxDo(b.s, b.sid, ekle); else watchWaitDo(b.sid, ekle); if (!ekle) sil(a); kayip(a, ad, k => (ekle ? (eski > 0 && k === eski) || esk.has(k) || (b.sets || []).some(z => z.s === kim.get(k) && vts.has(z.s)) : b.s ? k === b.kg : b.sets.some(z => z.kg === k))); } }
        else if (q < .97) { const u = [...document.querySelectorAll('#toastWrap [data-undo] button')].pop(); if (u) { ad = 'tel GERİ AL'; u.click(); gor(); all(V()).forEach(k => gitti.delete(olay.get(k))); kayip(a, ad); } }
        else if (q < .985 && yedek) { ad = 'YEDEKTEN DÖNÜŞ'; const s0 = state; state = normalizeState(JSON.parse(yedek)); undoSnap = null; dropUndo(); watchNewEpoch(); checkNewDay(); renderAll(); yedek = ''; }
        else if (q < .985) { ad = 'yedek alındı'; woIds(); yedek = JSON.stringify(state); }
        else { ad = 'uygulama yeniden açıldı'; state = normalizeState(JSON.parse(JSON.stringify(state))); undoSnap = null; dropUndo(); renderAll(); kayip(a, ad); }
      }
    } catch (e2) { err('HATA ' + ad + ' ' + (e2 && e2.stack || e2)); }
    if (ad) log.push(ad); cift(ad); izle(ad); await new Promise(q => setTimeout(q, 0));   // "Geri al"ın kurulması bir sonraki göreve kalır
  }
  // son: her şey teslim edilir
  for (let k = 0; k < 6 * saatler.length && !bad.length; k++) { const S = saatler[k % saatler.length]; watchSig = ''; await watchSend(); planTo(S, __g.plan); T += 60e3; __g.inbox = __g.inbox.filter(e => e.w !== S.w).concat(S.q.map(e => ({ first: S.q[0].n, ...clone(e) }))); log.push('son teslim'); await teslim(); if (S.o && !S.q.length && k < 4 * saatler.length) { const v = view(S).flatMap(h => h.sets.filter(s => s.d === 1).map(s => ({ h, s }))); if (v.some(q => q.s.tp !== 'w')) { op(S, 'finish', { list: v.map(({ h, s }) => ({ ...val(S, h, s), at: s.at || T, vt: s.vt || S.plan.at })) }); S.o = null; log.push('saat BİTİR (son)'); } } }
  watchSig = ''; await watchSend(); saatler.forEach(S => { planTo(S, __g.plan); if (!bad.length && S.q.length) err('kuyruk boşalmadı: ' + S.w + ' ' + S.q.length); });
  return { bad, iz, log: state.workoutLogs.length, sets: V().hist.length };
}"""
with server(R) as url, sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch(); c = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", timezone_id="Europe/Istanbul"); c.add_init_script(TEST_INIT); c.add_init_script(FAKE)
    pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(url); pg.wait_for_function("window.aykBooted === true && watchOn")
    kotu = logs = sets = 0
    if "--iz" in sys.argv: pg.evaluate("window.__iz = true")
    for s in range(A, A + N):
        r = pg.evaluate(RUN, s); logs += r["log"]; sets += r["sets"]
        if r["bad"]:
            kotu += 1
            if r["iz"]: print("\n".join(r["iz"]))
            if kotu <= 6: print("TOHUM", s, r["bad"][0]["m"]); print("    " + " | ".join(r["bad"][0]["son"]))
    b.close()
print(f"{N} deneme, {logs} antrenman kaydı, {sets} kayıtlı set, hatalı deneme: {kotu}, sayfa hatası: {len(errs)} {errs[:2]}")
sys.exit(1 if kotu or errs else 0)
