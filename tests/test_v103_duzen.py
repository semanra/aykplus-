# v103: yalnız sıradaki öğün açık · boş antrenman ekranı · "Set nasıl geçti?" dinlenme çubuğunda · çoklu hareket ekleme · küçük düzenler
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8880'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def ac(w=390, h=844, lang="tr"):
        cx = b.new_context(viewport={"width": w, "height": h}, locale="tr-TR", has_touch=True); cx.add_init_script(TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8880/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => setLang(l)", lang)
        return pg
    WIDE = "document.documentElement.scrollWidth <= document.documentElement.clientWidth"

    # ---- Öğün kartları
    pg = ac(); ev = pg.evaluate
    OPEN = "[...document.querySelectorAll('#todayMeals [data-today-meal]')].map(m => m.querySelector('[data-edit-btn]') ? 1 : 0)"
    ev("switchTab('nutrition'); setNutriView('today')")
    check(ev(OPEN) == [1, 0, 0, 0], "yalnız sıradaki öğün açık %s" % ev(OPEN))
    pg.locator('[data-today-meal="2"] button[aria-expanded="false"]').tap(); check(ev(OPEN) == [1, 0, 1, 0], "kısa öğüne dokununca açılır")
    pg.locator('[data-today-meal="2"] button[aria-expanded="true"]').first.tap(); check(ev(OPEN) == [1, 0, 0, 0], "başlığına dokununca kapanır")
    pg.locator('[data-today-meal="0"] button[onclick="toggleMealDone(0)"]').tap(); check(ev(OPEN) == [0, 1, 0, 0], "yenince sıradaki öğün kendiliğinden açılır %s" % ev(OPEN))
    pg.locator('[data-today-meal="3"] button[onclick="toggleMealDone(3)"]').tap(); check(ev("dayMeals()[3].done") and ev(OPEN) == [0, 1, 0, 0], "kısa karttaki Yedim çalışır, açık öğün değişmez")
    check(pg.locator("#todayMeals .swap").count() == 0, "İkame düğmesi günlük görünümde yok")
    ev("toggleMealEdit(1)"); check(pg.locator('[data-today-meal="1"] .swap').count() >= 2, "İkame düzenlemede")
    same = ev("[...document.querySelectorAll('[data-today-meal=\"1\"] .swap')].every(s => { const m = s.parentElement.querySelector('input').getBoundingClientRect(), r = s.getBoundingClientRect(); return Math.abs(m.top + m.height / 2 - r.top - r.height / 2) < 4; })"); check(same, "390 px: İkame ile miktar aynı satırda")
    pg.set_viewport_size({"width": 320, "height": 640}); check(ev(WIDE), "320 px taşma yok"); pg.set_viewport_size({"width": 390, "height": 844}); ev("toggleMealEdit(1)")
    ev("dayMeals()[2].items; const c = ensureDayCopy(); c[2].items = []; renderAll()"); check(pg.locator('[data-today-meal="2"] button[onclick^="goAddFood"]').count() == 1, "besinsiz kısa öğünde Yedim yerine Besin")
    # besin ekleyince o öğüne dönülür
    r = ev("() => { goAddFood(2, 'day'); quickAddFood(Object.keys(getFoodDB()).find(k => !isHiddenFood(getFoodDB()[k]) && getFoodDB()[k].unit === 'g')); setNutriView('today'); const el = document.querySelector('[data-today-meal=\"2\"]'), q = el.getBoundingClientRect(); return [!!el.querySelector('[data-edit-btn]'), q.top >= 60 && q.top < innerHeight - 160, scrollY > 0]; }"); check(r == [True, True, True], "besin eklenen öğün açık ve ekranda %s" % r)
    ev("setNutriView('history'); setNutriView('today')"); check(ev("scrollY") == 0, "sonraki açılışta sayfa baştan başlar")
    pg.context.close()

    # ---- İlk öğün
    pg = ac(); ev = pg.evaluate
    ev("state.meals = []; state.restMeals = []; state.dayPlan = null; switchTab('nutrition'); setNutriView('today')"); pg.click("#todayMeals [data-empty-menu] button")
    check(pg.input_value("#mmName") == "" and pg.get_attribute("#mmName", "placeholder") == "örn: Kahvaltı", "ilk öğünde ad kutusu boş, örnekli")
    pg.fill("#mmName", "Kahvaltı"); ev("saveMealModal()"); check(ev("[state.nutriView, foodUI.dest, foodTargetIdx()].join()") == "foods,menu,0", "ilk öğün kaydedilince besin arama açılır")
    ev("setNutriView('menus'); openMealModal()"); check(pg.input_value("#mmName").strip() == "2. Öğün:", "sonraki öğünde numara hazır gelir"); pg.context.close()

    # ---- Boş antrenman
    pg = ac(); ev = pg.evaluate
    ev("state.workoutDays = [{ id: 'd1', name: '1. GÜN', exercises: [] }]; state.activeWorkoutDayIdx = 0; state = normalizeState(state); switchTab('gym'); setGymView('today')")
    x = pg.inner_text("#gymRoot"); check("0 hareket" not in x and "Antrenmanı Başlat" not in x and pg.locator("[data-empty-day] button").count() == 2, "boş günde soluk Başlat düğmesi yok, iki seçenek var")
    pg.click("[data-sample-prog]"); check(ev("[state.workoutDays.length, state.workoutDays[0].exercises.length > 0]") == [3, True], "örnek program 3 gün")
    pg.locator("#toastWrap button", has_text="Geri al").click(); check(ev("[state.workoutDays.length, state.workoutDays[0].name, state.workoutDays[0].exercises.length]") == [1, "1. GÜN", 0], "örnek program geri alınır")
    ev("addPickedExercises(['Barbell Bench Press']); state.workoutDays.push({ id: 'd2', name: '2. GÜN', exercises: [] }); state.activeWorkoutDayIdx = 1; setGymView('today')"); check(pg.locator("[data-sample-prog]").count() == 0, "programı olana örnek önerilmez"); ev("startSampleProgram()"); check(ev("state.workoutDays.length") == 2, "var olan program ezilmez"); pg.context.close()

    # ---- Çoklu hareket ekleme
    pg = ac(); ev = pg.evaluate
    ev("state.exerciseHistory[exKey('Incline Dumbbell Press')] = [{ ts: Date.now() - 864e5, kind: 'weight', sets: [{ kg: 32.5, reps: 9 }] }]; switchTab('gym'); setGymView('program'); openExercisePicker()"); n0 = ev("activeDay().exercises.length")
    check("Özel hareket" in pg.inner_text("#pickerExtraBtn"), "seçim yokken özel hareket düğmesi")
    pg.fill("#pickerSearch", "incline dumbbell press"); ev("pickerChoose(picker.flat.findIndex(i => i.id === 'Incline Dumbbell Press'))"); pg.fill("#pickerSearch", "plank"); ev("pickerChoose(picker.flat.findIndex(i => i.id === 'Plank / RKC Plank'))"); pg.fill("#pickerSearch", "")
    check(pg.inner_text("#pickerExtraBtn") == "2 hareketi ekle" and "süreyi" in pg.inner_text("#pickerMultiNote"), "arama değişince seçim kalır; süreli harekette not doğru %s" % pg.inner_text("#pickerMultiNote"))
    check(ev("[...document.querySelectorAll('#pickerList .pk-row.on .pk-no')].map(x => x.textContent).every(x => x === '1' || x === '2')"), "seçilenler numaralı")
    pg.click("#pickerExtraBtn"); r = ev("n => activeDay().exercises.slice(n).map(e => [e.name, e.kind, e.sets.length, e.targetInfo, e.kind === 'weight' ? e.sets[0].kg : e.sets[0].sec])", n0)
    check(r == [["Incline Dumbbell Press", "weight", 3, "3x8–12", 32.5], ["Plank / RKC Plank", "time", 3, "3x45 sn", 45]], "doğru tür, set ve geçmişteki kiloyla eklendi %s" % r)
    pg.locator("#toastWrap button", has_text="Geri al").click(); check(ev("activeDay().exercises.length") == n0, "hepsi tek Geri al ile gider")
    ev("openSwapExercise(0)"); check(pg.locator("#pickerList .pk-no").count() == 0, "Hareketi değiştir tek seçimli kalır"); ev("closeModal('pickerModal')"); pg.context.close()

    # ---- Set nasıl geçti?
    pg = ac(); ev = pg.evaluate
    VIS = "() => ['restPill', 'restRow', 'restAsk'].map(i => $(i).offsetParent !== null || getComputedStyle($(i)).position === 'fixed' && getComputedStyle($(i)).display !== 'none')"
    ev("switchTab('gym'); startWorkout(); scrollTo(0, 60)")
    Y = "document.querySelector('[data-set-row=\"0-1\"]').getBoundingClientRect().top"; y0 = ev(Y); ev("toggleSetDone(0, 0)"); check(abs(ev(Y) - y0) < 2, "✓ sonrası sıradaki setin düğmesi yerinde (%.1f px)" % (ev(Y) - y0))
    check(ev(VIS) == [True, True, True] and pg.locator("#gymRoot [data-effort-row]").count() == 0, "soru dinlenme çubuğunda, satır arasında değil")
    pg.locator("#restAsk button", has_text="Zor").tap(); check(ev("activeDay().exercises[0].sets[0].e") == 3 and ev(VIS) == [True, True, False], "cevap verince soru kapanır, sayaç sürer")
    ev("toggleSetDone(0, 1)"); pg.locator("#restPill button", has_text="Atla").tap(); check(ev(VIS) == [False, False, False], "Atla hepsini kapatır")
    ev("openSetSheet(0, 1)"); pg.locator("#exSheet [data-effort-row] button", has_text="Orta").tap(); check(ev("activeDay().exercises[0].sets[1].e") == 2, "atlanan soru set penceresinden cevaplanır")
    ev("openSetSheet(0, 1)"); pg.locator("#exSheet [data-effort-row] button", has_text="Orta").tap(); check(ev("activeDay().exercises[0].sets[1].e") is None, "aynı seçenek kaldırır")
    ev("activeDay().exercises[0].sets.push({ kg: 20, reps: 8, target: '8', done: false, tp: 'd' }); renderAll(); toggleSetDone(0, 2)"); check(ev(VIS) == [True, False, True], "drop sete geçerken çubuk sayaçsız sorar %s" % ev(VIS))
    b0 = ev("$('restAsk').querySelector('button').getBoundingClientRect().height"); check(b0 >= 44, "kapat düğmesi 44 px")
    ev("switchTab('nutrition')"); check(ev(VIS) == [False, False, False], "başka sekmede soru yok"); ev("switchTab('gym')"); check(ev(VIS)[2], "dönünce soru duruyor"); pg.locator("#restAsk button").first.tap(); check(ev(VIS) == [False, False, False], "çarpı kapatır")
    ev("toggleSetDone(0, 2); toggleSetDone(0, 2); toggleSetDone(0, 2)"); check(not ev(VIS)[2], "işaret kaldırılınca soru gider")
    ev("quickWarmup(1); toggleSetDone(1, 0)"); check(not ev(VIS)[2], "ısınma setinde sorulmaz")
    ev("toast('REKOR', 'pr'); toast('x'); state.workoutLogs.push({ ts: Date.now(), dayName: 'a', volume: 1, sets: 1, durationMin: 5 }); openFinishSummary(state.workoutLogs.length - 1, [])"); check("REKOR" not in pg.inner_text("#toastWrap"), "bitiş penceresinde rekor bildirimi kalkar"); ev("closeModal('finishModal'); stopTimer()")

    # ---- Geçen seferki tekrar
    r = ev("""() => { uncheckAllSets(); const ex = exFromLibrary('Lat Pulldown (Wide Grip / Geniş Tutuş)'); ex.sets.forEach(s => { s.kg = 0; s.reps = 6; }); state.exerciseHistory[exKey(ex.name)] = [{ ts: Date.now() - 864e5, kind: 'weight', sets: [{ kg: 110, reps: 9 }, { kg: 105, reps: 8 }] }];
      activeDay().exercises.unshift(ex); renderAll(); const q = i => document.querySelector(`[data-fk="w-0-${i}-reps"]`), a = [q(0).value, q(0).placeholder, q(2).value, setValL(ex, 0)]; toggleSetDone(0, 0); a.push(ex.sets[0].kg, ex.sets[0].reps); updateSetData(0, 1, 'reps', '12'); toggleSetDone(0, 1); a.push(ex.sets[1].kg, ex.sets[1].reps); toggleSetDone(0, 2); a.push(ex.sets[2].reps); return a; }""")
    check(r == ["", "9", "6", "110 kg × 9", 110, 9, 105, 12, 6], "kilo geçen seferden geliyorsa tekrar da gelir; elle yazılan kalır %s" % r); pg.context.close()

    # ---- Küçük iPhone'da esneme
    pg = ac(375, 667); ev = pg.evaluate
    ev("switchTab('mobility')"); r = ev("""() => { const it = mobAllItems().find(i => i.mode === 'time' && exImgSrc(i.name)); if (!it) return null; mobTimerStart ? mobTimerStart(it.id) : 0; const q = $('mobTImg'), t = $('mobTimer'); return q ? [q.getBoundingClientRect().width, t.scrollHeight <= t.clientHeight + 1] : 'yok'; }"""); check(r is None or r[0] >= 145, "küçük iPhone'da esneme resmi en az 145 px %s" % r); pg.context.close()
    pg = ac(320, 640, "en"); ev = pg.evaluate
    ev("switchTab('gym'); startWorkout(); toggleSetDone(0, 0)"); check(ev(WIDE) and ev("[...$('restAsk').querySelectorAll('.eff-btn')].every(b => b.scrollWidth <= b.clientWidth + 1)"), "320 px İngilizce: soru düğmeleri sığar"); pg.context.close()
    # ---- Animasyon açıkken: çıkışlar yalnız görüntü, kod anında kapanır
    cx = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", has_touch=True); cx.add_init_script(TEST_INIT.replace("AYK_NO_ANIM = true", "AYK_NO_ANIM = false").replace("AYK_NO_ANIM=true", "AYK_NO_ANIM=false")); pg = cx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8880/index.html"); pg.wait_for_function("window.aykBooted === true"); ev = pg.evaluate; pg.wait_for_timeout(200)
    check(ev("animOK()"), "animasyon açık")
    ev("switchTab('gym'); startWorkout(); openExSheet(0)"); pg.wait_for_timeout(420)
    r = ev("() => { const m = $('exSheet'); closeModal('exSheet'); return [m.classList.contains('hidden'), m.classList.contains('ayk-out'), m.inert, getComputedStyle(m).display, toastOverlayOpen()]; }"); check(r == [True, True, True, "flex", False], "pencere kodda hemen kapalı, görüntüsü iner %s" % r)
    pg.wait_for_timeout(320); r = ev("[$('exSheet').className.includes('ayk-out'), $('exSheet').inert, getComputedStyle($('exSheet')).display, $('exSheet').getAttribute('style') || '', $('exSheet').firstElementChild.getAnimations().length]"); check(r == [False, False, "none", "", 0], "çıkış bitince iz kalmaz %s" % r)
    r = ev("() => { openExSheet(0); closeModal('exSheet'); openExSheet(1); const m = $('exSheet'); return [m.classList.contains('hidden'), m.inert, m.classList.contains('ayk-out')]; }"); check(r == [False, False, False], "kapanırken yeniden açılan pencere kullanılabilir %s" % r)
    pg.wait_for_timeout(400); check(ev("getComputedStyle($('exSheet')).display") == "flex" and not ev("$('exSheet').inert"), "eski çıkış yeni pencereyi kapatmaz")
    r = ev("() => { closeModal('exSheet'); void uiAsk({ title: 'x' }); return [$('exSheet').classList.contains('ayk-out'), $('uiDialog').classList.contains('hidden')]; }"); check(r == [False, False], "pencereden pencereye geçişte eskisi hemen kalkar"); ev("uiDialogDone(false)")
    ev("toggleSetDone(0, 0)"); pg.wait_for_timeout(300); ev("restSkip()"); r = ev("[$('restPill').classList.contains('hidden'), document.querySelectorAll('#restPill').length]"); check(r == [True, 2], "dinlenme çubuğu kayarak gider %s" % r); pg.wait_for_timeout(260); check(ev("document.querySelectorAll('#restPill').length") == 1, "kopyası kalkar")
    ev("snapshot(); offerUndo('Silindi')"); r = ev("() => { const b = document.querySelector('#toastWrap [data-undo] button'); b.click(); return document.querySelectorAll('#toastWrap [data-undo]').length; }"); check(r == 0, "Geri al'a basılan bildirim bir daha basılamaz"); pg.wait_for_timeout(220); check(ev("[...$('toastWrap').children].every(x => !x.dataset.out)"), "giden bildirim kalktı")
    ev("openAra()"); ev("araCancel()"); check(not ev("araIsOpen()"), "arama hemen kapalı"); ev("openAra()"); pg.wait_for_timeout(260); check(ev("araIsOpen() && $('araBody').innerHTML.length > 100 && !$('araPage').inert"), "kapanırken yeniden açılan arama dolu"); ev("closeAra()")
    check(ev("() => { openProfile(); return navOnTop(); }") is False, "kayarak gelen Profil'de cam menü hemen gizlenir"); pg.wait_for_timeout(360)
    r = ev("() => { closeProfile(); return navOnTop(); }"); check(r is False, "Profil giderken cam menü üstüne binmez"); pg.wait_for_timeout(300); check(ev("navOnTop()"), "gidince menü geri gelir")
    ev("openProfile(); closeProfile()"); pg.wait_for_timeout(300); check(ev("getComputedStyle($('profilePage')).display") == "none", "Profil kapandı")
    ev("switchTab('nutrition'); setNutriView('today'); setNutriView('foods')"); check(pg.locator("#nutriNav .ayk-line").count() == 1, "alt sekme çizgisi kayar"); pg.wait_for_timeout(330); check(pg.locator(".ayk-line, .ayk-lined").count() == 0, "çizgi yerine oturur")
    cx.close()
    check(errs == [], "sayfa hatası yok %s" % errs[:3])
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
