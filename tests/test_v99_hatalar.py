# v99: saat uygulamasından önce düzeltilen dört eski hata: düzeltilen sette kalan rekor, geç kaydedilince şişen süre,
# süperset arasına giren dinlenme, kilit ekranından set gelince açık kalan başka günün menüsü
import os, sys, subprocess, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8902
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
eng = "webkit" if "--webkit" in sys.argv else "chromium"
T = datetime.datetime.fromisoformat
# d1: Bench (geçmişi var) + süperset Row / Curl; d2: Squat
DAYS = """() => { const w = (kg, reps, tp) => ({ kg, reps, done: false, ...(tp ? { tp } : {}) }), E = (name, sets, ss) => ({ name, kind: 'weight', targetInfo: '3x 8', rest: 120, sets, ...(ss ? { ss } : {}) });
  state.workoutDays = [{ id: 'd1', name: '1. GÜN: Üst', exercises: [E('Bench Press', [w(50, 8), w(50, 8), w(50, 8)]), E('Barbell Row', [w(40, 8), w(40, 8)], 'g1'), E('Barbell Curl', [w(20, 8), w(20, 8)], 'g1')] },
    { id: 'd2', name: '2. GÜN: Alt', exercises: [E('Squat', [w(80, 5), w(80, 5)])] }];
  state.exerciseHistory = {}; state.exerciseHistory[exKey('Bench Press')] = [{ ts: Date.now() - 3 * 864e5, logId: 'w1', kind: 'weight', name: 'Bench Press', sets: [{ kg: 60, reps: 8 }] }];
  state.activeWorkoutDayIdx = 0; state.workoutLogs = []; state.workoutStartedAt = 0; state.gymActive = false; stopTimer(); state = normalizeState(state); switchTab('gym'); renderAll(); }"""
