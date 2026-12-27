# v101: Yapay zekâna sor, denetim bulguları (27 Aralık): besin ve hareket eşleştirme, miktar biçimleri, yenen öğünün korunması, taşınan hareket, eski kayıt.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8877'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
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
        pg = c.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://localhost:8877/index.html"); pg.wait_for_function("window.aykBooted === true")
        if loc == "en-US": pg.evaluate("() => { state.settings.lang = 'en'; i18nTouched = true; applyStaticI18n(null, true); renderAll(); return loadFoodsEn(); }")
        return pg
    def yap(pg, tab, text, q=""):   # cevabı elle yapıştır
        pg.evaluate("([x, q]) => { closeModal('yzModal'); if (state.activeTab !== x) switchTab(x); yzOpen(x); state.settings.yzQ = q ? { id: q, ts: Date.now() } : null; yzPasteSheet(true); }", [tab, q])
        pg.fill("#yzInp", text); pg.click("#yzGo")
    def go(pg):   # sarı kutularda ilk öneriyi seçip onaylar
        pg.evaluate("() => { if (yzIn2) yzIn2.asks.forEach((x, i) => { if (x.fresh) yzPick(i, x.opts[0]); }); }"); pg.click("#yzGo")
    PANO = "window.__pano = ''; Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async s => { window.__pano = s; }, readText: async () => { if (window.__red) throw new Error('x'); return window.__pano; } } }); Object.defineProperty(navigator, 'share', { configurable: true, value: undefined });"

    # 13. Denetim bulguları (27 Aralık)
    pg = ac(ek=PANO)
    # sık besin adları sormadan doğru besine gider; benzer adlı yanlış besin hazır seçili gelmez
    r = pg.evaluate("""() => { const db = getFoodDB(), u = f => isScalable(f), q = (n, w) => { const m = yzFoodMatch(n, w || u); return m.id ? db[m.id].name : "?"; };
      return { a: ["Tavuk göğsü", "Pirinç", "Süt", "Yoğurt", "Muz", "Yulaf ezmesi", "Zeytinyağı", "Somon", "Patates", "Domates", "Badem", "Beyaz peynir", "Yumurta", "Ton balığı", "Bal"].map(n => q(n)), e: ["Chicken breast", "Rice", "Banana", "Rolled oats", "Eggs", "Salmon", "Olive oil", "Greek yogurt", "Whole milk", "Broccoli"].map(n => q(n)), ad: q("Yumurta", f => f.unit === "adet"),
        sor: ["Haşlanmış makarna", "Basmati Pirinç (Pişmiş)", "constructor"].map(n => q(n, f => true)), piş: q("Izgara tavuk göğsü"), zero: q("Coca-Cola (Zero Sugar)", f => true), yok: Object.keys(YZ_FOODS).concat(Object.keys(YZ_FOODS_COOKED)).filter(id => !db[id]) }; }""")
    check("?" not in r["a"] + r["e"] and r["a"][2].startswith("Süt,") and r["a"][3].startswith("Yoğurt,") and "Yumurta" in r["e"][4] and r["e"][5].startswith("Somon ("), "sık besinler tanınır %s" % (r["a"] + r["e"])); check("Yumurta" in r["ad"], "3 adet yumurta: " + r["ad"]); check(r["sor"] == ["?"] * 3 and "Pişmiş" in r["piş"] and "Zero" in r["zero"], "pişmiş / bilinmeyen ad sorulur, ızgara tavuk pişmişe gider %s %s" % (r["sor"], r["piş"])); check(r["yok"] == [], "ad tablosundaki kimlikler var")
    a = pg.evaluate("""() => ["200 g", "150-200 g", "1/2 kg", "1,500 g", "1.500 g", "1.250,5 g", "0,5 kg", "3 adet", "1 yemek kaşığı (10 g)", "1 yemek kaşığı", "2,5 g"].map(s => { const x = yzAmt(s); return [x.g, x.u]; })""")
    check(a == [[200, "g"], [175, "g"], [0.5, "kg"], [1500, "g"], [1500, "g"], [1250.5, "g"], [0.5, "kg"], [3, "adet"], [10, "g"], [1, "yemek"], [2.5, "g"]], "miktarlar doğru okunur %s" % a)
    a = pg.evaluate("""() => ["3x8-12", "3 sets | 8-12 reps", "4 sets of 6-8 reps", "2 sets | 30 seconds", "8-12 reps", "3 set | 6–10 tekrar", "3 set x 10"].map(s => { const o = yzSpec(s); return [o.s || 0, o.t || "", o.sec || 0]; })""")
    check(a == [[3, "8–12", 0], [3, "8–12", 0], [4, "6–8", 0], [2, "", 30], [0, "8–12", 0], [3, "6–10", 0], [3, "10", 0]], "set / tekrar biçimleri %s" % a)
    # soruyla giden örnek biçim "|" işaretinden sonra kesilmez
    f = pg.evaluate("['prog', 'meal', 'menu', 'rut'].map(k => YZ_FMT[k]())"); check("3 set | 6–10 tekrar" in f[0] and "Plank | 3 set | 45 sn" in f[0] and "Tavuk göğsü | 200 g" in f[1] and "Muz | 120 g" in f[2] and "2 set | 30 sn | iki taraf" in f[3], "örnek biçim eksiksiz gider")
    # "|" yazılmamış satır, tablo, başlıksız karşılaştırma tablosu
    r = pg.evaluate("""() => { const f = (s, w) => { const r = yzParse(s, w); return r ? r.days.map(d => d.rows.map(x => x.n)) : null; }; return [f("AYK+ PROGRAM\\n# Push\\n**Barbell Bench Press** | 3x8-12\\n- Dumbbell Fly — 3x12\\n2. Triceps Pushdown: 3x15\\nNot: 3 dk dinlen", "prog"), f("AYK+ PROGRAM\\n# Push\\nBench Press\\t3x8\\nSquat\\t4x6", "prog"), f("Hareket | Eski | Yeni\\nBench Press | 60 kg | 65 kg\\nSquat | 80 kg | 85 kg", "prog"), f("AYK+ ÖĞÜN: X\\nMuz: 120 g\\nToplam: 300 g", "meal")]; }""")
    check(r == [[["Barbell Bench Press", "Dumbbell Fly", "Triceps Pushdown"]], [["Bench Press", "Squat"]], None, [["Muz"]]], "biçimi bozuk satırlar %s" % r)
    # parantezdeki tür: kendisi karar vermez
    r = pg.evaluate("() => { const l = yzExList(); return ['Leg Press (Single Leg)', 'Barbell Bench Press (Incline)', 'Cable Fly (Low to High)', 'Romanian Deadlift (RDL)', 'Romanian Deadlift'].map(n => !!yzMatch(n, l).id); }"); check(r == [False, False, False, True, True], "parantezdeki tür sorulur %s" % r)
    # seçilmeden eklenmez; gramı olmayan besin sorulur
    yap(pg, "nutrition", "AYK+ ÖĞÜN: Akşam\nHaşlanmış makarna | 200 g\nZeytinyağı | 1 yemek kaşığı\nMuz | 120 g"); n0 = pg.evaluate("dayMeals().length"); check(pg.locator("[data-yz-ask] [aria-checked='true']").count() == 0 and "Gram yaz" in pg.inner_text("#yzBody"), "hazır seçim yok, gramı eksik olan görünür"); cek(pg, "secilmedi")
    pg.click("#yzGo"); check(pg.is_visible("#yzModal") and pg.evaluate("dayMeals().length") == n0, "seçim yapılmadan eklenmez"); pg.locator("[data-yz-ask] [role=radio]").first.click(); pg.click("#yzGo"); check(pg.is_visible("#yzModal"), "gram yazılmadan eklenmez")
    pg.locator("[data-yz-gram]").click(); pg.fill("#uiDialogInput" if pg.locator("#uiDialogInput").count() else "[role=dialog] input[type=text]:visible", "10"); pg.keyboard.press("Enter"); pg.wait_for_function("!document.querySelector('[data-yz-gram]')"); pg.click("#yzGo"); pg.wait_for_function("yzModal.classList.contains('hidden')"); check(pg.evaluate("dayMeals().slice(-1)[0].items.length") == 3, "gram yazılınca eklenir")
    # menüye dön / menüye kaydet / öbür gün türü: yenen kalmalı
    YE = "nutritionTotals(dayMeals().filter(m => m.done)).cal"
    def yeni(): 
        pg.evaluate("() => { state.dayType = 'train'; state.dayPlan = null; state.oldMenus = []; state.meals.forEach((m, i) => { m.done = i === 0; }); renderAll(); }"); return pg.evaluate(YE)
    def menu(dest, metin=None):
        yap(pg, "nutrition", metin or MENU2); pg.click("[data-yz-dest='%s']" % dest); pg.click("#yzGo"); pg.wait_for_function("yzModal.classList.contains('hidden')")
    MENU = MENU2 = "AYK+ MENÜ\n# Kahvaltı\nMuz | 120 g\n# Öğle\nTavuk göğsü | 200 g"; ilk = pg.evaluate("clone(state.meals)")
    k = yeni(); menu("train"); pg.evaluate("revertDayToMenu()"); r = pg.evaluate("[%s, dayMeals().map(m => m.title)]" % YE); check(k > 0 and r[0] == k and r[1][1:] == ["Kahvaltı", "Öğle"], "menüye döndürünce yenen öğün kalır %s" % r)
    pg.evaluate("m => { state.meals = m; }", ilk); k = yeni(); pg.evaluate("() => { state.dayType = 'rest'; renderAll(); }"); menu("train"); pg.evaluate("() => { state.dayType = 'train'; renderAll(); }"); check(pg.evaluate(YE) == k, "gün türü değişikken de yenen kalır")
    pg.evaluate("m => { state.meals = m; }", ilk); k = yeni(); yap(pg, "nutrition", MENU2); pg.click("[data-yz-dest='day']"); a = pg.inner_text(".yz-tot2 .t-display").replace(".", ""); check("Bugün yediğin" in pg.inner_text("#yzBody"), "önizlemede yenen de yazar"); pg.click("#yzGo"); check(abs(pg.evaluate("Math.round(nutritionTotals(dayMeals()).cal)") - int(a)) <= 1, "önizlemedeki toplam = kaydedilen toplam")
    pg.evaluate("m => { state.meals = m; }", ilk); yeni(); menu("train"); menu("train", MENU2.replace("120", "90")); r = pg.evaluate("state.oldMenus.map(o => o.meals.length)"); check(r == [2, len(ilk)], "iki kez değişince kendi menüsü de saklı %s" % r)
    pg.evaluate("() => { state.nutriView = 'menus'; renderAll(); }"); check(pg.locator("[data-yz-oldmenu]").count() == 2, "iki eski menü listelenir"); pg.locator("[data-yz-oldmenu] button", has_text="Geri getir").last.click(); r = pg.evaluate("[state.meals.map(m => m.title), state.oldMenus.length]"); check(r == [[m["title"] for m in ilk], 2], "kendi menüsü geri gelir")
    n = pg.evaluate("state.meals.length"); pg.evaluate("saveDayToMenu()"); check(pg.evaluate("state.meals.length") == pg.evaluate("dayMeals().length") , "menüye kaydet iki menüyü karıştırmaz"); pg.evaluate("() => { state.oldMenus = []; state.meals = []; renderAll(); }"); pg.context.close()
    # program: taşınan hareket, süreli set, açıkken geri al, hafif gün, numara çakışması, çoklu gün
    pg = ac(ek=PANO); r = pg.evaluate("""() => { const d = state.workoutDays, x = d[0].exercises[0]; x.rest = 210; x.sets.forEach(s => { s.kg = 77; }); window.__ad = x.name; d[1].exercises = d[1].exercises.filter(e => exKey(e.name) !== exKey(x.name)); delete state.exerciseHistory[exKey(x.name)];
      d[0].exercises.push(progReadEx({ n: "Plank", k: "time", s: 2, sec: 40 }, [])); renderAll(); return [x.name, d[0].name, d[1].name, yzExLine(d[0].exercises[1]), yzExLine(d[1].exercises[0])]; }""")
    yap(pg, "gym", "AYK+ PROGRAM\n# %s\n%s\nPlank | 3 set | 45 sn\n# %s\n%s\n%s | 4x6" % (r[1], r[3], r[2], r[4], r[0]), "eval"); pg.click("#yzGo"); pg.wait_for_function("yzModal.classList.contains('hidden')")
    q = pg.evaluate("() => { const e = state.workoutDays[1].exercises.find(e => e.name === window.__ad), p = state.workoutDays[0].exercises.find(e => e.name === 'Plank'); return [e.rest, e.sets.filter(s => !isWarmSet(s)).map(s => num(s.kg)), p.sets.length, new Set(p.sets).size, p.sets[2].sec]; }"); check(q == [210, [77, 77, 77, 77], 3, 3, 45], "taşınan hareket ayarlarını korur; süreli set sayısı doğru %s" % q)
    yap(pg, "gym", "AYK+ PROGRAM\n# Bugün (hafif)\nLeg Press | 2x12"); check(not pg.locator("[data-yz-mode]").count() and "ekle" in pg.inner_text("#yzGo"), "hafif gün: yalnız ekleme"); pg.evaluate("closeModal('yzModal')")
    yap(pg, "gym", "AYK+ PROGRAM\n# Bambaşka\nLeg Press | 2x12"); check(pg.get_attribute("[data-yz-mode='add']", "aria-checked") == "true", "hangi sorunun cevabı bilinmiyorsa: sona ekle seçili"); pg.evaluate("closeModal('yzModal')")
    yap(pg, "gym", "AYK+ PROGRAM\n# 1. Gün: Bambaşka\nJump Rope | 10 dk", "eval"); check(pg.evaluate("yzIn2.days[0].to") == -1, "numarası aynı, konusu başka gün eşleşmez")
    yap(pg, "gym", "AYK+ PROGRAM\n# %s\nLeg Press | 2x12" % r[2], "eval"); pg.evaluate("() => { state.workoutDays.shift(); }"); pg.click("#yzGo"); check(pg.is_visible("#yzModal") and pg.evaluate("yzIn2.days[0].to") == 0, "önizleme açıkken program değişirse yeniden hesaplanır")
    # gizlilik: kilo anahtarı kapalıyken aylık karşılaştırmada kilo gitmez
    s = pg.evaluate("() => { const d = Date.now(); state.weightLogs = [{ ts: d - 36e5, weight: 80 }, { ts: d, weight: 78 }]; closeModal('yzModal'); switchTab('progress'); yzOpen('progress'); yzAsk('cmp'); const a = yzMonthText('month'); yz.on.add('weight'); return [a, yzMonthText('month')]; }"); check("kilo " not in s[0], "kilo kapalıyken kilo gitmez")
    # soru, uygulama kapanıp açılınca hatırlanır
    pg.evaluate("() => { yzOpen('gym'); yzAsk('new'); yzSent(''); }"); pg.wait_for_timeout(500); pg.reload(); pg.wait_for_function("window.aykBooted === true"); check(pg.evaluate("yzLast()") == "new", "son soru yeniden açılınca duruyor"); pg.context.close()
    # eski kayıt: alanlar yok / bozuk / boş adlı gün saklanır
    pg = ac(); r = pg.evaluate("""() => { const a = clone(state); delete a.oldMenus; delete a.oldPrograms; delete a.settings.yzQ; const n = normalizeState(a); const b = clone(state); b.oldMenus = [{ kind: "train", ts: 1, meals: [{ title: "Boş", items: [] }, clone(state.meals[0])] }, { kind: "zzz", meals: [] }, 5]; b.oldPrograms = [{ ts: 1, days: [clone(state.workoutDays[0]), { name: "Cumartesi", exercises: [] }] }, null, { days: [] }]; b.settings.yzQ = 7; const m = normalizeState(b);
      return [n.oldMenus, n.oldPrograms, n.settings.yzQ, m.oldMenus.map(x => x.meals.length), m.oldPrograms.map(p => p.days.map(d => d.name)), m.settings.yzQ, state.workoutDays[0].name]; }"""); check(r[:4] == [[], [], None, [2]] and r[4] == [[r[6], "Cumartesi"]] and r[5] is None, "eski ve bozuk kayıt %s" % r[:6]); pg.context.close()

    check(errs == [], "sayfa hatası yok %s" % errs[:3])
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
