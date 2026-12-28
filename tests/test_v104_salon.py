# v104: iki salon: makine / kablo kiloları ayrı, bar ve dambıl ortak; eski kayıtlar ilk salonun; tek salonda hiçbir şey değişmez
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOT = os.environ.get("AYK_SHOT")
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8886'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + str(label))
    if not cond: fails.append(label)
KUR = """() => { const D = 864e5, W = (n, kg, o) => ({ name: n, kind: 'weight', targetInfo: '3x8–12', note: '', rest: 90, sets: [0, 1, 2].map(() => ({ kg, reps: 10, target: '8–12', done: false })), ...(o || {}) });
  state.workoutDays = [{ id: 'g1', name: '1. GÜN', exercises: [W('Barbell Bench Press', 75), W('Lat Pulldown', 60, { levels: { mode: 'step', start: 5, step: 5, addon: 0 } }), W('Dumbbell Curl', 14)] }, { id: 'g2', name: '2. GÜN', exercises: [W('Lat Pulldown', 60)] }];
  const S = (n, kg, d, id) => ({ ts: Date.now() - d * D, logId: id, kind: 'weight', name: n, sets: [{ kg, reps: 10 }, { kg, reps: 10 }, { kg, reps: 9 }] });
  state.exerciseHistory = {}; [['Barbell Bench Press', 75], ['Lat Pulldown', 60], ['Dumbbell Curl', 14]].forEach(([n, kg]) => { state.exerciseHistory[exKey(n)] = [S(n, kg - 5, 9, 'w1'), S(n, kg, 4, 'w2')]; });
  state.workoutLogs = [{ id: 'w1', ts: Date.now() - 9 * D, dayId: 'g1', dayName: '1. GÜN', sets: 9, volume: 1 }, { id: 'w2', ts: Date.now() - 4 * D, dayId: 'g1', dayName: '1. GÜN', sets: 9, volume: 1 }];
  state.activeWorkoutDayIdx = 0; state.gymView = 'today'; state.gymActive = false; state.workoutStartedAt = 0; switchTab('gym'); renderAll();
  window.kg = (e, d) => state.workoutDays[d || 0].exercises[e].sets.map(s => s.kg); window.bitir = () => { const d = activeDay(); d.exercises.forEach(x => x.sets.forEach((s, i) => woSetDone(d, x, i, true))); d.exercises.forEach(woPr); const r = woTotals(d); woFinish(d, { ts: Date.now(), startedAt: 0, keep: [] }); renderAll(); return r.prs; }; }"""
