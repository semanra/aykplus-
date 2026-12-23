# v96: ekran klavyesi (sahte visualViewport ile) ve besin arama kipi / tek dokunuşla ekleme
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(REPO, "tests", "shots"); os.makedirs(SHOTS, exist_ok=True)
PORT = 8853
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
# iPhone gibi: yerleşim 844 kalır, görünen alan küçülür; __kb(yükseklik, üst kayma)
VV = """(() => { const v = new EventTarget(); v.height = 844; v.width = 390; v.offsetTop = 0; v.offsetLeft = 0; v.pageTop = 0; v.scale = 1;
  Object.defineProperty(window, 'visualViewport', { value: v, configurable: true });
  window.__kb = (h, top = 0) => { v.height = h; v.offsetTop = top; v.dispatchEvent(new Event('resize')); v.dispatchEvent(new Event('scroll')); }; })();"""
cls = lambda pg: pg.evaluate("document.documentElement.className.split(' ').filter(c => c.startsWith('kb-')).sort().join(' ')")
vis = lambda pg, s: pg.evaluate("s => { const e = document.querySelector(s), c = getComputedStyle(e); return c.visibility !== 'hidden' && c.display !== 'none' }", s)
def raf(pg): pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, service_workers="block")
    c.add_init_script(TEST_INIT); c.add_init_script(VV)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true")
    # ===== antrenman =====
    pg.evaluate("() => { state.settings.swipeHint = true; state.gymActive = true; state.gymView = 'today'; switchTab('gym'); startTimer(90, 'Dinlenme • x'); }")
    pg.locator("[data-fk='w-0-1-kg']").tap()
    check(cls(pg) == "kb-soon" and not vis(pg, ".bottom-nav"), "kutuya dokununca alt sekmeler hemen çekilir")
    pg.evaluate("__kb(508, 180)"); raf(pg)
    check(cls(pg) == "kb-open kb-soon", "klavye algılandı: " + cls(pg))
    r = pg.evaluate("(() => { const p = $('restPillInner').getBoundingClientRect(); return { b: p.bottom, t: p.top } })()")
    check(600 < r["b"] <= 688, f"dinlenme sayacı klavyenin hemen üstünde: {r}")
    check(pg.evaluate("getComputedStyle($('kbShade')).display + getComputedStyle($('kbShade')).top") == "block180px", "saat satırının altı kapalı")
    pg.wait_for_timeout(150)
    r = pg.evaluate("(() => { const e = document.activeElement.getBoundingClientRect(), p = $('restPillInner').getBoundingClientRect(); return { t: e.top, b: e.bottom, pill: p.top } })()")
    check(r["t"] >= 240 and r["b"] <= r["pill"], f"yazılan kutu görünür alanda, sayacın altında değil: {r}")
    pg.locator("[data-fk='w-0-1-reps']").tap(); pg.wait_for_timeout(120)
    check(cls(pg) == "kb-open kb-soon", "kutudan kutuya geçişte sekmeler yanıp sönmez")
    pg.evaluate("document.activeElement.blur(); __kb(844, 40)")   # iOS 26: offsetTop sıfırlanmıyor
    pg.wait_for_function("!document.documentElement.className.includes('kb-')"); raf(pg)
    check(vis(pg, ".bottom-nav") and pg.evaluate("document.documentElement.style.getPropertyValue('--kb-top')") == "", "klavye kapanınca her şey eski yerinde")
    pg.evaluate("stopTimer()")
    # Safari adres çubuğu (küçük değişim) klavye sayılmaz
    pg.locator("[data-fk='w-0-1-reps']").tap(); pg.evaluate("__kb(770, 0)"); raf(pg)
    check("kb-open" not in cls(pg), "74 px'lik değişim klavye değil")
    pg.wait_for_function("!document.documentElement.className.includes('kb-')", timeout=3000)
    check(vis(pg, ".bottom-nav"), "klavye çıkmazsa (fiziksel klavye) sekmeler geri gelir")
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(120)
    pg.locator("[data-fk='w-0-1-kg']").tap()
    check(cls(pg) == "", "fiziksel klavye hatırlanır, sekmeler artık hiç oynamaz")
    pg.evaluate("__kb(508, 0)"); raf(pg); check("kb-open" in cls(pg), "sonra ekran klavyesi çıkarsa yine algılanır")
    pg.evaluate("__kb(844, 0); document.activeElement.blur()"); pg.wait_for_timeout(150)
    # ===== pencereler =====
    for name, op, sel in [("hareket düzenle", "openEditExercise(0)", "#exRest"), ("seçici", "openExercisePicker()", "#pickerSearch"), ("özel besin", "openCustomFoodModal()", "#cfF"), ("ad sorma", "void uiAsk({ title: 'a', input: { value: 'x' } })", "#uiDlgInput")]:
        pg.evaluate(op); pg.focus(sel); pg.evaluate("__kb(508, 200)"); raf(pg); pg.wait_for_timeout(140)
        r = pg.evaluate("""s => { const e = document.querySelector(s), ov = e.closest('.fixed'), box = ov.firstElementChild.getBoundingClientRect(), i = e.getBoundingClientRect(); return { top: box.top, bot: box.bottom, it: i.top, ib: i.bottom } }""", sel)
        check(r["top"] >= 199 and r["bot"] <= 709 and r["it"] >= 199 and r["ib"] <= 709, f"{name}: pencere ve kutu klavyenin üstünde {r}")
        if name == "seçici": pg.screenshot(path=os.path.join(SHOTS, "v96-klavye-secici.png"))
        pg.evaluate("__kb(844, 0); document.activeElement.blur(); document.querySelectorAll('.fixed.inset-0.flex').forEach(m => { if (m.id === 'uiDialog') uiDialogDone(false); else closeModal(m.id) })"); pg.wait_for_timeout(130)
    # sabit Kaydet çubuğu yazılan kutuyu örtmez (koordinat değil, gerçekten görünen öğe)
    GOR = "s => { const e = document.querySelector(s), r = e.getBoundingClientRect(); return [r.top + 3, r.bottom - 3].every(y => { const x = document.elementFromPoint(r.left + r.width / 2, y); return x === e || e.contains(x); }) }"
    pg.evaluate("activeDay().exercises[0].equip = 'stack'; openEditExercise(0)")
    for sel in ["#exRest", "#exLvStart", "#exLvStep", "#exLvAddon"]:
        pg.evaluate("$('exerciseModal').querySelectorAll('*').forEach(x => { x.scrollTop = 0 })"); pg.focus(sel); pg.evaluate("__kb(508, 0)"); raf(pg)
        try: pg.wait_for_function(GOR, arg=sel, timeout=2000); ok = True
        except Exception: ok = False
        check(ok, f"hareket düzenle {sel}: Kaydet çubuğunun altında kalmaz")
    pg.evaluate("__kb(844, 0); document.activeElement.blur(); closeModal('exerciseModal'); delete activeDay().exercises[0].equip; renderAll()"); pg.wait_for_timeout(130)
    # Profil
    pg.evaluate("openProfile()"); pg.focus("#manF" if pg.locator("#manF").is_visible() else "#setBf"); pg.evaluate("__kb(508, 100)"); raf(pg); pg.wait_for_timeout(140)
    r = pg.evaluate("(() => { const p = $('profilePage').getBoundingClientRect(), i = document.activeElement.getBoundingClientRect(); return { pb: p.bottom, it: i.top, ib: i.bottom } })()")
    check(abs(r["pb"] - 608) < 2 and r["ib"] <= 608 and r["it"] >= 100, f"Profil: kutu görünür {r}")
    pg.evaluate("__kb(844, 0); document.activeElement.blur(); closeProfile()"); pg.wait_for_timeout(130)
    # "Bitti" tuşu
    pg.evaluate("switchTab('nutrition'); goAddFood(0)")
    pg.focus("#foodSearch"); pg.keyboard.press("Enter")
    check(pg.evaluate("document.activeElement.id") != "foodSearch", "Ara / Bitti tuşu klavyeyi kapatır"); pg.wait_for_timeout(120)

    # ===== besin arama kipi =====
    pg.evaluate("window.scrollTo(0, 300)")
    pg.focus("#foodSearch"); raf(pg)
    r = pg.evaluate("({ y: $('foodSearch').getBoundingClientRect().bottom, l: document.querySelector('#foodList [data-food]').getBoundingClientRect().top, head: $('foodHead').offsetHeight, cats: $('foodCats').offsetHeight, q: !!document.querySelector('[data-food-quick]'), sy: scrollY })")
    check(r["y"] < 280 and r["l"] < 330 and not r["head"] and not r["cats"] and r["q"] and r["sy"] == 0, f"dokununca kutu üstte, son/sık eklenenler hemen altında: {r}")
    pg.keyboard.type("yulaf"); pg.wait_for_function("document.querySelector('#foodList').textContent.includes('Yulaf')")
    n = pg.evaluate("[...document.querySelectorAll('#foodList [data-food]')].filter(e => e.getBoundingClientRect().bottom < 508).length")
    check(n >= 2, f"klavye üstünde görünen sonuç: {n}")
    check(pg.locator("#foodSearchX").is_visible() and not pg.locator("#foodSearchBc").is_visible(), "yazı varken temizle düğmesi")
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(120)
    check(pg.locator("#foodCats").is_visible() and not pg.locator("#foodHead").is_visible(), "klavye kapanınca kategori ve süzgeçler geri gelir")
    pg.click("#foodSearchX")
    check(pg.input_value("#foodSearch") == "" and pg.evaluate("document.activeElement.id") == "foodSearch", "temizle: kutu boş, yazmaya devam")
    # tek dokunuşla ekleme
    fid = pg.evaluate("document.querySelector('#foodList [data-food]:nth-of-type(3)').dataset.food")
    before = pg.evaluate("JSON.stringify([state.dayPlan, state.meals])"); n0 = pg.evaluate("dayMeals()[0].items.length")
    order = pg.evaluate("[...document.querySelectorAll('#foodList [data-food]')].map(e => e.dataset.food)")
    menu0 = pg.evaluate("JSON.stringify(state.meals)")
    amt = pg.evaluate("id => foodQuickAmt(id, getFoodDB()[id])", fid); was = pg.evaluate("id => (dayMeals()[0].items.find(i => i.foodId === id) || { amount: 0 }).amount", fid)
    pg.click(f"#foodList [data-food='{fid}'] [data-food-plus]")
    now = pg.evaluate("id => (dayMeals()[0].items.find(i => i.foodId === id) || { amount: 0 }).amount", fid)
    check(abs(now - was - amt) < 0.11 and pg.evaluate("JSON.stringify(state.meals)") == menu0, f"+ tek dokunuşla {amt} ekledi, menü değişmedi")
    check(pg.locator(f"#foodList [data-food='{fid}'] .fq-ok").count() == 1, "düğme ✓ gösterir")
    pg.evaluate("id => quickAddFood(id)", fid)
    check(pg.evaluate("id => dayMeals()[0].items.find(i => i.foodId === id).amount", fid) == now, "çift dokunma iki kez eklemez")
    check(pg.evaluate("[...document.querySelectorAll('#foodList [data-food]')].map(e => e.dataset.food)") == order, "ekleyince liste parmağın altında yer değiştirmez")
    pg.locator(".toast-wrap button", has_text="Geri al").last.click()
    check(pg.evaluate("dayMeals()[0].items.length") == n0 and abs(pg.evaluate("id => (dayMeals()[0].items.find(i => i.foodId === id) || { amount: 0 }).amount", fid) - was) < 0.01, "Geri al eklenen besini çıkarır")
    # satıra dokununca eski miktar kartı
    pg.click(f"#foodList [data-food='{fid}'] button >> nth=0")
    check(pg.locator("#foodSelCard").is_visible() and pg.evaluate("document.activeElement.id") != "foodSearch", "satıra dokununca miktar kartı açılır, klavye iner")
    v0 = pg.input_value("#foodAmt"); pg.locator("#foodAmt").tap()
    pg.evaluate("__kb(508, 0)"); raf(pg)
    try: pg.wait_for_function("(() => { const a = $('foodAmt').getBoundingClientRect(), b = $('foodAddBtn').getBoundingClientRect(); return a.top >= 0 && b.bottom <= 508 })()", timeout=2000); ok = True
    except Exception: ok = False
    check(ok, "miktar yazarken 'Öğüne ekle' de klavyenin üstünde"); pg.evaluate("__kb(844, 0)")
    check(pg.input_value("#foodAmt") == "" and pg.get_attribute("#foodAmt", "placeholder") == v0, "miktar kutusunda eski değer silik")
    pg.keyboard.type("5"); pg.keyboard.press("Backspace"); pg.evaluate("document.activeElement.blur()")
    check(pg.input_value("#foodAmt") == v0 and pg.evaluate("fmtNum(foodUI.amt)") == v0 and pg.locator("#foodAddBtn").is_enabled(), "yazıp silince eski miktara ve hesaba döner")
    pg.evaluate("setNutriView('today'); goAddFood(0)"); pg.wait_for_timeout(100)
    check(pg.locator("#foodHead").is_visible() and pg.evaluate("$('nvFoods').className").find("fs-") < 0, "ekrana yeniden girince normal düzen")
    pg.evaluate("setNutriView('today')")
    a = pg.locator("[data-fk^='damt-']").first
    if a.count() and a.is_visible():
        n1 = pg.evaluate("dayMeals().reduce((a, m) => a + m.items.length, 0)"); a.tap(); pg.evaluate("document.activeElement.blur()")
        check(pg.evaluate("dayMeals().reduce((a, m) => a + m.items.length, 0)") == n1, "bugünkü miktar kutusuna dokunup çıkmak besini silmez")
    # ===== inceleme: yazıp hemen başka düğmeye dokunma (iki yol: animasyonsuz ve animasyonlu) =====
    IT = "dayMeals()[0].items.map(i => [i.foodId, i.amount])"
    for anim in (False, True):
        pg.evaluate("a => { window.AYK_NO_ANIM = !a; syncAnimClass(); document.getElementById('toastWrap').innerHTML = ''; state.dayPlan = null; const c = ensureDayCopy(); c[0].items = c[0].items.concat(c[1].items).filter((x, i, l) => x.foodId && l.findIndex(y => y.foodId === x.foodId) === i).slice(0, 3); setNutriView('today'); renderAll(); openEditMeals.add(dayMeals()[0].id); renderAll(); }", anim)
        a = pg.evaluate(IT)
        inp = pg.locator("[onchange^='daySetAmount(0, 0']"); inp.tap(); pg.keyboard.type("0")
        pg.evaluate("document.querySelector(\"[onclick='dayChangeAmount(0, 0, 1)']\").click()")
        check(len(a) == 3 and pg.evaluate(IT) == a[1:], f"0 yazıp +'ya basmak başka besini değiştirmez (animasyon {anim})")
        inp = pg.locator("[onchange^='daySetAmount(0, 0']"); inp.tap(); pg.keyboard.type("7")
        pg.evaluate("document.querySelector(\"[onclick='dayRemoveItem(0, 1)']\").click()")
        pg.wait_for_function("dayMeals()[0].items.length === 1", timeout=3000)
        check(pg.evaluate("[dayMeals()[0].items[0].foodId, fmtNum(effAmount(dayMeals()[0].items[0]))]") == [a[1][0], "7"], f"miktar yazıp başka besini silmek yazılanı kaybetmez (animasyon {anim})")
    # ===== veri bekçisi bulguları =====
    pg.evaluate("window.AYK_NO_ANIM = true; syncAnimClass(); openEditMeals.clear(); setNutriView('today'); goAddFood(0)")
    pg.evaluate("$('foodSearch').focus()"); ids = pg.evaluate("[...document.querySelectorAll('#foodList [data-food]')].map(e => e.dataset.food).filter(i => !dayMeals()[0].items.some(x => x.foodId === i)).slice(0, 3)")
    say = lambda: pg.evaluate("ids => ids.map(i => dayMeals()[0].items.some(x => x.foodId === i))", ids)
    pg.evaluate("ids => { quickAddFood(ids[0]); quickAddFood(ids[1]); }", ids)
    check(say() == [True, True, False], f"iki farklı besine art arda + : ikisi de eklenir {say()}")
    pg.wait_for_function("undoBase !== ''"); pg.evaluate("id => { selectFood(id); addSelectedFood(); }", ids[2])
    check(say() == [True, True, True] and pg.locator(".toast-wrap button", has_text="Geri al").count() == 0, "+ sonrası kartla eklenen besini eski Geri al silemez")
    m = pg.evaluate("""() => { const o = []; dayMeals()[0].done = false; state.settings.eatHint = 0; for (let i = 0; i < 6; i++) { quickAddAt = 0; $('toastWrap').innerHTML = ''; quickAddFood(Object.keys(getFoodDB())[i]); o.push((n => !!n && n.innerText.includes('deyince sayılır') && n.scrollHeight <= n.clientHeight + 1)($('toastWrap').querySelector('.toast-note'))); } return o; }""")
    check(m == [True] * 5 + [False], f"'Yedim deyince sayılır' ilk 5 eklemede: {m}")
    # kutuya yazıp "yedim" tikine basma (iPhone: tik kutusu odağı almaz)
    pg.evaluate("() => { setNutriView('today'); dayMeals()[0].done = false; openEditMeals.add(dayMeals()[0].id); renderAll(); }")
    inp = pg.locator("[onchange^='daySetAmount(0, 0']"); inp.tap(); pg.keyboard.type("77")
    pg.evaluate("document.querySelector(\"[onchange='toggleMealDone(0)']\").click()")
    check(pg.evaluate("[fmtNum(effAmount(dayMeals()[0].items[0])), !!curMeals()[0].done || !!dayMeals()[0].done]") == ["77", True], "miktar yazıp hemen 'yedim': miktar da tik de kaydedilir")
    c.close(); b.close()
finally:
    srv.kill()
if errs: print("SAYFA HATALARI:", errs[:5])
print("SONUÇ:", "BAŞARISIZ " + str(fails) if fails or errs else "HEPSİ GEÇTİ")
sys.exit(1 if fails or errs else 0)
