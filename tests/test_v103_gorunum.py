# v103: görünüm, haftalık bütçe ve boş durumlar
import os, sys, subprocess
from ortak_tohum import TEST_INIT
from playwright.sync_api import sync_playwright

PORT = 8881
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    cx = b.new_context(viewport={"width": 320, "height": 568}, locale="tr-TR", has_touch=True, color_scheme="dark")
    cx.add_init_script(TEST_INIT)
    pg = cx.new_page(); pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.set_fixed_time("2026-12-27T12:00:00")
    pg.goto(f"http://127.0.0.1:{PORT}/index.html")
    pg.wait_for_function("window.aykBooted === true")
    ev = pg.evaluate

    # 37: Pazar, gerçek boş başlangıç. İlk kayıttan önceki günler eksik sayılmaz.
    ev("delete window.AYK_TEST_SEED; state = freshState(); state.settings.onboarded = true; switchTab('nutrition'); setNutriView('history')")
    target = ev("getTargets().calTarget")
    w = ev("weekStats()")
    check(w["daysLeft"] == 1 and w["missing"] == w["taken"] == 0 and w["total"] == target > 0
          and "Kaydı olmayan" not in pg.inner_text("#weekBudget"), f"37 Pazar, yalnız bugünün hedefi {w}")
    ev("""state.dailyLogs = {
      '2026-12-23': {kcal:2490, calTarget:2478, eatenKcal:0, mealsDone:0},
      '2026-12-24': {water:2},
      '2026-12-25': {kcal:2400, eatenKcal:2300, mealsDone:1, calTarget:2478},
      '2026-12-26': {kcal:3100, calTarget:2478}
    }; renderAll()""")
    w = ev("weekStats()")
    check(w["total"] == 3 * 2478 + target and w["taken"] == 7890 and w["missing"] == 1
          and "Kaydı olmayan 1 gün" in pg.inner_text("#weekBudget"), "37 plan, yenen ve yalnız su kaydı")
    ev("state.dailyLogs['2026-12-10'] = {kcal:1200}; setLang('en')")
    check("3 days with no entries" in pg.inner_text("#weekBudget"), "37 önceki haftadan kaydı olan kullanıcı")
    ev("setLang('tr')")
    for day, cls, color in [(23, "ok", "accent"), (25, "near", "k"), (26, "far", "over"), (27, "today", "accent")]:
        key = f"2026-12-{day}"
        card = pg.locator(f'[data-history-day="{key}"]')
        check(pg.get_attribute(f'[data-heat="{key}"]', "data-cls") == cls
              and f"var(--n-{color})" in card.locator(".n-bar-bg > div").get_attribute("style")
              and card.locator(".t-display.n-over").count() == int(cls == "far"), f"38 takvim ve kart {cls}")

    # 39: yalnız adla kayıt yapılmaz, yalnız kalori kabul edilir.
    ev("openCustomFoodModal(); cfSetKind('drink'); cfSetKind('food')")
    empty = "['cfK','cfP','cfC','cfF'].every(id => !$(id).value)"
    check(ev(empty), "39 tür değişince değerler boş")
    pg.fill("#cfName", "Deneme")
    pg.click("#customFoodModal [onclick='saveCustomFood()']")
    check("Değer eksik" in pg.inner_text("#uiDialog") and ev("!Object.keys(state.customFoods).length"), "39 ad tek başına yetmez")
    pg.click("#uiDlgOk"); pg.fill("#cfK", "175")
    # 41: iPhone'da klavye açıldığında kalan görünür alanı taklit et.
    check(ev("""() => {
      const root = document.documentElement, save = document.querySelector("#customFoodModal [onclick='saveCustomFood()']");
      root.style.setProperty('--kb-h','300px'); root.style.setProperty('--kb-bot','268px'); root.classList.add('kb-open');
      $('cfK').scrollIntoView({block:'center'});
      const r = save.getBoundingClientRect(), field = $('cfK').getBoundingClientRect();
      return r.bottom <= 300 && field.height >= 48 && field.bottom <= r.top && field.top >= 0;
    }"""), "41 klavye açıkken kalori ve Kaydet görünür")
    pg.click("#customFoodModal [onclick='saveCustomFood()']")
    ev("document.documentElement.classList.remove('kb-open')")
    check(ev("Object.values(state.customFoods).map(f => [f.kcal, f.p, f.c, f.f])") == [[1.75, 0, 0, 0]], "39 yalnız kalori")
    ev("cfKindNext = 'drink'; openCustomFoodModal()")
    check(ev(empty) and pg.input_value("#cfDef") == "250", "39 içecek makroları boş, 250 ml")
    ev("closeModal('customFoodModal')")

    # 43, 49, 50, 54: 13 ana set + 1 yardımcı set
    ev("""state.workoutLogs = [{id:'log', ts:Date.now(), dayName:'Alt Vücut', durationMin:125, volume:12503, sets:14, prs:2, cardioMin:20}];
      state.exerciseHistory = {};
      for (const [name, muscle, n] of [['Leg Curl','Arka Bacak & Kalça',13],['Squat','Ön Bacak',1]]) {
        state.exerciseHistory[exKey(name)] = [{name, muscle, ts:Date.now(), logId:'log', kind:'weight',
          sets:Array.from({length:n}, () => ({kg:102.5, reps:8}))}];
      }
      switchTab('progress'); setProgressView('guc')""")
    for lang in ("tr", "en"):
        ev("l => setLang(l)", lang)
        for width in (320, 390):
            pg.set_viewport_size({"width": width, "height": 640})
            check(ev("""() => { const rows = [...document.querySelectorAll('#pMuscles .p-bl')];
              return rows.some(r => r.querySelector('b').textContent === fmtNum(13.5)) &&
                rows.every(r => [...r.children].every(el => el.scrollWidth <= el.clientWidth + 1)); }"""), f"43 kas adı ve sayı sığıyor {lang} {width}")
    ev("setLang('tr'); switchTab('gym'); setGymView('history'); openWorkoutCalendar()")
    for width in (320, 360, 375, 390):
        pg.set_viewport_size({"width": width, "height": 640})
        check(ev("""() => { const days = [...document.querySelectorAll('[data-cal-day]')];
          return days.length >= 28 && days.every(d => d.offsetHeight >= 44 && d.getBoundingClientRect().right <= innerWidth); }"""),
              f"50 pazar dahil bütün günler görünür {width}")
    pg.set_viewport_size({"width": 320, "height": 568})
    ev("closeModal('calModal'); openEditLog(0)")
    check(ev("""() => { const el = document.querySelector('[data-el-in="0-0-kg"]');
        return el && el.value === '102,5' && el.scrollWidth <= el.clientWidth + 1; }"""), "54 102,5 kg kutuya sığıyor")
    ev("""closeModal('editLogModal'); activeDay().exercises = [exFromLibrary('Barbell Bench Press')];
          openPlateTool(0); $('ptKg').value = '102,5'; renderPlateTool()""")
    check("92,5 kg × 1" in pg.inner_text("#ptOut") and ev("""[...$('ptOut').querySelectorAll('.grid > span')].every(s => s.scrollWidth <= s.clientWidth + 1)"""), "54 plaka satırları")
    ev("closeModal('chartModal'); setLang('en')")
    check(ev("warmupSets(125,20).some(x=>x.label==='40%') && warmupLevels([10,20,30],40)[0].label==='50%'"), "54 İngilizce yüzde")

    for lang, units in (("tr","metric"), ("en","imperial")):
        ev("([l,u]) => { setLang(l); setUnits(u); }", [lang, units])
        for tpl, size in (("map","story"), ("map","post"), ("list","story"), ("photo","story")):
            # Gerçek tuvale yazılan metinleri yakala, ölçüm işlevini değiştirme.
            missing = ev("""async ([tpl, size]) => {
              const log = state.workoutLogs[0], drawn = [], proto = CanvasRenderingContext2D.prototype, orig = proto.fillText;
              proto.fillText = function(s,...args) { drawn.push(s); return orig.call(this,s,...args); };
              try { await buildShareCanvas(log, {tpl, size}); } finally { proto.fillText = orig; }
              return shareVisStats(shareData(log), {}).filter(s => !drawn.includes(s.value)).map(s => s.value);
            }""", [tpl, size])
            check(not missing, f"49 tam istatistikler {lang} {tpl} {size} {missing}")

    ev("setLang('tr'); activeDay().exercises = []; setGymView('program')")
    check(ev("estimateMinutes(activeDay())") == 0 and "~5 dk" not in pg.inner_text("#gymRoot"), "56 boş günün süresi yok")
    ev("""state.mobilityRoutine.routines = [{id:'r', name:'Test', items:[]}];
          switchTab('mobility'); mobOpenRoutine('r')""")
    pg.click("#mobList button")
    check(pg.is_visible("#mobAdd") and ev("mobUI.edit"), "56 boş rutinden eklemeye geçiş")
    pg.click("#mobAddClose")
    check(pg.locator("#mobCopyRoutine, #mobResetBtn").count() == 0 and "Sıralamak" not in pg.inner_text("#mobRoutine"), "56 boş düzenleme")
    pg.click("#mobAddBtn"); pg.locator("[data-mob-add]").first.click()
    ev("state.mobilityLog = {'2026-12-11':['Test']}; mobItems()[0].done = true")
    check(ev("[Object.keys(progMobDays()).length, recapData('month').mob]") == [2, 2], "58 bugünkü tik özette")
    ev("state.mobilityLog[logicalToday()] = ['Test']")
    check(ev("recapData('month').mob") == 2, "58 bugün iki kere sayılmaz")
    check(not errs, f"sayfa hatası yok {errs[:3]}")
    b.close()
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails))
sys.exit(1 if fails else 0)
