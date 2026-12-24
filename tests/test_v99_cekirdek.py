# v99: antrenman çekirdeği (61-antrenman-cekirdek.js). Kurallar açık olmayan bir günde de ekrana dokunmadan çalışır (kilit ekranı, saat).
import os, sys, subprocess, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8903
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
eng = "webkit" if "--webkit" in sys.argv else "chromium"
T = datetime.datetime.fromisoformat
DAYS = """() => { const w = (kg, reps, tp) => ({ kg, reps, done: false, ...(tp ? { tp } : {}) }), E = (name, sets) => ({ name, kind: 'weight', targetInfo: '3x 8', rest: 120, sets });
  state.workoutDays = [{ id: 'd1', name: '1. GÜN: Üst', exercises: [E('Bench Press', [w(40, 5, 'w'), w(50, 8), w(50, 8), w(50, 8), w(35, 8, 'd'), w(0, 6, 'f')])] },
    { id: 'd2', name: '2. GÜN: Alt', exercises: [E('Squat', [w(80, 5), w(80, 5)]), { name: 'Koşu Bandı', kind: 'cardio', targetInfo: '', sets: [{ min: 20, km: 3, lvl: '', done: false }] }] }];
  state.exerciseHistory = {}; state.exerciseHistory[exKey('Squat')] = [{ ts: Date.now() - 3 * 864e5, logId: 'w1', kind: 'weight', name: 'Squat', sets: [{ kg: 60, reps: 5 }] }];
  state.activeWorkoutDayIdx = 0; state.workoutLogs = []; state.workoutStartedAt = 0; state.gymActive = false; stopTimer(); state = normalizeState(state); switchTab('gym'); renderAll(); }"""
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch(); c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.clock.install(time=T("2026-03-09T18:00:00"))
    pg.goto(f"http://localhost:{PORT}/index.html"); pg.wait_for_function("window.aykBooted === true"); pg.evaluate(DAYS)
    html = pg.inner_html("#gymRoot")
    r = pg.evaluate("""() => { const d = state.workoutDays[1], ex = d.exercises[0], at = Date.now() - 60000; woSetDone(d, ex, 0, true, at); const ch = woPr(ex); return [ex.sets[0].done, ch, ex.sets[0].pr, d.lastAt === at, state.activeWorkoutDayIdx, state.workoutStartedAt, timer.running]; }""")
    check(r == [True, [0], True, True, 0, 0, False], "açık olmayan günün seti tamamlanır, rekoru hesaplanır; açık gün, başlangıç ve sayaç değişmez: " + str(r))
    check(pg.inner_html("#gymRoot") == html and pg.locator("#toastWrap > *").count() == 0, "ekran çizilmez, bildirim çıkmaz")
    r = pg.evaluate("""() => { const d = state.workoutDays[1], ex = d.exercises[0], a = d.lastAt; woSetDone(d, ex, 1, true, a - 600000); const same = d.lastAt === a; woSetDone(d, ex, 1, true, Date.now() + 9e8); const now = d.lastAt <= Date.now(); woSetDone(d, ex, 1, false); return [same, now, ex.sets[1].done, 'e' in ex.sets[1]]; }""")
    check(r == [True, True, False, False], "geç gelen istek son setin saatini geriye, bozuk saat ileriye almaz: " + str(r))
    r = pg.evaluate("""() => { const ex = state.workoutDays[0].exercises[0], s = ex.sets; s[1].kg = 60; const a = woCarry(ex, 1, 50, [s[3]]); return [a, s.map(x => x.kg), woCarry(ex, 1, 60, [])]; }""")
    check(r == [[2], [40, 60, 60, 50, 35, 0], []], "yeni kilo yalnız aynı eski kilodaki, aynı tür, atlanmamış setlere geçer: " + str(r))
    r = pg.evaluate("""() => { const d = state.workoutDays[0], ex = d.exercises[0]; [0, 1, 2, 5].forEach(i => woSetDone(d, ex, i, true)); return [woTotals(d), ex.sets[5].e]; }""")
    check(r == [{"sets": 3, "vol": 960, "cMin": 0, "cKm": 0, "prs": 0}, 4], "toplamda ısınma sayılmaz, tükeniş setinin zorluğu yazılır: " + str(r))
    r = pg.evaluate("""() => { const d = state.workoutDays[1]; woSetDone(d, d.exercises[1], 0, true); const ts = Date.now() - 120000, o = woFinish(d, { ts, startedAt: ts - 45 * 60000, keep: [] }), l = state.workoutLogs[o.li];
      return { o, l: [l.dayId, l.sets, l.durationMin, l.volume, l.cardioMin, l.cardioKm, l.prs, l.ts === ts], h: state.exerciseHistory[exKey('Squat')].map(x => [x.sets.length, x.logId === l.id]), left: d.exercises.flatMap(e => e.sets).some(s => s.done || s.pr), lastAt: 'lastAt' in d, open: state.workoutDays[0].exercises[0].sets.filter(s => s.done).length }; }""")
    check(r["l"] == ["d2", 2, 45, 400, 20, 3, 1, True] and r["o"] == {"li": 0, "prList": [{"name": "Squat", "kg": 80, "reps": 5}]}, "açık olmayan gün kaydedilir: " + str(r["l"]) + str(r["o"]))
    check(r["h"] == [[1, False], [1, True]] and not r["left"] and not r["lastAt"] and r["open"] == 4, "geçmişe eklenir, o günün işaretleri silinir, süren günün 4 işareti durur: " + str(r["h"]))
    r = pg.evaluate("""() => { const s = JSON.stringify(state); state = normalizeState(JSON.parse(s)); return [state.workoutLogs.length, state.exerciseHistory[exKey('Koşu Bandı')][0].sets[0]]; }""")
    check(r == [1, {"min": 20, "km": 3, "lvl": ""}], "kayıt normal açılır: " + str(r))
    b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
