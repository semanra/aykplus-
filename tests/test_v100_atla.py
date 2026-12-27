# v100: kurulumda "Atla", örnek hedef kartı ve kurulumu sonradan tamamlama.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT, SPLASH_OFF
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8871'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = "http://localhost:8871/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true")
S = "({ob: state.settings.onboarded, sk: state.settings.setupSkipped, w: state.weight, log: state.weightLogs.map(l => l.weight), sex: state.settings.sex, age: state.settings.age, h: state.settings.height, goal: state.settings.goal, tw: state.settings.targetWeight, act: state.settings.activity, meals: state.meals.length, days: state.workoutDays.map(d => d.name + ':' + d.exercises.length), mob: state.mobilityRoutine.routines.length, tab: state.activeTab})"
OUT = "document.getElementById('onboard').classList.contains('hidden')"
shots = os.environ.get("AYK_CEKIM")

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def fresh(loc="tr-TR", w=390, h=844, anim=False, scheme="dark"):
        ctx = b.new_context(locale=loc, color_scheme=scheme, viewport={"width": w, "height": h})
        ctx.add_init_script(SPLASH_OFF + (";window.AYK_NO_ANIM = false;" if anim else ""))
        pg = ctx.new_page(); pg.set_default_timeout(5000); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); boot(pg); return pg

    # 1. İlk ekranda atla
    pg = fresh()
    r = pg.evaluate("(() => { const a = document.getElementById('obSkip').getBoundingClientRect(); return [a.width, a.height, a.right <= innerWidth] })()")
    check(pg.inner_text("#obSkip") == "Atla" and r[0] >= 44 and r[1] >= 44 and r[2], "ilk ekranda Atla düğmesi, en az 44 px %s" % r)
    pg.click("#obSkip"); s = pg.evaluate(S)
    check(pg.evaluate(OUT) and s["ob"] is True and s["sk"] is True and s["tab"] == "nutrition", "Atla: uygulama açılır, kurulum bitmiş sayılır")
    check(s["w"] == 70 and s["log"] == [] and s["meals"] == 0 and s["days"] == ["1. Gün:0"] and s["mob"] == 0, "Atla: sahte tartı ve istenmemiş örnek içerik yok %s" % s)
    check(pg.is_visible("#setupCard") and "örnek değerler" in pg.inner_text("#setupCard"), "Bugün'de örnek hedef kartı")
    pg.evaluate("saveState()"); pg.reload(); boot(pg)
    check(pg.evaluate(OUT) and pg.is_visible("#setupCard"), "yeniden açınca kurulum gelmez, kart durur")

    # 2. Sonradan tamamlama: Vazgeç hiçbir şey yazmaz
    pg.evaluate("state.meals = [{id:'m1', name:'Kahvaltı', items:[]}]; renderAll()")
    before = pg.evaluate("JSON.stringify([state.settings, state.weight, state.weightLogs, state.meals])")
    pg.click("#setupGo")
    check(pg.get_attribute("#onboard", "data-step") == "2" and pg.inner_text("#obSkip") == "Vazgeç" and pg.locator(".ob-dot").count() == 4, "Bilgilerimi gir: yalnız sorular (4 adım), Vazgeç")
    pg.evaluate("renderAll()"); check(not pg.evaluate(OUT), "arkadaki çizim pencereyi kapatmaz")
    check(pg.locator("#obUnits").count() == 0, "sonradan tamamlarken birim değişmez (Profil'den değişir)"); pg.click("#obSexFemale"); pg.click("#obSkip")
    check(pg.evaluate(OUT) and pg.evaluate("JSON.stringify([state.settings, state.weight, state.weightLogs, state.meals])") == before, "Vazgeç: kayıt birebir aynı")
    # tamamla: eski tartı silinmez
    pg.evaluate("state.weightLogs = [{date: '1 Oca', weight: 74, ts: Date.now() - 5 * 86400000}]; state.weight = 74; renderAll()")
    pg.click("#setupGo"); check(pg.input_value("#obWeight") == "74", "bilinen kilo hazır gelir")
    pg.click("#obSexFemale"); pg.fill("#obAge", "34"); pg.fill("#obHeight", "165"); pg.fill("#obWeight", "72,5"); pg.click("#obNext")
    pg.click("#obGoalLose"); pg.fill("#obTarget", "65"); pg.click("#obNext"); pg.click("#obActLow"); pg.click("#obNext")
    check(pg.get_attribute("#onboard", "data-step") == "7" and pg.inner_text("#obFinish") == "Kaydet", "son adım özet, düğme Kaydet")
    kcal = pg.inner_text(".ob-sum-kcal b"); pg.click("#obFinish"); s = pg.evaluate(S)
    check(s["sk"] is False and s["log"] == [74, 72.5] and s["w"] == 72.5 and s["sex"] == "female" and s["age"] == 34 and s["goal"] == "lose" and s["tw"] == 65 and s["meals"] == 1, "tamamlandı: değerler yazıldı, tartı ve menü korundu %s" % s)
    check(not pg.is_visible("#setupCard") and pg.evaluate("fmtInt((state.dayType = 'train', getTargets().calTarget))") == kcal, "kart kalktı, hedef özettekiyle aynı")
    pg.context.close()

    # 3. Yarıda atla: yazılmış geçerli bilgi kalır, geçersiz olan alınmaz
    pg = fresh()
    pg.click("#obStart"); pg.click("#obSexFemale"); pg.fill("#obAge", "8"); pg.fill("#obHeight", "165"); pg.fill("#obWeight", "72,5"); pg.click("#obSkip"); s = pg.evaluate(S)
    check(s["sex"] == "female" and s["h"] == 165 and s["w"] == 72.5 and s["tw"] == 72.5 and s["log"] == [72.5] and s["age"] == 30 and s["sk"] is True, "yarıda: geçerli olan yazıldı, yaş 8 alınmadı %s" % s)
    # Profil'den girince kart kalkar
    pg.evaluate("openProfile(); document.getElementById('setAge').value = '34'; applyProfileFields()")
    check(pg.evaluate("[state.settings.setupSkipped, state.settings.setupMiss, state.settings.age]") == [False, [], 34], "eksik kalan tek bilgi Profil'den girilince kart kalkar")
    pg.context.close()
    # 4. Hedefler tam girildiyse kart çıkmaz
    pg = fresh()
    pg.click("#obStart"); pg.click("#obSexMale"); pg.fill("#obAge", "28"); pg.fill("#obHeight", "180"); pg.fill("#obWeight", "80"); pg.click("#obNext")
    pg.click("#obGoalKeep"); pg.click("#obNext"); pg.click("#obActMid"); pg.click("#obNext"); pg.click("#obSkip"); s = pg.evaluate(S)
    check(s["sk"] is False and s["age"] == 28 and s["act"] == "mid" and s["log"] == [80] and s["meals"] == 0, "5. adımda atla: hedefler gerçek, kart yok %s" % s)
    pg.context.close()
    # Yalnız yaş girilince cinsiyet ve boy hâlâ örnektir: kart durur, hepsi girilince kalkar
    pg = fresh(); pg.click("#obSkip")
    P = "(a => { if (!profileIsOpen()) openProfile(); for (const [i, v] of a) document.getElementById(i).value = v; applyProfileFields(); return [state.settings.setupSkipped, state.settings.setupMiss]; })"
    check(pg.evaluate(P + "([['setAge', '41']])") == [True, ["sex", "height", "weight"]], "yalnız yaş: kart durur")
    check(pg.evaluate(P + "([['setHeight', '182'], ['setSex', 'female']])") == [True, ["weight"]], "kilo hâlâ örnek")
    pg.evaluate("closeProfile(); state.weightLogs = [{ date: '1 Oca', weight: 81, ts: Date.now() }]; state.weight = 81; renderAll()")
    check(not pg.is_visible("#setupCard"), "tartı başka ekrandan girilince kart kalkar")
    check(pg.evaluate("[['x'], 5, undefined].map(m => normalizeState({ ...JSON.parse(JSON.stringify(state)), settings: { ...state.settings, setupSkipped: true, setupMiss: m } }).settings.setupMiss.length)") == [4, 4, 4], "bozuk liste: hepsi eksik sayılır")
    pg.context.close()
    # Dokunulmayan hazır kilo yeni tartı değildir; kullanıcının boş günleri silinmez; kaydetme geri alınır
    for u, w in (("metric", 79.832), ("imperial", 80)):
        pg = fresh(); pg.click("#obSkip")
        pg.evaluate("([u, w]) => { state.settings.units = u; state.weight = w; state.weightLogs = [{ date: '1 Oca', weight: w, ts: Date.now() - 5 * 864e5 }]; state.workoutDays = [{ id: 'a', name: 'Göğüs günüm', exercises: [] }, { id: 'b', name: 'Sırt günüm', exercises: [] }]; renderAll(); }", [u, w])
        once = pg.evaluate("JSON.stringify([state.settings, state.weight, state.weightLogs, state.workoutDays])")
        pg.click("#setupGo"); check(pg.locator(".ob-dot").count() == 4, u + ": kendi günleri varken örnek adımı yok")
        pg.click("#obSexFemale"); pg.fill("#obAge", "34")
        if u == "metric": pg.fill("#obHeight", "165")
        else: pg.fill("#obHeightFt", "5"); pg.fill("#obHeightIn", "5")
        pg.click("#obNext"); pg.click("#obGoalKeep"); pg.click("#obNext"); pg.click("#obActLow"); pg.click("#obNext"); pg.click("#obFinish"); s = pg.evaluate(S)
        check(s["w"] == w and s["log"] == [w] and s["tw"] == w and s["days"] == ["Göğüs günüm:0", "Sırt günüm:0"] and s["age"] == 34 and s["sk"] is False, "%s: dokunulmayan kilo aynen, günler duruyor %s" % (u, s))
        pg.click("#toastWrap [data-undo] button"); check(pg.evaluate("JSON.stringify([state.settings, state.weight, state.weightLogs, state.workoutDays])") == once and pg.is_visible("#setupCard"), u + ": kaydetme geri alınır")
        pg.context.close()
    # Bugünün planında yemek varsa örnek menü adımı gelmez
    pg = fresh(); pg.click("#obSkip"); pg.evaluate("state.dayPlan = { date: state.today, meals: [{ id: 'm', name: 'Öğün', items: [] }] }"); pg.click("#setupGo")
    check(pg.locator(".ob-dot").count() == 4, "bugünün planı varken örnek adımı yok"); pg.context.close()
    # 5 ft 18 in geçersizdir
    pg = fresh("en-US"); pg.evaluate("obPickUnits('imperial'); obGo(2)"); pg.fill("#obHeightFt", "5"); pg.fill("#obHeightIn", "18"); pg.click("#obSkip")
    check(pg.evaluate("[state.settings.height, state.settings.setupMiss.includes('height')]") == [170, True], "5 ft 18 in alınmaz"); pg.context.close()
    # 5. Kart kapatılır, geri alınır
    pg = fresh(); pg.click("#obSkip"); pg.click("#setupHide"); check(not pg.is_visible("#setupCard"), "kart kapatılır")
    pg.evaluate("doUndo()"); check(pg.is_visible("#setupCard"), "geri alınır")
    # boş uygulamada örnek adımları da gelir
    pg.click("#setupGo"); check(pg.locator(".ob-dot").count() == 6, "hiçbir şey yokken örnek içerik adımları da var"); pg.context.close()
    # 6. İngilizce + 320 px
    for loc, w, name in (("en-US", 320, "Skip"), ("tr-TR", 320, "Atla")):
        pg = fresh(loc, w, 568)
        for st in range(1, 8):
            pg.evaluate("n => { obDraft.weight = '80'; obDraft.age = '30'; obDraft.height = '180'; obDraft.heightFt = '5'; obDraft.goal = 'keep'; obDraft.act = 'mid'; obDraft.sex = 'male'; obDraft.exp = 'new'; obGo(n) }", st)
            o = pg.evaluate("(() => { const q = [...document.querySelectorAll('.ob-top > *')].filter(e => getComputedStyle(e).visibility !== 'hidden').map(e => e.getBoundingClientRect()); return q.every((r, i) => r.left >= 0 && r.right <= innerWidth && (!i || r.left >= q[i-1].right)) && document.documentElement.scrollWidth <= innerWidth })()")
            check(o and (st == 7 or pg.inner_text("#obSkip") == name) and pg.is_visible("#obSkip") == (st < 7), "%s %d px adım %d: başlık sığıyor" % (loc, w, st))
        pg.context.close()
    # 7. Animasyon: çift dokunuş zararsız, biter, ekran çalışır
    pg = fresh(anim=True); pg.click("#obSkip"); pg.click("#obSkip", force=True, no_wait_after=True)
    if shots:
        for i in range(8): pg.screenshot(path=os.path.join(shots, "anim%d.png" % i)); pg.wait_for_timeout(30)
    pg.wait_for_function(OUT, timeout=5000)
    check(pg.evaluate(S)["sk"] is True and pg.evaluate("!document.body.classList.contains('ob-open')"), "animasyonla atla: biter")
    pg.wait_for_timeout(600)
    pg.click("#setupGo"); pg.wait_for_timeout(500)
    check(pg.is_visible("#obSexMale") and pg.evaluate("getComputedStyle(document.getElementById('obBody')).opacity") == "1" and pg.evaluate("document.getElementById('onboard').getBoundingClientRect().top") == 0, "yeniden açılınca yerinde ve görünür")
    pg.context.close()
    if shots:
        for sch in ("dark", "light"):
            pg = fresh(scheme=sch); pg.screenshot(path=os.path.join(shots, "ob1-%s.png" % sch)); pg.click("#obStart"); pg.screenshot(path=os.path.join(shots, "ob2-%s.png" % sch))
            pg.click("#obSkip"); pg.screenshot(path=os.path.join(shots, "kart-%s.png" % sch)); pg.context.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok %s" % errs[:3])
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails))
sys.exit(1 if fails else 0)
