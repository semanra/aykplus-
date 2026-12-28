# v104: "Ne yedin?": öğün tek cümleyle yazılır; besin ve kalori yalnız listeden; emin olunmayan sorulur; eski kayıt bozulmaz
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOT = os.environ.get("AYK_SHOT")
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8887'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + str(label))
    if not cond: fails.append(label)
OKU = """s => { if (!ny) nyOpen(); ny.text = s; ny.pick = new Map(); ny.ask = new Set(); nyRead(); return ny.items.map(x => (x.id ? x.id + '=' + x.a.g + (x.a.src ? '*' : '') : x.ids.length ? '?' + x.ids[0] : 'yok:' + x.n)).join(' '); }"""
# cümle → beklenen (kimlik=miktar, * hazır miktar, ? sorulur)
TR = [("200 ml yarım yağlı süt", "u171267=200"), ("yarım kilo yoğurt", "u171284=500"), ("200 g balık", "?u175168"), ("1 adet pizza", "ince_pizza_dilim=0"), ("1 kutu kola (şekersiz)", "u175099=355"), ("yoğurt (200 g)", "u171284=200"), (".5 kg yoğurt", "u171284=500"),
      ("2 yumurta, 1 dilim ekmek, 200 g yoğurt, muz, peynir", "u173424=100 tr_beyaz_ekmek=1 u171284=200 u173944=118* ?tr_beyaz_peynir"),
      ("iki yumurta bir dilim ekmek yarım simit", "u173424=100 tr_beyaz_ekmek=1 tr_simit=0.5"), ("yumurta ekmek peynir zeytin", "u173424=50* tr_beyaz_ekmek=2* ?tr_beyaz_peynir zeytin=10*"),
      ("yoğurt 200 g, badem 10 tane", "u171284=200 u170567=0"), ("1,5 bardak süt ile 2 yemek kaşığı bal", "u171265=300 u169640=42"), ("bir buçuk lahmacun ve 1 ayran içtim", "tr_lahmacun=1.5 tr_ayran=1"),
      ("tantuni", "yok:tantuni"), ("200 g makarna", "?u169737"), ("1 ölçek protein tozu", "whey_shake=1"), ("tereyağı", "u173430=10*"), ("çiğ köfte", "?cig_kofte_durum"), ("1.500 g karpuz", "u167765=1500"), ("yüz elli gram yoğurt", "u171284=150"),
      ("1 pizza", "ince_pizza_dilim=0"), ("yarım ekmek", "tr_beyaz_ekmek=0"), ("½ avokado", "u171706=68"), ("ızgara somon 200 g", "u175168=200"), ("yumrta", "?u173424"), ("muz 2 yumurta 1 elma", "u173944=118* u173424=100 u171688=182"), ("kahvaltıda peynirli omlet yedim", "r_peynirli_omlet=200*"), ("yedim", ""), ("99999 g yoğurt", "u171284=0")]
EN = [("half an avocado", "u171706=68"), ("half a cup of milk", "u171265=122"), (".5 kg yogurt", "u171284=500"), ("one hundred and fifty grams of yogurt", "u171284=150"), ("1 and 1/2 cups milk", "u171265=366"), ("two and a quarter cups of milk", "u171265=549"), ("half fat milk 200 ml", "u171267=200"), ("1 can cola (sugar free)", "u175099=355"), ("200 g fish", "?u175168"), ("2 eggs and 1 banana", "u173424=100 u173944=118"),
      ("I had two eggs and a half avocado", "u173424=100 u171706=68"), ("one and a half cups of milk", "u171265=366"), ("2 slices of bread with butter", "tr_beyaz_ekmek=2 u173430=10*"), ("3 oz salmon", "?u175168"), ("a handful of almonds", "u170567=30*"), ("greek yogurt 200g", "u170903=200"), ("sushi", "yok:sushi"), ("fried egg", "u173423=46*")]
