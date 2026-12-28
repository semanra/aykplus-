# v99: Apple Watch'tan gelen işlemler (62-saat.js). Sahte saat, docs/PLAN-watch.md §4'teki kurallarla konuşur: işlemi sıra numarasıyla
# saklar, onaylanana kadar hepsini yeniden gönderir, "aldım" gelince siler. Senaryolar §11'deki listedir.
import os, sys, subprocess, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
eng = "webkit" if "--webkit" in sys.argv else "chromium"
PORT = 8904 if eng == "chromium" else 8905
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
T = datetime.datetime.fromisoformat
FAKE = r"""(() => {
  const K = 'sahte_saat', F = window.__w = { acks: [], live: [], liveAck: [], failAck: false, off: false, plan: null, cb: null };
  const load = () => JSON.parse(localStorage.getItem(K) || '{"w":{},"in":[]}'), save = s => localStorage.setItem(K, JSON.stringify(s));
  F.load = load; F.clear = () => localStorage.removeItem(K);
  F.op = (k, o, w = 'saat1') => { const s = load(), c = s.w[w] = s.w[w] || { n: 0, q: [] }; c.q.push({ n: ++c.n, k, at: Date.now(), ep: F.plan ? F.plan.ep : 'x', ...o }); save(s); };
  F.put = (w = 'saat1', pick) => { const s = load(), q = s.w[w].q; s.in = s.in.filter(e => e.w !== w).concat(q.filter(pick || (() => true)).map(e => ({ w, first: q[0].n, ...e }))); save(s); };
  F.send = async (w = 'saat1', pick) => { F.put(w, pick); return await liveTake(); };
  F.left = (w = 'saat1') => (load().w[w] || { q: [] }).q.length;
  F.sync = async () => { watchSig = ''; await watchSend(); return F.plan; };
  // planın gördüğü set → işlem alanları
  F.f = (d, e, s, more) => { const D = F.plan.days[d], X = D.ex[e], S = X.sets[s], { l, sets, rest, ss, ...x } = X, { d: _, at: _a, vt: _v, ...v } = S; return { day: D.id, dn: D.dn, ...x, ...v, vt: F.plan.at, ...(more || {}) }; };
  F.done = (sid, d, e, s, more, w) => F.op('set', { sid, ...F.f(d, e, s), d: 1, ...(more || {}) }, w);
  F.list = (d, a) => a.map(([e, s, m]) => ({ ...F.f(d, e, s), at: Date.now(), ...(m || {}) }));
  F.fin = (sid, d, a, more, w) => F.op('finish', { sid, day: F.plan.days[d].id, dn: F.plan.days[d].dn, list: F.list(d, a), ...(more || {}) }, w);
  window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykLive: { addListener: () => {}, start: async () => ({ ok: true }), end: async () => ({}), take: async () => ({ events: F.live.slice() }), ack: async o => { F.liveAck.push(o.upTo); F.live = F.live.filter(e => e.n > o.upTo); return {}; } },
    AykWatch: { addListener: (n, cb) => { F.cb = cb; }, status: async () => ({ installed: true }), plan: async o => { F.plan = JSON.parse(o.json); return {}; }, take: async () => { if (F.off) throw new Error('kapalı'); return { events: load().in }; },
      ack: async o => { if (F.failAck) throw new Error('ack'); F.acks.push(o); const s = load(); o.list.forEach(a => { s.in = s.in.filter(e => e.w !== a.w || e.n > a.n); if (s.w[a.w]) s.w[a.w].q = s.w[a.w].q.filter(e => e.n > a.n); }); save(s); return {}; } } } };
  // kısa görünümler
  F.d = () => state.workoutDays.map(d => d.exercises.map(e => e.sets.map(s => s.done ? 1 : 0).join('')).join(' '));
  F.h = n => (state.exerciseHistory[exKey(n)] || []).map(x => x.sets.map(s => s.kg !== undefined ? s.kg + 'x' + s.reps : s.sec !== undefined ? s.sec + 'sn' : s.min + 'dk').join(','));
  F.l = () => state.workoutLogs.map(l => [l.dayId, l.sets, l.durationMin, l.volume]);
  F.box = () => ((state.watch || {}).box || []).map(b => b.ex + ' ' + (b.kg !== undefined ? b.kg + 'x' + b.reps : b.sec || b.min) + (b.log ? ' kayıt' : '') + (b.was ? ' ' + b.was : ''));
  F.wait = () => ((state.watch || {}).wait || []).map(x => x.dn + ':' + x.sets.filter(s => s.d === 1).length);
  F.seed = async () => { F.clear(); F.live = []; const w = (kg, reps, tp) => ({ kg, reps, target: '8–12', done: false, ...(tp ? { tp } : {}) });
    state.workoutDays = [
      { id: 'd1', name: 'Üst Vücut A', exercises: [{ name: 'Bench Press', kind: 'weight', targetInfo: '3x 8–12', rest: 90, sets: [w(40, 10, 'w'), w(80, 8), w(80, 8), w(80, 8)] },
        { name: 'Cable Row', kind: 'weight', targetInfo: '2x 8–12', rest: 75, sets: [w(55, 10), w(55, 10)] }, { name: 'Plank', kind: 'time', targetInfo: '1x45 sn', rest: 30, sets: [{ sec: 45, target: '45 sn', done: false }] },
        { name: 'Koşu Bandı', kind: 'cardio', targetInfo: '10 dk', sets: [{ min: 10, km: 0, lvl: '', done: false }] }] },
      { id: 'd2', name: 'Alt Vücut', exercises: [{ name: 'Squat', kind: 'weight', targetInfo: '2x 5', rest: 120, sets: [w(100, 5), w(100, 5)] }] } ];
    state.exerciseHistory = {}; state.workoutLogs = []; delete state.watch; state.activeWorkoutDayIdx = 0; state.workoutStartedAt = 0; state.gymActive = false; state.gymView = 'today'; state.liveSeen = []; state.weightUnit = 'kg';
    document.querySelectorAll('#toastWrap > *').forEach(x => x.remove()); stopTimer(); state = normalizeState(state); switchTab('nutrition'); await F.sync(); };
})();"""
def run(pg, js): return pg.evaluate("async () => { const F = window.__w; try { " + js + " } catch (e) { return ['HATA ' + (e && e.stack || e), '', '', '', '', '', '', '']; } }")
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch(); c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR", timezone_id="Europe/Istanbul"); c.add_init_script(TEST_INIT); c.add_init_script(FAKE)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.clock.install(time=T("2026-03-09T18:00:00"))
    def boot(): pg.wait_for_function("window.aykBooted === true && watchOn")
    def at(ts): pg.clock.set_fixed_time(T(ts))
    def yeni(ts="2026-03-09T18:00:00"): at(ts); run(pg, "await F.seed();")
    pg.goto(f"http://localhost:{PORT}/index.html"); boot()

    # 1 eski kayıt değişmeden açılır
    r = run(pg, "await F.seed(); delete state.watch; state.workoutDays.forEach(d => d.exercises.forEach(e => { delete e.id; e.sets.forEach(s => delete s.id); })); const a = JSON.stringify(state); return [a === JSON.stringify(normalizeState(JSON.parse(a))), a.includes('watch')];")
    check(r == [True, False], "1 eski kayıt açılırken değişmez, saat alanı eklenmez: " + str(r))
    r = run(pg, "await F.seed(); const ids = F.plan.days.flatMap(d => d.ex.flatMap(e => [e.x, ...e.sets.map(s => s.s)])); state.workoutDays[0].exercises[0].sets.push(clone(state.workoutDays[0].exercises[0].sets[1])); woIds(); const all = state.workoutDays.flatMap(d => d.exercises.flatMap(e => [e.id, ...e.sets.map(s => s.id)])); return [new Set(ids).size === ids.length, new Set(all).size === all.length, ids.every(x => all.includes(x)), Object.keys(F.plan).sort().join()];")
    check(r[:3] == [True, True, True] and r[3] == "ack,at,days,done,ep,lang,lb,mh,mob,next,open,v", "kimlikler tek; kopyalanan set yeni kimlik alır, eskisi değişmez; planda yalnız antrenman ve esneme var: " + str(r))

    # 3 aynı istek iki kez · dinlenme sayacı · sekme bozulmaz
    yeni(); at("2026-03-09T18:05:00")
    r = run(pg, "F.op('start', { sid: 's1', day: 'd1', dn: 'Üst Vücut A', st: Date.now() - 60000 }); F.done('s1', 0, 0, 0); F.done('s1', 0, 0, 1, { ends: Date.now() + 90000 }); F.failAck = true; await F.send(); const a = [F.d()[0], F.left()]; F.failAck = false; toggleSetDone(0, 1); await F.send(); return [a, F.d()[0], F.left(), state.activeTab, state.gymActive, F.acks.slice(-1)[0].list[0].n];")
    check(r == [["1100 00 0 0", 3], "1000 00 0 0", 0, "nutrition", True, 3], "3 aynı istek ikinci kez gelince elle kaldırılan ✓ geri gelmez; açık sekme değişmez: " + str(r))
    r = run(pg, "F.done('s1', 0, 0, 1, { ends: Date.now() + 90000 }); await F.send(); return [timer.running, Math.round((timer.endAt - Date.now()) / 1000), timer.label, state.workoutStartedAt === new Date('2026-03-09T18:04:00').getTime()];")
    check(r[0] and 88 <= r[1] <= 90 and r[2] == "Dinlenme • Bench Press" and r[3], "dinlenme telefonda da kaldığı yerden sürer, antrenman saatteki anda başlar: " + str(r))

    # 4 sırasız ve eksik paket
    yeni(); r = run(pg, "F.done('s1', 0, 0, 1); F.done('s1', 0, 0, 2); F.done('s1', 0, 0, 3); await F.send('saat1', e => e.n !== 2); const a = [F.d()[0], F.left()]; await F.send(); return [a, F.d()[0], F.left()];")
    check(r == [["0100 00 0 0", 2], "0111 00 0 0", 0], "4 aradaki eksik paket beklenir, gelince sırayla işlenir: " + str(r))
    # 5 kayıt yazılamazsa onay yok
    yeni(); r = run(pg, "const old = saveSettled; saveSettled = async () => false; F.acks = []; F.done('s1', 0, 0, 1); await F.send(); const a = [F.acks.length, F.left()]; saveSettled = old; await liveTake(); return [a, F.acks.length, F.left(), F.d()[0]];")
    check(r == [[0, 1], 1, 0, "0100 00 0 0"], "5 kayıt diske yazılamazsa saate 'aldım' denmez, sonra yeniden gelir: " + str(r))

    # 6 iki gün sonra açılan telefon
    yeni(); r = run(pg, "F.op('start', { sid: 's6', day: 'd1', dn: 'Üst Vücut A' });")
    at("2026-03-09T18:10:00"); run(pg, "F.done('s6', 0, 0, 1, { st: Date.now() - 600000 }); F.done('s6', 0, 0, 2, { st: Date.now() - 600000 });")
    at("2026-03-09T18:50:00"); run(pg, "F.done('s6', 0, 1, 0, { st: Date.now() - 3000000 }); F.fin('s6', 0, [[0, 1], [0, 2], [1, 0]], { st: Date.now() - 3000000 });")
    at("2026-03-11T09:00:00"); r = run(pg, "await F.send(); const l = state.workoutLogs[0]; return [F.l(), new Date(l.ts).toISOString(), F.d()[0], F.h('Bench Press'), state.activeWorkoutDayIdx, state.gymActive, state.workoutStartedAt, document.querySelector('#toastWrap').innerText];")
    check(r[:7] == [[["d1", 3, 50, 1830]], "2026-03-09T15:50:00.000Z", "0000 00 0 0", ["80x8,80x8"], 1, False, 0], "6 iki gün sonra gelen antrenman doğru güne ve süreyle yazılır, sıradaki gün seçilir: " + str(r[:7]))
    check("Saatte yaptığın antrenman kaydedildi: Üst Vücut A · 3 set" in r[7], "telefonda kısa bilgi: " + r[7][:80])
    # 7 aynı gün geç bitirme
    yeni(); at("2026-03-09T18:20:00"); run(pg, "F.done('s7', 0, 0, 1, { st: Date.now() - 1200000 }); F.fin('s7', 0, [[0, 1]], { st: Date.now() - 1200000, at: Date.now() + 1 });")
    r = run(pg, "const q = F.load(); q.w.saat1.q[1].at += 3 * 3600000; localStorage.setItem('sahte_saat', JSON.stringify(q));"); at("2026-03-09T21:30:00")
    r = run(pg, "await F.send(); return [F.l()[0][2], new Date(state.workoutLogs[0].ts).toISOString()];")
    check(r == [20, "2026-03-09T15:20:00.000Z"], "7 'Bitir'e 3 saat sonra basılınca süre son sete göre: " + str(r))

    # 8 sil / ekle yanlış sete yazmaz
    yeni(); r = run(pg, "F.done('s8', 0, 0, 1); F.done('s8', 0, 0, 3); deleteSet(0, 0); addSetToExercise(0); state.workoutDays[0].exercises[0].sets[3].kg = 85; deleteSet(0, 2); await F.send(); return [state.workoutDays[0].exercises[0].sets.map(s => s.kg + 'x' + s.reps + (s.done ? '✓' : '')), F.box(), document.querySelector('#toastWrap').innerText.includes('yeri bulunamadı')];")
    check(r == [["80x8✓", "80x8", "85x8"], ["Bench Press 80x8"], True], "8 set silinip eklenince ✓ yanlış sete yazılmaz, yeri olmayan set kartta durur: " + str(r))
    # 25 karttaki set finish ile ikinci kez yazılmaz
    r = run(pg, "F.fin('s8', 0, [[0, 1], [0, 3]]); await F.send(); return [F.box(), F.h('Bench Press'), state.workoutDays[0].exercises[0].sets.length];")
    check(r == [[], ["80x8,80x8"], 3], "25 'Bitir'in kapsadığı kart satırı kalkar, set bir kez yazılır, programa set eklenmez: " + str(r))

    # 9 bitmiş antrenmana geç set · 5b
    yeni(); r = run(pg, "F.done('s9', 0, 0, 1); await F.send(); await F.sync(); const sid = F.plan.open.sid; F.done('s9', 0, 0, 2); F.done('s9', 0, 0, 1, { kg: 85, ok: 80, vt: Date.now() + 1 }); window.uiAsk = async () => true; await finishAndLogWorkout(); closeModal('finishModal'); const n = state.workoutLogs.length; await F.send(); return [sid, n, state.workoutLogs.length, F.l(), F.d()[0], F.box(), F.h('Bench Press')];")
    check(r == ["s9", 1, 1, [["d1", 1, 0, 640]], "0000 00 0 0", ["Bench Press 80x8 kayıt", "Bench Press 85x8 kayıt 80|8"], ["80x8"]], "9 telefonda kaydedilmiş antrenmana geç gelen set onu yeniden açmaz, geçmişi sessizce değiştirmez: " + str(r))
    pg.evaluate("switchTab('gym')"); txt = pg.inner_text("#watchCard")
    check("Saatten gelenler" in txt and "85 kg × 8 (kayıtta 80 kg × 8)" in txt and "Üst Vücut A · bugün" in txt and "Düzelt" in txt, "kart iki satırı açıkça söyler: " + txt.replace("\n", " | ")[:260])
    pg.click("#watchCard button:has-text('Ekle')"); pg.click("#watchCard button:has-text('Düzelt')")
    r = run(pg, "return [F.h('Bench Press'), F.l(), F.box(), document.querySelector('#watchCard') === null];")
    check(r == [["85x8,80x8"], [["d1", 2, 0, 1320]], [], True], "'Ekle' kayda ekler / düzeltir, özet yeniden hesaplanır, kart kalkar: " + str(r))
    pg.click("#toastWrap [data-undo] button, #toastWrap button:has-text('Geri al')"); r = run(pg, "return [F.h('Bench Press'), F.box().length];")
    check(r == [["80x8,80x8"], 1], "'Geri al' son eklemeyi geri alır: " + str(r))

    # 10 başka gün sürerken ayrı kayıt
    yeni(); r = run(pg, "switchTab('gym'); selectWorkoutDay(1); toggleSetDone(0, 0); F.done('s10', 0, 0, 1); F.done('s10', 0, 0, 2); await F.send(); renderAll(); return [F.d(), state.activeWorkoutDayIdx, F.wait(), document.querySelector('#watchCard').innerText];")
    check(r[:3] == [["0000 00 0 0", "10"], 1, ["Üst Vücut A:2"]] and "Saatte sürüyor: Üst Vücut A" in r[3] and "Ekle" not in r[3], "10 telefonda başka gün sürerken programa ✓ konmaz, kart söyler: " + str(r))
    r = run(pg, "F.fin('s10', 0, [[0, 1], [0, 2]]); await F.send(); return [F.l(), F.d(), F.wait(), F.h('Bench Press'), state.gymActive || workoutInProgress()];")
    check(r == [[["d1", 2, 0, 1280]], ["0000 00 0 0", "10"], [], ["80x8,80x8"], True], "bitince ayrı kayıt olur, telefondaki antrenman sürer: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); selectWorkoutDay(1); toggleSetDone(0, 0); F.done('s10b', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.done('s10b', 0, 0, 2); await F.send(); return [F.d(), state.activeWorkoutDayIdx, F.wait(), F.l().length];")
    check(r == [["0110 00 0 0", "00"], 0, [], 1], "telefondaki bitince saatte süren antrenman programa yerleşir: " + str(r))

    # 11 aynı set farklı kilo · 23 geç gelen ✓ · 13 bilerek 0 / lb
    yeni(); r = run(pg, "switchTab('gym'); F.done('s11', 0, 0, 1);"); at("2026-03-09T18:02:00")
    r = run(pg, "updateSetData(0, 1, 'kg', '85'); await F.send(); return state.workoutDays[0].exercises[0].sets.map(s => s.kg + (s.done ? '✓' : ''));")
    check(r == ["40", "85✓", "85", "85"], "11 aynı sette yeni yazılan değer kalır, ✓ kaybolmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s23', 0, 0, 2);"); at("2026-03-09T18:02:00")
    r = run(pg, "updateSetData(0, 1, 'kg', '85'); await F.send(); return state.workoutDays[0].exercises[0].sets.map(s => s.kg + (s.done ? '✓' : ''));")
    check(r == ["40", "85", "80✓", "85"], "23 kendiliğinden taşınan kilo, saatte gerçekten yapılan seti ezmez: " + str(r))
    yeni(); r = run(pg, "F.done('s11c', 0, 0, 1, { kg: 82.5, ok: 80, vt: Date.now() }); await F.send(); return state.workoutDays[0].exercises[0].sets.map(s => s.kg);")
    check(r == [40, 82.5, 82.5, 82.5], "saatte değişen kilo sonraki aynı setlere geçer: " + str(r))
    yeni(); r = run(pg, "state.weightUnit = 'lb'; const s = state.workoutDays[0].exercises[0].sets; s[1].kg = 61.2349695; await F.sync(); F.done('s13', 0, 0, 1); F.done('s13', 0, 0, 2, { kg: 0, z: 1, vt: Date.now() }); await F.send(); state.weightUnit = 'kg'; return [s[1].kg, s[2].kg, s[2].z, s[2].done];")
    check(r == [61.2349695, 0, 1, True], "13 lb'de değişmeyen kilo kaymaz, bilerek 0 korunur: " + str(r))
    yeni(); r = run(pg, "F.done('s11d', 0, 0, 1); await F.send(); F.op('set', { sid: 's11d', ...F.f(0, 0, 1), d: 0 }); await F.send(); return F.d()[0];"); ilk = r; at("2026-03-09T18:01:00"); r = run(pg, "const a = '" + str(ilk) + "'; F.op('effort', { sid: 's11d', ...F.f(0, 0, 1), e: 3 }); F.done('s11d', 0, 0, 1); F.op('effort', { sid: 's11d', ...F.f(0, 0, 1), e: 3 }); await F.send(); return [a, state.workoutDays[0].exercises[0].sets[1].e, state.workoutDays[0].exercises[0].sets[1].kg];")
    check(r == ["0000 00 0 0", 3, 80], "saatten geri alma ve zorluk işlenir: " + str(r))

    # 12 açık menü ve yazılan kutu
    yeni(); pg.evaluate("switchTab('gym'); startWorkout()"); sel = "#gymRoot [data-set-row='0-1'] input >> nth=0"; pg.click(sel); pg.fill(sel, "77")
    r = run(pg, "F.done('s12', 0, 0, 0); await F.send(); return [F.d()[0], F.left(), document.activeElement.value];")
    check(r == ["0000 00 0 0", 1, "77"], "12 kilo yazılırken saatin isteği bekler, kutu bozulmaz: " + str(r))
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_function("window.__w.left() === 0")
    r = run(pg, "return [F.d()[0], state.workoutDays[0].exercises[0].sets[1].kg];"); check(r == ["1000 00 0 0", 77], "kutudan çıkınca ikisi de işlenir: " + str(r))
    at("2026-03-09T18:00:10"); pg.evaluate("document.activeElement.blur()")   # odağı geri verme süresi (0,8 sn) durmuş saatte dolmaz
    r = run(pg, "openExSheet(1); F.done('s12', 0, 0, 2); await F.send(); const a = [F.left(), document.querySelector('#exSheet').classList.contains('hidden')]; closeModal('exSheet'); return a;"); pg.wait_for_function("window.__w.left() === 0")
    check(r == [1, False], "açık menü kapanmaz, istek menü kapanınca işlenir: " + str(r))

    # 14 geri yükleme sonrası bekleyen istek
    yeni(); r = run(pg, "F.done('s14', 0, 0, 1); await F.send(); F.done('s14', 0, 0, 2); F.fin('s14', 0, [[0, 1], [0, 2]]); const back = JSON.parse(JSON.stringify(state)); back.workoutDays[0].exercises[0].sets.forEach(s => { s.done = false; }); delete back.watch.open; state = normalizeState(back); watchNewEpoch(); renderAll(); await F.send(); switchTab('gym'); return [F.d()[0], F.wait(), F.l(), F.left(), document.querySelector('#watchCard').innerText];")
    check(r[:4] == ["0000 00 0 0", ["Üst Vücut A:2"], [], 0] and "Üst Vücut A antrenmanı" in r[4] and "2 set" in r[4], "14 yedekten dönünce eski istek kendiliğinden yazılmaz, kartta sorulur: " + str(r))
    pg.click("#watchCard button:has-text('Ekle')"); r = run(pg, "return [F.l(), F.h('Bench Press'), !!document.querySelector('#watchCard')];")
    check(r == [[["d1", 2, 0, 1280]], ["80x8,80x8"], False], "'Ekle' antrenmanı bir kez kaydeder: " + str(r))
    # 24 yedekten dönünce kuyruk kilitlenmez
    yeni(); r = run(pg, "for (let i = 0; i < 6; i++) { F.op('skip', { sid: 's24', day: 'd1', dn: '' }); } await F.send(); state.watch.seen[0].n = 2; F.done('s24', 0, 0, 1); await F.send(); return [F.d()[0], F.left(), state.watch.seen[0].n];")
    check(r == ["0100 00 0 0", 0, 7], "24 telefonun sayacı geride kaldıysa kuyruk kilitlenmez: " + str(r))

    # 15 silinen antrenman geri gelmez · 21 iki yerde Kaydet
    yeni(); r = run(pg, "F.done('s15', 0, 0, 1); F.fin('s15', 0, [[0, 1]]); F.put(); await liveTake(); const a = F.l().length; F.fin('s15', 0, [[0, 1]]); await F.send(); const b = F.l().length; deleteWorkoutLog(0); F.fin('s15', 0, [[0, 1]]); F.done('s15', 0, 0, 1); await F.send(); return [a, b, F.l().length, F.box(), F.d()[0]];")
    check(r == [1, 1, 0, [], "0000 00 0 0"], "15 silinen antrenman geri gelmez: " + str(r))
    yeni(); r = run(pg, "F.done('s21', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.fin('s21', 0, [[0, 1]]); await F.send(); return [F.l().length, F.box(), F.h('Bench Press')];")
    check(r == [1, [], ["80x8"]], "21 iki yerde 'Kaydet' tek kayıt olur: " + str(r))

    # 16 iki saat aynı n
    yeni(); r = run(pg, "F.done('s16', 0, 0, 1, {}, 'saatA'); F.done('s16', 0, 0, 2, {}, 'saatB'); await F.send('saatA'); await F.send('saatB'); return [F.d()[0], F.left('saatA'), F.left('saatB')];")
    check(r == ["0110 00 0 0", 0, 0], "16 iki saatin aynı numaralı istekleri karışmaz: " + str(r))
    # 17 gece yarısı
    yeni("2026-03-09T23:40:00"); run(pg, "F.op('start', { sid: 's17', day: 'd1', dn: 'Üst Vücut A' }); F.done('s17', 0, 0, 1);"); at("2026-03-10T00:20:00")
    r = run(pg, "const st = Date.now() - 2400000; F.done('s17', 0, 0, 2, { st }); F.fin('s17', 0, [[0, 1], [0, 2]], { st }); await F.send(); return [F.l()[0].slice(0, 3), fmtDateStore(state.workoutLogs[0].ts, true) === state.workoutLogs[0].date, todayStr(new Date(state.workoutLogs[0].ts))];")
    check(r == [["d1", 2, 40], True, "2026-03-10"], "17 gece yarısını geçen antrenman tek kayıt, süresi doğru: " + str(r))
    # 18 salt okunur ve kurulum
    yeni(); r = run(pg, "F.done('s18', 0, 0, 1); storeReadOnly = true; await F.send(); const a = F.left(); storeReadOnly = false; state.settings.onboarded = false; await F.send(); const b = F.left(); state.settings.onboarded = true; await F.send(); return [a, b, F.left(), F.d()[0]];")
    check(r == [1, 1, 0, "0100 00 0 0"], "18 kayıt salt okunurken ve kurulumda istek alınmaz: " + str(r))
    # 19 bozuk istek ve HTML
    yeni(); r = run(pg, "const X = '<img src=x onerror=window.__xss=1>'; [{ k: 'set' }, { k: 'set', sid: 's19' }, { k: 'set', sid: 's19', s: '__proto__', ex: 5, d: 1 }, { k: 'zzz', sid: 's19' }, { k: 'finish', sid: 's19x', day: 'd1', list: 'x' }, { k: 'add', sid: 's19', x: 'yok', s: 'y' }, { k: 'set', sid: 's19', day: 'd1', s: 'yeni1', ex: X, dn: X, kd: 'weight', kg: 'abc', reps: 1e9, d: 1, at: 9e15 }, { k: 'set', sid: 's19', day: 'd1', s: 'yeni2', ex: 'Curl', kd: 'weight', kg: 50000, reps: 70000, d: 1 }].forEach(o => F.op(o.k, o)); await F.send(); switchTab('gym'); await new Promise(r => setTimeout(r, 0)); return [F.left(), F.box(), F.wait().join() + F.d()[0], window.__xss === undefined, document.querySelectorAll('#watchCard img').length, state.watch.box.every(x => x.at <= Date.now())];")
    check(r == [0, ["<img src=x onerror=window.__xss=1> 0x9999", "Curl 9999x9999"], "0000 00 0 0", True, 0, True], "19 bozuk istek kuyruğu kilitlemez, sayılar sınırlanır, HTML çalışmaz: " + str(r))
    r = run(pg, "watchBoxDo('yeni2', 's19', true); const e = state.workoutDays[0].exercises.slice(-1)[0]; return [e.name, e.sets[0].done, F.box().length];")
    check(r == ["Curl", True, 1], "programda olmayan hareket 'Ekle' ile süren antrenmana eklenir: " + str(r))
    yeni(); r = run(pg, "F.op('start', { sid: 's19b', day: 'd1', dn: 'Üst Vücut A' }); await F.send(); const a = state.gymActive; F.op('leave', { sid: 's19b', day: 'd1' }); await F.send(); return [a, state.gymActive, state.workoutStartedAt, state.watch.open];")
    check(r == [True, False, 0, None], "saatte başlatılıp hiç set yapılmadan bırakılan antrenman telefonda açık kalmaz: " + str(r))
    # 20 Sağlık verisi kayda girmez
    yeni(); r = run(pg, "F.done('s20', 0, 0, 1, { hr: 141, kcal: 300 }); F.fin('s20', 0, [[0, 1, { hr: 150 }]], { hr: 133, energy: 250 }); await F.send(); return /141|150|133|\"hr\"|energy|\"kcal\":300/.test(JSON.stringify([state.workoutLogs, state.exerciseHistory, state.watch, state.workoutDays]));")
    check(r is False, "20 nabız ve enerji kayda, yedeğe girmez")

    # 22 finish telefondaki ✓'yi düşürmez · 27 yarısı saatte yarısı telefonda · finish'ten sonra telefonda set
    yeni(); r = run(pg, "switchTab('gym'); F.done('s22', 0, 0, 1); await F.send();"); at("2026-03-09T18:03:00"); run(pg, "toggleSetDone(1, 0); toggleSetDone(3, 0);"); at("2026-03-09T18:12:00")
    r = run(pg, "F.fin('s22', 0, [[0, 1], [0, 2]]); await F.send(); return [F.l(), F.h('Cable Row'), F.h('Koşu Bandı'), F.d()[0]];")
    check(r == [[["d1", 4, 12, 1830]], ["55x10"], ["10dk"], "0000 00 0 0"], "22 / 27 yarısı saatte, yarısı telefonda yapılan antrenman tek kayıt: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s7b', 0, 0, 1); F.fin('s7b', 0, [[0, 1]]);"); at("2026-03-09T18:05:00")
    r = run(pg, "toggleSetDone(1, 0); await F.send(); renderAll(); return [F.l(), F.d()[0], document.querySelector('#watchCard').innerText];")
    check(r[:2] == [[], "0100 10 0 0"] and "Antrenmanı saatte bitirdin" in r[2] and "Bitir" in r[2], "saatte bittikten sonra telefonda set yapıldıysa sorulur: " + str(r))
    pg.click("#watchCard button:has-text('Bitir')"); pg.wait_for_function("state.workoutLogs.length === 1"); r = run(pg, "closeModal('finishModal'); return [F.l()[0][1], F.box(), !!document.querySelector('#watchCard')];")
    check(r == [2, [], False], "karttaki 'Bitir' ikisini tek kayıt yapar: " + str(r))

    # 26 kart ve saat istekleri birlikte
    yeni(); r = run(pg, "const id = i => liveSetId(state.workoutDays[0], 0, i), t0 = Date.now(); F.live = [{ n: 1, k: 'done', id: id(1), at: t0 - 50000, ends: 0, lb: '' }, { n: 2, k: 'undo', id: id(1), at: t0 - 10000, ends: 0, lb: '' }]; F.done('s26', 0, 0, 1, { at: t0 - 30000 }); F.done('s26', 0, 0, 2, { at: t0 - 5000 }); await F.send(); return [F.d()[0], F.live.length, F.left(), id(1).startsWith('#')];")
    check(r == ["0010 00 0 0", 0, 0, True], "26 kilit ekranı ve saat istekleri yapıldıkları sırayla işlenir: " + str(r))
    # 28 iki cihazda habersiz başlatılan aynı gün
    yeni(); r = run(pg, "switchTab('gym'); F.done('s28', 0, 0, 1, { st: Date.now() }); F.done('s28', 0, 0, 2, { st: Date.now() });"); at("2026-03-09T18:20:00")
    r = run(pg, "toggleSetDone(1, 0); await F.sync(); const p = F.plan.open.sid; await F.send(); await F.sync(); return [p !== 's28', F.plan.open.sid === p, F.plan.open.al, F.d()[0], new Date(state.workoutStartedAt).toISOString()];")
    check(r == [True, True, ["s28"], "0110 10 0 0", "2026-03-09T15:00:00.000Z"], "28 habersiz başlatılan aynı gün birleşir: " + str(r))
    r = run(pg, "await finishAndLogWorkout(); closeModal('finishModal'); F.fin('s28', 0, [[0, 1], [0, 2]]); await F.send(); return [F.l().length, F.l()[0][1], F.l()[0][2], F.box()];")
    check(r == [1, 3, 20, []], "tek kayıt, süre ilk setten: " + str(r))

    # saatte + Set / + Isınma, hareketi telefonda silinmiş set, kartta Sil
    yeni(); r = run(pg, "const x = F.plan.days[0].ex[0].x; F.op('add', { sid: 'sA', day: 'd1', dn: 'Üst Vücut A', x, s: 'yeniw', tp: 'w', kg: 60, reps: 5 }); F.op('add', { sid: 'sA', day: 'd1', dn: 'Üst Vücut A', x, s: 'yenis', kg: 70, reps: 12 }); F.op('set', { sid: 'sA', ...F.f(0, 0, 3), s: 'yenis', kg: 70, reps: 12, d: 1 }); await F.send(); return [state.workoutDays[0].exercises[0].sets.map(s => (s.tp || '') + s.kg + (s.done ? '✓' : '')), state.workoutDays[0].exercises[0].targetInfo];")
    check(r == [["w40", "w60", "80", "80", "80", "70✓"], "4x 8–12"], "saatte eklenen set ve ısınma yerine girer: " + str(r))
    yeni(); r = run(pg, "const d = state.workoutDays[0], e = d.exercises[0], n0 = e.sets.length; e.tr = 0; d.trim = { d: logicalToday(), min: 45, out: [], cut: [{ p: 0, n: e.name, k: 'weight', ti: e.targetInfo, g: 80, s: [e.sets.pop()] }] }; await F.sync(); const x = F.plan.days[0].ex[0].x; F.op('add', { sid: 'sT', day: 'd1', dn: 'Üst Vücut A', x, s: 'kisas', kg: 80, reps: 10 }); await F.send(); const D = state.workoutDays[0], ara = D.exercises[0].sets.length; trimRestore(D); return [ara === n0, D.exercises[0].sets.length === n0, D.exercises[0].sets.some(q => q.id === 'kisas')];")
    check(r == [True, True, True], "v104: kısaltılmış harekette saatten + Set fazladan set bırakmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('sB', 0, 0, 1); F.done('sB', 0, 1, 0); await F.send('saat1', e => e.n === 1); removeExercise(1); await F.send(); watchBoxDo(state.watch.box[0].s, 'sB', false); const a = F.box(); F.fin('sB', 0, [[0, 1], [1, 0]]); await F.send(); return [a, F.l()[0][1], F.h('Cable Row')];")
    check(r == [[], 1, []], "karttan silinen set, saat bitirince geri gelmez: " + str(r))
    # ---- veri denetiminin bulguları (24 Aralık 2026) ----
    B = "const bek = ms => new Promise(r => setTimeout(r, ms)), geri = () => [...document.querySelectorAll('#toastWrap [data-undo] button')].pop(); "
    # 29 saate plan giderken (kimlik verme) "Geri al" kaybolmaz ve antrenmanın kimliğini bozmaz
    for var in ("true", "false"):
        yeni(); r = run(pg, B + "switchTab('gym'); startWorkout(); toggleSetDone(1, 0); stopTimer(); await F.sync(); const sid = F.plan.open.sid; watchOn = " + var + "; swapExercise(0, 'Incline Bench Press'); woIds(); if (watchOn) await F.sync(); await bek(900); const a = !!geri(); if (a) geri().click(); await bek(50); watchOn = true; await F.sync(); return [a, state.workoutDays[0].exercises[0].name, F.plan.open.sid === sid];")
        check(r == [True, "Bench Press", True], "29 'Geri al' plan giderken kaybolmaz (saat: " + var + "): " + str(r))
    # 30 Profil'de yazarken gelen set, "Kaydedildi"den sonra silinemez
    yeni(); r = run(pg, B + "openProfile(''); const el = $('setAge'); let q = el; while (q && q.id !== 'profilePage') { if (q.tagName === 'DETAILS') q.open = true; q.classList.remove('hidden'); q = q.parentElement; } el.focus(); el.value = '41'; el.dispatchEvent(new Event('input', { bubbles: true })); await bek(1100); const a = pfLiveSaved; F.done('s30', 0, 0, 1); await F.send(); el.dispatchEvent(new Event('change', { bubbles: true })); await bek(50); if (geri()) geri().click(); const o = [a, state.settings.age, F.d()[0]]; el.blur(); closeProfile(); return o;")
    check(r == ["setAge", 41, "0100 00 0 0"], "30 Profil'deki 'Geri al' saatten gelen seti silmez: " + str(r))
    # 31 karttan tek set, bekleyen antrenmanı silmez · Sil dediği bitirince gelmez
    yeni(); J = "switchTab('gym'); F.done('s31', 0, 1, 0); await F.send(); removeExercise(0); F.done('s31', 0, 0, 1); await F.send(); state.workoutDays.splice(0, 1); state.activeWorkoutDayIdx = 0; renderAll(); F.done('s31', 0, 0, 2); F.done('s31', 0, 0, 3); await F.send(); const a = [F.box(), F.wait()]; watchBoxDo(state.watch.box[0].s, 's31', EKLE); const b = [F.box(), F.wait(), F.l()]; F.fin('s31', 0, [[1, 0], [0, 1], [0, 2], [0, 3]]); await F.send(); return [a, b, F.l().map(x => x[1]), F.wait()];"
    r = run(pg, J.replace("EKLE", "true")); check(r == [[["Bench Press 80x8"], ["Üst Vücut A:2"]], [[], ["Üst Vücut A:3"], []], [4], []], "31 karttan eklenen set bekleyen antrenmana katılır: " + str(r))
    yeni(); r = run(pg, J.replace("EKLE", "false")); check(r[1:] == [[[], ["Üst Vücut A:2"], []], [3], []], "karttan silinen set bekleyen antrenman bitince geri gelmez: " + str(r))
    # 32 adı değişen hareket: aynı set iki kez yazılmaz
    yeni(); r = run(pg, "switchTab('gym'); F.done('s32', 0, 0, 1); await F.send(); state.workoutDays[0].exercises[0].name = 'Dar Bench'; renderAll(); F.done('s32', 0, 0, 2); await F.send(); F.fin('s32', 0, [[0, 1], [0, 2], [0, 3]]); await F.send(); return [F.l().map(x => x[1]), F.h('Bench Press'), F.h('Dar Bench'), F.box()];")
    check(r == [[3], [], ["80x8,80x8,80x8"], []], "32 telefonda adı değişen hareketin setleri bir kez yazılır: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s32b', 0, 1, 0); await F.send(); state.workoutDays[0].exercises[0].name = 'Dar Bench'; renderAll(); F.done('s32b', 0, 0, 1); await F.send(); const a = F.box(); watchBoxDo(state.watch.box[0].s, 's32b', true); woIds(); const b = state.workoutDays[0].exercises.map(x => x.name + x.sets.length).join(); F.fin('s32b', 0, [[1, 0], [0, 1]]); await F.send(); return [a, b, F.l().map(x => x[1]), F.h('Bench Press'), F.h('Dar Bench'), state.workoutDays[0].exercises.map(x => x.name + x.sets.length).join()];")
    check(r == [["Bench Press 80x8"], "Dar Bench4,Cable Row2,Plank1,Koşu Bandı1,Bench Press1", [2], ["80x8"], [], "Dar Bench4,Cable Row2,Plank1,Koşu Bandı1"], "karttan eklenen hareket yalnız bugünlüktür, program eski hâline döner: " + str(r))
    yeni(); r = run(pg, B + "switchTab('gym'); state.gymActive = true; F.done('s32c', 0, 1, 0); await F.send(); deleteSet(0, 2); F.done('s32c', 0, 0, 2); F.put(); const x = state.workoutDays[0].exercises[0]; await liveTake(); const a = [F.box(), x.sets.length]; watchBoxDo(state.watch.box[0].s, 's32c', true); const b = [x.sets.length, x.targetInfo]; F.fin('s32c', 0, [[1, 0], [0, 2]]); await F.send(); return [a, b, F.l().map(x => x[1]), F.h('Bench Press'), state.workoutDays[0].exercises[0].sets.length, state.workoutDays[0].exercises[0].targetInfo, JSON.stringify(state.workoutDays).includes('tmp')];")
    check(r == [[["Bench Press 80x8"], 3], [4, "3x 8–12"], [2], ["80x8"], 3, "2x 8–12", False], "silinen setin yerine eklenen set de bugünlüktür: " + str(r))
    # 33 günler önce yarım kalan antrenman bugünkünü bozmaz
    yeni("2026-03-07T18:00:00"); run(pg, "F.done('s33', 0, 0, 1, { st: Date.now() }); F.done('s33', 0, 0, 2, { st: Date.now() });"); at("2026-03-09T18:00:00")
    r = run(pg, "switchTab('gym'); startWorkout(); await F.sync(); await F.send(); renderAll(); return [F.d()[0], new Date(state.workoutStartedAt).toISOString(), F.wait(), document.querySelector('#watchCard').innerText.includes('Ekle')];")
    check(r == ["0000 00 0 0", "2026-03-09T15:00:00.000Z", ["Üst Vücut A:2"], True], "33 iki gün önceki yarım antrenman bugünküne karışmaz, kartta sorulur: " + str(r))
    r = run(pg, "toggleSetDone(1, 0); await finishAndLogWorkout(); closeModal('finishModal'); const st = new Date('2026-03-07T18:00:00').getTime(); F.fin('s33', 0, [[0, 1], [0, 2]], { st, at: st + 2400000 }); await F.send(); return [F.l().map(x => x.slice(0, 3)), F.wait(), F.box()];")
    check(r == [[["d1", 2, 40], ["d1", 1, 0]], [], []], "geç gelen 'Bitir' onu kendi gününe yazar: " + str(r))
    # 34 dünden kalan ✓ telefonda kaldırıldı, saatin bugünkü seti sonra geldi
    yeni("2026-03-08T19:00:00"); run(pg, "switchTab('gym'); toggleSetDone(0, 1);"); at("2026-03-09T18:05:00"); run(pg, "F.done('s34', 0, 0, 1, { st: Date.now() }); F.done('s34', 0, 0, 2, { st: Date.now() });"); at("2026-03-09T18:30:00")
    r = run(pg, "toggleSetDone(0, 1); await F.send(); return [F.d()[0], F.box()];"); check(r == ["0110 00 0 0", []], "34 kaldırılan eski işaret, saatin bugünkü setini yutmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); toggleSetDone(1, 0); F.done('s34b', 0, 0, 1);"); at("2026-03-09T18:02:00"); r = run(pg, "toggleSetDone(0, 1); toggleSetDone(0, 1); await F.send(); const a = [F.d()[0], F.box()]; watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, true); return [a, F.d()[0], F.box(), state.workoutDays[0].exercises[0].sets.length];")
    check(r == [["0000 10 0 0", ["Bench Press 80x8"]], "0100 10 0 0", [], 4], "aynı antrenmanda telefonda kaldırılan ✓ sorulur, 'Ekle' programdaki seti işaretler: " + str(r))
    # 35 kart yapamadığını "yaptım" demez
    pg.evaluate("window.__al = []; window.__eskiAl = uiAlert; window.uiAlert = uiAlert = (a, b) => { window.__al.push(a); }")
    yeni(); r = run(pg, "F.done('s35', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.done('s35', 0, 0, 2); await F.send(); const a = F.box().length; deleteWorkoutLog(0); return [a, F.box()];")
    check(r == [1, []], "35 silinen kaydın soruları da kalkar: " + str(r))
    yeni(); r = run(pg, "F.done('s35b', 0, 0, 1); F.done('s35b', 0, 0, 2); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.done('s35b', 0, 0, 1, { kg: 85, ok: 80, vt: Date.now() + 1 }); await F.send(); state.exerciseHistory[exKey('Bench Press')][0].sets[0].kg = 85; recalcLogSummary(state.workoutLogs[0]); window.__al = []; watchBoxDo(state.watch.box[0].s, 's35b', true); return [F.h('Bench Press'), F.box().length, window.__al];")
    check(r == [["85x8,80x8"], 1, ["Kayıt değişmiş"]], "kullanıcının elle düzelttiği kayıtta başka set değişmez: " + str(r))
    yeni(); r = run(pg, "F.done('s35c', 0, 0, 0); F.done('s35c', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.done('s35c', 0, 0, 0, { kg: 45, ok: 40, vt: Date.now() + 1 }); await F.send(); watchBoxDo(state.watch.box[0].s, 's35c', true); const x = state.exerciseHistory[exKey('Bench Press')][0]; return [x.warm, x.sets.length, F.box()];")
    check(r == [[{"kg": 45, "reps": 10}], 1, []], "ısınma setinin düzeltmesi ikinci satır açmaz: " + str(r))
    yeni(); r = run(pg, "const id = F.plan.days[0].ex[0].sets[0].s; switchTab('gym'); removeExercise(0); F.done('s35d', 0, 0, 0); await F.send(); state.watch.open = null; window.__al = []; watchBoxDo(id, 's35d', true); return [F.box().length, F.l().length, window.__al.length];")
    check(r == [1, 0, 1], "yalnız ısınma kaydedilemez: satır durur, söylenir: " + str(r))
    pg.evaluate("window.uiAlert = uiAlert = window.__eskiAl")
    # 36 'Önceki' ile doldurulan değer · telefonda silinen yapılmış set
    yeni(); r = run(pg, "switchTab('gym'); state.exerciseHistory[exKey('Bench Press')] = [{ ts: Date.now() - 864e5, logId: 'x', kind: 'weight', name: 'Bench Press', sets: [{ kg: 90, reps: 6 }, { kg: 90, reps: 6 }, { kg: 90, reps: 6 }] }]; startWorkout(); F.done('s36', 0, 0, 1);"); at("2026-03-09T18:02:00")
    r = run(pg, "fillPrevSet(0, 1); await F.send(); const s = state.workoutDays[0].exercises[0].sets[1]; return [s.kg, s.reps, s.done];"); check(r == [90, 6, True], "36 'Önceki'den doldurulan yeni değer ezilmez: " + str(r))
    yeni(); r = run(pg, B + "switchTab('gym'); F.done('s36b', 0, 0, 1); F.done('s36b', 0, 0, 2); F.done('s36b', 0, 0, 3); await F.send(); deleteSet(0, 3); geri().click(); deleteSet(0, 2); F.fin('s36b', 0, [[0, 1], [0, 2], [0, 3]]); await F.send(); return [F.l().map(x => x[1]), F.h('Bench Press'), F.box()];")
    check(r == [[2], ["80x8,80x8"], []], "telefonda silinen yapılmış set 'Bitir' ile geri gelmez; silmesi geri alınan gelir: " + str(r))

    # ---- rastgele denemenin bulduğu yollar (tests/sim/saat_rastgele.py) ----
    yeni(); r = run(pg, "switchTab('gym'); toggleSetDone(1, 0); await F.sync(); F.done('s37', 0, 0, 1); await F.send(); deleteSet(0, 3); F.done('s37', 0, 0, 3); await F.send(); const a = F.box(); await finishAndLogWorkout(); closeModal('finishModal'); F.fin('s37', 0, [[0, 1], [0, 3]]); await F.send(); return [a, F.box(), F.l().map(x => x[1])];")
    check(r == [["Bench Press 80x8"], ["Bench Press 80x8 kayıt"], [2]], "37 birleşmiş antrenmanda aynı set kartta iki satır olmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); toggleSetDone(1, 0); F.done('s38', 0, 0, 1);"); at("2026-03-09T18:02:00"); r = run(pg, "toggleSetDone(0, 1); toggleSetDone(0, 1); await F.send(); return F.box().length;"); at("2026-03-09T18:04:00")
    r = run(pg, "const n = F.box().length; F.op('set', { sid: 's38', ...F.f(0, 0, 1), d: 0 }); await F.send(); const b = F.box().length; F.done('s38', 0, 0, 1, { kg: 90, vt: Date.now() }); await F.send(); return [n, b, F.box().length, F.d()[0], state.workoutDays[0].exercises[0].sets[1].kg];")
    check(r == [1, 0, 0, "0100 10 0 0", 90], "38 saatte geri alınıp yeniden yapılan setin eski sorusu kartta kalmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); toggleSetDone(1, 0); F.done('s39', 0, 0, 1);"); at("2026-03-09T18:02:00")
    r = run(pg, "toggleSetDone(0, 1); toggleSetDone(0, 1); await F.send(); updateSetData(0, 1, 'kg', '95'); toggleSetDone(0, 1); await finishAndLogWorkout(); closeModal('finishModal'); return [F.h('Bench Press'), F.box()];")
    check(r == [["95x8"], ["Bench Press 80x8 kayıt 95|8"]], "39 cevaplanmamış soru, antrenman bitince sessizce silinmez: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s40', 0, 0, 1); await F.send(); toggleSetDone(0, 1); const a = state.workoutStartedAt; F.done('s40', 0, 0, 2); await F.send(); const sid = watchOpen().sid; return [a, new Date(state.workoutStartedAt).toISOString(), sid];")
    check(r == [0, "2026-03-09T15:00:00.000Z", "s40"], "40 bütün ✓'ler kalkıp saatten set gelince başlangıç saati ve kimlik durur: " + str(r))

    # ---- ikinci veri denetiminin bulduğu yollar ----
    R3 = "const f = window.__f; "
    yeni(); run(pg, "switchTab('gym'); await F.sync(); toggleSetDone(1, 0); window.__f = F.f(0, 0, 1); swapExercise(0, 'Incline Bench Press');"); at("2026-03-09T18:01:00")
    run(pg, R3 + "F.op('set', { sid: 's41', ...f, d: 1 }); await F.send(); watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, true); swapExercise(0, 'Bench Press'); window.__a = Date.now(); await F.sync();"); at("2026-03-09T18:02:00")
    r = run(pg, R3 + "F.op('finish', { sid: 's41', day: 'd1', dn: f.dn, list: [{ ...f, d: 1, at: window.__a }] }); await F.send(); return [F.l().map(x => [x[1], x[3]]), F.h('Bench Press'), F.box()];")
    check(r == [[[2, 1190]], ["80x8"], []], "41 bugünlük değiştirilen harekete karttan eklenen set, asıl hareket dönünce iki kez yazılmaz: " + str(r))
    yeni(); run(pg, "switchTab('gym'); toggleSetDone(1, 0); toggleSetDone(0, 1);"); at("2026-03-09T18:01:00"); run(pg, "F.done('s42', 0, 0, 1, { st: Date.now() - 60000, kg: 82, vt: Date.now() });"); at("2026-03-09T18:02:00")
    r = run(pg, "toggleSetDone(0, 1); await F.send(); const a = F.box(); F.fin('s42', 0, [[1, 0], [0, 1, { at: Date.now() - 60000, vt: Date.now() - 60000, kg: 82 }]], { st: Date.now() - 120000 }); await F.send(); return [a, F.box(), F.l().map(x => x[1])];")
    check(r == [["Bench Press 82x8"], ["Bench Press 82x8 kayıt"], [1]], "42 kartta sorulan set, saat bitirince silinmez: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s43', 0, 0, 1); await F.send(); const y = JSON.stringify(state); F.done('s43', 0, 0, 2, { kg: 81 }); F.done('s43', 0, 0, 3, { kg: 82 }); await restoreFromText(y); await F.send(); const a = [F.wait(), F.d()[0]]; switchTab('gym'); state.activeWorkoutDayIdx = 0; await finishAndLogWorkout(); closeModal('finishModal'); const b = F.box(); [...state.watch.box].forEach(x => watchBoxDo(x.s, x.sid, true)); return [a, b, F.wait(), F.h('Bench Press'), F.l().length];")
    check(r == [[["Üst Vücut A:2"], "0100 00 0 0"], ["Bench Press 81x8 kayıt", "Bench Press 82x8 kayıt"], [], ["80x8,81x8,82x8"], 1], "43 yedekten dönünce bekleyen setler telefonda bitirince silinmez, kartta sorulur: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s44', 0, 0, 1); await F.send(); const y = JSON.stringify(state); F.done('s44', 0, 0, 2, { kg: 81 }); F.fin('s44', 0, [[0, 1], [0, 2, { kg: 81 }]]); await restoreFromText(y); await F.send(); const a = [F.wait(), F.l().length]; watchWaitDo('s44', true); const b = [F.d()[0], F.l().length, !!watchOpen().fin, F.wait()]; switchTab('gym'); await finishAndLogWorkout(); closeModal('finishModal'); return [a, b, F.h('Bench Press'), F.box(), F.wait()];")
    check(r == [[["Üst Vücut A:1"], 0], ["0110 00 0 0", 0, True, []], ["80x8,81x8"], [], []], "44 yedekten dönünce karttan eklenen aynı antrenman ikinci kayıt açmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s44b', 0, 0, 1); await F.send(); const y = JSON.stringify(state); F.done('s44b', 0, 0, 2, { kg: 81 }); await restoreFromText(y); await F.send(); watchWaitDo('s44b', false); await F.sync();"); at("2026-03-09T18:03:00")
    r = run(pg, "F.done('s44b', 0, 0, 3, { kg: 83 }); await F.send(); F.fin('s44b', 0, [[0, 1, { at: Date.now() - 180000 }], [0, 2, { kg: 81, at: Date.now() - 180000 }], [0, 3, { kg: 83 }]]); await F.send(); return [F.h('Bench Press'), F.l().length, F.box(), F.wait()];")
    check(r == [["80x8,83x8"], 1, [], []], "karttan silinen setler gelmez, aynı antrenmanın sonraki setleri kaybolmaz: " + str(r))
    yeni(); run(pg, "switchTab('gym'); F.done('s45', 0, 0, 2); F.done('s45', 0, 0, 3); await F.send(); window.__f = F.f(0, 0, 3); deleteSet(0, 3);"); at("2026-03-09T18:01:00")
    run(pg, R3 + "F.op('set', { sid: 's45', ...f, kg: 90, d: 1, vt: Date.now() }); await F.send(); window.__b = F.box(); window.__a = Date.now();"); at("2026-03-09T18:02:00")
    r = run(pg, R3 + "F.op('finish', { sid: 's45', day: 'd1', dn: f.dn, list: [{ ...F.f(0, 0, 2), d: 1, at: window.__a - 60000 }, { ...f, kg: 90, d: 1, at: window.__a, vt: window.__a }] }); await F.send(); return [window.__b, F.h('Bench Press'), F.box()];")
    check(r == [["Bench Press 90x8"], ["80x8,90x8"], []], "45 telefonda silinen set sonradan saatte gerçekten yapılırsa kaybolmaz: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s46', 0, 1, 0); F.done('s46', 0, 0, 1); await F.send('saat1', e => e.n === 1); removeExercise(0); await F.send(); state.workoutLogs.unshift({ ts: Date.now() - 9e8, date: 'x', dayName: 'Eski', sets: 3 }); deleteWorkoutLog(0); return F.box();")
    check(r == ["Bench Press 80x8"], "46 kimliksiz eski kayıt silinince karttaki sorular durur: " + str(r))
    yeni(); r = run(pg, B + "switchTab('gym'); F.done('s47', 0, 0, 1); await F.send(); switchTab('nutrition'); const n = state.supplementList.length; snapshot(); state.supplementList.splice(0, 1); renderAll(); offerUndo('silindi'); await new Promise(q => setTimeout(q, 50)); F.op('rest', { sid: 's47', ...F.f(0, 0, 1), ends: Date.now() + 90000 }); F.op('skip', { sid: 's47', ...F.f(0, 0, 2) }); await F.send(); const a = !!geri(); geri().click(); return [a, state.supplementList.length === n, F.left(), state.watch.seen[0].n, F.d()[0]];")
    check(r == [True, True, 0, 3, "0100 00 0 0"], "47 dinlenme / atlama isteği başka ekranın 'Geri al'ını kaldırmaz, geri alınca istek yeniden işlenmez: " + str(r))
    yeni(); run(pg, "switchTab('gym'); toggleSetDone(1, 0); toggleSetDone(0, 1);"); at("2026-03-09T18:01:00"); run(pg, "F.done('s48', 0, 0, 1, { st: Date.now() - 60000 });"); at("2026-03-09T18:02:00")
    r = run(pg, "toggleSetDone(0, 1); await F.send(); updateSetData(0, 1, 'kg', '85'); toggleSetDone(0, 1); await finishAndLogWorkout(); closeModal('finishModal'); switchTab('gym'); const a = [F.box(), $('watchCard').innerText.includes('Düzelt')]; watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, true); return [a, F.h('Bench Press'), F.l().map(x => x[1])];")
    check(r == [[["Bench Press 80x8 kayıt 85|8"], True], ["80x8"], [2]], "48 başka değerle kaydolan set için kart 'Düzelt' der, ikinci set yazmaz: " + str(r))
    for ev, bek in (("false", ["Bench Press:3", "3x 8–12"]), ("true", ["Pec Deck:3", "3x 8–12"])):
        yeni(); r = run(pg, "switchTab('gym'); F.op('set', { sid: 's49', ...F.f(0, 0, 1), s: 'olmayan1', d: 1 }); F.done('s49', 0, 1, 0); await F.send(); watchBoxDo('olmayan1', 's49', true); swapExercise(0, 'Pec Deck'); const e = uiAsk; uiAsk = window.uiAsk = async o => /Programda/.test(o.title) ? " + ev + " : true; await finishAndLogWorkout(); uiAsk = window.uiAsk = e; closeModal('finishModal'); const x = state.workoutDays[0].exercises[0]; return [x.name + ':' + workSets(x).length, x.targetInfo];")
        check(r == bek, "49 bugünlük set, değiştirilen hareketin programdaki set sayısını artırmaz (" + ev + "): " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s50', 0, 0, 1); F.done('s50', 0, 0, 2); await F.send(); deleteSet(0, 2); await deleteWorkoutDay(); F.fin('s50', 0, [[0, 1], [0, 2]]); await F.send(); return [F.l().map(x => x[1]), F.h('Bench Press')];")
    check(r == [[1], ["80x8"]], "50 silinen set, sonra gün de silinse geri gelmez: " + str(r))
    yeni(); r = run(pg, "switchTab('gym'); F.done('s51', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); for (let i = 0; i < 24; i++) { setDayIdx(1); toggleSetDone(0, 0); await F.sync(); await finishAndLogWorkout(); closeModal('finishModal'); } const v = state.watch.done.filter(d => d.v).length; F.done('s51', 0, 0, 1); F.done('s51', 0, 0, 2, { kg: 84 }); await F.send(); return [v, F.box()];")
    check(r == [20, ["Bench Press 84x8 kayıt"]], "51 çok eski kayda gelen geç set sessizce düşmez, kayıtta olan yeniden sorulmaz: " + str(r))

    yeni(); run(pg, "switchTab('gym'); F.done('s52', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); deleteWorkoutLog(0);"); at("2026-03-09T18:03:00")
    r = run(pg, "F.done('s52', 0, 0, 1, { at: Date.now() - 180000 }); F.done('s52', 0, 0, 2, { kg: 84 }); await F.send(); const a = [F.d()[0], F.l().length]; F.fin('s52', 0, [[0, 1, { at: Date.now() - 180000 }], [0, 2, { kg: 84 }]]); await F.send(); return [a, F.h('Bench Press'), F.l().length, F.box(), F.wait()];")
    check(r == [["0010 00 0 0", 0], ["84x8"], 1, [], []], "52 silinen kayıt geri gelmez, saatte sonradan yapılan set kaybolmaz: " + str(r))

    yeni(); r = run(pg, "switchTab('gym'); F.done('s53', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); F.done('s53', 0, 0, 2); F.done('s53', 0, 0, 3); await F.send(); const a = F.box().length; F.op('set', { sid: 's53', ...F.f(0, 0, 2), kg: 88, ok: 80, vt: Date.now() }); F.op('set', { sid: 's53', ...F.f(0, 0, 3), d: 0 }); await F.send(); return [a, F.box()];")
    check(r == [2, ["Bench Press 88x8 kayıt"]], "53 kartta bekleyen set saatte düzeltilince yeni değeri görünür, geri alınınca kalkar: " + str(r))

    # ---- üçüncü denetim: silinen İŞARET yalnız kendisini engeller, başka antrenmanın aynı setini yutmaz ----
    AY = "const L = window.__f.map((f, i) => ({ ...f, kg: 95 + i, d: 1, at: window.__b + 20000 * (i + 1), vt: window.__b + 20000 * (i + 1) })), st = window.__b; F.op('start', { sid: 'sB', day: L[0].day, dn: 'x', st, at: st }); L.forEach(x => F.op('set', { sid: 'sB', st, ...x })); F.op('finish', { sid: 'sB', day: L[0].day, dn: 'x', st, at: st + 60000, list: L }); await F.send(); "
    yeni(); run(pg, "switchTab('gym'); selectWorkoutDay(1); toggleSetDone(0, 0); const y = JSON.stringify(state); window.__f = [F.f(0, 0, 1), F.f(0, 0, 2)]; F.done('sA', 0, 0, 1); F.done('sA', 0, 0, 2); await restoreFromText(y); await F.send(); await F.sync();"); at("2026-03-09T18:02:00"); run(pg, "window.__b = Date.now();"); at("2026-03-09T18:04:00")
    r = run(pg, "const a = F.wait(); watchWaitDo('sA', false); " + AY + "return [a, F.h('Bench Press'), F.box(), F.wait()];"); check(r == [["Üst Vücut A:2"], ["95x8,96x8"], [], []], "54 karttan silinen antrenman, saatte önce yapılıp sonra gelen başka antrenmanı yutmaz: " + str(r))
    yeni(); run(pg, "switchTab('gym'); window.__f = [F.f(1, 0, 0), F.f(1, 0, 1)]; toggleSetDone(1, 0); window.__b = Date.now();"); at("2026-03-09T18:04:00")
    r = run(pg, "await finishAndLogWorkout(); closeModal('finishModal'); selectWorkoutDay(1); toggleSetDone(0, 0); deleteSet(0, 0); " + AY + "return [F.h('Squat'), F.box(), F.wait()];"); check(r == [["96x5,95x5"], [], []], "telefonda silinen set, saatteki ayrı antrenmanın aynı setini yutmaz: " + str(r))
    yeni(); run(pg, "switchTab('gym'); toggleSetDone(1, 0); toggleSetDone(0, 1); await F.sync(); window.__f = [F.f(0, 0, 1), F.f(0, 0, 2)];"); at("2026-03-09T18:02:00"); run(pg, "F.op('set', { sid: 'sA', ...window.__f[0], d: 1, at: Date.now() - 90000 }); toggleSetDone(0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); window.__b = Date.now();"); at("2026-03-09T18:06:00")
    r = run(pg, "const a = F.box(); watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, false); " + AY + "return [a, F.h('Bench Press'), F.box()];"); check(r == [["Bench Press 80x8 kayıt"], ["95x8,96x8"], []], "karttan silinen tek set de yutmaz: " + str(r))
    for ad in ("Bench Press", "Dar Bench"):
        yeni(); run(pg, "switchTab('gym'); F.done('s55', 0, 0, 1); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); window.__f = [F.f(0, 0, 2), F.f(0, 0, 3)]; deleteWorkoutLog(0); state.workoutDays[0].exercises[0].name = '" + ad + "'; renderAll();"); at("2026-03-09T18:02:00")
        run(pg, "const [a, b] = window.__f; F.op('set', { sid: 's55', ...a, d: 1 }); F.op('set', { sid: 's55', ...b, d: 1 }); await F.send(); window.__k = F.box().length; [...state.watch.box].forEach(x => watchBoxDo(x.s, x.sid, true));"); at("2026-03-09T18:04:00")
        r = run(pg, "const [a, b] = window.__f; F.op('set', { sid: 's55', ...a, kg: 92.5, ok: 80, vt: Date.now() }); F.op('set', { sid: 's55', ...b, d: 0 }); await F.send(); await finishAndLogWorkout(); closeModal('finishModal'); return [window.__k, F.h('Bench Press'), F.box(), F.l().length];")
        check(r == [0 if ad == "Bench Press" else 2, ["92.5x8"], [], 1], "55 kaydı silinen antrenman saatte sürerken düzeltme ve geri alma işlenir, karttan 'Ekle' çalışır (" + ad + "): " + str(r))
    yeni(); run(pg, "switchTab('gym'); F.done('s56', 0, 0, 1); await F.send(); const y = JSON.stringify(state); F.done('s56', 0, 0, 2, { kg: 81 }); await restoreFromText(y); await F.send(); await F.sync(); window.__f = F.f(0, 0, 3); window.__a = Date.now();"); at("2026-03-09T18:02:00")
    r = run(pg, "watchWaitDo('s56', false); F.op('set', { sid: 's56', ...window.__f, kg: 97, d: 1, at: window.__a, vt: window.__a }); await F.send(); return [F.d()[0], state.workoutDays[0].exercises[0].sets[3].kg, F.box(), F.wait()];")
    check(r == ["0101 00 0 0", 97, [], []], "56 bekleyen silinince, aynı antrenmanın henüz gelmemiş seti kaybolmaz: " + str(r))
    yeni("2026-03-10T18:00:00"); run(pg, "switchTab('gym'); toggleSetDone(1, 0); await F.sync(); window.__f = F.f(0, 0, 1); toggleSetDone(0, 1);"); at("2026-03-10T18:01:00"); run(pg, "F.op('set', { sid: state.watch.open.sid, ...window.__f, d: 1, at: Date.now() - 50000 }); toggleSetDone(0, 1); await F.send(); watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, false);"); at("2026-03-09T18:05:00")
    r = run(pg, "F.op('set', { sid: state.watch.open.sid, ...window.__f, kg: 83, d: 1, vt: Date.now() }); await F.send(); return F.box().concat(F.d()[0]);"); check(r == ["Bench Press 83x8", "0000 10 0 0"], "57 telefonun saati yanlışken silinen set, saat düzelince yeniden yapılırsa kaybolmaz: " + str(r))
    yeni(); run(pg, "switchTab('gym'); toggleSetDone(1, 0); toggleSetDone(0, 1);"); at("2026-03-09T18:01:00"); run(pg, "F.done('s58', 0, 0, 1, { st: Date.now() - 60000 });"); at("2026-03-09T18:02:00")
    r = run(pg, "toggleSetDone(0, 1); await F.send(); updateSetData(0, 1, 'kg', '85'); toggleSetDone(0, 1); renderAll(); const k = $('watchCard').innerText; const a = [k.includes('telefonda 85'), k.includes('Düzelt')]; watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, true); const s = state.workoutDays[0].exercises[0].sets; return [a, s.length, s[1].kg, F.d()[0], F.box()];")
    check(r == [[True, True], 4, 80, "0100 10 0 0", []], "58 antrenman sürerken yeri dolu olan set için kart 'Düzelt' der, ikinci set eklemez: " + str(r))

    yeni(); run(pg, "switchTab('gym'); F.done('s60', 0, 0, 1); F.op('set', { sid: 's60', ...F.f(0, 0, 2), s: 'olmayan', kg: 83, d: 1 }); await F.send(); window.__f = { ...F.f(0, 0, 2), s: 'olmayan', at: Date.now() }; window.__e = F.plan.ep; const y = JSON.stringify(state); await restoreFromText(y);"); at("2026-03-09T18:03:00")
    r = run(pg, "const a = F.box(); F.op('set', { sid: 's60', ep: window.__e, ...window.__f, kg: 84, at: Date.now(), vt: Date.now() }); await F.send(); const b = [F.box(), state.watch.wait.map(x => x.sets.map(s => s.kg))]; F.op('finish', { sid: 's60', day: 'd1', dn: 'x', ep: window.__e, list: [{ ...window.__f, kg: 84, vt: Date.now() }] }); await F.send(); const d = [F.box(), state.watch.wait.map(x => x.sets.map(s => s.kg))]; watchWaitDo('s60', true); const e = F.box().concat(F.wait()); await finishAndLogWorkout(); closeModal('finishModal'); return [a, b, d, e, F.h('Bench Press'), F.l().length];")
    check(r == [["Bench Press 83x8"], [[], [[84]]], [[], [[84]]], [], ["80x8,84x8"], 1], "60 yedekten dönünce kartta sorulan set, saat bitirince ikinci kez sorulmaz: " + str(r))

    yeni(); run(pg, "switchTab('gym'); window.__f = [F.f(0, 0, 1), F.f(0, 0, 2)]; window.__e = F.plan.ep; const y = JSON.stringify(state); await restoreFromText(y); window.__a = Date.now();"); at("2026-03-09T18:05:00")
    r = run(pg, "const [a, b] = window.__f, ep = window.__e, at = window.__a; F.op('set', { sid: 's62', ep, ...a, d: 1, at }); F.op('set', { sid: 't62', ep, ...b, d: 1, at: at + 9e4 }); await F.send(); const k = F.wait(); F.op('finish', { sid: 't62', ep, day: 'd1', dn: 'x', list: [{ ...a, kg: 82, vt: at + 5e3, at }, { ...b, at: at + 9e4 }] }); await F.send(); const m = [F.wait(), state.watch.wait[0].sets.map(s => s.kg)]; watchWaitDo(state.watch.wait[0].sid, true); F.op('set', { sid: 's62', ep, ...a, kg: 82, d: 1, at }); await F.send(); return [k, m, F.wait(), F.box(), F.h('Bench Press'), F.l().length];")
    check(r == [["Üst Vücut A:1", "Üst Vücut A:1"], [["Üst Vücut A:2"], [82, 80]], [], [], ["82x8,80x8"], 1], "62 yedekten dönünce iki kimlikle gelen aynı antrenman tek bekleyen olur, bir kez sorulur: " + str(r))

    yeni(); run(pg, "switchTab('gym'); toggleSetDone(1, 0); await F.sync(); window.__f = F.f(0, 0, 1);"); at("2026-03-09T18:02:00")
    r = run(pg, "F.op('set', { sid: state.watch.open.sid, ...window.__f, d: 1, at: Date.now() - 60000, vt: Date.now() - 60000 }); toggleSetDone(0, 1); toggleSetDone(0, 1); await F.send(); state.workoutDays[0].exercises[0].name = 'Dips'; updateSetData(0, 1, 'kg', '20'); toggleSetDone(0, 1); renderAll(); const k = $('watchCard').innerText.includes('Düzelt'); watchBoxDo(state.watch.box[0].s, state.watch.box[0].sid, true); await finishAndLogWorkout(); closeModal('finishModal'); return [k, F.h('Dips'), F.h('Bench Press'), F.box()];")
    check(r == [False, ["20x8"], ["80x8"], []], "63 hareket başkasıyla değişmişse kart 'Düzelt' demez, yeni hareketin seti ezilmez: " + str(r))

    yeni(); r = run(pg, """const y = JSON.stringify(state), K = 'sahte_saat', ep = F.plan.ep, f = [0, 1, 2, 3].map(i => F.f(0, 0, i)); F.op('start', { sid: 's64', day: 'd1', dn: 'x' }); F.op('set', { sid: 's64', ...f[1], d: 1 }); await F.send(); const son = F.d()[0];
      F.op('set', { sid: 's64', ...f[2], kg: 81, d: 1 }); F.failAck = true; await F.send(); F.failAck = false; const s = F.load(), kalan = s.in.filter(e => e.n === 3); s.w.saat1.q = []; localStorage.setItem(K, JSON.stringify(s)); await restoreFromText(y);
      F.op('set', { sid: 's64', ep, ...f[3], kg: 82, d: 1 }); F.put(); const z = F.load(); z.in = kalan.concat(z.in); localStorage.setItem(K, JSON.stringify(z)); await liveTake(); return [son, kalan.length, state.watch.wait.map(x => x.sets.map(q => q.kg)), F.load().in.length];""")
    check(r == ["0100 00 0 0", 1, [[81, 82]], 0], "64 yedekten dönünce telefonun kutusunda kalmış set atlanmaz: " + str(r))

    yeni(); run(pg, "F.done('s65', 0, 0, 1); await F.send(); window.__a = Date.now(); window.__f = F.f(0, 0, 1);"); at("2026-03-09T18:02:00"); run(pg, "toggleSetDone(0, 1); updateSetData(0, 1, 'kg', '85'); toggleSetDone(0, 1);"); at("2026-03-09T18:04:00")
    r = run(pg, "F.op('set', { sid: 's65', ...window.__f, d: 0, ma: window.__a }); await F.send(); const a = [F.d()[0], state.workoutDays[0].exercises[0].sets[1].kg], ma = state.workoutDays[0].exercises[0].sets[1].at; F.op('set', { sid: 's65', ...window.__f, d: 0, ma }); await F.send(); return [a, F.d()[0]];")
    check(r == [["0100 00 0 0", 85], "0000 00 0 0"], "65 saatteki geri alma, telefonda sonradan konan ✓'yi kaldırmaz; gördüğü işareti kaldırır: " + str(r))
    yeni(); run(pg, "switchTab('gym'); selectWorkoutDay(1); toggleSetDone(0, 0); F.done('s66', 0, 0, 1); await F.send(); window.__f = F.f(0, 0, 1); window.__a = Date.now();"); at("2026-03-09T18:03:00")
    r = run(pg, "const o = { sid: 's66', ...window.__f }; F.op('set', { ...o, kg: 84, d: 1, vt: Date.now() }, 'saat2'); await F.send('saat2'); F.op('set', { ...o, kg: 82, d: 1, at: window.__a + 6e4, vt: window.__a + 6e4 }); await F.send(); return state.watch.wait.map(x => x.sets.map(s => [s.kg, s.at === Date.now()]));")
    check(r == [[[84, True]]], "66 bekleyen sette sonra yazılan değer geçerlidir, geç gelen eski paket ezmez: " + str(r))

    yeni(); r = run(pg, """switchTab('gym'); state.watch.open = null; toggleSetDone(0, 1); const y = JSON.stringify(state), s0 = state.workoutDays[0].exercises[0].sets[1], F0 = { ...F.f(0, 0, 1), at: s0.at, vt: s0.vt || s0.at }, F1 = F.f(0, 0, 2);
      F.op('start', { sid: 's67', day: 'd1', dn: 'x' }); await F.send(); await restoreFromText(y); state.watch.open = null; window.__f0 = F0; window.__f1 = F1; window.uiAsk = async () => true; return state.workoutDays[0].exercises[0].sets[1].done;""")
    check(r is True, "67 hazırlık: yedekte ✓'li set var"); run(pg, "await finishAndLogWorkout(); closeModal('finishModal');"); at("2026-03-09T18:20:00")
    r = run(pg, "const ep = 'eskiep12', now = Date.now(); F.op('finish', { sid: 's67', ep, list: [window.__f0, { ...window.__f1, kg: 83, at: now, vt: now }] }); await F.send(); return [state.workoutLogs.length, state.watch.wait.map(x => x.sets.map(s => s.kg)), state.watch.box.length];")
    check(r == [1, [[83]], 0], "67 yedekten dönüp telefonda bitirilen set, saatin eski listesiyle ikinci kez sorulmaz: " + str(r))

    yeni(); run(pg, "switchTab('gym'); F.done('s68', 0, 0, 1); F.done('s68', 0, 0, 2); await F.send(); window.__f = F.f(0, 0, 1); deleteSet(0, 1);"); at("2026-03-09T18:03:00")
    r = run(pg, "F.op('set', { sid: 's68', ...window.__f, d: 1, vt: 1 }); await F.send(); const a = state.watch.box.length; [...document.querySelectorAll('#toastWrap [data-undo] button')].pop().click(); return [a, state.watch.box.length, F.d()[0]];")
    check(r == [1, 0, "0110 00 0 0"], "68 silinen set 'Geri al' ile gelince kartta aynı setin sorusu kalmaz: " + str(r))

    yeni(); r = run(pg, """switchTab('gym'); const f = F.f(0, 0, 1), it = { s: 'yoksetim', day: f.day, dn: f.dn, ex: f.ex, kd: f.kd, kg: 101, reps: 8, d: 1, at: Date.now() - 6e4, vt: Date.now() - 6e4 }; F.op('set', { sid: 's69', ...it }); await F.send(); state.watch.open = null; state.workoutStartedAt = 0; state.gymActive = false;
      const a = state.watch.box.length; toggleSetDone(0, 1); await F.sync(); F.op('set', { sid: 's69', ...it }); await F.send(); return [a, state.watch.box.map(b => b.sid === state.watch.open.sid), state.watch.open.al];""")
    check(r == [1, [True], ["s69"]], "69 iki cihazın antrenmanı birleşince karttaki soru iki kez görünmez: " + str(r))

    yeni(); run(pg, "switchTab('gym'); toggleSetDone(0, 1); await F.sync(); window.__f = F.f(0, 0, 1); window.__sid = F.plan.open.sid;"); at("2026-03-09T18:03:00")
    r = run(pg, "const i = { ...window.__f, kg: 84, at: Date.now(), vt: Date.now() }; F.op('set', { sid: window.__sid, ...i, d: 1 }); await F.send(); const y = JSON.stringify(state); await restoreFromText(y); F.op('finish', { sid: window.__sid, ep: 'eskiep12', list: [i] }); await F.send(); return [state.workoutDays[0].exercises[0].sets[1].kg, state.watch.wait.length, state.watch.box.length];")
    check(r == [84, 0, 0], "70 yedekten dönünce programda duran set, iki cihazda ayrı işaretlenmiş olsa da kartta sorulmaz: " + str(r))

    # 71-76 dinlenme sonunda kim haber verir (PLAN-watch §6) ve Apple Sağlık ayarı (§5)
    yeni(); run(pg, """const L = window.__ln = { on: null, n: 0 }; window.Capacitor.Plugins.LocalNotifications = { checkPermissions: async () => ({ display: 'granted' }), requestPermissions: async () => ({ display: 'granted' }),
      schedule: async o => { L.on = o.notifications[0].schedule.at.getTime(); L.n++; }, cancel: async () => { L.on = null; }, removeDeliveredNotifications: async () => {} }; window.__bek = () => new Promise(r => setTimeout(r, 30));""")
    r = run(pg, "const L = window.__ln, e = Date.now() + 90000; F.done('s71', 0, 0, 1, { ends: e, vb: 1 }); await F.send(); await __bek(); nativeTimerNow(); await __bek(); const a = [timer.running, timer.watch, L.on]; renderAll(); await nativeTimerSync(true); return [a, L.on, JSON.parse(localStorage.getItem('ayk_timer')).watch];")
    check(r == [[True, True, None], None, 1], "71 saat titreyecekse telefon dinlenme bildirimi kurmaz, sayaç yine görünür: " + str(r))
    r = run(pg, "const L = window.__ln; timer.running = false; timer.watch = false; localStorage.setItem('ayk_timer', JSON.stringify({ endAt: Date.now() + 60000, label: 'Dinlenme', watch: 1 })); resumeTimer(); await __bek(); const a = [timer.watch, L.on]; startTimer(60, 'Dinlenme'); await __bek(); return [a, timer.watch, L.on === timer.endAt];")
    check(r == [[True, None], False, True], "uygulama yeniden açılınca da susar; telefonda başlayan dinlenmede bildirim kurulur: " + str(r))
    yeni(); r = run(pg, "const L = window.__ln, e = Date.now() + 90000; L.on = null; F.done('s72', 0, 0, 1, { ends: e }); await F.send(); await __bek(); return [timer.watch, L.on === e];")
    check(r == [False, True], "72 saat haber veremeyecekse (izin yok) telefonun bildirimi kurulur: " + str(r))
    yeni(); r = run(pg, "const L = window.__ln; switchTab('gym'); toggleSetDone(0, 1); await F.sync(); await __bek(); const a = L.on === timer.endAt && L.on > 0, sid = F.plan.open.sid, day = 'd1'; F.op('buzz', { sid, day, ends: timer.endAt - 40000 }); await F.send(); await __bek(); const b = L.on === timer.endAt; F.op('buzz', { sid, day, ends: timer.endAt }); await F.send(); await __bek(); return [a, b, L.on, timer.running, timer.watch, F.d()[0], state.watch.box.length];")
    check(r == [True, True, None, True, True, "0100 00 0 0", 0], "73 telefonda başlayan dinlenmeyi saat üstlenince bildirim kalkar; eski dinlenmenin sözü geçmez: " + str(r))
    yeni(); r = run(pg, """const p0 = 'hw' in F.plan; snapshot(); undoArm(); F.op('health', { sid: 's74', day: 'd1', d: 1 }); await F.send(); const p1 = await F.sync(), a = [state.watch.hw, p1.hw, state.watch.open, F.l().length, !!undoSnap, state.watch.last === Date.now()]; doUndo(); const b = state.watch.hw;
      F.op('health', { sid: 's74', day: 'd1', d: 1, iz: 0 }); await F.send(); const c = [state.watch.hw, state.watch.perm]; const n = normalizeState(JSON.parse(JSON.stringify(state))).watch; F.op('health', { sid: 's74', day: 'd1', d: 1, iz: 1 }); await F.send(); return [p0, a, b, c, [n.hw, n.perm, n.last > 0], 'perm' in state.watch];""")
    check(r == [False, [True, True, None, 0, True, True], True, [True, 0], [True, 0, True], False], "74 saatte verilen Sağlık cevabı telefona geçer; antrenman açmaz, 'Geri al' onu geri almaz: " + str(r))
    r = run(pg, "state.watch.hw = 'evet'; state.watch.perm = 7; state.watch.last = 'x'; const n = normalizeState(JSON.parse(JSON.stringify(state))).watch; return ['hw' in n, 'perm' in n, 'last' in n, JSON.stringify(state).includes('heart')];")
    check(r == [False, False, False, False], "bozuk Sağlık ayarı atılır: " + str(r))
    r = run(pg, """const W = n => watchType({ name: n, kind: 'cardio' }), lib = Object.entries(EXERCISE_LIBRARY).find(([k]) => k.includes('Cardio'))[1].map(W);
      return [lib, ['Koşu Bandı', 'KÜREK', 'İp Atlama', 'Yürüyüş', 'Boks'].map(W), watchType({ name: 'Plank', kind: 'time' }), watchType({ name: 'Bench Press', kind: 'weight' }), F.plan.days[0].ex.map(x => x.tu || '')];""")
    check(r == [["walk", "stairs", "bike", "bike", "row", "elliptical", "rope", "run", "run", "walk", "bike", ""], ["run", "row", "rope", "walk", ""], "core", "", ["", "", "core", "run"]], "75 Apple Sağlık'taki antrenman türü doğru bulunur: " + str(r))
    yeni(); r = run(pg, "window.AYK_PF_FLAT = false; switchTab('progress'); openProfile(); pfOpen('data'); const g = () => ['pfHealth', 'pfWatchRow', 'pfWatchHealth', 'pfWatchNote', 'pfWatchPerm', 'pfHealthEnergy'].map(i => $(i).offsetParent ? 1 : 0).join(''), a = g(); $('setWatchHealth').click(); const b = [g(), state.watch.hw]; state.watch.perm = 0; state.watch.last = Date.now(); healthUI(); const c = [g(), $('pfWatchInfo').textContent, $('pfHHealth').textContent]; $('setWatchHealth').click(); const d = [g(), state.watch.hw, 'perm' in state.watch]; $('setWatchHealth').click(); const d2 = [g(), (await F.sync()).hp]; $('setWatchHealth').click(); watchOn = false; healthUI(); const e = g(); watchOn = true; closeProfile(); return [a, b, c, d, d2, e];")
    check(r == ["111000", ["111100", True], ["111110", "Saatte yüklü · son bilgi bugün 18:00", "Apple Watch ve Apple Sağlık"], ["111000", False, True], ["111110", 0], "000000"], "76 Profil'de saat satırları: anahtar, not, izin uyarısı; saat yoksa görünmez: " + str(r))
    yeni(); r = run(pg, "const L = window.__ln, T = async e => { await F.send(); await __bek(); return [timer.running, !!timer.watch, L.on === timer.endAt]; }, e = Date.now() + 90000, sid = 's77', day = 'd1'; F.done(sid, 0, 0, 1, { ends: e, vb: 1 }); const a = await T(); adjustTimer(15); await __bek(); const b = [timer.endAt - e, !!timer.watch, L.on === timer.endAt]; F.op('buzz', { sid, day, ends: timer.endAt }); const c = await T(); F.op('buzz', { sid, day, d: 0 }); const d = await T(); F.op('buzz', { sid, day, ends: timer.endAt }); F.op('leave', { sid, day }); const f = await T(); F.done(sid, 0, 0, 2, { ends: e + 5000, vb: 1 }); F.op('buzz', { sid, day, d: 0 }); const g = await T(); F.op('buzz', { sid, day, d: 0 }); F.done(sid, 0, 0, 3, { ends: e + 9000, vb: 1 }); return [a, b, c, d, f, g, await T()];")
    var, sus = [True, False, True], [True, True, False]
    check(r == [sus, [15000, False, True], sus, var, var, var, sus], "77 telefonda uzatılan, saatin haber veremediği veya bıraktığı dinlenmede telefonun bildirimi kurulur: " + str(r))
    yeni(); r = run(pg, "const o = []; for (const [yedek, asil] of [[true, false], [undefined, true]]) { watchSt(); if (yedek === undefined) delete state.watch.hw; else state.watch.hw = yedek; const y = JSON.stringify(state); state.watch.hw = asil; saveState(); const j = window.aykSnapJson, k = window.askConfirm; window.aykSnapJson = async () => y; window.askConfirm = async () => true; await aykSnapRestore('x'); window.aykSnapJson = j; window.askConfirm = k; const a = state.watch.hw; doUndo(); o.push([a === yedek, state.watch.hw === asil, (await F.sync()).hw === asil]); } return o;")
    check(r == [[True, True, True], [True, True, True]], "78 yedeğe dönüş geri alınınca Sağlık'a yazma ayarı asıl hâline döner: " + str(r))
    run(pg, "delete window.Capacitor.Plugins.LocalNotifications;")

    # 79 saat km ve eğimi bilmez: kardiyo telefon yanındayken, ertesi gün ve karttan kayda eklenince programdakiyle kaydolur
    KOSU = "Object.assign(state.workoutDays[0].exercises[3].sets[0], { km: 3, lvl: '6' }); await F.sync(); "
    GOR = "return [(state.exerciseHistory[exKey('Koşu Bandı')] || []).map(x => x.sets), state.workoutLogs.map(l => [l.cardioMin, l.cardioKm])];"
    bek = [[[{"min": 10, "km": 3, "lvl": "6"}]], [[10, 3]]]
    yeni(); a = run(pg, KOSU + "F.done('s79', 0, 3, 0); F.fin('s79', 0, [[3, 0]]); await F.send(); " + GOR)
    yeni(); run(pg, KOSU + "F.done('s79', 0, 3, 0); F.fin('s79', 0, [[3, 0]]);"); at("2026-03-10T09:00:00"); g = run(pg, "await F.send(); " + GOR)
    yeni(); k = run(pg, KOSU + "const f = F.f(0, 3, 0); F.done('s79', 0, 0, 1); F.fin('s79', 0, [[0, 1]]); await F.send(); const b = watchItem({ ...f, d: 1, at: Date.now() }); watchBoxLog(b, null, state.workoutLogs[0].id); " + GOR)
    check([a, g, k] == [bek] * 3, "79 kardiyonun mesafesi ve eğimi her yolda kayda girer: " + str([a, g, k]))
    # 80 çizim hatası: set yalnız bellekteyken saate "aldım" denmez
    yeni(); r = run(pg, """await saveSettled(); const asil = watchDraw; watchDraw = () => { throw new Error('deneme çizim hatası'); }; F.done('s80', 0, 0, 1); await F.send(); const a = F.left(); watchDraw = asil; await liveTake();
      const { raw } = partsToRaw(await idbGetAll('parts')); return [a, F.left(), raw.workoutDays[0].exercises[0].sets.map(s => s.done ? 1 : 0).join('')];""")
    check(r[1:] == [0, "0100"], "80 çizim hatasından sonra onaylanan set depoda da vardır: " + str(r))
    # 81 çok tekrar ve çok uzun ad: değer kırpılmaz, set yerini ve geçmişini bulur
    yeni(); r = run(pg, "const ad = 'Uzun hareket adı '.repeat(9).trim(), E = state.workoutDays[0].exercises[0]; E.name = ad; E.sets[1].reps = 600; E.sets[1].kg = 1200; await F.sync(); F.done('s81', 0, 0, 1); await F.send(); const a = [F.d()[0], F.box().length, E.sets[1].kg, E.sets[1].reps]; F.fin('s81', 0, [[0, 1]]); await F.send(); return [a, ad.length > 100, F.h(ad), Object.keys(state.exerciseHistory).length];")
    check(r == [["0100 00 0 0", 0, 1200, 600], True, ["1200x600"], 1], "81 600 tekrar 500'e inmez; 100 harften uzun adlı hareket kendi geçmişine yazılır: " + str(r))
    # 82 türü değiştirilen hareketin silinen seti geri gelmez
    yeni(); r = run(pg, "switchTab('gym'); F.done('s82', 0, 0, 1); await F.send(); await F.sync(); const it = { ...F.f(0, 0, 1), d: 1, at: Date.now() }; state.gymActive = true; renderAll(); openEditExercise(0); setExModalKind('time'); $('exTimeSetCount').value = '2'; saveExerciseModal(); F.op('finish', { sid: 's82', day: 'd1', dn: 'Üst Vücut A', list: [it] }); await F.send(); return [F.left(), F.h('Bench Press'), F.box(), F.wait()];")
    check(r == [0, [], [], []], "82 türü değiştirilen hareketin silinen seti saatten geri gelmez: " + str(r))
    # 83 özet açıkken saatten daha eski bir kayıt gelirse Paylaş yine bu antrenmanı açar
    yeni(); r = run(pg, "state.workoutLogs = [{ id: 'yeni', ts: Date.now(), dayName: 'Yeni', sets: 3 }]; const asil = shareData; let ad = ''; shareData = l => { ad = l.dayName; throw new Error('yeter'); }; const dene = async (...a) => { ad = ''; try { await openShareCard(...a); } catch (e) {} return ad; }; const a = await dene(0, 'yeni'); state.workoutLogs.unshift({ id: 'eski', ts: 1, dayName: 'Eski', sets: 1 }); const b = [await dene(0, 'yeni'), await dene(0, 'silinmis'), await dene(1)]; shareData = asil; return [a, b];")
    check(r == ["Yeni", ["Yeni", "", "Yeni"]], "83 paylaşım, sıra kaysa da aynı antrenmanı bulur: " + str(r))

    # 84 fabrika ayarları: saate boş plan gider (kimlik yeni, Sağlık onayı yok); kurulum bitince yeni program gider
    yeni(); r = run(pg, "state.watch && (state.watch.hw = true); const p0 = await F.sync(), sor = askConfirm; tohum = window.AYK_TEST_SEED, eski = state; askConfirm = async () => true; window.AYK_TEST_SEED = null; F.plan = null; await resetToDefaults(); askConfirm = sor; window.AYK_TEST_SEED = tohum; for (let i = 0; i < 60 && !F.plan; i++) await new Promise(r => setTimeout(r, 50)); renderAll(); await new Promise(r => setTimeout(r, 700)); const p = F.plan, son = state.settings.onboarded; state = eski; renderAll(); return [p0.days.length > 0, p && p.days, p && p.open, p && p.done, p && p.ep !== p0.ep, p && p.hw === undefined, son];")
    check(r == [True, [], None, [], True, True, False], "84 sıfırlayınca saatteki eski program boşalır: " + str(r))

    # 61 saatte gösterilecekler: geçen seferki, hedef, not, adım, kademeler, koç önerisi. Yalnız gerekenler gider.
    yeni(); r = run(pg, """const T = Date.now() - 4 * 864e5, E = state.workoutDays[0].exercises; state.exerciseHistory[exKey('Bench Press')] = [{ ts: T, logId: 'w1', kind: 'weight', name: 'Bench Press', warm: [{ kg: 40, reps: 10 }], sets: [{ kg: 77.5, reps: 12 }, { kg: 77.5, reps: 12 }, { kg: 77.5, reps: 12 }] }];
      state.exerciseHistory[exKey('Plank')] = [{ ts: T, logId: 'w1', kind: 'time', name: 'Plank', sets: [{ sec: 50 }] }]; state.exNotes = { [exKey('Bench Press')]: 'koltuk 4\\nikinci satır' };
      E[0].sets.forEach((s, i) => { if (i) s.kg = 77.5; }); E[1].levels = { mode: 'step', start: 2.5, step: 2.5, addon: 0 };
      const p = await F.sync(), [b, c, k, m] = p.days[0].ex, sq = p.days[1].ex[0], s = JSON.stringify(p);
      return [[b.nt, b.gl, b.st, b.sg, b.lv === undefined], b.sets.map(x => x.pv || ''), [c.lv.length, c.lv.includes(55), c.lv[0], c.st], [k.sets[0].pv, k.gl === undefined, k.st === undefined], [m.nt === undefined, sq.pv === undefined], ['weight\"', 'measure', 'waterLiters', 'calor'].filter(x => s.includes(x + ':'))];""")
    check(r[0] == ["koltuk 4", "8–12", 2.5, {"kg": 80, "reps": 8}, True] and r[1] == ["40 × 10", "77,5 × 12", "77,5 × 12", "77,5 × 12"] and r[2][1] and r[2][0] <= 40 and r[2][3] == 2.5 and r[3] == ["50 sn", True, True] and r[4] == [True, True] and r[5] == [], "61 plan: geçen seferki, hedef, not, adım, kademe ve öneri gider: " + str(r))
    r = run(pg, "const e = (await F.sync()).days[0].ex, E = state.workoutDays[0].exercises, ad = E[1].name; E[1].name = 'Pull Up'; E[1].equip = 'bodyweight'; const v = (await F.sync()).days[0].ex[1]; E[1].name = ad; delete E[1].equip; return [e[0].e1, e[0].bw === undefined, e[1].e1 === undefined, v.bw, e[2].e1 === undefined];")
    check(r == [108.5, True, True, 1, True], "saatin rekoru için geçmişteki en iyi, geçmişi olmayan harekette yok; vücut ağırlığı işareti gider: " + str(r))
    r = run(pg, "state.settings.units = 'imperial'; state.settings.lang = 'en'; const p = await F.sync(), b = p.days[0].ex[0], k = p.days[0].ex[2]; state.settings.units = 'metric'; state.settings.lang = 'tr'; return [b.st, b.sets[1].pv, b.sets[1].kg, k.sets[0].pv];")
    check(r == [5, "171 × 12", 77.5, "50 sec"], "lb ve İngilizcede metinler çevrilir, kayıt kg kalır: " + str(r))

    r = run(pg, """const ad = Object.values(EXERCISE_LIBRARY).flat(), T = Date.now() - 4 * 864e5; let n = 0; state.workoutDays = Array.from({ length: 7 }, (_, d) => ({ id: 'g' + d, name: 'Gün ' + d, exercises: Array.from({ length: 12 }, () => { const a = ad[n++ % ad.length]; state.exNotes[exKey(a)] = 'koltuk 4 tutuş dar '.repeat(4);
      state.exerciseHistory[exKey(a)] = [{ ts: T, logId: 'w1', kind: 'weight', name: a, sets: Array.from({ length: 5 }, () => ({ kg: 60, reps: 12 })) }]; return { name: a, kind: 'weight', equip: 'stack', levels: { mode: 'step', start: 2.5, step: 2.5, addon: 1.25 }, targetInfo: '5x 8–12', rest: 90, sets: Array.from({ length: 5 }, () => ({ kg: 70, reps: 8, target: '8–12', done: false })) }; }) }));
      state = normalizeState(state); const p = await F.sync(), boy = new TextEncoder().encode(JSON.stringify(p)).length, i = p.days.findIndex(d => d.id === p.next), b = p.days[i].ex[0], c = p.days[(i + 1) % 7].ex[0]; return [boy < 50000 || boy, p.days.every(d => d.ex.length === 12 && d.ex.every(x => x.sets.length === 5 && x.sets.every(s => s.s && s.kg === 70))), !!(b.lv && b.nt && b.sets[0].pv), !!(c.lv || c.nt || c.sets[0].pv), c.gl];""")
    check(r == [True, True, True, False, "8–12"], "çok büyük programda plan 50 KB altında kalır, bütün setler gider: " + str(r))

    # ---- v100: saatte esneme ----
    ESN = """state.today = logicalToday(); state.settings.mobSuggest = false; state.mobilityLog = {}; state.mobilityRoutineLog = {}; state.mobilityRoutine.routines = [{ id: 'mr_a', name: 'Rutinim', items: [{ id: 'i1', name: 'Couch Stretch', type: 'static', region: 'hip', sets: 2, mode: 'time', sec: 30, sides: 2, note: 'gizli not' },
      { id: 'i2', name: '90/90 Hip Switch', type: 'dynamic', region: 'hip', sets: 2, mode: 'reps', reps: 10, sides: 1 }] }, { id: 'mr_b', name: 'Boş rutin', items: [] }]; state = normalizeState(state); await F.sync();
      const mob = (id, o) => { const i = state.mobilityRoutine.routines[0].items.find(x => x.id === id); F.op('mob', { sid: 'e1', day: '', dn: 'Rutinim', st: Date.now() - 60000, s: id, x: 'mr_a', ex: i ? i.name : id, ...(o || {}) }); }, tik = () => state.mobilityRoutine.routines[0].items.map(i => i.done ? 1 : 0).join(''); """
    yeni(); r = run(pg, ESN + "const p = F.plan; return [p.mob, p.mh, JSON.stringify(p).includes('gizli not'), p.days.some(d => d.es)];")
    check(r == [[{"id": "mr_a", "ad": "Rutinim", "dk": 4, "hr": [{"i": "i1", "ex": "Couch Stretch", "sec": 30, "sets": 2, "sides": 2}, {"i": "i2", "ex": "90/90 Hip Switch", "reps": 10, "sets": 2, "sides": 1}]}], {"n": 0, "sr": 0, "bu": 0, "son": 1773090000000}, False, False], "100 rutin saate gider: boş rutin, not ve kapalı öneri gitmez: " + str(r))
    r = run(pg, ESN + "undoSnap = JSON.stringify(state); offerUndo('eski iş'); mob('i1'); await F.send(); const a = [tik(), F.left(), state.mobilityLog, undoSnap, state.workoutStartedAt, F.d()[0]]; await F.sync(); return [a, F.plan.mh.n, F.plan.mh.sr, F.plan.mh.bu];")
    check(r == [["10", 0, {}, None, 0, "0000 00 0 0"], 1, 1, 1], "101 biten hareket telefonda tiklenir; antrenman açılmaz, eski Geri al bunu silemez: " + str(r))
    r = run(pg, ESN + "mob('i1'); mob('i1'); mob('i2', { ex: 'Eski ad' }); mob('sg', { s: '', x: '', ex: 'Pigeon Pose' }); mob('sg', { s: '', x: '', ex: 'Pigeon Pose' }); await F.send(); return [tik(), F.left(), state.mobilityLog, state.mobilityRoutineLog];")
    check(r == ["10", 0, {"2026-03-09": ["Eski ad", "Pigeon Pose"]}, {"2026-03-09": ["mr_a"]}], "102 aynı hareket günde bir kez; adı değişen ve öneri hareketi günlüğe adıyla yazılır, başka hareket tiklenmez: " + str(r))
    # gece: saatte dün yapılan bugün gelir; telefon gece açık kalmış olabilir
    yeni("2026-03-09T23:50:00"); run(pg, ESN + "mob('i1');"); at("2026-03-10T00:20:00"); run(pg, "const i = state.mobilityRoutine.routines[0].items[1]; F.op('mob', { sid: 'e1', day: '', dn: 'Rutinim', st: Date.now(), s: 'i2', x: 'mr_a', ex: i.name });")
    r = run(pg, "await F.send(); return [state.today, state.mobilityRoutine.routines[0].items.map(i => i.done ? 1 : 0).join(''), state.mobilityLog, state.mobilityRoutineLog];")
    check(r == ["2026-03-10", "01", {"2026-03-09": ["Couch Stretch"]}, {"2026-03-09": ["mr_a"]}], "103 gece yarısından önce biten düne, sonra biten bugüne yazılır: " + str(r))
    yeni("2026-03-10T01:30:00"); r = run(pg, "state.settings.dayStartHour = 3; state.today = logicalToday(); " + ESN + "mob('i1'); await F.send(); const s = F.plan.mh.son; const x = [state.today, tik(), state.mobilityLog, s === new Date('2026-03-10T03:00:00').getTime()]; state.settings.dayStartHour = 0; state.today = logicalToday(); return x;")
    check(r == ["2026-03-09", "10", {}, True], "104 gün geçişi saati 03 iken 01.30 önceki gündür: " + str(r))
    yeni(); r = run(pg, ESN + "F.op('mob', { sid: 'e1' }); F.op('mob', { sid: 'e1', ex: { a: 1 }, s: 5, x: [] }); F.op('mob', { sid: 'e1', ex: '<img src=x>', at: 'x' }); mob('i2'); await F.send(); return [F.left(), tik(), state.mobilityLog];")
    check(r == [0, "01", {}], "105 bozuk esneme isteği kuyruğu kilitlemez, hiçbir şey yazmaz: " + str(r))
    # öneri: her gün kendi kaslarına göre; sıfırlayınca esneme de boşalır
    yeni(); r = run(pg, ESN + "state.settings.mobSuggest = true; const p = await F.sync(), q = await F.sync(), [a, b] = p.days; return [p.mob.length, a.es.og, a.es.id, a.es.hr.length > 2 && a.es.hr.length <= 6, a.es.hr.every(h => h.ex && h.i === '' && (h.sec > 0) !== (h.reps > 0) && h.sets > 0 && [1, 2].includes(h.sides)), JSON.stringify(a.es) !== JSON.stringify(b.es), JSON.stringify({ ...p, at: 0 }) === JSON.stringify({ ...q, at: 0 }), a.es.dk > 0];")
    check(r == [1, 1, "", True, True, True, True, True], "106 her günün esnemesi kendi kaslarına göre; plan durduk yerde değişmez: " + str(r))
    r = run(pg, "const T = Date.now() - 36e5; state.exerciseHistory[exKey('Squat')] = [{ ts: T, logId: 'w1', kind: 'weight', name: 'Squat', sets: [{ kg: 100, reps: 5 }] }]; state.settings.lang = 'en'; const p = await F.sync(); state.settings.lang = 'tr'; return [p.mob[0].og, p.mob[0].ad, p.mob.length, JSON.stringify(p.mob[0].hr) === JSON.stringify(p.days[1].es.hr)];")
    check(r == [1, "Stretch suggestion", 2, True], "107 son çalışan kasların önerisi ilk satırda, telefonun dilinde: " + str(r))
    yeni(); run(pg, ESN)

    yeni(); r = run(pg, ESN + "mob('i1'); mob('sg', { s: '', x: '', ex: 'Pigeon Pose' }); watchSt().rst = Date.now(); await F.send(); return [tik(), F.left(), state.mobilityLog, normWatch(state.watch).rst === state.watch.rst && state.watch.rst > 0];")
    check(r[1] == 0 and r[2] == {} and r[3] is True and '1' not in r[0], "108 fabrika ayarından önce yapılmış esneme yeni kayda yazılmaz: " + str(r))
    yeni(); r = run(pg, ESN + "const it = state.mobilityRoutine.routines[0].items[0]; state.mobilityRoutine.routines = Array.from({ length: 20 }, (_, i) => ({ id: 'mr' + i, name: 'Rutin ' + i, items: Array.from({ length: 60 }, (_, j) => ({ ...it, id: 'x' + i + '_' + j })) })); const p = await F.sync(); return [JSON.stringify(p.mob).length <= 24000, p.mob.length > 0, p.mob[0].id];")
    check(r == [True, True, "mr0"], "109 çok fazla rutinde plan sınırda kalır, ilk rutinler gider: " + str(r))
    # yeniden açılış: kart ve kimlikler durur
    yeni(); run(pg, "F.op('set', { sid: 'sC', ...F.f(0, 0, 1), s: 'olmayan', d: 1 }); await F.send(); await F.sync(); window.__ids = JSON.stringify(state.workoutDays); sessionStorage.setItem('ids', window.__ids);")
    pg.reload(); boot(); ilk = run(pg, "return [F.box(), JSON.stringify(state.workoutDays) === sessionStorage.getItem('ids')];")
    check(ilk == [["Bench Press 80x8"], True], "uygulama kapanıp açılınca kart ve kimlikler durur: " + str(ilk))

    # 59 telefon yeniden başlatıldı, kilidi hiç açılmadan saat uygulamayı arka planda açtı: hiçbir depo okunamıyor. Boş kayıt hiçbir yere yazılmaz,
    # setler onaylanmaz; uygulama ekrana gelince asıl kayıt yeniden yüklenir.
    c.add_init_script("""if (location.search.includes('kilit') && !window.name) { window.__kilit = true; const o = IDBFactory.prototype.open, g = Storage.prototype.getItem, s = Storage.prototype.setItem;
      IDBFactory.prototype.open = function (...a) { if (window.__kilit) throw new Error('kilitli'); return o.apply(this, a); }; Storage.prototype.getItem = function (k) { return window.__kilit ? null : g.call(this, k); }; Storage.prototype.setItem = function (...a) { if (window.__kilit) throw new Error('kilitli'); return s.apply(this, a); }; }""")
    yeni(); run(pg, "F.done('s59', 0, 0, 1); F.put(); state.waterLiters = 1.5; saveState(); await saveSettled(); writeMirror(true);")
    pg.goto(f"http://localhost:{PORT}/index.html?kilit=1"); pg.wait_for_function("window.aykBooted === true")
    r = run(pg, "const a = [storeReadOnly, state.waterLiters === 1.5]; window.__kilit = false; const once = localStorage.getItem(STORAGE_KEY); await liveTake(); state.waterLiters = 9; renderAll(); writeMirror(true); await saveSettled(); return [a, localStorage.getItem(STORAGE_KEY) === once, once.length > 100, F.acks.length, F.load().in.length, await icloudSync(true)];")
    check(r == [[True, False], True, True, 0, 1, "skip"], "59 kilitliyken açılan boş oturum hiçbir şeyin üstüne yazmaz, setler kutuda kalır: " + str(r))
    r = run(pg, "const a = storageReadOnlyAct().label; sessionStorage.setItem('ayk_blind', '1'); const b = storageReadOnlyAct().label; sessionStorage.removeItem('ayk_blind'); return [a, b];")
    check(r == ["Yeniden dene", "Bu verilerle devam"], "59 kilitliyken önce yeniden denenir, boş kayıtla devam ilk seçenek değildir: " + str(r))
    with pg.expect_navigation(): pg.evaluate("window.name = 'acik'; document.dispatchEvent(new Event('visibilitychange'))")
    boot(); pg.wait_for_function("window.__w.left() === 0"); r = run(pg, "return [storeReadOnly, state.waterLiters, F.d()[0], F.left()];"); check(r == [False, 1.5, "0100 00 0 0", 0], "ekrana gelince asıl kayıt döner, bekleyen set işlenir: " + str(r))
    b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(len(fails)) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
