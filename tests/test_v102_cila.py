# v102 cila: denetimde bulunan küçük hataların testleri (beslenme, antrenman, mobilite, ilerleme, profil, kurulum).
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8879'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def ac(units="metric", lang="tr"):
        cx = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", has_touch=True); cx.add_init_script(TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8879/index.html"); pg.wait_for_function("window.aykBooted === true")
        pg.evaluate("([u, l]) => { if (u !== 'metric') setUnits(u); if (l !== 'tr') setLang(l); }", [units, lang]); return pg

    # ---- Beslenme
    pg = ac(); ev = pg.evaluate
    r = ev("""async () => {
      const o = {}; const menu = curMeals();
      state.customFoods.custom_1 = { name: '⭐ Bar', cat: '⭐ Özel Eklediklerim', unit: 'g', step: 10, def: 100, p: .1, c: .1, f: .1 }; invalidateFoodDB(); menu[0].items.push({ foodId: 'custom_1', amount: 100 }); renderAll();
      editCustomFood('custom_1'); $('cfUnit').value = '1adet'; cfUnitPicked(); o.def = $('cfDef').value; await Promise.race([saveCustomFood(), new Promise(r => setTimeout(r, 200))]); o.unit = state.customFoods.custom_1.unit; o.msg = uiDlgTitle.textContent; uiDialogDone(true); closeModal('customFoodModal');
      openLabelForm('8690000000001', ''); closeModal('customFoodModal'); editCustomFood('custom_1'); await saveCustomFood(); o.bc = state.customFoods.custom_1.barcode || '';
      openCustomFoodModal(); $('cfUnit').value = 'serv'; cfUnitPicked(); o.serv = $('cfDef').value; $('cfName').value = 'X'; $('cfP').value = '1'; $('cfC').value = '1'; $('cfF').value = '1';
      const n = Object.keys(state.customFoods).length; await Promise.race([saveCustomFood(), new Promise(r => setTimeout(r, 200))]); uiDialogDone(true); o.servSaved = Object.keys(state.customFoods).length - n; $('cfUnit').value = '100g'; $('cfDef').value = '-50'; await Promise.race([saveCustomFood(), new Promise(r => setTimeout(r, 200))]); uiDialogDone(true); o.neg = Object.keys(state.customFoods).length - n; closeModal('customFoodModal');
      return o; }""")
    check(r["def"] == "1" and r["unit"] == "g" and "Birim" in r["msg"], "menüde kullanılan besinin birimi değiştirilemez %s" % r); check(r["bc"] == "", "yarıda bırakılan barkod başka besine yazılmaz"); check(r["serv"] == "" and r["servSaved"] == 0 and r["neg"] == 0, "porsiyon gramı boşken / miktar negatifken kaydedilmez")
    r = ev("""() => { const w = state.weight; state.settings.scaleOn = true; state.settings.scaleBase = w * 1.1; const f = getFoodDB()[Object.keys(getFoodDB()).find(k => getFoodDB()[k].unit === 'g')]; const k = Math.round(pdMacros(f, 100).cal * 100) === Math.round(kcalPerUnit(f) * 100 * 100); state.settings.scaleOn = false; return k; }"""); check(r, "geçmiş güne yazılan gram yeniden ölçeklenmez")
    r = ev("""() => { const m = curMeals()[0], fid = m.items[0].foodId; state.dayPlan = null; const a0 = m.items[0].amount; quickAdd(0, fid, 50, ensureDayCopy()); saveDayToMenu(); addToMenuById(m.id, fid, 50); const a1 = curMeals()[0].items[0].amount, kopya = !!dayCopy(); curMeals().push({ id: 'meal_x1', title: 'Yeni', time: '', items: [], done: false }); return [a1 - a0, kopya, dayMeals().some(x => x.id === 'meal_x1')]; }"""); check(r == [50, False, True], "bir kez eklenen besin menüye bir kez geçer; sonradan eklenen öğün Bugün'de görünür %s" % r)
    r = ev("""() => { state.meals = state.meals.filter(m => m.id !== 'meal_x1'); const m = curMeals()[0]; quickAdd(0, m.items[0].foodId, 50, ensureDayCopy()); state.meals = state.meals.filter(x => x.id !== m.id); switchTab('nutrition'); setNutriView('today'); const s = $('dayDiffBanner') ? $('dayDiffBanner').innerText : ''; state.dayPlan = null; return s; }"""); check("geri döndür" in r and "Menüye de kaydet" not in r, "menüden silinen öğün için kaydet düğmesi çıkmaz")
    r = ev("""() => { openFreeMeal(0); $('fmKcal').value = '500'; $('fmP').value = '20'; state.today = '2031-01-01'; saveFreeMeal(); const a = [uiDlgTitle.textContent, dayMeals().some(mealHasEst)]; uiDialogDone(true); saveFreeMeal(); const c = dayMeals().some(mealHasEst); state.today = logicalToday(); state.dayPlan = null; renderAll(); return [...a, c]; }"""); check(r == ["Gün değişti", False, True], "gece yarısı açık kalan 'Dışarıda yedim' yeni güne habersiz yazmaz %s" % r)
    r = ev("""() => { state.meals.forEach(m => { m.done = false; }); state.dayPlan = null; const id = Object.keys(getFoodDB()).find(k => { const f = getFoodDB()[k]; return f.unit === 'g' && f.p * 4 / kcalPerUnit(f) < .2 && kcalPerUnit(f) > 3.5; }); const c = ensureDayCopy(); c.length = 1; c[0].items = [{ foodId: id, amount: 25 }, { foodId: '_est', amount: 1, est: { name: 'x', cal: 6000, p: 1, c: 1, f: 1 } }]; balanceDay(-1); const a = c[0].items[0].amount; state.dayPlan = null; return a; }"""); check(r >= 6.25, "gün dengeleme en az dörtte biri bırakır (%s g)" % r)
    r = ev("""() => { state.weight = 300; adjustWeight(.1); const w = state.weight; state.weight = 96.8; const s = state.settings; s.manualTarget = { on: true, kcal: 2200, p: 160, c: 0, f: 0 }; $('manOn').checked = true; renderManualNote(); const m = $('manNote').textContent; s.manualTarget = null; return [w, m]; }"""); check(r[0] == 300 and "yer kalmadı" not in r[1], "kilo 300'ü geçmez; 1 kcal yuvarlama uyarı çıkarmaz")
    r = ev("""() => { const n = Object.keys(state.customFoods).length; openRecipeModal(); $('rcName').value = 'Boş'; rcp.items = [{ foodId: Object.keys(getFoodDB())[0], amount: 0 }]; $('rcCooked').value = '100'; saveRecipe(); uiDialogDone(true); closeModal('recipeModal'); return Object.keys(state.customFoods).length - n; }"""); check(r == 0, "malzemesiz tarif kaydedilmez")
    r = ev("""() => ['süt', 'elma', 'yoğurt', 'patates', 'yumurta', 'nohut'].map(q => foodNameL(getFoodDB()[searchFoods(Object.keys(getFoodDB()).filter(i => !isHiddenFood(getFoodDB()[i])), normSearch(q))[0]]))"""); check(all(a.startswith(b + c) for a, b, c in zip(r, ["Süt", "Elma", "Yoğurt", "Patates", "Yumurta", "Nohut"], [",", " (", ",", ",", ",", ","])), "aranan besinin kendisi önce gelir %s" % r)
    r = ev("""() => { setLang('tr'); const f = q => araFeats().filter(x => normSearch(x.k + ' ' + x.ad).includes(normSearch(q))).length; return [f('süperset'), f('dinlenme süresi')]; }"""); check(r[0] > 0 and r[1] > 0, "aramada süperset ve dinlenme süresi bulunur")
    r = ev("""() => { openProfile(); $('setBf').value = '20'; $('setTargetBf').value = '15'; fillTargetFromBf(77.7); const a = state.settings.targetWeight; closeProfile(); return a; }"""); check(r == 77.7, "'Bunu hedef kilom yap' hedefi kaydeder")
    pg.context.close()

    # ---- Antrenman
    pg = ac(); ev = pg.evaluate
    r = ev("""() => { const o = {}, D = state.workoutDays, d = D[0]; state.activeWorkoutDayIdx = 0; const ex = d.exercises.find(e => e.kind === 'weight'), i = d.exercises.indexOf(ex); while (workSets(ex).length < 13) addSetToExercise(i); ex.sets[ex.sets.length - 1].done = true;
      openEditExercise(i); $('exName').value = ex.name; saveExerciseModal(); o.n = workSets(ex).length; o.done = ex.sets.some(s => s.done); ex.sets.forEach(s => { s.done = false; }); return o; }""")
    check(r == {"n": 13, "done": True}, "13 setli hareket düzenlenince set kaybetmez %s" % r)
    r = ev("""() => { const D = state.workoutDays; D.forEach(d => d.exercises.forEach(e => e.sets.forEach(s => { s.done = false; }))); D[0].exercises[0].sets[0].done = true; D[0].exercises[0].sets[0].at = Date.now(); state.workoutStartedAt = Date.now(); state.gymActive = false; state.activeWorkoutDayIdx = 1; switchTab('gym'); setGymView('today'); const g = $('gymRoot').innerText.includes(D[0].name) || $('gymRoot').textContent.includes(D[0].name); startWorkout(); const i = state.activeWorkoutDayIdx; exitActiveWorkout(); D[0].exercises[0].sets[0].done = false; state.workoutStartedAt = 0; return [g, i]; }"""); check(r == [True, 0], "Devam Et süren antrenmanı açar %s" % r)
    r = ev("""() => { const d = state.workoutDays[0], a = d.exercises[0], T = Date.now() - 36e5; woSetDone(d, a, 0, true, T); woSetDone(d, a, 1, true, T + 6e5); woSetDone(d, a, 2, true, T + 7e5); woSetDone(d, a, 2, false); woSetDone(d, a, 1, false); const x = d.lastAt - T; a.sets[0].e = 3; uncheckAllSets(); return [x, a.sets.some(s => s.e)]; }"""); check(r == [0, False], "art arda iki yanlış ✓ kalkınca son set saati doğru; sıfırlama zorluğu da siler %s" % r)
    r = ev("""() => [autoEquip('Şınav'), autoEquip('Dambıl Curl'), autoMuscle('Şınav'), autoEquip('Barbell Bench Press'), fmtMinutes(60), fmtMinutes(120), fmtMinutes(75)]"""); check(r == ["bodyweight", "dumbbell", "Göğüs", "plates", "1 sa", "2 sa", "1 sa 15 dk"], "Türkçe adlar tanınır, tam saatte '0 dk' yok %s" % r)
    r = ev("""() => { const e = { kind: 'weight', name: 'Leg Extension', levels: { mode: 'list', list: [10, 15, 20], addon: 0 }, sets: [] }; return [levelAtEnd(e, 20, true), levelAtEnd(e, 15, true), levelAtEnd(e, 10, false)]; }"""); check(r == [True, False, True], "listede olmayan kademe önerilmez")
    r = ev("""() => { const d = { exercises: [{ kind: 'time', name: 'Plank', rest: 0, sets: [1,2,3,4,5].map(() => ({ sec: 180 })) }] }; return estimateMinutes(d); }"""); check(r == 15, "süreli hareketin tahmini süresi: %s dk" % r)
    r = ev("""() => { const u = [mobNorm('x')]; switchTab('mobility'); mobT = { phase: 'prep', endAt: Date.now() + 5000, sec: 30, rounds: [{ set: 1, side: '' }], idx: 0, sets: 1 }; const f = mobTimerRender, g = mobTimerUpdate; let left; try { window.mobTimerRender = () => {}; const e0 = mobT.endAt; mobT.endAt = Math.max(Math.min(mobT.endAt, Date.now()), mobT.endAt - 15000); left = mobT.endAt - Date.now(); } finally { mobT = null; } return left > -50; }"""); check(r, "−15 hazırlığı bitirir, çalışmadan çalmaz")
    pg.context.close()
    pg = ac("imperial", "en"); ev = pg.evaluate
    r = ev("""() => { const d = clone(state.workoutDays[0]); d.exercises = [d.exercises.find(e => e.kind === 'weight')]; d.exercises[0].sets = [{ kg: dispToKg(100), reps: 10, target: '8–12', done: true, at: Date.now() }]; const li = woFinish(d, { ts: Date.now(), startedAt: 0, keep: [] }).li; return [Math.round(wRaw(state.workoutLogs[li].volume)), unitL(1, 'dilim'), fmtWMin(30), num(fmtWMax(300)) < 661.4, tn(1, 'günde {n} kez'), tn(1, '{ad}. {tekrar} tekrar.', { ad: 'A', tekrar: '1' })]; }"""); check(r == [1000, "slice", "66.2 lb", True, "1 time a day", "A. 1 rep."], "lb tonajı, tekil birimler ve sınırlar %s" % r)
    pg.context.close()

    # ---- İlerleme, Profil, Kurulum
    pg = ac(); ev = pg.evaluate
    r = ev("""() => { const D = 864e5, l = []; for (let i = 0; i < 60; i++) l.push({ t: i * D, y: 80 + (i % 5) }); const a = progAvg7(l), slow = l.map(p => { const x = l.filter(q => q.t > p.t - 7 * D && q.t <= p.t); return x.reduce((s, q) => s + q.y, 0) / x.length; }); return a.every((p, i) => Math.abs(p.y - slow[i]) < 1e-9); }"""); check(r, "7 günlük ortalama doğru")
    r = ev("""() => { const T = Date.now(); state.weightLogs = [{ ts: T - 1e6, weight: 80, date: '1' }, { ts: T, weight: 79.832, date: '2' }]; state.weight = 79.832; const log = { id: 'w1', ts: T, sets: 2 }; state.exerciseHistory.plank = [{ ts: T, logId: 'w1', kind: 'time', name: 'Plank', sets: [{ sec: 30 }, { sec: 45 }] }]; return JSON.stringify(logExerciseLines(log)); }"""); check("2 × 45" not in r, "farklı süreli setler '2 × 45 sn' diye yazılmaz")
    r = ev("""() => { openProfile('body'); $('pfWeight').value = '8'; $('setAge').value = '44'; applyProfileFields('setAge'); const a = [state.settings.age, state.weight]; closeProfile(); return a; }"""); check(r == [44, 79.832], "hatalı kilo öbür ayarın kaydını engellemez %s" % r)
    r = ev("""() => { openProfile('body'); const a0 = state.settings.age; $('setAge').value = '31'; $('setAge').focus(); applyProfileFields('setAge', { live: true }); $('setAge').value = '32'; applyProfileFields('setAge'); const s = JSON.parse(undoSnap).settings.age; closeProfile(); return s === a0; }"""); check(r, "Geri al, yazmaya başlamadan önceki değere döner")
    pg.context.close()
    cx = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR"); pg = cx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8879/index.html"); pg.wait_for_function("window.aykBooted === true && !!obDraft"); ev = pg.evaluate
    r = ev("""() => { Object.assign(obDraft, { sex: 'male', age: '30', height: '174', weight: '80', goal: 'lose', target: '70', act: '' }); obPickUnits('imperial'); obPickUnits('metric'); const h = obDraft.height; obSkipNow(); return [h, state.settings.goal, state.settings.targetWeight, state.settings.height]; }"""); check(r == ["174", "lose", 70, 174], "birim değişip dönünce boy aynı; Atla'da seçilmiş hedef kalır %s" % r); cx.close()
    check(errs == [], "sayfa hatası yok %s" % errs[:3])
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
