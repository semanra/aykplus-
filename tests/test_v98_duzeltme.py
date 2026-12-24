# v98 düzeltmeleri: unutulup ertesi gün kaydedilen antrenmanın tarihi, bitince sıradaki güne geçiş, widget'ta "kaldı",
# en küçük ekranda en büyük yazıyla kilo kutusu, tekrarlanan başlık kimliği
import os, sys, subprocess, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8875
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
eng = "webkit" if "--webkit" in sys.argv else "chromium"
T = datetime.datetime.fromisoformat
DAYS = """() => { const w = (kg, reps) => ({ kg, reps, done: false }), D = (id, name, ex) => ({ id, name, exercises: [{ name: ex, kind: 'weight', targetInfo: '3x 8', rest: 60, sets: [w(50, 8), w(50, 8), w(50, 8)] }] });
  state.workoutDays = [D('d1', '1. GÜN: Üst', 'Bench Press'), D('d2', '2. GÜN: Alt', 'Squat'), D('d3', '3. GÜN: Sırt', 'Lat Pulldown')];
  state.activeWorkoutDayIdx = 0; state.workoutLogs = []; state.exerciseHistory = {}; state.workoutStartedAt = 0; state.gymActive = false; state = normalizeState(state); switchTab('gym'); renderAll(); }"""
