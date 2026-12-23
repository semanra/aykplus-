# v98: ana ekran widget'ının verisi (58-widget.js) ve uygulama kapalıyken eklenen su (Siri / Denetim Merkezi, 50-kisayol.js)
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8899
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
FAKE = """(() => {
  const F = window.__w = { sets: [], water: [], acked: [], failAck: false, cb: null, type: '' };
  const keep = () => localStorage.setItem('sahte_su', JSON.stringify(F.water)); F.water = JSON.parse(localStorage.getItem('sahte_su') || '[]');
  F.add = (id, at) => { F.water.push({ id, at }); keep(); };
  window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykWidget: { set: async o => { F.sets.push(o.json); } },
    AykEntry: { setItems: async () => {}, addListener: (n, cb) => { F.cb = cb; }, openSettings: async () => {},
      take: async () => { const x = F.type; F.type = ''; return { type: x, program: '', water: JSON.parse(JSON.stringify(F.water)) }; },
      ackWater: async o => { if (F.failAck) throw new Error('ack'); F.acked.push(...o.ids); F.water = F.water.filter(w => !o.ids.includes(w.id)); keep(); } } } };
})();"""
eng = "webkit" if "--webkit" in sys.argv else "chromium"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(120)
def data(pg): pg.evaluate("widgetSync()"); return pg.evaluate("widgetData()")
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch()
    def page(lang="tr-TR"):
        c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale=lang); c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
        g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.goto(URL); boot(g); return c, g
    c, pg = page()
    # ===== 1) Beslenme sayıları ekrandakiyle aynı =====
    pg.evaluate("() => { state.settings.macroView = 'eaten'; dayMeals().forEach((m, i) => { m.done = i === 0; }); switchTab('nutrition'); }")
    d = data(pg); left = pg.evaluate("$('calLeft').textContent.trim()")
    check(d["today"]["food"]["kcal"] == left and d["today"]["food"]["label"] == "Kalan" and not d["today"]["food"]["over"], f"kalan kalori ekrandaki sayı: {left}")
    check(0 < d["today"]["food"]["kcalBar"] < 1 and d["today"]["food"]["pro"].endswith(" g kaldı") and not d["today"]["food"]["proDone"], "çubuk ve kalan protein")
    check(d["fresh"]["food"]["kcalBar"] == 0 and d["fresh"]["food"]["kcal"] == pg.evaluate("fmtInt(getTargets().calTarget)"), "yeni gün: hedefin tamamı kalır")
    pg.evaluate("() => { state.settings.macroView = 'plan'; renderAll(); }"); check(data(pg)["today"] == d["today"], "Plan görünümü seçiliyken de widget yeneni gösterir")
    pg.evaluate("() => { dayMeals().forEach(m => { m.done = true; }); ensureDayCopy(); dayMeals()[0].items.push({ foodId: '_est', amount: 1, est: { name: 'x', cal: 3000, p: 200, c: 60, f: 20 } }); renderAll(); }")
    f = data(pg)["today"]["food"]
    check(f["over"] and f["label"] == "Aşım" and f["kcal"].startswith("+") and f["kcalBar"] == 1 and f["proDone"], "aşım: +sayı, protein tamam")
    # ===== 2) Antrenman tarafı =====
    pg.evaluate("() => { state.dayType = 'train'; state.workoutDays[0].name = '1. GÜN: Üst Vücut İtiş'; state.workoutLogs = []; state.gymActive = false; state.workoutStartedAt = 0; state.activeWorkoutDayIdx = 0; state.workoutDays.forEach(d => d.exercises.forEach(e => e.sets.forEach(s => { s.done = false; }))); renderAll(); }")
    g = data(pg)["today"]["gym"]
    check(g["kind"] == "next" and g["label"] == "Sıradaki" and "hareket · ~" in g["sub"] and g["name"] == pg.evaluate("widgetDayName(state.workoutDays[nextDayIdx() ?? state.activeWorkoutDayIdx].name)"), "sıradaki gün: " + g["name"] + " · " + g["sub"])
    check(pg.evaluate("[widgetDayName('1. GÜN: Üst Vücut İtiş'), widgetDayName('Pull day'), widgetDayName('Gün 2:')]") == ["ÜST VÜCUT İTİŞ", "PULL DAY", "GÜN 2:"], "gün adı: büyük harf, Türkçe İ")
    pg.evaluate("() => { state.dayType = 'rest'; renderAll(); }"); g = data(pg)["today"]["gym"]
    check(g["kind"] == "rest" and g["label"] == "Dinlenme günü" and g["next"] == "Sıradaki" and g["sub"] == "", "dinlenme günü")
    pg.evaluate("() => { state.dayType = 'train'; state.workoutLogs.push({ id: 'z', ts: Date.now(), date: fmtDate(Date.now()), dayId: state.workoutDays[0].id, dayName: state.workoutDays[0].name, sets: 3, volume: 10, durationMin: 40 }); renderAll(); }")
    dd = data(pg); check(dd["today"]["gym"]["kind"] == "done" and dd["today"]["gym"]["label"] == "Bugün tamam" and dd["fresh"]["gym"]["kind"] == "next", "antrenman bitince Bugün tamam; yeni günde yine Sıradaki")
    pg.evaluate("() => { state.workoutDays = []; renderAll(); }"); check(data(pg)["today"]["gym"]["name"] == "", "program boşken hata yok")
    r = pg.evaluate("""() => { const W = n => ({ id: n, name: n, exercises: [{ name: 'Bench Press', kind: 'weight', sets: [{ kg: 20, reps: 8, done: n === 'A' }, { kg: 20, reps: 8, done: false }] }] }); state.workoutLogs = []; state.workoutDays = [W('A'), W('B')]; state.activeWorkoutDayIdx = 1; const x = widgetData().today.gym.name; state.activeWorkoutDayIdx = 0; state.workoutDays = []; renderAll(); return x; }""")
    check(r == "A", "antrenman sürerken başka güne bakınca widget süren antrenmanı gösterir")
    # ===== 3) Gün dönümü saati =====
    r = pg.evaluate("() => { state.settings.dayStartHour = 4; const a = new Date(widgetData().flip); state.settings.dayStartHour = 0; const z = new Date(widgetData().flip); return [a.getHours(), a > new Date(), z.getHours(), z > new Date(), (z - Date.now()) / 36e5 <= 25]; }")
    check(r == [4, True, 0, True, True], "gün, ayarlanan saatte döner: " + str(r))
    # ===== 4) Yalnız değişince gönderilir; kurulumda boş =====
    pg.wait_for_timeout(800); n = pg.evaluate("__w.sets.length"); pg.evaluate("() => { for (let i = 0; i < 5; i++) renderAll(); }"); pg.wait_for_timeout(900)
    check(pg.evaluate("__w.sets.length") == n, "değişmeyen veri yeniden gönderilmez")
    check(len(pg.evaluate("__w.sets[__w.sets.length - 1]")) < 2000, "veri küçük"); check(pg.evaluate("() => { state.settings.onboarded = false; const v = widgetData(); state.settings.onboarded = true; return v; }") is None, "kurulum bitmeden widget boş")
    # ===== 5) Dışarıdan su =====
    pg.evaluate("() => { state.waterLiters = 1; const k = todayStr(new Date(Date.now() - 864e5)); state.dailyLogs = {}; state.dailyLogs[k] = { kcal: 2000, p: 100, c: 1, f: 1, water: 2 }; renderAll(); __w.add('a', Date.now()); __w.add('b', Date.now()); __w.add('dun', Date.now() - 864e5); __w.add('eski', Date.now() - 9 * 864e5); __w.cb(); }")
    pg.wait_for_function("__w.acked.length === 4", timeout=5000)
    r = pg.evaluate("() => [state.waterLiters, state.dailyLogs[todayStr(new Date(Date.now() - 864e5))].water, $('toastWrap').textContent, state.quickSeen]")
    check(r[0] == 1.5 and r[1] == 2.25, f"bugünün suyu bugüne, dünün suyu düne: {r[0]} / {r[1]}")
    check("500 ml su eklendi. Bugün 1,5 L" in r[2], "bildirim: bugünün toplamı")
    # uygulamanın hiç açılmadığı günün suyu kaybolmaz; o gün öğün ekranlarında 0 kcal sayılmaz
    r = pg.evaluate("""() => { const k = todayStr(new Date(Date.now() - 9 * 864e5)), s = historySeries(14).find(x => x.key === k), w = JSON.stringify(weekStats()); const l = state.dailyLogs[k]; delete state.dailyLogs[k]; const w2 = JSON.stringify(weekStats()); state.dailyLogs[k] = l;
      const n = normalizeState(clone(state)).dailyLogs[k]; switchTab('progress'); setProgressView('beslenme'); setHistRange(14); const row = [...document.querySelectorAll('#pDayList .p-row')].map(x => [...x.children].map(y => y.textContent).join(' | ')), tile = $('pNutriHist').textContent;
      switchTab('nutrition'); renderNutriHistory(); const all = [...document.querySelectorAll(`[data-history-day="${k}"] > div:not(.hidden)`)].map(x => x.textContent).join(' | '); return { log: l, water: s.water, noFood: s.noFood, same: w === w2, n, row, tile, card: all }; }""")
    check(r["log"] == {"water": 0.25} and r["n"] == {"water": 0.25} and r["water"] == 0.25 and r["noFood"] and r["same"], "açılmayan günün suyu o güne yazıldı, haftalık kalori değişmedi")
    check(any("0,3 L" in x and "kcal" not in x and "–" in x for x in r["row"]) and "0/1 gün" in r["tile"], "İlerleme: yalnız sulu günde kalori yok, protein günü sayılmaz " + str(r["row"]))
    check("Öğün kaydı yok" in r["card"] and "planlanan" not in r["card"], "Geçmiş kartı: öğün kaydı yok")
    r = pg.evaluate("""() => { const k = todayStr(new Date(Date.now() - 9 * 864e5)), d = state.dailyLogs[k], S = () => { const s = historySeries(14).find(x => x.key === k); return [!!s.noFood, s.eaten, s.kcal, logIntake(d) && logIntake(d).k]; };
      openPastDay(k); pdPush({ n: 'x', k: 850, p: 40.4, c: 90.3, f: 20.2 }); const a = S(); pdRemove(0); const b = S(), d2 = clone(state.dailyLogs[k]); closeModal('pastFoodModal');
      const old = { kcal: 2000, p: 100, c: 1, f: 1, water: 2 }; pdApply(old, { k: 500, p: 20, c: 1, f: 1 }, 1); return { a, b, d2, old: dayEaten(old) }; }""")
    check(r["a"] == [False, True, 850, 850] and r["b"][0] and r["d2"] == {"water": 0.25}, "sulu güne yemek eklenince yenen sayılır, çıkarılınca eski hâline döner: " + str(r))
    check(r["old"] is False, "eski biçimde planı olan gün değişmedi")
    # kayıt hiçbir yere yazılamıyorsa istek silinmez
    pg.evaluate("() => { __w.eski = [saveSettled]; window.saveSettled = async () => false; __w.add('disk', Date.now()); __w.cb(); }"); pg.wait_for_timeout(400)
    check(pg.evaluate("[__w.water.length, state.waterLiters, state.quickSeen.includes('disk')]") == [1, 1.75, True], "kaydedilemeyen su silinmedi")
    pg.evaluate("() => { window.saveSettled = __w.eski[0]; __w.cb(); }"); pg.wait_for_function("__w.acked.includes('disk')", timeout=5000)
    # disk hatası düzelince istek, ekran çizilmesini beklemeden işlenir (veri bekçisi, 23 Aralık)
    r = pg.evaluate("""async () => { const o = idbWrite, l = Storage.prototype.setItem; window.idbWrite = () => Promise.reject(new Error('dolu')); Storage.prototype.setItem = () => { throw new Error('dolu'); };
      const w0 = state.waterLiters; state.waterLiters = 2; flushSave(true); await new Promise(x => setTimeout(x, 150)); const a = await saveSettled(); window.idbWrite = o; Storage.prototype.setItem = l;
      idbReconnectAt = 0; aykDB = aykDB || await idbOpen(); const b = await saveSettled(); const y = [a, b, idbBroken]; state.waterLiters = w0; saveState(); return y; }""")
    check(r == [False, True, False], "disk bozukken 'yazıldı' denmez, düzelince ilk istekte yazılır " + str(r))
    check(pg.evaluate("state.waterLiters") == 1.75, "yeniden gelince iki kez sayılmadı"); pg.evaluate("() => { addWater(-0.25); }")
    # yazılmakta olan kilo, dışarıdan su gelince kaybolmaz
    pg.evaluate("() => { state.workoutDays = [{ id: 'd1', name: 'A', exercises: [{ name: 'Bench Press', kind: 'weight', sets: [{ kg: 20, reps: 8, done: false }, { kg: 20, reps: 8, done: false }] }] }]; state.activeWorkoutDayIdx = 0; }")
    for q in ("__w.add('yaz', Date.now())", "__w.type = 'water'"):
        pg.evaluate("() => { switchTab('gym'); startWorkout(); }"); pg.wait_for_timeout(150); box = pg.locator('#gymRoot [data-fk$="-kg"]').first; fk = box.get_attribute("data-fk")
        box.click(); pg.keyboard.type("73,5"); pg.evaluate("() => { " + q + "; __w.cb(); }"); pg.wait_for_timeout(350)
        kg = pg.evaluate("activeDay().exercises[0].sets[0].kg"); pg.evaluate("commitActiveInput()"); pg.wait_for_timeout(100)   # kutu yeniden seçili kalır, eski değer silik görünür (v96)
        check(kg == 73.5 and pg.evaluate("activeDay().exercises[0].sets[0].kg") == 73.5 and pg.locator(f'[data-fk="{fk}"]').first.input_value() == "73,5", "yazılan kilo korundu: " + q)
        pg.evaluate("fk => { const a = fk.split('-'); updateSetData(+a[1], +a[2], 'kg', '20'); addWater(-0.25); }", fk)
    pg.evaluate("() => { __w.failAck = true; __w.add('c', Date.now()); __w.cb(); }"); pg.wait_for_function("state.waterLiters === 1.75", timeout=5000); pg.wait_for_timeout(300)
    pg.reload(); boot(pg); pg.wait_for_function("__w.acked.includes('c')", timeout=5000)
    check(pg.evaluate("state.waterLiters") == 1.75, "silme isteği ulaşmadan kapanınca aynı su iki kez sayılmaz")
    pg.evaluate("() => { __w.type = 'water'; __w.add('d', Date.now()); __w.cb(); __w.cb(); }"); pg.wait_for_function("state.waterLiters === 2.25", timeout=5000); pg.wait_for_timeout(200)
    check(pg.evaluate("state.waterLiters") == 2.25, "simge kısayolu ve Siri suyu birlikte")
    # gece yarısından sonra açılan uygulama: dün eklenen su dünün özetine
    pg.evaluate("() => { const y = todayStr(new Date(Date.now() - 864e5)); delete state.dailyLogs[y]; state.today = y; state.waterLiters = 1; dayMeals()[0].done = true; __w.add('gece', Date.now() - 864e5); __w.cb(); }")
    pg.wait_for_function("__w.acked.includes('gece')", timeout=5000)
    r = pg.evaluate("() => [state.today === logicalToday(), state.waterLiters, (state.dailyLogs[todayStr(new Date(Date.now() - 864e5))] || {}).water]"); check(r == [True, 0, 1.25], "gün dönerken eklenen su dünün özetinde: " + str(r))
    # ===== 6) Widget / kart dokunuşu =====
    pg.evaluate("() => { openProfile(); __w.type = 'nutrition'; __w.cb(); }"); pg.wait_for_function("state.activeTab === 'nutrition' && !profileIsOpen()", timeout=3000); check(True, "widget'a dokununca Beslenme açılır")
    pg.evaluate("() => { __w.type = 'gym'; __w.cb(); }"); pg.wait_for_function("state.activeTab === 'gym'", timeout=3000); check(True, "antrenman tarafına dokununca Antrenman açılır")
    pg.evaluate("() => { __w.type = 'zararli'; __w.cb(); }"); pg.wait_for_timeout(150); check(pg.evaluate("state.activeTab") == "gym", "bilinmeyen istek yok sayılır")
    # bozuk kayıt
    check(pg.evaluate("() => { const s = clone(state); s.quickSeen = { a: 1 }; const n = normalizeState(s); const z = clone(state); z.quickSeen = [1, null, 'x'.repeat(90)]; return [n.quickSeen.length, normalizeState(z).quickSeen.map(x => x.length)]; }") == [0, [40]], "bozuk quickSeen temizlenir")
    c.close()
    c, pg = page("en-US")
    pg.evaluate("() => { state.settings.lang = 'en'; state.dayType = 'train'; state.workoutLogs = []; dayMeals().forEach(m => { m.done = false; }); renderAll(); }"); d = data(pg)
    check([d["today"]["food"]["label"], d["today"]["gym"]["label"], d["protein"]] == ["Remaining", "Up next", "Protein"] and "exercises · ~" in d["today"]["gym"]["sub"] and "," in d["fresh"]["food"]["kcal"], "İngilizce: " + json.dumps(d["today"]["gym"], ensure_ascii=False))
    c.close(); b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