try:
  with sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch()
    def ac(lang="tr", w=390, tema="dark", ek=""):
        cx = b.new_context(viewport={"width": w, "height": 844}, locale="tr-TR", has_touch=True, color_scheme=tema); cx.add_init_script(TEST_INIT + ek)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8887/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => { setLang(l); return loadFoodsEn(); }", lang)
        pg.evaluate("state.nutriView = 'today'; switchTab('nutrition'); renderAll()"); return pg
    pg = ac(); ev = pg.evaluate
    for s, x in TR: r = ev(OKU, s); check(r == x, "%s → %s%s" % (s, r, "" if r == x else "   BEKLENEN " + x))
    ev("closeModal('yzModal')")
    # giriş: kalori kartının hemen altında, su kartının üstünde
    check(ev("nyBox.previousElementSibling.classList.contains('n-hero') && nyBox.getBoundingClientRect().height >= 44 && nyBox.compareDocumentPosition(waterCard) === 4"), "kutu kalori kartının altında")
    if SHOT: pg.screenshot(path=SHOT + "/ny-kutu.png")
    once = ev("[dayMeals().length, state.meals.length, nutritionTotals().cal]"); yenen = ev("parseInt(document.getElementById('mmEatenVal').textContent.replace(/\\D/g, ''))")
    pg.tap("#nyBox"); check(ev("document.activeElement.id") == "nyInp" and pg.is_disabled("#yzGo"), "pencere yazı kutusuyla açılır, boşken Kontrol et kapalı")
    pg.locator("#nyInp").press_sequentially("2 yumurta, 200 g yoğurt, muz, peynir", delay=5); pg.wait_for_function("document.querySelectorAll('.ny-chip').length === 4")
    check(pg.locator(".ny-chip.w").count() == 1 and "peynir: hangisi?" in pg.inner_text(".ny-chip.w") and ev("document.activeElement.id") == "nyInp", "yazarken etiketler çıkar, odak kutuda kalır")
    if SHOT: pg.screenshot(path=SHOT + "/ny-yaz.png")
    pg.tap("#yzGo"); check(pg.locator("[data-ny-ask]").count() == 1 and pg.locator("[data-ny-amt]").count() == 3 and ev("document.activeElement.id") != "nyInp", "önizleme: bir soru, üç besin")
    check(pg.locator("[data-ny-amt]").first.inner_text() == "118 g" and "varsayılan miktar" in pg.locator(".yz-it").first.inner_text() and "2 adet" in pg.inner_text(".yz-meal") and "100 g · 155 kcal" in pg.inner_text(".yz-meal"), "yazılmayan miktar başta ve işaretli; 2 adet = 100 g")
    if SHOT: pg.screenshot(path=SHOT + "/ny-on.png")
    pg.tap("#yzGo"); check(ev("!!ny") and ev("dayMeals().length") == once[0], "seçim yapılmadan eklenmez")
    pg.tap("[data-ny-o=tr_beyaz_peynir]"); check(pg.locator("[data-ny-ask]").count() == 0 and pg.locator("[data-ny-amt]").count() == 4, "peynir seçildi")
    pg.locator("[data-ny-food]", has_text="Beyaz Peynir").tap(); check(pg.locator("[data-ny-ask]").count() == 1, "besine dokununca seçim geri gelir"); pg.tap("[data-ny-o=tr_beyaz_peynir]")
    pg.locator("[data-ny-amt]", has_text="118 g").tap(); pg.fill("#uiDlgInput", "100,5"); pg.tap("#uiDlgOk"); pg.wait_for_function("document.querySelector('.yz-meal').textContent.includes('100,5 g')"); check(True, "miktar elle değişir")
    kc = ev("Math.round(nutritionTotals([{ items: nyItems() }]).cal)"); check(str(kc) == pg.inner_text("#nyKcal").replace(".", ""), "alttaki toplam doğru")
    pg.tap("#yzGo"); m = ev("dayMeals()[dayMeals().length - 1]")
    check(ev("yzModal.classList.contains('hidden')") and m["done"] and m["title"] == "Ek öğün" and [i["foodId"] for i in m["items"]] == ["u173424", "u171284", "u173944", "tr_beyaz_peynir"] and m["items"][2]["amount"] == 100.5, "yeni öğün olarak ve yenmiş eklenir")
    check(ev("state.meals.length") == once[1] and ev("[...state.meals, ...state.restMeals].every(m => m.title !== 'Ek öğün')"), "menü değişmez, yalnız bugün")
    check(abs(ev("parseInt(document.getElementById('mmEatenVal').textContent.replace(/\\D/g, ''))") - yenen - kc) <= 1, "yenen toplam hemen artar")
    pg.get_by_text("Geri al", exact=True).first.tap(); check(ev("dayMeals().length") == once[0] and not ev("Object.keys(state.foodPicks).length"), "Geri al hepsini kaldırır")
    # hatırlama ve planlı öğün
    ev("nyOpen('peynir, 1 elma'); nyCheck()"); pg.tap("[data-ny-o=tr_kasar]"); mid = ev("dayMeals()[0].id"); pg.select_option("#nyMeal", mid); once2 = ev("[dayMeals()[0].done, dayMeals()[0].items.length, dayMeals().length]")
    check("Yedim" in pg.inner_text("#yzFoot"), "yenmemiş öğün seçilince 'Yedim deyince sayılır' yazar"); pg.tap("#yzGo")
    check(ev("[dayMeals()[0].done, dayMeals().length]") == [once2[0], once2[2]] and ev("dayMeals()[0].items.some(i => i.foodId === 'tr_kasar')"), "planlı öğüne eklenir, yendi sayılmaz"); check(ev("state.meals[0].items.every(i => i.foodId !== 'tr_kasar') || dayKind() === 'rest'"), "menüdeki öğün aynı")
    check(ev(OKU, "peynir") == "tr_kasar=30*" and pg.locator("[data-ny-ask]").count() == 0, "seçim hatırlanır, bir daha sorulmaz")
    ev("ny = null; nyOpen('tantuni, su'); nyCheck()"); check("“tantuni” listede yok" in pg.inner_text("#nyOut"), "listede olmayan söylenir")
    if SHOT: pg.screenshot(path=SHOT + "/ny-yok.png")
    pg.get_by_text("Listeden seç").tap(); pg.wait_for_selector("#pickerModal:not(.hidden)"); ev("closeModal('pickerModal')"); pg.get_by_text("Bunu ekleme").tap(); check("Eklenmeyecek" in pg.inner_text("#nyOut") and pg.is_enabled("#yzGo"), "eklenmeden geçilir")
    ev("closeModal('yzModal')")
    # güvenlik ve kayıt
    ev("nyOpen('<img src=x onerror=window.kotu=1>, \"><b>x'); nyDraw(); nyCheck()"); pg.wait_for_timeout(80); check(not ev("window.kotu"), "yazılan metin güvenli"); ev("closeModal('yzModal')")
    n = ev("""() => [5, null, [1], { a: 1, '': 'x', __proto__: { q: 1 }, peynir: 'tr_kasar', b: 'yokboyle' }].map(v => { const s = JSON.parse(JSON.stringify(state)); s.foodPicks = v; return normalizeState(s).foodPicks; })"""); check(n[:3] == [{}, {}, {}] and n[3].get("peynir") == "tr_kasar" and "a" not in n[3], "bozuk kayıt temizlenir %s" % n)
    check(ev("(() => { const s = JSON.parse(JSON.stringify(state)); delete s.foodPicks; delete s.gyms; const r = normalizeState(s); return JSON.stringify(r.meals) === JSON.stringify(state.meals) && JSON.stringify(r.dayPlan) === JSON.stringify(state.dayPlan); })()"), "eski kayıt aynen açılır")
    ev("state.foodPicks.kurabiye = 'silinmis_besin'"); check(ev(OKU, "kurabiye").startswith("?"), "silinen besin hatırlanmaz, yeniden sorulur")
    ev("closeModal('yzModal'); state.customFoods.custom_x = { name: 'Tantuni', unit: 'adet', p: 20, c: 30, f: 15, def: 1, cat: 'Diğer' }; invalidateFoodDB(); renderAll()"); check(ev(OKU, "2 tantuni") == "custom_x=2", "kendi eklediğin besin adıyla bulunur")
    ev("closeModal('yzModal'); state.settings.scaleOn = true; state.settings.scaleBase = state.weight / 1.2; renderAll(); nyOpen('200 g yoğurt'); nyCheck(); nyGo()"); check(abs(ev("effAmount(dayMeals()[dayMeals().length - 1].items[0])") - 200) <= 1, "kiloya göre gramaj açıkken de yazılan gram görünür")
    en = ac("en")
    for s, x in EN: r = en.evaluate(OKU, s); check(r == x, "EN %s → %s%s" % (s, r, "" if r == x else "   BEKLENEN " + x))
    for lang, w, tema, buyuk in (("tr", 320, "light", 0), ("en", 320, "dark", 1), ("tr", 390, "light", 1)):
        q = ac(lang, w, tema)
        if buyuk: q.evaluate("setTextSize('xlarge')")
        s = "2 eggs, cheese, sushi, 1 slice of whole wheat bread, banana" if lang == "en" else "2 yumurta, peynir, tantuni, 1,5 su bardağı süt, 1 pizza, muz"
        O = "() => { const bad = []; document.querySelectorAll('#nyBox, #yzCard button, #yzCard select, .ny-chip').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width) return; if (r.right > innerWidth + .5 || r.left < -.5) bad.push('taşma ' + e.textContent.trim().slice(0, 20)); if (!e.classList.contains('ny-chip') && (r.height < 43.5 || r.width < 43.5)) bad.push('44 ' + e.textContent.trim().slice(0, 20) + r.height); if (e.scrollWidth > e.clientWidth + 1 && e.tagName === 'BUTTON') bad.push('kesik ' + e.textContent.trim().slice(0, 20)); }); return bad; }"
        a = q.evaluate(O)
        if SHOT and w == 390: q.screenshot(path=SHOT + "/ny-b0.png")
        q.evaluate("s => nyOpen(s)", s); a += q.evaluate(O); q.evaluate("nyCheck()"); a += q.evaluate(O); check(not a, "taşma yok, 44 px: %s %s %s" % (lang, w, a))
        if SHOT: q.screenshot(path=SHOT + f"/ny-b-{lang}-{w}.png")
        q.close()
  check(not errs, "sayfa hatası yok %s" % errs[:3])
finally:
  srv.terminate()
print("SONUÇ:", "TEMİZ" if not fails else "HATA %s" % fails); sys.exit(1 if fails else 0)