PRS = "() => activeDay().exercises[0].sets.map(s => !!s.pr)"
STARS = "() => [0, 1, 2].map(i => !!document.querySelector(`#gymRoot [data-set-no=\"0-${i}\"] .set-star`))"
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch(); c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.clock.install(time=T("2026-03-09T18:00:00"))
    pg.goto(f"http://localhost:{PORT}/index.html"); pg.wait_for_function("window.aykBooted === true")
    # ===== 1) Rekor işareti düzeltilen değere uyar =====
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); activeDay().exercises[0].sets[0].kg = 100; toggleSetDone(0, 0); }")
    check(pg.evaluate(PRS) == [True, False, False] and pg.evaluate(STARS)[0], "100 kg rekor sayılır")
    box = '#gymRoot [data-fk="w-0-0-kg"]'; pg.fill(box, "50"); pg.dispatch_event(box, "change"); pg.evaluate("document.activeElement.blur()")
    check(pg.evaluate("activeDay().exercises[0].sets[0].kg") == 50 and pg.evaluate(PRS) == [False] * 3 and pg.evaluate(STARS) == [False] * 3, "50 kg'a düzeltilince rekor işareti ve yıldız kalkar")
    pg.evaluate("() => { updateSetData(0, 0, 'kg', '100'); updateSetData(0, 1, 'kg', '90'); toggleSetDone(0, 1); }"); check(pg.evaluate(PRS) == [True, False, False], "ikinci set ilkinin gerisinde: tek rekor")
    pg.evaluate("updateSetData(0, 0, 'reps', '1')"); r = pg.evaluate(PRS); check(r == [True, True, False] and pg.evaluate(STARS) == r, "ilki düşünce ikinci set de rekor olur (103,3 < 114): " + str(r))
    pg.evaluate("updateSetData(0, 0, 'kg', '50')"); check(pg.evaluate(PRS) == [False, True, False], "yalnız gerçekten rekor olan kalır")
    pg.evaluate("updateSetData(0, 2, 'kg', '200')"); check(pg.evaluate(PRS) == [False, True, False], "✓ konmamış set rekor sayılmaz")
    pg.evaluate("void finishAndLogWorkout()"); pg.click("#uiDlgOk"); pg.wait_for_selector("#finishModal.flex"); check(pg.evaluate("state.workoutLogs[0].prs") == 1 and "50" not in pg.inner_text("#finishModal").split("rekor")[-1][:40], "kayıtta tek rekor"); pg.evaluate("closeModal('finishModal')")
    pg.evaluate(DAYS); pg.evaluate("() => { state.exerciseHistory = {}; startWorkout(); toggleSetDone(0, 0); updateSetData(0, 0, 'kg', '120'); }"); check(pg.evaluate(PRS) == [False] * 3, "geçmişi olmayan harekette düzeltmek rekor üretmez")
    pg.evaluate(DAYS); pg.evaluate("() => { const e = activeDay().exercises[0]; e.sets[0].tp = 'w'; startWorkout(); toggleSetDone(0, 0); updateSetData(0, 0, 'kg', '150'); }"); check(pg.evaluate(PRS) == [False] * 3, "ısınma seti düzeltilince rekor olmaz")
    # tek kural: sonuç dokunma sırasına bağlı değil; ✓ kaldırma, silme, geri al, tür ve "Hareketi düzenle" de yeniden hesaplar
    P3 = "() => { startWorkout(); const e = activeDay().exercises[0].sets; e[0].kg = 100; e[1].kg = 90; e[2].kg = 80; toggleSetDone(0, 0); toggleSetDone(0, 1); }"
    pg.evaluate(DAYS); pg.evaluate(P3); check(pg.evaluate(PRS) == [True, False, False], "100 rekor, 90 değil")
    pg.evaluate("toggleSetDone(0, 0)"); check(pg.evaluate(PRS) == [False, True, False] and pg.evaluate(STARS) == [False, True, False], "100'ün ✓'si kalkınca 90 rekor olur")
    pg.evaluate("toggleSetDone(0, 0)"); check(pg.evaluate(PRS) == [True, False, False], "✓ geri konunca yine tek rekor")
    pg.evaluate("deleteSet(0, 0)"); check(pg.evaluate(PRS) == [True, False], "100 silinince 90 rekor olur")
    pg.evaluate("updateSetData(0, 0, 'reps', '9')"); pg.click("#toastWrap [data-undo] button"); check(pg.evaluate(PRS) == [True, False, False], "geri alınınca yine tek rekor: " + str(pg.evaluate(PRS)))
    pg.evaluate("setSetType(0, 0, 'w')"); check(pg.evaluate(PRS) == [False, True, False], "100 ısınmaya çevrilince 90 rekor olur")
    pg.evaluate("setSetType(0, 0, '')"); check(pg.evaluate(PRS) == [True, False, False], "çalışma setine dönünce 100 rekor olur")
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); const e = activeDay().exercises[0].sets; e[0].kg = 90; e[1].kg = 100; toggleSetDone(0, 1); toggleSetDone(0, 0); }"); a = pg.evaluate(PRS); check(pg.locator("#toastWrap").inner_text().count("REKOR") <= 1 and "90 kg" not in pg.inner_text("#toastWrap"), "önce 100, sonra 90: hafif set için rekor bildirimi yok"); pg.evaluate("toggleSetDone(0, 2); updateSetData(0, 2, 'reps', '7')"); check(a == pg.evaluate(PRS) == [True, True, False], "ters sırayla ✓: ilgisiz set düzeltilince sonuç değişmez: " + str(a))
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); activeDay().exercises[0].sets[0].kg = 100; toggleSetDone(0, 0); openEditExercise(0); }"); pg.fill("#exStartKg", "50"); pg.evaluate("saveExerciseModal()"); check(pg.evaluate("activeDay().exercises[0].sets[0].kg") == 50 and pg.evaluate(PRS) == [False] * 3, "Hareketi düzenle'den 50'ye çekilince rekor kalkar")
    # ===== 2) Aynı gün geç kaydedilen antrenmanın süresi =====
    def run(finish):   # 18:00 başla, 18:52 son set, finish'te kaydet
        pg.clock.set_system_time(T("2026-03-09T18:00:00")); pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0)")
        pg.clock.set_system_time(T("2026-03-09T18:52:00")); pg.evaluate("toggleSetDone(0, 1)"); pg.clock.set_system_time(T(finish))
        pg.evaluate("void finishAndLogWorkout()"); pg.wait_for_selector("#uiDlgOk", state="visible"); m = pg.inner_text("#uiDialog"); pg.click("#uiDlgOk"); pg.wait_for_selector("#finishModal.flex"); pg.evaluate("closeModal('finishModal')")
        return pg.evaluate("() => { const l = state.workoutLogs[0], d = new Date(l.ts), h = state.exerciseHistory[exKey('Bench Press')]; return [l.durationMin, d.getHours() + ':' + d.getMinutes(), l.ts === h[h.length - 1].ts]; }"), m
    r, m = run("2026-03-09T22:52:00"); check(r == [52, "18:52", True] and "o güne yazılır" not in m, "4 saat sonra kaydedilen 52 dakikalık antrenman 52 dakika: " + str(r))
    r, m = run("2026-03-09T18:58:00"); check(r == [58, "18:58", True], "hemen kaydedilince bitiş kayıt anıdır: " + str(r))
    r, m = run("2026-03-09T19:10:00"); check(r[0] == 70, "son setten 18 dakika sonra da kayıt anı sayılır (esneme, duş öncesi): " + str(r))
    r, m = run("2026-03-10T07:00:00"); check(r[0] == 52 and "o güne yazılır" in m, "ertesi güne kalan antrenman eskisi gibi yapıldığı güne yazılır: " + str(r))
    # kardiyo: ✓ koşunun başında konabilir
    def cardio(lift, tick, finish, mins=30):   # lift: önce ağırlık seti (saat) · tick: koşunun ✓'si
        pg.clock.set_system_time(T("2026-03-09T18:00:00")); pg.evaluate(DAYS); pg.evaluate("m => { activeDay().exercises.push({ name: 'Koşu Bandı', kind: 'cardio', targetInfo: '', sets: [{ min: m, km: 0, lvl: '', done: false }] }); renderAll(); startWorkout(); }", mins)
        if lift: pg.clock.set_system_time(T("2026-03-09T" + lift)); pg.evaluate("toggleSetDone(0, 0)")
        pg.clock.set_system_time(T("2026-03-09T" + tick)); pg.evaluate("toggleSetDone(3, 0)"); pg.clock.set_system_time(T("2026-03-09T" + finish)); pg.evaluate("void finishAndLogWorkout()"); pg.click("#uiDlgOk"); pg.wait_for_selector("#finishModal.flex"); pg.evaluate("closeModal('finishModal')"); return pg.evaluate("state.workoutLogs[0].durationMin")
    r = [cardio(None, "18:01:00", "18:33:00"), cardio("18:45:00", "18:46:00", "19:28:00", 40), cardio(None, "18:31:00", "18:33:00")]; check(r == [33, 88, 33], "kardiyo süresi kaybolmaz (✓ başta, ağırlıktan sonra, ✓ sonda): " + str(r))
    r = [cardio(None, "18:01:00", "22:00:00"), cardio("18:45:00", "18:46:00", "23:00:00", 40)]; check(r == [30, 46], "kardiyolu antrenman 4 saat sonra kaydedilince şişmez, kardiyodan kısa da olmaz: " + str(r))
    pg.clock.set_system_time(T("2026-03-09T18:00:00")); r = cardio("18:45:00", "18:52:00", "23:59:00", 400); check(r == 52, "kardiyoya 40 yerine 400 yazılınca antrenmanın süresi silinmez: " + str(r))
    # ===== 3) Süperset arasında dinlenme yok =====
    pg.clock.set_system_time(T("2026-03-09T18:00:00")); REST = "() => timer.running ? Math.round((timer.endAt - Date.now()) / 1000) : 0"
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); stopTimer(); toggleSetDone(1, 0)"); check(pg.evaluate(REST) == 0, "önceki hareket yarımken A1'den sonra dinlenme başlamaz: " + str(pg.evaluate(REST)))
    pg.evaluate("toggleSetDone(2, 0)"); check(pg.evaluate(REST) == 120, "tur bitince dinlenme başlar: " + str(pg.evaluate(REST)))
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); [0, 1, 2].forEach(i => toggleSetDone(0, i)); stopTimer(); toggleSetDone(1, 0)"); check(pg.evaluate(REST) == 0, "önceki hareket tamamsa da dinlenme yok (eskisi gibi)")
    pg.evaluate("toggleSetDone(2, 0); stopTimer(); toggleSetDone(2, 1)"); check(pg.evaluate(REST) == 0 or pg.evaluate("activeDay().exercises[1].sets[1].done") is False, "sıra dışı işaretleme hata vermez")
    # listenin sonundaki hareket bitti ama öndeki yarım: dinlenme başlar (kullanıcı kararı, 24 Aralık)
    LAST = "f => { startWorkout(); %s; activeDay().exercises.splice(1, 2); activeDay().exercises.push({ name: 'Leg Press', kind: 'weight', rest: 90, targetInfo: '', sets: [{ kg: 100, reps: 10, done: false }] }); renderAll(); stopTimer(); toggleSetDone(1, 0); }"
    pg.evaluate(DAYS); pg.evaluate(LAST % "toggleSetDone(0, 0)"); check(pg.evaluate(REST) == 90, "öndeki hareket yarımken son hareket bitince dinlenme başlar: " + str(pg.evaluate(REST)))
    pg.evaluate(DAYS); pg.evaluate(LAST % "[0, 1, 2].forEach(i => toggleSetDone(0, i))"); check(pg.evaluate(REST) == 0, "her şey bitince dinlenme başlamaz")
    pg.evaluate(DAYS); pg.evaluate(LAST % "activeDay().exercises[0].sets[0].tp = 'w'; toggleSetDone(0, 1); toggleSetDone(0, 2)"); check(pg.evaluate(REST) == 0, "önde yalnız işaretlenmemiş ısınma seti kaldıysa dinlenme başlamaz")
    pg.evaluate(DAYS); pg.evaluate("startWorkout(); toggleSetDone(0, 0); toggleSetDone(1, 0); toggleSetDone(2, 0); toggleSetDone(1, 1); stopTimer(); toggleSetDone(2, 1)"); check(pg.evaluate(REST) == 120, "süperset bitti, önceki hareket yarım: dinlenme başlar: " + str(pg.evaluate(REST)))
    # ===== 4) Kilit ekranından gelen set, açık kalan başka günün menüsünü kapatır =====
    MENU = "() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); setGymView('program'); selectWorkoutDay(1); openExSheet(0); }"
    SEND = "() => { liveApply([{ n: %d, k: 'done', id: liveSetId(state.workoutDays[0], 0, 1), at: Date.now(), ends: 0, lb: '' }]); }"
    pg.evaluate(DAYS); pg.evaluate(MENU); check(pg.is_visible("#exSheet"), "Squat'ın menüsü açık")
    pg.evaluate(SEND % 1); check(not pg.is_visible("#exSheet") and pg.evaluate("activeDay().id") == "d1" and pg.evaluate("state.workoutDays[0].exercises[0].sets[1].done"), "set işlenir, eski günün menüsü kapanır")
    pg.evaluate("() => { selectWorkoutDay(1); window.__r = null; uiAsk({ title: 'Gün silinsin mi?' }).then(x => { __r = x === null || x === false ? 'vazgeç' : 'onay'; }); }")
    pg.evaluate("() => { liveApply([{ n: 2, k: 'done', id: liveSetId(state.workoutDays[0], 0, 2), at: Date.now(), ends: 0, lb: '' }]); }"); pg.wait_for_function("__r !== null"); check(pg.evaluate("__r") == "vazgeç" and not pg.evaluate("!!uiDlg"), "açık soru vazgeçilmiş sayılır")
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); openExSheet(1); }"); pg.evaluate(SEND % 3); check(pg.is_visible("#exSheet") and pg.evaluate("activeDay().exercises[0].sets[1].done"), "aynı günün menüsü açık kalır"); pg.evaluate("closeModal('exSheet')")
    # seçici ve plaka aracı da kapanır; karta (düğmeye değil) dokununca da; gece yarısı gün değişince de. Yazılmakta olan "Hareket ekle" ve ölçü penceresi açık kalır.
    BENCH = "state.workoutDays[0].exercises.map(e => e.name + e.sets.length).join()"
    for name, op, sel in [("seçici", "() => { setGymView('program'); selectWorkoutDay(1); openPicker('x', [], () => {}); }", "#pickerModal"), ("plaka aracı", "() => { setGymView('program'); selectWorkoutDay(1); openPlateTool(0); }", "#chartModal"), ("düzenleme", "() => { setGymView('program'); selectWorkoutDay(1); openEditExercise(0); }", "#exerciseModal")]:
        for how, js in [("kilit ekranından set", SEND % 10), ("karta dokunma", "() => quickGym(false)")]:
            pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); }"); pg.evaluate(op); a = pg.is_visible(sel); n0 = pg.evaluate(BENCH); pg.evaluate("state.liveSeen = []"); pg.evaluate(js)
            check(a and not pg.is_visible(sel) and pg.evaluate("activeDay().id") == "d1" and pg.evaluate(BENCH) == n0, f"{name} açıkken {how}: pencere kapanır, program değişmez")
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); setGymView('program'); selectWorkoutDay(1); openExSheet(0); quickGym(false); }"); check(not pg.is_visible("#exSheet"), "hareket menüsü açıkken karta dokunma")
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); setGymView('program'); selectWorkoutDay(1); openExerciseModal({ name: 'Leg Press' }); state.liveSeen = []; }"); pg.evaluate(SEND % 11); check(pg.is_visible("#exerciseModal"), "Hareket ekle açık kalır"); pg.evaluate("saveExerciseModal()"); check(pg.evaluate("state.workoutDays.map(d => d.exercises.length)") == [3, 2], "ve seçilen güne ekler")
    pg.evaluate(DAYS); pg.evaluate("() => { startWorkout(); toggleSetDone(0, 0); stopTimer(); setGymView('program'); selectWorkoutDay(1); switchTab('progress'); openMeasureModal(); state.liveSeen = []; }"); pg.evaluate(SEND % 12); check(pg.is_visible("#chartModal") and pg.evaluate("state.workoutDays[0].exercises[0].sets[1].done"), "ölçü yazarken gelen set yazılanı kapatmaz"); pg.evaluate("closeModal('chartModal')")
    pg.evaluate(DAYS); pg.evaluate("() => { state.workoutLogs = [{ id: 'w9', ts: Date.now(), dayId: 'd1', dayName: 'x', sets: 1 }]; openProfile(); openMeasureModal(); document.querySelector('#ms_bel').value = '82'; autoSelectNextDay(); }"); check(pg.is_visible("#chartModal") and pg.input_value("#ms_bel") == "82" and pg.evaluate("activeDay().id") == "d2", "Profil'de yazılan ölçü gün değişince kaybolmaz"); pg.evaluate("closeModal('chartModal'); closeProfile()")
    pg.evaluate(DAYS); pg.evaluate("() => { state.workoutLogs = [{ id: 'w9', ts: Date.now(), dayId: 'd1', dayName: 'x', sets: 1 }]; setGymView('program'); selectWorkoutDay(0); openExSheet(0); autoSelectNextDay(); }"); check(not pg.is_visible("#exSheet") and pg.evaluate("activeDay().id") == "d2", "gün kendiliğinden değişince menü kapanır")
    b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