LOGS = "() => state.workoutLogs.map(l => [l.dayId, todayStr(new Date(l.ts)), new Date(l.ts).getHours(), l.durationMin, l.date])"
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch()
    def page(at, lang="tr-TR", w=390, h=844, extra=None):
        c = b.new_context(color_scheme="dark", viewport={"width": w, "height": h}, locale=lang); c.add_init_script(TEST_INIT)
        if extra: c.add_init_script(extra)
        g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e)))
        if at: g.clock.install(time=T(at))
        g.goto(URL); g.wait_for_function("window.aykBooted === true"); g.evaluate(DAYS); return c, g
    def ask(g):   # kaydetme sorusunun metni; sonra Kaydet
        g.evaluate("void finishAndLogWorkout()"); g.wait_for_selector("#uiDlgOk", state="visible")
        m = g.evaluate("uiDlg ? document.querySelector('#uiDialog').textContent : ''"); g.click("#uiDlgOk"); g.wait_for_selector("#finishModal.flex"); g.evaluate("closeModal('finishModal')"); return m
    # ===== 1) Unutulup ertesi gün kaydedilen antrenman son setin gününe yazılır =====
    c, pg = page("2026-03-09T18:00:00")
    pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); pg.clock.set_system_time(T("2026-03-09T18:40:00")); pg.evaluate("toggleSetDone(0, 1)")
    pg.clock.set_system_time(T("2026-03-10T09:00:00")); pg.reload(); pg.wait_for_function("window.aykBooted === true")
    check(pg.evaluate("workoutInProgress() && activeDay().id") == "d1", "ertesi sabah antrenman hâlâ açık (uygulama kapanıp açıldı)")
    m = ask(pg); l = pg.evaluate(LOGS)
    check(l == [["d1", "2026-03-09", 18, 40, l[0][4]]] and l[0][4].startswith("09"), "dünün antrenmanı düne, 40 dk olarak yazıldı: " + str(l))
    check("9 Mart Pazartesi" in m and "o güne yazılır" in m, "kaydetmeden önce hangi güne yazılacağı söylenir")
    check(pg.evaluate("todayStr(new Date(historyFor('Bench Press')[0].ts))") == "2026-03-09", "hareket geçmişi de dünde")
    check(pg.evaluate("state.workoutDays.every(d => d.lastAt == null)"), "bitince saat bilgisi temizlenir")
    # dünkü antrenmana bugün devam edilirse bugüne yazılır
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-10T20:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); pg.clock.set_system_time(T("2026-03-11T10:00:00")); pg.evaluate("toggleSetDone(0, 1)"); m = ask(pg); l = pg.evaluate(LOGS)
    check(l[0][1] == "2026-03-11" and l[0][3] == 0 and "yazılır" not in m, "bugün devam edilen antrenman bugüne yazılır, süre uydurulmaz")
    # gece yarısını geçen sıradan antrenman değişmez
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-11T23:20:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); pg.clock.set_system_time(T("2026-03-12T00:10:00")); pg.evaluate("toggleSetDone(0, 1)"); pg.clock.set_system_time(T("2026-03-12T00:15:00")); ask(pg); l = pg.evaluate(LOGS)
    check(l[0][1] == "2026-03-12" and l[0][3] == 55, "gece yarısını geçen antrenman eskisi gibi: " + str(l))
    # aynı gün geç kaydetme: v99'dan beri son setin saati (eskiden kayıt anıydı, süre şişiyordu)
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-12T10:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); pg.clock.set_system_time(T("2026-03-12T21:00:00")); ask(pg); l = pg.evaluate(LOGS)
    check(l[0][1:4] == ["2026-03-12", 10, 0], "aynı gün geç kaydedilen antrenman son setin saatine yazılır: " + str(l))
    # dün hiç işaretlenememiş (telefonun şarjı bitmiş), sabah hepsi giriliyor: gün sorulmaz, engel yok; o gün sıradaki antrenman da ayrıca yapılır
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-13T08:00:00")); pg.evaluate("startWorkout(); [0, 1, 2].forEach(i => toggleSetDone(0, i))"); m = ask(pg)
    pg.clock.set_system_time(T("2026-03-13T12:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); ask(pg); l = pg.evaluate(LOGS)
    check([x[:2] for x in l] == [["d1", "2026-03-13"], ["d2", "2026-03-13"]] and "yazılır" not in m and pg.evaluate("activeDay().id") == "d3" and pg.evaluate("historyFor('Bench Press').at(-1).sets.length") == 3, "sabah sonradan girilen antrenman ve aynı günün antrenmanı ayrı ayrı kaydedilir: " + str(l))
    # araya başka antrenman girdiyse sıra tarihe göre kalır
    pg.evaluate(DAYS); pg.evaluate("state.workoutDays[1].exercises[0].name = 'Bench Press'")
    pg.clock.set_system_time(T("2026-03-13T18:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)")
    pg.clock.set_system_time(T("2026-03-14T18:00:00")); pg.evaluate("state.activeWorkoutDayIdx = 1; renderAll(); toggleSetDone(0, 0)"); ask(pg)
    pg.evaluate("state.activeWorkoutDayIdx = 0; renderAll()"); pg.clock.set_system_time(T("2026-03-14T19:00:00")); ask(pg); l = pg.evaluate(LOGS)
    check([x[:2] for x in l] == [["d1", "2026-03-13"], ["d2", "2026-03-14"]], "eski antrenman yenisinin önüne girer: " + str(l))
    check(pg.evaluate("historyFor('Bench Press').map(s => todayStr(new Date(s.ts)))") == ["2026-03-13", "2026-03-14"] and pg.evaluate("state.workoutDays[nextDayIdx()].id") == "d3", "hareket geçmişi sıralı, sıradaki gün son antrenmana göre")
    pg.wait_for_timeout(50); pg.evaluate("flushSave && flushSave()"); pg.clock.run_for(3000); pg.reload(); pg.wait_for_function("window.aykBooted === true")
    check([x[:2] for x in pg.evaluate(LOGS)] == [["d1", "2026-03-13"], ["d2", "2026-03-14"]], "yeniden açılınca da öyle (araya giren kayıt diske yazıldı)")
    # güncellemeden önce başlamış antrenman (lastAt yok) ve bozuk değer
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-15T18:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0); delete activeDay().lastAt"); pg.clock.set_system_time(T("2026-03-16T09:00:00")); ask(pg)
    check(pg.evaluate(LOGS)[0][1] == "2026-03-15", "eski sürümde başlayıp unutulan antrenman başladığı güne yazılır")
    check(pg.evaluate("""() => ['x', -5, 5, {}, null, Infinity].map(v => { const s = clone(state); s.workoutDays[0].lastAt = v; return normalizeState(s).workoutDays[0].lastAt === undefined; }).every(Boolean)"""), "bozuk saat atılır")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); activeDay().lastAt = Date.now() + 9 * 864e5"); ask(pg)
    check(pg.evaluate(LOGS)[0][1] == "2026-03-16", "gelecekteki saat kullanılmaz")
    check("lastAt" not in pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); const x = JSON.stringify(progPack(state.workoutDays)); uncheckAllSets(); return x; }"), "arkadaşa giden program dosyasında saat yok")
    # ileri tarihli kayıt (telefonun saati bir ara ileriymiş) "sıradaki gün"ü ve "geçen sefer"i kilitlemez
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-17T18:00:00"))
    pg.evaluate("() => { const ts = Date.now() + 300 * 864e5; state.workoutLogs = [{ id: 'wx', ts, date: '', dayId: 'd1', dayName: 'x', sets: 1, volume: 0 }]; state.exerciseHistory[exKey('Bench Press')] = [{ ts, logId: 'wx', kind: 'weight', name: 'Bench Press', sets: [{ kg: 20, reps: 5 }] }]; }")
    seq = []
    for i in range(3):
        pg.evaluate("autoSelectNextDay(); startWorkout(); toggleSetDone(0, 0)"); ask(pg); seq.append(pg.evaluate("activeDay().id")); pg.clock.run_for(3600000)
    check(seq == ["d3", "d1", "d2"] and pg.evaluate("historyFor('Bench Press').at(-1).sets[0].kg") == 50, "ileri tarihli kayıt sırayı ve geçen seferi kilitlemez: " + str(seq))
    # dünkü antrenmanda bugün yanlışlıkla konup kaldırılan ✓ kaydı bugüne çekmez; geciken kilit ekranı isteği düne çekmez
    pg.evaluate(DAYS); pg.clock.set_system_time(T("2026-03-18T18:00:00")); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); pg.clock.set_system_time(T("2026-03-19T09:00:00")); pg.evaluate("toggleSetDone(0, 1); toggleSetDone(0, 1)"); ask(pg)
    check(pg.evaluate(LOGS)[0][1] == "2026-03-18", "yanlış dokunuş geri alınınca kayıt dünde kalır")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); toggleSetDone(0, 0)"); check(pg.evaluate("activeDay().lastAt") is None, "tek ✓ kaldırılınca saat de silinir")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); markSetDone(0, 1, true, Date.now() - 864e5)"); ask(pg)
    check(pg.evaluate(LOGS)[0][1] == "2026-03-19", "geciken kilit ekranı isteği kaydı düne çekmez")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); delete activeDay().lastAt; state.workoutStartedAt = 5"); ask(pg)
    check(pg.evaluate(LOGS)[0][1] == "2026-03-19", "bozuk başlangıç saati 1970'e yazdırmaz")
    # açık kalan pencere bitince sıradaki günün hareketini değiştirmez
    for w, ac in (("exerciseModal", "openEditExercise(0)"), ("exSheet", "openExSheet(0)")):
        pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); " + ac); ask(pg)
        check(pg.evaluate("w => !document.getElementById(w).classList.contains('flex')", w) and pg.evaluate("activeDay().id") == "d2", "bitirirken açık pencere kapanır: " + w)
    # ===== 2) Bitince sıradaki gün seçilir (kısayol / Siri / düğme aynı günü yeniden açmaz) =====
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0)"); ask(pg)
    check(pg.evaluate("activeDay().id") == "d2" and "sıradaki antrenman" in pg.inner_text("#gymRoot").replace("İ", "i").replace("I", "ı").lower(), "bitince ekranda sıradaki gün")
    pg.evaluate("checkNewDay()"); pg.evaluate("quickRun('workout')"); check(pg.evaluate("state.gymActive && activeDay().id") == "d2" and pg.evaluate("widgetData().today.gym.name") == "ALT", "Antrenmanı başlat sıradaki günü açar, widget aynı günü gösterir")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); state.activeWorkoutDayIdx = 2; toggleSetDone(0, 0)"); ask(pg)
    check(pg.evaluate("workoutInProgress() && activeDay().id") == "d3", "başka günde yarım antrenman varken gün kendiliğinden değişmez")
    # ===== 3) Widget: protein "kaldı" =====
    r = pg.evaluate("""() => { const tg = getTargets(); return [widgetFood(0, tg.proTarget - 84, tg), widgetFood(0, tg.proTarget + 6, tg)].map(f => [f.pro, f.proDone]); }""")
    check(r[0] == ["84 g kaldı", False] and r[1][0].endswith(" g") and r[1][1], "kalan protein: " + str(r))
    c.close()
    c, pg = page(None, "en-US"); r = pg.evaluate("() => { state.settings.lang = 'en'; const tg = getTargets(); return widgetFood(0, tg.proTarget - 84, tg).pro; }")
    check(r == "84 g left", "İngilizce: " + r); c.close()
    # ===== 4) 320 px + en büyük yazı: "102,5" kırpılmaz =====
    for w in (320, 360, 390):
        c, pg = page(None, w=w, h=640); pg.evaluate("() => { setTextSize('xlarge'); const s = activeDay().exercises[0].sets; s[0].kg = 102.5; s[0].reps = 12; s[1].kg = 1002.5; startWorkout(); }"); pg.wait_for_timeout(150)
        r = pg.evaluate("""() => ['w-0-0-kg', 'w-0-0-reps'].map(k => { const e = document.querySelector(`#gymRoot [data-fk="${k}"]`), cs = getComputedStyle(e), x = document.createElement('canvas').getContext('2d'); x.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
          return [e.value, Math.round(x.measureText(e.value).width * 10) / 10, Math.round((e.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)) * 10) / 10]; })""")
        check(all(tw <= bw for _, tw, bw in r) and r[0][0] == "102,5", f"{w} px, en büyük yazı: kutuya sığıyor {r}")
        check(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{w} px: yatay taşma yok")
        os.makedirs(os.path.join(REPO, "tests", "shots"), exist_ok=True); pg.screenshot(path=os.path.join(REPO, "tests", "shots", f"v98_kilo_{w}.png")); c.close()
    # ===== 5) Başlık kimlikleri tek =====
    c, pg = page(None); r = pg.evaluate("() => { const n = {}; document.querySelectorAll('[id]').forEach(e => { n[e.id] = (n[e.id] || 0) + 1; }); return Object.keys(n).filter(k => n[k] > 1); }")
    check(r == [], "aynı kimlik iki yerde kullanılmıyor " + str(r))
    check(pg.evaluate("[...document.querySelectorAll('#profilePage [aria-labelledby]')].every(e => document.getElementById(e.getAttribute('aria-labelledby')))"), "Profil bölümlerinin adı bağlı"); c.close(); b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