try:
  with sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch()
    def ac(lang="tr", w=390, tema="dark"):
        cx = b.new_context(viewport={"width": w, "height": 844}, locale="tr-TR", has_touch=True, color_scheme=tema); cx.add_init_script(TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8886/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => setLang(l)", lang)
        pg.evaluate(KUR); return pg
    def ekle(pg, ad):
        pg.locator("#uiDlgInput").fill(ad); pg.locator("#uiDlgOk").tap(); pg.wait_for_function("n => state.gyms.some(g => g.name === n)", arg=ad)
    pg = ac(); ev = pg.evaluate
    # tek salon: hiçbir iz yok
    ev("startWorkout()"); check(pg.locator("[data-gym-pill],[data-gym-chip],[data-gym-first]").count() == 0 and "Makine" in pg.inner_text("#exCard_1"), "tek salonda ekran aynı"); ev("exitActiveWorkout()")
    check(ev("normalizeState({ workoutDays: [] }).gyms.length === 0 && normalizeState({}).gymId === 'main'"), "eski kayıtta salon yok")
    # ekleme: Profil
    ev("openProfile(); pfOpen('train')"); check(pg.locator("#pfGymRow").is_visible() and not pg.locator("#pfGymsBox").is_visible(), "Profil: İkinci salon satırı")
    if SHOT: pg.screenshot(path=SHOT + "/sa-profil0.png")
    pg.locator("#pfGymRow button").tap(); ekle(pg, "Ev")
    check(ev("state.gyms.map(g => g.name).join()") == "Spor salonu,Ev" and pg.locator("[data-gym-row]").count() == 2 and not pg.locator("#pfGymRow").is_visible() and ev("state.gymId") == "main", "eklendi, seçili salon ilk salon")
    check(pg.locator("[data-gym-row=main] button").count() == 1, "ilk salon silinemez")
    if SHOT: pg.screenshot(path=SHOT + "/sa-profil.png")
    ev("closeProfile()"); once = ev("JSON.stringify([kg(0), kg(1), kg(2), kg(0, 1)])")
    # seçim
    pg.locator("[data-gym-pill]").tap(); check(pg.locator("[data-gym]").count() == 2 and "Henüz antrenman yok" in pg.inner_text("[data-gym]:nth-of-type(2)"), "seçim penceresi")
    if SHOT: pg.screenshot(path=SHOT + "/sa-secim.png")
    pg.locator("[data-gym]").nth(1).tap(); check("Ev" in pg.inner_text("[data-gym-pill]"), "Ev seçildi")
    check(ev("kg(1)") == [0, 0, 0] and ev("kg(0, 1)") == [0, 0, 0] and ev("kg(0)") == [75, 75, 75] and ev("kg(2)") == [14, 14, 14] and not ev("!!state.workoutDays[0].exercises[1].levels"), "makine boş, bar ve dambıl aynı")
    ev("startWorkout()"); c = pg.inner_text("#exCard_1"); check("Burada ilk kez" in c and "Spor salonu: 60 kg" in c and "Makine · Ev" in c and "Geçen sefer" not in c, "ilk kez bilgisi: öteki salonun kilosu")
    check("Geçen sefer" in pg.inner_text("#exCard_0") and pg.locator("#exCard_0 [data-gym-chip]").count() == 0 and "Geçen sefer" in pg.inner_text("#exCard_2"), "bar ve dambılda geçen sefer durur")
    if SHOT: pg.locator("#exCard_1").screenshot(path=SHOT + "/sa-ilk.png"); pg.screenshot(path=SHOT + "/sa-antr.png")
    ev("state.workoutDays[0].exercises[1].sets.forEach(s => { s.kg = 45; }); state.workoutDays[0].exercises[1].levels = { mode: 'step', start: 7.5, step: 7.5, addon: 0 }")
    check(ev("bitir()") == 0, "evde ilk kez yapılan makinede rekor yok"); h = ev("state.exerciseHistory[exKey('Lat Pulldown')].map(x => x.g || '')"); gid = ev("state.gyms[1].id")
    check(h == ["", "", gid] and ev("state.exerciseHistory[exKey('Barbell Bench Press')].every(x => !x.g)") and ev("state.workoutLogs[2].g") == gid, "kayıt evin, bar ortak")
    # geri dön
    ev("exitActiveWorkout()"); pg.locator("[data-gym-pill]").tap(); pg.locator("[data-gym]").nth(0).tap()
    check(ev("JSON.stringify([kg(0), kg(1), kg(2), kg(0, 1)])") == once and ev("state.workoutDays[0].exercises[1].levels.step") == 5, "salona dönünce kilolar ve kademe aynen")
    ev("startWorkout()"); check("60×10" in pg.inner_text("#exCard_1") and "45×10" not in pg.inner_text("#exCard_1"), "geçen sefer: bu salondaki")
    ev("state.workoutDays[0].exercises[1].sets.forEach(s => { s.kg = 62.5; }); 0"); check(ev("bitir()") >= 1, "rekor bu salonun geçmişine göre")
    ev("gymSet(state.gyms[1].id); renderAll()"); check(ev("kg(1)") == [45, 45, 45] and ev("state.workoutDays[0].exercises[1].levels.step") == 7.5, "eve dönünce ev kiloları"); ev("startWorkout()"); check("45×10" in pg.inner_text("#exCard_1"), "geçen sefer: ev")
    ev("state.workoutDays[0].exercises[1].sets.forEach(s => { s.kg = 47.5; }); 0"); check(ev("(() => { const d = activeDay(), x = d.exercises[1]; woSetDone(d, x, 0, true); woPr(x); return x.sets[0].pr })()"), "47,5 evde rekor (salonda 62,5 olsa da)")
    # antrenman sürerken salon değiştirme: yapılmış set durur
    ev("gymSet('main')"); check(ev("kg(1)") == [47.5, 62.5, 62.5] and not ev("activeDay().exercises[1].sets[0].pr"), "yapılmış set aynı, kalanlar salonun kilosu; yıldız yeniden hesaplandı"); ev("uncheckAllSets(); exitActiveWorkout()")
    # kısaltma ile birlikte
    ev("""() => { gymSet('main'); state.workoutDays[0].exercises[1].sets.forEach(s => { s.kg = 62.5; }); const d = activeDay(), x = d.exercises[1]; d.exercises.forEach((e, i) => { e.tr = i; }); d.trim = { d: logicalToday(), min: 30, out: [], cut: [{ p: 1, n: x.name, k: 'weight', ti: x.targetInfo, g: 62.5, s: x.sets.splice(2) }] }; gymSet(state.gyms[1].id); trimRestore(activeDay()); }""")
    check(ev("kg(1).length") == 3 and len(set(ev("kg(1)"))) == 1 and 0 < ev("kg(1)")[0] < 60 and not ev("activeDay().trim"), "kısaltılmış antrenmanda çıkarılan set de evin kilosunu alır %s" % ev("kg(1)"))
    # denetim (28 Aralık): kısaltma + salon, çıkarılan setin kendi kilosu; yanlış salon; ekipman değişimi; saklanan program; yalnız evde yapılan makine
    onc = ev("JSON.stringify([state.workoutDays, state.workoutLogs, state.exerciseHistory, state.gyms, state.gymId, state.oldPrograms || [], state.activeWorkoutDayIdx])")
    GERI = "o => { const a = JSON.parse(o); state.workoutDays = a[0]; state.workoutLogs = a[1]; state.exerciseHistory = a[2]; state.gyms = a[3]; state.gymId = a[4]; state.oldPrograms = a[5]; state.activeWorkoutDayIdx = a[6]; renderAll(); }"
    n = ev("""() => { const ev2 = state.gyms[1].id; gymSet('main'); const d = activeDay(), x = d.exercises[1]; x.gy = {}; [5, 7.5, 10].forEach((v, i) => { x.sets[i].kg = v; x.sets[i].reps = 12 - i; });
      x.tr = 1; d.trim = { d: logicalToday(), min: 45, out: [], cut: [{ p: 1, n: x.name, k: 'weight', ti: x.targetInfo, g: 7.5, s: x.sets.splice(2) }] };
      gymSet(ev2); const ara = x.sets.length; gymSet('main'); trimRestore(d); return [ara, x.sets.map(s => s.kg), x.sets.map(s => s.reps)]; }""")
    check(n == [2, [5, 7.5, 10], [12, 11, 10]], "kısaltılmışken salona gidip dönünce her setin kendi kilosu durur %s" % n); ev(GERI, onc)
    n = ev("""() => { const ev2 = state.gyms[1].id; gymSet('main'); const d = activeDay(), x = d.exercises[1]; x.sets.forEach(s => { s.kg = 60; s.done = false; }); x.gy = { [ev2]: { k: [40, 40, 40], r: [10, 10, 10], w: [], wr: [] } };
      woSetDone(d, x, 0, true); gymSet(ev2); const a = x.sets.map(s => s.kg); gymSet('main'); const b = x.sets.map(s => s.kg), c = x.gy[ev2].k; woSetDone(d, x, 0, false); return [a, b, c, x.sets.some(s => 'gk' in s)]; }""")
    check(n == [[60, 40, 40], [60, 60, 60], [40, 40, 40], False], "yanlış salona dokunup dönmek öbür salonun kilosunu bozmaz %s" % n); ev(GERI, onc)
    n = ev("""() => { const ev2 = state.gyms[1].id; gymSet('main'); const x = activeDay().exercises[1]; x.sets.forEach(s => { s.kg = 60; s.done = false; }); x.gy = { [ev2]: { k: [40, 40, 40], r: [10, 10, 10], w: [], wr: [] } }; gymSet(ev2);
      const cevir = eq => { const w = gymSplit(x) ? gymTake(x) : null; x.equip = eq; gymEquip(x, w, false); }; cevir('plates'); const h = historyFor(x).length, t = exHist(exKey(x.name)).length; gymSet('main'); cevir('stack'); const a = x.sets.map(s => s.kg); gymSet(ev2); return [h === t, a, x.sets.map(s => s.kg)]; }""")
    check(n == [True, [60, 60, 60], [40, 40, 40]], "makine bara çevrilip geri dönünce iki salonun kilosu da durur, ortak hareket bütün geçmişi görür %s" % n); ev(GERI, onc)
    n = ev("""() => { const ev2 = state.gyms[1].id; gymSet('main'); const x = activeDay().exercises[1]; x.sets.forEach(s => { s.kg = 60; s.done = false; }); x.gy = { [ev2]: { k: [40, 40, 40], r: [10, 10, 10], w: [], wr: [] } }; state.gymActive = false; state.workoutStartedAt = 0;
      yzKeepProgram(); gymSet(ev2); yzOldBack(0); const e = () => state.workoutDays[0].exercises.find(y => y.name === x.name).sets.map(s => s.kg), a = e(); gymSet('main'); return [a, e()]; }""")
    check(n == [[40, 40, 40], [60, 60, 60]], "önceki program başka salonda geri gelince kilolar doğru %s" % n); ev(GERI, onc)
    n = ev("""() => { state.exerciseHistory[exKey('Leg Press')] = [{ ts: Date.now(), logId: 'zz', kind: 'weight', name: 'Leg Press', g: state.gyms[1].id, sets: [{ kg: 100, reps: 10 }] }]; gymSet('main'); state.progressView = 'guc'; progressSel = exKey('Leg Press'); switchTab('progress'); renderAll(); return [historyFor('Leg Press').length, document.querySelector('#pExChart [data-gym-cap]')?.innerText]; }""")
    check(n == [1, "Salon: Ev"], "yalnız evde yapılmış makine ana salondayken İlerleme'yi bozmaz %s" % n); ev("switchTab('gym')"); ev(GERI, onc)
    ev("() => { const d = activeDay(); d.exercises.forEach(x => x.sets.forEach(s => { s.done = false; })); woSetDone(d, d.exercises[0], 0, true); renderAll(); }"); g0 = ev("state.gymId"); baska = ev("state.gyms.find(g => g.id !== state.gymId).id")
    ev("id => void gymPick(id)", baska); pg.locator("#uiDlgOk").wait_for(); pg.locator("#uiDlgCancel").tap(); pg.wait_for_timeout(60); check(ev("state.gymId") == g0, "yapılmış set varken sorulur; vazgeçince salon değişmez")
    ev("id => void gymPick(id)", baska); pg.locator("#uiDlgOk").tap(); pg.wait_for_function("id => state.gymId === id", arg=baska); check(True, "onaylayınca değişir"); ev(GERI, onc)
    check(ev("(() => { const s = JSON.parse(JSON.stringify(state)); s.workoutDays[0].exercises[1].gy = { main: { k: [5], lv: { mode: 'list', list: '5 10' } } }; return normalizeState(s).workoutDays[0].exercises[1].gy.main.lv === undefined })()"), "bozuk kademe atılır")
    # düzeltme, grafik, kayıttan okuma, silme
    check(ev("(() => { const l = state.workoutLogs[3]; const a = l.prs; recalcLogSummary(l); return a === l.prs && a >= 1 })()"), "'Antrenmanı düzelt' aynı rekoru sayar")
    ev("state.progressView = 'guc'; progressSel = exKey('Lat Pulldown'); switchTab('progress')"); check(pg.inner_text("#pExChart [data-gym-cap]") == "Salon: Ev", "grafik hangi salon olduğunu yazar"); ev("switchTab('gym')")
    a = ev("JSON.stringify([state.gyms, state.gymId, state.workoutDays])"); check(ev("(() => { const s = normalizeState(JSON.parse(JSON.stringify(state))); return JSON.stringify([s.gyms, s.gymId, s.workoutDays]) })()") == a, "kayıttan okununca aynı")
    ev("openProfile(); pfOpen('train')"); pg.locator("[data-gym-row] button[aria-label='Ev salonunu sil']").tap(); pg.locator("#uiDlgOk").tap(); pg.wait_for_function("state.gyms.length === 1")
    check(ev("kg(1)") == [62.5] * 3 and ev("state.gymId") == "main" and ev("historyFor(activeDay().exercises[1]).length") == 3 and ev("state.workoutLogs.length") == 4 and pg.locator("#pfGymRow").is_visible(), "silinince ilk salon, kilolar ve geçmiş durur")
    pg.get_by_text("Geri al", exact=True).first.tap(); check(ev("state.gyms.length") == 2 and pg.locator("[data-gym-row]").count() == 2, "Geri al salonu getirir")
    n = ev("""() => [5, 'x', [null, { id: '__proto__' }, { id: 'g1', name: 7 }], [{ id: 'main' }, { id: 'main' }, { id: 'gabc', name: '<img src=x onerror=1>' }]].map(g => { const s = JSON.parse(JSON.stringify(state)); s.gyms = g; s.gymId = { a: 1 }; s.workoutDays[0].exercises[1].gy = { constructor: 1, main: { k: ['a', -5, null], lv: 3 }, gx: 'a' }; const r = normalizeState(s); return [r.gyms.map(x => x.id), r.gymId, r.workoutDays[0].exercises[1].gy]; })""")
    check(n[0][0] == [] and n[2][0] == ["main", "g1"] and all(x[1] == "main" and x[2]["main"]["k"] == [0, 0, 0] and len(x[2]) == 1 for x in n), "bozuk salon kaydı temizlenir %s" % n)
    ev("closeProfile(); state.gyms[1].name = '<img src=x onerror=window.kotu=1>'; renderAll(); openGymPick(); startWorkout(); openProfile()"); pg.wait_for_timeout(100); check(not ev("window.kotu"), "salon adı güvenli yazılır")
    for lang, w, tema in (("tr", 320, "light"), ("en", 320, "dark"), ("tr", 390, "light")):
        q = ac(lang, w, tema); q.evaluate("state.gyms = [{ id: 'main', name: 'Spor salonu' }, { id: 'gab', name: 'Yazlıktaki küçük salon ab' }]; gymSet('gab'); renderAll()")
        O = "() => { const bad = []; document.querySelectorAll('.tm-row, .tm-pill, .tm-chip, .gy-row, .gy-pf, .gy-add, #pfGymsBox').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > innerWidth + .5 || r.left < -.5)) bad.push(e.className); }); document.querySelectorAll('[data-gym-pill], .gy-row, .gy-b, .gy-add, #exSheetBody button').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 43.5 || r.width < 43.5)) bad.push('44:' + e.className); }); return bad; }"
        a = q.evaluate(O)
        if SHOT: q.screenshot(path=SHOT + f"/sa-b-{lang}-{w}.png")
        q.evaluate("openGymPick()"); a += q.evaluate(O); q.evaluate("closeModal('exSheet'); startWorkout()"); a += q.evaluate(O); q.evaluate("openProfile(); pfOpen('train')"); a += q.evaluate(O); check(not a, "taşma yok, 44 px: %s %s %s" % (lang, w, a))
        if SHOT: q.screenshot(path=SHOT + f"/sa-p-{lang}-{w}.png")
        q.close()
  check(not errs, "sayfa hatası yok %s" % errs[:3])
finally:
  srv.terminate()
print("SONUÇ:", "TEMİZ" if not fails else "HATA %s" % fails); sys.exit(1 if fails else 0)
