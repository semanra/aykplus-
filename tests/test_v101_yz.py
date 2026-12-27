# v101: Yapay zekâna sor. Gidecek metin, cevabın okunması, önizleme, onayla ekleme, Geri al, önceki program, güvenilmez metin.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8874'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
shots = os.environ.get("AYK_CEKIM")
ACIK = "!yzModal.classList.contains('hidden')"
BADGE = "[...document.querySelectorAll('#yzBody .yz-tag')].map(x => x.textContent.trim())"
def cek(pg, ad):
    if shots: pg.wait_for_timeout(350); pg.screenshot(path=os.path.join(shots, ad + ".png"))
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def ac(loc="tr-TR", w=390, h=844, scheme="dark", ek=""):
        c = b.new_context(locale=loc, color_scheme=scheme, viewport={"width": w, "height": h}, has_touch=True); c.add_init_script(TEST_INIT + ";" + ek)
        pg = c.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://localhost:8874/index.html"); pg.wait_for_function("window.aykBooted === true")
        if loc == "en-US": pg.evaluate("() => { state.settings.lang = 'en'; i18nTouched = true; applyStaticI18n(null, true); renderAll(); return loadFoodsEn(); }")
        return pg
    def yap(pg, tab, text, q=""):   # cevabı elle yapıştır
        pg.evaluate("([x, q]) => { closeModal('yzModal'); if (state.activeTab !== x) switchTab(x); yzOpen(x); state.settings.yzQ = q ? { id: q, ts: Date.now() } : null; yzPasteSheet(true); }", [tab, q])
        pg.fill("#yzInp", text); pg.click("#yzGo")
    def go(pg):   # sarı kutularda ilk öneriyi seçip onaylar
        pg.evaluate("() => { if (yzIn2) yzIn2.asks.forEach((x, i) => { if (x.fresh) yzPick(i, x.opts[0]); }); }"); pg.click("#yzGo")
    PANO = "window.__pano = ''; Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async s => { window.__pano = s; }, readText: async () => { if (window.__red) throw new Error('x'); return window.__pano; } } }); Object.defineProperty(navigator, 'share', { configurable: true, value: undefined });"

    # 1. Dört sekmede giriş, sorular, gidecek veri
    pg = ac(ek=PANO)
    for tab, n in (("gym", 6), ("nutrition", 5), ("mobility", 4), ("progress", 4)):
        pg.evaluate("x => { switchTab(x); if (x === 'gym') { state.gymView = 'program'; renderAll(); } }", tab)
        el = pg.locator("[data-yz-open='%s']" % tab); check(el.count() == 1 and el.bounding_box()["height"] >= 44, tab + ": giriş satırı var")
        el.scroll_into_view_if_needed(); cek(pg, "giris-" + tab); el.click(); check(pg.evaluate(ACIK) and pg.locator("#yzBody [data-yz-q]").count() == n, "%s: %d soru" % (tab, n)); cek(pg, "soru-" + tab)
        for q in pg.evaluate("x => yzQuestions(x).map(q => q.id)", tab):
            if q in ("form", "stuck"): continue   # 11. bölümde
            pg.click("[data-yz-q='%s']" % q); s = pg.evaluate("yzText()")
            check(len(s) > 100 and "undefined" not in s and "NaN" not in s and "[object" not in s and "|yz" not in s, "%s/%s: metin temiz (%d harf)" % (tab, q, len(s)))
            check(pg.evaluate("[...document.querySelectorAll('#yzBody [data-yz-on]')].every(x => !x.disabled || !x.checked)"), "%s/%s: kaydı olmayan veri kapalı" % (tab, q))
            pg.click("#yzBody [aria-label='Geri']")
        pg.evaluate("closeModal('yzModal')")
    # yalnız açık olan gider
    pg.evaluate("() => { switchTab('gym'); yzOpen('gym'); yzAsk('eval'); }"); pg.click("#yzSee"); once = pg.inner_text("#yzPre"); check("Hack Squat" in once and "HEDEF" not in once, "gidecek metin görünür, kapalı veri içinde değil"); cek(pg, "veri")
    pg.locator("[data-yz-on='prog']").uncheck(force=True); check("Hack Squat" not in pg.inner_text("#yzPre"), "kapatılan veri metinden çıkar")
    pg.locator("[data-yz-on='prog']").check(force=True); go(pg); pg.wait_for_function("window.__pano.length > 100"); check(pg.evaluate("window.__pano") == once.strip() or "Hack Squat" in pg.evaluate("window.__pano"), "Kopyala panoya yazar")
    pg.wait_for_function("document.getElementById('yzTitle').textContent === 'Cevabı yapıştır'"); check(True, "kopyalayınca yapıştırma adımları açılır"); cek(pg, "yapistir")

    # 2. Program: değişen gün; gerisi aynı; ayarlar korunur
    ex0 = pg.evaluate("() => { const d = state.workoutDays[1]; d.exercises[0].notes = 'dar duruş'; d.exercises[0].sets.forEach((s, i) => { s.kg = 100 + i; }); d.exercises[1].id = d.exercises[1].id || 'ex_test'; saveState(); return JSON.stringify(state.workoutDays); }")
    CEVAP = """Tabii! Programın iyi görünüyor.

```
AYK+ PROGRAM
# 2. GÜN: Alt Vücut A
Hack Squat | 4 set | 6–8 tekrar
Romanian Deadlift | 3 set | 6–10 tekrar
Seated Leg Curl | 3 set | 8–12 tekrar
Hareket şeysi | 3 set | 10 tekrar
Standing Calf Raise | 4 set | 8–12 tekrar
Crunch Machine | 3 set | 10–15 tekrar
```
Başka sorun var mı? | evet | 3
"""
    pg.evaluate("s => { window.__pano = s; }", CEVAP); go(pg); pg.wait_for_function("document.getElementById('yzTitle').textContent === 'Program önizlemesi'")
    tag = pg.evaluate(BADGE); check(tag.count("Çıkan") == 1 and tag.count("Değişen") == 1, "fark: 1 çıkan, 1 değişen %s" % tag)
    t = pg.inner_text("#yzBody"); check("3 set" in t and "4 set" in t and "Romanian" not in t and "3. GÜN" not in t, "aynı kalan hareket ve gün gösterilmez")
    check(pg.locator("[data-yz-ask]").count() == 1 and "hangisi?" in t, "tanınmayan hareket sorulur")
    check(pg.get_attribute("[data-yz-mode='swap']", "aria-checked") == "true", "'Eski günlerin yerine koy' işaretli gelir"); cek(pg, "program")
    pg.locator("[data-yz-ask] [role=radio]").last.click(); check(pg.evaluate("yzIn2.asks[0].pick") in ("",) or pg.evaluate("yzIn2.asks[0].opts.includes(yzIn2.asks[0].pick)"), "seçim değişir")
    pg.locator("[data-yz-ask] .yz-opt").last.click(); pg.wait_for_function("!pickerModal.classList.contains('hidden')"); check(pg.evaluate("() => { const r = pickerModal.getBoundingClientRect(); return !!document.elementFromPoint(195, 600).closest('#pickerModal'); }"), "seçici önizlemenin üstünde açılır")
    pg.evaluate("() => { const it = exPickerGroups()[0].items[0]; closeModal('pickerModal'); const x = yzIn2.asks[0]; x.opts = ['Leg Press']; x.pick = 'Leg Press'; yzIn2.draw(true); }")
    go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')")
    r = pg.evaluate("() => { const d = state.workoutDays[1]; return { n: state.workoutDays.length, ad: d.name, ex: d.exercises.map(e => e.name), s: d.exercises[0].sets.map(s => [s.kg, s.target]), not: d.exercises[0].notes, id: d.exercises[1].id, old: state.oldPrograms.length }; }")
    check(r["n"] == 4 and r["ex"] == ["Hack Squat", "Romanian Deadlift", "Seated Leg Curl", "Leg Press", "Standing Calf Raise", "Crunch Machine"], "gün yenilendi, sıra doğru %s" % r["ex"])
    check(len(r["s"]) == 4 and [x[0] for x in r["s"]][:3] == [100, 101, 102] and all(x[1] == "6–8" for x in r["s"]) and r["not"] == "dar duruş" and r["id"] == "ex_test", "kilo, not ve kimlik korundu, set 4 oldu %s" % r)
    check(r["old"] == 1 and pg.evaluate("s => JSON.stringify([0, 2, 3].map(i => state.workoutDays[i])) === JSON.stringify([0, 2, 3].map(i => JSON.parse(s)[i]))", ex0), "öbür günler hiç değişmedi, eskisi saklandı")
    check(pg.locator("[data-yz-old]").count() == 1, "Programım'ın sonunda önceki program"); pg.locator("[data-yz-old]").scroll_into_view_if_needed(); cek(pg, "onceki")
    pg.locator("#toastWrap button", has_text="Geri al").last.click(); pg.wait_for_function("state.oldPrograms.length === 0")
    check(pg.evaluate("s => JSON.stringify(state.workoutDays.map(d => d.exercises.map(e => [e.name, e.sets.length, e.notes]))) === JSON.stringify(JSON.parse(s).map(d => d.exercises.map(e => [e.name, e.sets.length, e.notes])))", ex0), "Geri al her şeyi geri getirir")

    # 3. Aynı metin, iki gün, "Sona ekle"
    ayni = pg.evaluate("'AYK+ PROGRAM\\n' + yzDayText(state.workoutDays[0])"); yap(pg, "gym", ayni); pg.wait_for_function("document.body.innerText.includes('Gelen metin programınla aynı')"); check(True, "aynı program: değişiklik yok")
    pg.reload(); pg.wait_for_function("window.aykBooted === true")
    yap(pg, "gym", CEVAP, "eval"); pg.click("[data-yz-mode='add']"); check("1 günü ekle" in pg.inner_text("#yzGo"), "Sona ekle düğmesi"); go(pg); pg.wait_for_function("state.workoutDays.length === 5")
    ids = pg.evaluate("state.workoutDays.flatMap(d => [d.id, ...d.exercises.map(e => e.id)]).filter(Boolean)"); check(len(ids) == len(set(ids)) and pg.evaluate("state.oldPrograms.length") == 0, "sona eklenince kimlikler çakışmaz, eski program saklanmaz")
    pg.evaluate("() => { state.workoutDays.pop(); renderAll(); }")
    # 4. Yeni program (bütünü değişir) ve geri getirme
    YENI = "AYK+ PROGRAM\n# Gün A\nBarbell Bench Press | 3 set | 6–10 tekrar\nPlank | 3 set | 45 sn\n# Gün B\nLeg Press | 3x8-12\nTreadmill | 20 dk\n"
    yap(pg, "gym", YENI, "new"); check("Şimdiki programın yerine koy" in pg.inner_text("#yzBody"), "yeni program: bütünü değişir"); cek(pg, "yeni-program"); go(pg); pg.wait_for_function("state.workoutDays.length === 2")
    r = pg.evaluate("state.workoutDays.map(d => [d.name, d.exercises.map(e => [e.name, e.kind, e.sets.length, e.targetInfo])])"); check(r[0][0] == "Gün A" and r[0][1][1][1] == "time" and r[1][1][0][2] == 3 and r[1][1][1][1] == "cardio", "yeni program okundu %s" % json.dumps(r, ensure_ascii=False))
    pg.evaluate("saveState()"); pg.wait_for_timeout(600); pg.reload(); pg.wait_for_function("window.aykBooted === true"); check(pg.evaluate("state.oldPrograms.length === 1 && state.oldPrograms[0].days.length === 4"), "önceki program yeniden açılınca duruyor")
    pg.evaluate("() => { switchTab('gym'); state.gymView = 'program'; renderAll(); }"); pg.locator("[data-yz-old] button", has_text="Geri getir").click(); check(pg.evaluate("state.workoutDays.length === 4 && state.oldPrograms.length === 1 && state.oldPrograms[0].days.length === 2"), "Geri getir: yer değiştirirler")
    pg.click("[data-yz-old] [aria-label='Önceki programı sil']"); check(pg.evaluate("state.oldPrograms.length") == 0, "önceki program silinir")
    # 5. Ağrı: hafif gün sona eklenir; antrenman sürerken yerine konmaz
    HAFIF = "AYK+ PROGRAM\n# 1. GÜN: Üst Vücut A (hafif)\nLat Pulldown | 2 set | 12–15 tekrar\nPreacher Curl | 2 set | 12–15 tekrar"
    yap(pg, "gym", HAFIF, "pain"); check(pg.evaluate("yzIn2.mode") == "add" and "Sona ekle" not in pg.inner_text("#yzBody"), "hafif gün: yalnız sona eklenir")
    pg.evaluate("closeModal('yzModal')"); yap(pg, "gym", CEVAP, "eval"); pg.evaluate("() => { state.gymActive = true; }"); go(pg); pg.wait_for_function("document.body.innerText.includes('önce antrenmanını bitir')"); check(pg.evaluate("!!yzIn2 && state.workoutDays[1].exercises[0].sets.length === 3"), "antrenman sürerken program değişmez")
    pg.evaluate("() => { state.gymActive = false; }"); pg.context.close()

    # 6. Öğün
    pg = ac(ek=PANO)
    OGUN = "**AYK+ ÖĞÜN: Akşam yemeği**\n- Tavuk Göğsü (Çiğ) | 200 g | 220 kcal\n- Muz | 120 g\n- uzaylı yemeği zxqv | 50 g\n"
    yap(pg, "nutrition", OGUN); t = pg.inner_text("#yzBody"); check("Öğün önizlemesi" in t and pg.locator("[data-yz-ask]").count() >= 1, "öğün önizlemesi, bilinmeyen sorulur"); cek(pg, "ogun")
    check("Bunu ekleme" in pg.locator("[data-yz-ask]").last.inner_text() and pg.evaluate("yzIn2.asks.slice(-1)[0].pick") == "", "eşi olmayan besin: 'Bunu ekleme' işaretli")
    n0 = pg.evaluate("[dayMeals().length, state.meals.length]"); kc = pg.evaluate("nutritionTotals([{ items: yzIn2.items.map(yzItem).filter(Boolean) }]).cal"); check(200 < kc < 700, "kalori kendi listemizden: %s" % kc)
    go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')"); r = pg.evaluate("() => { const m = dayMeals().slice(-1)[0]; return [dayMeals().length, state.meals.length, m.title, m.done, m.items.map(i => Math.round(effAmount(i)))]; }")
    check(r[0] == n0[0] + 1 and r[1] == n0[1] and r[2] == "Akşam yemeği" and r[3] is False and r[4][0] == 200, "yalnız bugüne eklendi, menü değişmedi %s" % r)
    pg.evaluate("saveDayToMenu()")
    check(pg.evaluate("curMeals().filter(m => m.title === 'Akşam yemeği').length") == 1, "bugünü menüye kaydet yeni öğünü de alır")
    pg.reload(); pg.wait_for_function("window.aykBooted === true"); n0 = pg.evaluate("curMeals().length")
    yap(pg, "nutrition", OGUN); pg.click("[data-yz-dest='menu']"); go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')"); check(pg.evaluate("curMeals().length") == n0 + 1 and pg.evaluate("state.nutriView") == "menus", "Menüme eklenir")
    pg.locator("#toastWrap button", has_text="Geri al").last.click()
    check(pg.evaluate("curMeals().length") == n0, "öğün Geri al")
    yap(pg, "nutrition", "AYK+ ÖĞÜN: X\nYumurta | 3 adet\nSüt | 0,5 l"); check(pg.evaluate("yzIn2.items.map(x => x.g)") == [3, 500], "adet ve litre okunur"); pg.evaluate("closeModal('yzModal')")

    # 7. Rutin
    yap(pg, "mobility", "AYK+ RUTİN: Masa başı molası\nQuadruped Cat-Cow | 1 set | 10 tekrar\nCouch Stretch | 2 set | 40 sn | iki taraf\nBilinmeyen Zıpzıp | 1 set | 20 sn"); cek(pg, "rutin")
    n0 = pg.evaluate("mobRoutines().length"); go(pg); r = pg.evaluate("() => { const r = mobRoutines().slice(-1)[0]; return [mobRoutines().length, r.name, r.items.map(i => [i.name, i.mode, i.sets, i.sec, i.reps, i.sides])]; }")
    check(r[0] == n0 + 1 and r[1] == "Masa başı molası" and r[2][1][3] == 40 and r[2][1][5] == 2 and r[2][0][1] == "reps" and r[2][0][4] == 10, "rutin eklendi %s" % json.dumps(r, ensure_ascii=False))

    # 8. Yanlış sekmeye gelen cevap, boş pano, güvenilmez metin, izin reddi
    yap(pg, "mobility", CEVAP); check(pg.evaluate("state.activeTab") == "gym" and "Program önizlemesi" in pg.inner_text("#yzBody"), "başka sekmenin cevabı doğru sekmede açılır"); pg.evaluate("closeModal('yzModal')")
    yap(pg, "gym", "Merhaba, programın çok iyi."); pg.wait_for_function("document.body.innerText.includes('AYK+ metni bulunamadı')"); check(True, "AYK+ metni yoksa söylenir"); pg.reload(); pg.wait_for_function("window.aykBooted === true")
    KOTU = "AYK+ PROGRAM\n# <img src=x onerror=window.__x=1>\n<img src=x onerror=window.__x=1>'\"); window.__x=1;// | 999 set | <b>9</b> tekrar\n__proto__ | 3 set | 8 tekrar\nconstructor | 3 set | 1e9 tekrar\n"
    yap(pg, "gym", KOTU, "new"); pg.wait_for_timeout(200)
    for i in range(pg.evaluate("yzIn2.asks.length")): pg.evaluate("i => yzPick(i, '')", i)
    go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')"); pg.wait_for_timeout(200); r = pg.evaluate("[window.__x || 0, state.workoutDays[0].exercises.map(e => e.sets.length)]"); check(r[0] == 0 and max(r[1]) <= 20, "kötü niyetli metin çalışmaz, set sınırlı %s" % r)
    pg.evaluate("s => { yzParse(s, 'prog'); }", "a | 3 set\n" * 20000); t0 = time.time(); r = pg.evaluate("s => yzParse(s, 'prog').days[0].rows.length", "a | 3 set\n" * 20000); check(r <= 60 and time.time() - t0 < 2, "çok uzun metin kısalır (%d)" % r)
    pg.evaluate("() => { window.__red = true; switchTab('nutrition'); yzOpen('nutrition'); }"); pg.click("#yzPasteOpen"); go(pg); pg.wait_for_selector("#yzInp"); check(True, "pano izni verilmezse elle yapıştırma kutusu"); pg.context.close()

    # 9. İngilizce
    pg = ac("en-US", ek=PANO); pg.evaluate("() => { switchTab('gym'); yzOpen('gym'); yzAsk('eval'); }"); s = pg.evaluate("yzText()"); check("AYK+ PROGRAM" in s and "Answer in English" in s and not any(ch in s for ch in "ğşıİĞŞ") or "GÜN" in s, "İngilizce metin")
    yap(pg, "nutrition", "AYK+ MEAL: Dinner\nBanana | 120 g\nRice | 80 g"); check("Meal preview" in pg.inner_text("#yzBody"), "İngilizce öğün okunur"); cek(pg, "en-ogun")
    yap(pg, "mobility", "AYK+ ROUTINE: Desk break\nCouch Stretch | 2 sets | 30 sec | each side"); check(pg.evaluate("yzRutItem(yzIn2.items[0]).sides === 2 && yzRutItem(yzIn2.items[0]).sec === 30 && yzRutItem(yzIn2.items[0]).sets === 2"), "İngilizce rutin okunur"); pg.context.close()

    # 11. Menü: bütün gün; yenen öğün kaybolmaz; eski menü saklanır ve geri gelir
    MENU = "Merhaba!\n```\nAYK+ MENÜ\n# Kahvaltı\nYulaf Ezmesi | 80 g\nMuz | 120 g\n# Öğle\nTavuk göğsü | 200 g\nuzaylı sosu zxqv | 50 g\n# Akşam\nPirinç | 80 g\n```"
    pg = ac(ek=PANO)
    m0 = pg.evaluate("() => { state.dayType = 'train'; state.meals[0].done = true; renderAll(); return { t: state.meals.map(m => m.title), k: nutritionTotals(dayMeals().filter(m => m.done)).cal, r: JSON.stringify(state.restMeals) }; }")
    yap(pg, "nutrition", MENU); t = pg.inner_text("#yzBody"); check("Menü önizlemesi" in t and pg.locator(".yz-mh").count() == 3 and pg.get_attribute("[data-yz-dest='train']", "aria-pressed") == "true", "menü: 3 öğün, bugünün türü seçili"); cek(pg, "menu")
    n = pg.locator("[data-yz-ask]").count(); check(n == 1 and pg.is_visible("#yzNeed"), "yalnız gerçekten tanınmayan besin sorulur"); pg.click("#yzNeed"); pg.wait_for_timeout(500); check(pg.evaluate("() => { const r = document.querySelector('#yzBody [data-yz-ask]').getBoundingClientRect(), b = yzBody.getBoundingClientRect(); return r.top > b.top + 60 && r.top < b.bottom - 80; }"), "düğme ilgili kutuyu gösterir"); cek(pg, "menu-sor")
    while pg.locator("[data-yz-ask]").count(): pg.locator("[data-yz-ask] [role=radio]").first.click()
    check(not pg.locator("#yzNeed").count() and pg.locator(".yz-it").count() == 5, "hepsi seçilince uyarı kalkar"); pg.locator(".yz-it button.flex-1").last.click(); check(pg.locator("[data-yz-ask]").count() == 1, "seçim yeniden açılabilir"); pg.locator("[data-yz-ask] [role=radio]").first.click()
    a = pg.inner_text(".yz-tot2"); pg.click("[data-yz-dest='rest']"); check(a != pg.inner_text(".yz-tot2"), "gün türü değişince hedef değişir"); pg.click("[data-yz-dest='train']"); go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')")
    r = pg.evaluate("() => ({ m: state.meals.map(m => m.title), d: dayMeals().map(m => m.title), k: nutritionTotals(dayMeals().filter(m => m.done)).cal, r: JSON.stringify(state.restMeals), o: state.oldMenus.map(x => [x.kind, x.meals.length, x.meals.some(m => m.done)]) })")
    check(r["m"] == ["Kahvaltı", "Öğle", "Akşam"] and r["d"] == m0["t"] and r["k"] == m0["k"] and r["r"] == m0["r"] and r["o"] == [["train", len(m0["t"]), False]], "menü değişti; bugün yenenler ve dinlenme menüsü aynı, eskisi saklandı %s" % r["o"]); cek(pg, "menu-sonra")
    pg.evaluate("saveState()"); pg.wait_for_timeout(500); pg.reload(); pg.wait_for_function("window.aykBooted === true"); check(pg.evaluate("state.oldMenus.length") == 1, "eski menü yeniden açılınca duruyor")
    pg.evaluate("() => { switchTab('nutrition'); state.nutriView = 'menus'; renderAll(); }"); pg.locator("[data-yz-oldmenu] button", has_text="Geri getir").click(); check(pg.evaluate("[state.meals.map(m => m.title), state.oldMenus[0].meals.length]") == [m0["t"], 3], "Geri getir: menüler yer değiştirir")
    pg.click("[data-yz-oldmenu] [aria-label='Önceki menüyü sil']"); check(pg.evaluate("state.oldMenus.length") == 0 and not pg.locator("[data-yz-oldmenu]").count(), "önceki menü silinir")
    yap(pg, "nutrition", MENU); pg.click("[data-yz-dest='day']"); check("Yediğin öğünler kalır" in pg.inner_text("#yzFoot"), "bugün: yenen öğünün kalacağı yazar")
    for i in range(pg.evaluate("yzIn2.asks.length")): pg.evaluate("i => { const x = yzIn2.asks[i]; yzPick(i, x.opts[0] || ''); }", i)
    go(pg); r = pg.evaluate("[dayMeals().map(m => [m.title, m.done]), state.meals.map(m => m.title), nutritionTotals(dayMeals().filter(m => m.done)).cal]"); check(r[0][0][1] is True and [x[0] for x in r[0][1:]] == ["Kahvaltı", "Öğle", "Akşam"] and r[1] == m0["t"] and r[2] == m0["k"], "yalnız bugün: yenen kaldı, menü aynı")
    pg.evaluate("saveDayToMenu()"); r = pg.evaluate("[state.meals.length, state.meals.some(m => m.done), dayChangedIds().size, state.oldMenus.length, nutritionTotals(dayMeals().filter(m => m.done)).cal]"); check(r[:4] == [4, False, 0, 1] and r[4] == m0["k"], "menüye kaydet: menü bugünküyle aynı olur, çift öğün olmaz %s" % r)
    pg.context.close()

    # 12. Takıldığım hareket, Hareket tekniğime bak
    pg = ac(ek=PANO); pg.evaluate("() => { switchTab('progress'); state.progressView = 'genel'; renderAll(); yzOpen('progress'); }"); pg.click("[data-yz-q='stuck']"); check("Henüz antrenman kaydın yok" in pg.inner_text("#yzBody"), "kayıt yoksa ne yapılacağı yazar"); cek(pg, "takildi-bos")
    pg.evaluate("""() => { const G = 864e5, ek = (ad, a, son) => { state.exerciseHistory[exKey(ad)] = a.map(([kg, reps], i) => ({ ts: Date.now() - G * (son + 7 * (a.length - 1 - i)), logId: ad + i, kind: 'weight', name: ad, sets: [{ kg, reps }, { kg, reps: Math.max(1, reps - 1) }] })); };
      ek('Barbell Bench Press', [[75, 8], [80, 8], [80, 8], [80, 7], [80, 8]], 3); ek('Pull-up', [[0, 6], [0, 9], [0, 9], [0, 8], [0, 9]], 5); ek('Hack Squat', [[80, 8], [85, 8], [90, 8], [95, 8], [100, 8]], 2); ek('Leg Press', [[100, 8], [100, 8], [100, 8], [100, 8]], 90); }""")
    pg.evaluate("yzAsk('stuck')"); t = pg.inner_text("#yzExs"); check("4 antrenmandır 80 kg × 8" in t and "4 antrenmandır 9 tekrar" in t and t.index("Hack Squat") > t.index("Diğer hareketlerin") and t.index("Leg Press") > t.index("Diğer hareketlerin"), "takılanlar üstte; ilerleyen ve çoktandır yapılmayan altta"); cek(pg, "takildi")
    pg.fill("#yzFind", "hack"); check(pg.locator("[data-yz-ex]").count() == 1 and pg.evaluate("document.activeElement.id") == "yzFind", "arama süzer, odak kalır"); pg.fill("#yzFind", "")
    pg.locator("[data-yz-ex]", has_text="Barbell Bench Press").click(); s = pg.evaluate("yzText()"); check("Barbell Bench Press hareketinde takıldım" in s and s.count("80 kg × 8") >= 3 and "Hack Squat" not in s, "yalnız seçilen hareketin kayıtları gider"); cek(pg, "takildi-veri"); pg.click("#yzBody [aria-label='Geri']"); check(pg.locator("#yzExs").count() == 1, "Geri hareket listesine döner"); pg.evaluate("closeModal('yzModal')")
    pg.evaluate("() => { switchTab('gym'); yzOpen('gym'); }"); pg.click("[data-yz-q='form']"); check(pg.locator("[data-yz-ex]").count() > 3, "sıradaki günün hareketleri hazır"); cek(pg, "teknik-sec"); pg.fill("#yzFind", "romanian deadlift"); pg.locator("[data-yz-ex]").first.click()
    t = pg.inner_text("#yzBody"); check("Yandan çek" in t and "doktora danış" in t and pg.locator(".yz-shot img").count() == 1, "nasıl çekileceği görselle anlatılır"); pg.wait_for_timeout(300); cek(pg, "teknik"); pg.click("#yzSee"); check("Romanian Deadlift" in pg.inner_text("#yzPre") and "AYK+ PROGRAM" not in pg.inner_text("#yzPre"), "teknik sorusunda cevap biçimi istenmez"); go(pg); pg.wait_for_function("yzModal.classList.contains('hidden')")
    check(pg.evaluate("[yzView('Cable Lateral Raise'), yzView('Pull-up'), yzView('Hack Squat')]") == ["front", "back", "side"], "çekim yönü harekete göre"); pg.context.close()

    # 10. Dar ekran, büyük yazı, iki tema: taşma ve 44 px
    for scheme, w in (("dark", 320), ("light", 390)):
        pg = ac(w=w, h=640, scheme=scheme, ek=PANO); pg.evaluate("s => { state.settings.theme = s; state.settings.textSize = 'xlarge'; try { applyTheme(); applyTextSize(); } catch (e) {} renderAll(); }", scheme)
        for ad, js in (("soru", "yzOpen('gym')"), ("veri", "yzOpen('gym'); yzAsk('eval')"), ("yapistir", "yzPasteSheet()"), ("program", None), ("ogun", None), ("rutin", None), ("menu", None), ("teknik", "yzOpen('gym'); yzAsk('form'); yzExGo('Romanian Deadlift')"), ("teknik-sec", "yzOpen('gym'); yzAsk('form')")):
            if js: pg.evaluate("() => { switchTab('gym'); " + js + "; }")
            elif ad == "program": yap(pg, "gym", CEVAP)
            elif ad == "menu": yap(pg, "nutrition", MENU)
            elif ad == "ogun": yap(pg, "nutrition", OGUN)
            else: yap(pg, "mobility", "AYK+ RUTİN: Mola\nCouch Stretch | 2 set | 40 sn | iki taraf\nBilinmeyen Zıpzıp | 1 set | 20 sn")
            r = pg.evaluate("() => { const s = document.querySelector('#yzModal .sheet'), m = []; if (s.scrollWidth > s.clientWidth + 1 || yzBody.scrollWidth > yzBody.clientWidth + 1) m.push('taşma'); s.querySelectorAll('button, label').forEach(x => { const r = x.getBoundingClientRect(); if (r.height < 43.5) m.push(x.textContent.trim().slice(0, 20) + ' ' + r.height); }); return m; }")
            check(r == [], "%s %d px %s: taşma yok, 44 px %s" % (scheme, w, ad, r)); cek(pg, "%s-%d-%s" % (scheme, w, ad))
        pg.context.close()
    check(errs == [], "sayfa hatası yok %s" % errs[:3])
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
