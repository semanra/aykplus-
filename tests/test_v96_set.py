# v96: set girişi, set türleri, silme, sayaç, hareketli görsel
# 1) silik eski değer  2) kilo sonraki setlere  3) ✓'ye basınca yazılan kaybolmaz  4) kaydırıp silme + Geri al
# 5) ısınma seti hesap dışında (sayı, tonaj, rekor, öneri, kas, CSV)  6) eski kayıt aynen  7) düzeltme / düzenleme / değiştirme
# 8) plaka aracından ısınma ekleme  9) lb  10) bağımsız sayaç  11) iki poz  12) kilit ekranı metni  13) dil, 44 px
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT, NO_ANIM_FLAG
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(REPO, "tests", "shots"); os.makedirs(SHOTS, exist_ok=True)
PORT = 8852
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"

def fresh(b, lang="tr-TR", init=TEST_INIT, w=390):
    c = b.new_context(locale=lang, color_scheme="dark", viewport={"width": w, "height": 844}, has_touch=True, is_mobile=True, service_workers="block")
    c.add_init_script(init)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true")
    return pg
# İlk hareket: Bench, 3 set; geçmişte ısınmalı bir seans
SETUP = """(o) => { o = o || {}; const d = activeDay(), ex = d.exercises[0], now = Date.now();
  state.exerciseHistory = {}; state.workoutLogs = [];
  if (o.hist) state.exerciseHistory[exKey(ex.name)] = [o.hist];
  ex.sets = o.sets || [0, 0, 0].map(kg => ({ kg, reps: 8, target: '5–8', done: false })); ex.targetInfo = ex.sets.length + 'x5–8';
  d.exercises.length = 2; d.exercises.forEach(x => { delete x.ss; }); d.exercises[1].sets = [{ kg: 50, reps: 8, target: '8', done: false }, { kg: 50, reps: 8, target: '8', done: false }];
  state.settings.swipeHint = true; state.workoutStartedAt = 0; state.gymActive = true; state.gymView = 'today'; switchTab('gym'); stopTimer(); window.scrollTo(0, 0); }"""
def kg(pg, i, e=0): return pg.locator(f"[data-fk='w-{e}-{i}-kg']")
def sets(pg, f="kg", e=0): return pg.evaluate(f"activeDay().exercises[{e}].sets.map(s => s.{f})")
def swipe(pg, i, dist, e=0):
    pg.locator(f"[data-set-row='{e}-{i}']").scroll_into_view_if_needed()
    r = pg.locator(f"[data-set-row='{e}-{i}'] .sw-row").bounding_box()
    x, y = r["x"] + r["width"] - 75, r["y"] + 28
    pg.mouse.move(x, y); pg.mouse.down()
    for k in range(1, 7): pg.mouse.move(x - dist * k / 6, y + 1)
    pg.mouse.up()

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    pg = fresh(b)
    pg.evaluate(SETUP)
    # ===== 1) silik eski değer, 2) kilo taşıma =====
    kg(pg, 0).tap()
    check(kg(pg, 0).input_value() == "" and kg(pg, 0).get_attribute("placeholder") == "0", "dokununca kutu boş, eski değer silik")
    pg.keyboard.type("80"); kg(pg, 1).tap()
    check(sets(pg) == [80, 80, 80], f"80 yazınca sonraki setler de 80: {sets(pg)}")
    check(kg(pg, 1).input_value() == "" and kg(pg, 1).get_attribute("placeholder") == "80" and kg(pg, 2).input_value() == "80", "ikinci kutu silik 80, üçüncü kutuda 80 yazıyor")
    pg.evaluate("document.activeElement.blur()")
    check(kg(pg, 1).input_value() == "80" and sets(pg) == [80, 80, 80] and not kg(pg, 1).get_attribute("placeholder"), "yazmadan çıkınca eski değer aynen")
    kg(pg, 1).tap(); pg.keyboard.type("82,5"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [80, 82.5, 82.5], f"ikinci sette değişen kilo yalnız sonrakilere: {sets(pg)}")
    kg(pg, 0).tap(); pg.keyboard.type("85"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [85, 82.5, 82.5], "farklı kilodaki setlere dokunulmaz")
    kg(pg, 0).tap(); pg.keyboard.type("9"); pg.keyboard.press("Backspace"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg)[0] == 85 and kg(pg, 0).input_value() == "85", "yazıp silince eski değer kalır (0 olmaz)")
    kg(pg, 0).tap(); pg.keyboard.type("abc"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg)[0] == 85, "sayı olmayan yazı eski değeri bozmaz")
    kg(pg, 2).tap(); pg.keyboard.type("0"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg)[2] == 0, "bilerek yazılan 0 kaydedilir")
    # ===== 3) yazıp hemen ✓ (iPhone: düğme odağı almaz) =====
    pg.evaluate(SETUP)
    kg(pg, 0).tap(); pg.keyboard.type("60")
    pg.evaluate("document.querySelector('[onclick=\"toggleSetDone(0, 0)\"]').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))")
    pg.evaluate("document.querySelector('[onclick=\"toggleSetDone(0, 0)\"]').dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }))")
    r = pg.evaluate("({ s: activeDay().exercises[0].sets[0], timer: timer.running, ae: document.activeElement.tagName })")
    check(r["s"]["kg"] == 60 and r["s"]["done"] and sets(pg) == [60, 60, 60] and r["timer"], f"yazıp doğrudan ✓: değer kayıtlı {r['s']}")
    check(r["ae"] != "INPUT", "✓ sonrası kutudan çıkıldı (klavye kapanır)")
    kg(pg, 1).tap(); pg.keyboard.type("65"); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [60, 65, 65], "yapılmış set değişmez")

    # ===== 4) kaydırarak silme =====
    pg.evaluate(SETUP, {"sets": [{"kg": k, "reps": 8, "target": "5–8", "done": k == 1} for k in (1, 2, 3)]})
    swipe(pg, 1, 90)
    check(pg.evaluate("setSw.open && setSw.open.dataset.setRow") == "0-1" and sets(pg) == [1, 2, 3], "kısa kaydırma: Sil düğmesi açık, set duruyor")
    pg.wait_for_timeout(260)
    pg.screenshot(path=os.path.join(SHOTS, "v96-kaydir.png"))
    bx = pg.locator("[data-set-row='0-1']").bounding_box()
    pg.mouse.click(bx["x"] + bx["width"] - 30, bx["y"] + 28)
    check(sets(pg) == [1, 3] and pg.evaluate("activeDay().exercises[0].targetInfo") == "2x5–8", f"Sil'e basınca ortadaki set silinir: {sets(pg)}")
    check("2. set silindi" in pg.inner_text(".toast-wrap"), "Geri al bildirimi")
    pg.locator(".toast-wrap button", has_text="Geri al").click()
    check(sets(pg) == [1, 2, 3] and pg.evaluate("activeDay().exercises[0].targetInfo") == "3x5–8" and sets(pg, "done") == [True, False, False], "Geri al seti ve işaretleri getirir")
    swipe(pg, 2, 260)
    check(sets(pg) == [1, 2], "uzun kaydırma doğrudan siler")
    swipe(pg, 1, 90); pg.mouse.click(60, 20)   # başlık yazısı (200 px artık büyüteç, v100)
    pg.wait_for_function("!document.querySelector('.sw-on')")
    check(sets(pg) == [1, 2], "başka yere dokununca kapanır, silinmez")
    r = pg.locator("[data-set-row='0-1'] .sw-row").bounding_box()
    pg.mouse.move(r["x"] + 200, r["y"] + 28); pg.mouse.down(); pg.mouse.move(r["x"] + 197, r["y"] + 80, steps=5); pg.mouse.up()
    check(pg.locator(".sw-on").count() == 0, "dikey hareket kaydırma sayılmaz")
    swipe(pg, 1, 260); swipe(pg, 0, 260)
    check(sets(pg) == [1] and pg.locator(".sw-on").count() <= 1, "tek kalan set kaydırarak silinmez")
    pg.evaluate("deleteSet(0, 0)"); check(sets(pg) == [1], "tek set hiçbir yoldan silinmez")

    # ===== 5) set türleri =====
    H = {"ts": int(time.time() * 1000) - 3 * 864 * 10**5, "logId": "w1", "kind": "weight", "sets": [{"kg": 80, "reps": 8}, {"kg": 80, "reps": 8}, {"kg": 60, "reps": 4, "tp": "d"}], "warm": [{"kg": 40, "reps": 10}]}
    W = lambda kg, reps, **k: {"kg": kg, "reps": reps, "target": "5–8", "done": False, **k}
    pg.evaluate("n => { window.__nm = n }", 1)
    H["name"] = pg.evaluate("activeDay().exercises[0].name")
    pg.evaluate(SETUP, {"hist": H, "sets": [W(40, 10), W(80, 8), W(80, 8), W(60, 12)]})
    pg.click("[data-set-no='0-0']"); pg.wait_for_selector("[data-set-type='w']"); pg.wait_for_timeout(50)
    pg.screenshot(path=os.path.join(SHOTS, "v96-tur.png"))
    pg.click("[data-set-type='w']")
    pg.click("[data-set-no='0-3']"); pg.click("[data-set-type='d']")
    check(sets(pg, "tp") == ["w", None, None, "d"], f"tür seçimi: {sets(pg, 'tp')}")
    check(pg.evaluate("activeDay().exercises[0].targetInfo") == "3x5–8", "hedef yazısı ısınmasız sayıyla")
    nos = pg.evaluate("[...document.querySelectorAll('#exCard_0 [data-set-no]')].map(b => b.getAttribute('aria-label').split(',')[0])")
    check(nos == ["Isınma 1", "1. set", "2. set", "3. set"], f"numaralar: {nos}")
    prev = pg.evaluate("[...document.querySelectorAll('#exCard_0 [data-set-row]')].map(r => r.querySelector('.grid').children[1].textContent)")
    check(prev == ["40×10", "80×8", "80×8", "60×4"], f"Önceki sütunu türe göre eşleşir: {prev}")
    sg = pg.evaluate("overloadSuggestion(activeDay().exercises[0])")
    check(sg and sg["type"] == "up" and sg["kg"] == 82.5, f"öneri ısınma ve drop setten etkilenmez: {sg}")
    pg.click("[onclick='applySuggestion(0)']")
    check(sets(pg) == [40, 82.5, 82.5, 60], f"öneriyi uygula yalnız çalışma setlerine: {sets(pg)}")
    check(pg.inner_text("#gymProgText").startswith("0/" + str(pg.evaluate("3 + workSets(activeDay().exercises[1]).length"))), "ilerleme sayısında ısınma yok")
    pg.evaluate("activeDay().exercises[0].rest = 120")
    day0 = pg.evaluate("state.activeWorkoutDayIdx")
    pg.evaluate("toggleSetDone(0, 0)")
    r = pg.evaluate("({ left: Math.round((timer.endAt - Date.now()) / 1000), eff: document.querySelectorAll('[data-effort-row]').length, pr: activeDay().exercises[0].sets[0].pr, prog: $('gymProgText').textContent })")
    check(55 <= r["left"] <= 60 and r["eff"] == 0 and not r["pr"] and r["prog"].startswith("0/"), f"ısınma ✓: en çok 60 sn dinlenme, zorluk satırı ve rekor yok {r}")
    pg.evaluate("void finishAndLogWorkout()"); pg.wait_for_selector("#uiDlgOk")
    check("Yalnız ısınma" in pg.inner_text("#uiDlgTitle"), "yalnız ısınma yapılmışsa açık uyarı"); pg.click("#uiDlgOk")
    pg.evaluate("activeDay().exercises[0].sets[1].reps = 9; toggleSetDone(0, 1)")
    check(pg.evaluate("activeDay().exercises[0].sets[1].pr") is True, "çalışma setinde rekor çalışıyor")
    pg.evaluate("toggleSetDone(0, 2)")
    check(not pg.evaluate("timer.running"), "sıradaki drop set: dinlenme başlamaz")
    pg.evaluate("setSetType(0, 2, 'f')")
    check(pg.evaluate("activeDay().exercises[0].sets[2].e") == 4, "tükeniş türü zorluğu Tükeniş yapar")
    pg.evaluate("toggleSetDone(0, 3)")
    pg.evaluate("void finishAndLogWorkout()"); pg.wait_for_selector("#uiDlgOk"); pg.click("#uiDlgOk"); pg.wait_for_selector("#finBody #finSets")
    pg.evaluate("day => { state.activeWorkoutDayIdx = day; }", day0)   # v98: bitince sıradaki güne geçilir; aşağıdakiler biten güne bakar
    r = pg.evaluate("(() => { const h = historyFor(activeDay().exercises[0].name); return { s: h[h.length - 1], log: state.workoutLogs[0], left: activeDay().exercises[0].sets } })()")
    check(r["s"]["sets"] == [{"kg": 82.5, "reps": 9}, {"kg": 82.5, "reps": 5, "e": 4, "tp": "f"}, {"kg": 60, "reps": 12, "tp": "d"}] and r["s"]["warm"] == [{"kg": 40, "reps": 10}], f"geçmişte ısınma ayrı: {r['s']}")
    check(r["log"]["sets"] == 3 and r["log"]["volume"] == round(82.5 * 14 + 720) and r["log"]["prs"] == 1, f"kayıt özeti ısınmasız: {r['log']['sets']} set, {r['log']['volume']} kg")
    check([s.get("tp") for s in r["left"]] == ["w", None, "f", "d"] and not any(s["done"] for s in r["left"]), "türler programda kalır, işaretler temiz")
    pg.evaluate("closeModal('finishModal')")
    check(pg.evaluate("csvWorkouts().rows.filter(r => r[6] !== '').length") == 6 and pg.evaluate("weeklyMuscleSets(Date.now() - 864e5)['Göğüs']") == 3, "CSV ve haftalık kas setleri ısınmasız")
    # düzeltme: türler ve ısınma korunur
    pg.evaluate("openEditLog(0)"); pg.fill("[data-el-in='0-0-kg']", "85"); pg.click("#elSave")
    r = pg.evaluate("(() => { const h = historyFor(activeDay().exercises[0].name); return h[h.length - 1] })()")
    check(r["sets"][0]["kg"] == 85 and r["sets"][1].get("tp") == "f" and r["sets"][2].get("tp") == "d" and r["warm"] == [{"kg": 40, "reps": 10}], "antrenmanı düzelt: türler ve ısınma korunur")
    # hareketi düzenle: sayı çalışma seti
    pg.evaluate("openEditExercise(0)")
    check(pg.input_value("#exSetCount") == "3" and pg.input_value("#exStartKg") == "82,5", "düzenle penceresi çalışma setlerini gösterir")
    pg.fill("#exSetCount", "2"); pg.fill("#exStartKg", "90"); pg.evaluate("saveExerciseModal()")
    check(sets(pg) == [40, 90, 90] and sets(pg, "tp") == ["w", None, "f"], f"2 sete inince ısınma kalır, kilo yalnız çalışma setlerinde: {sets(pg)}")
    pg.evaluate("openEditExercise(0)"); pg.fill("#exSetCount", "4"); pg.evaluate("saveExerciseModal()")
    check(len(sets(pg)) == 5 and sets(pg, "tp") == ["w", None, "f", None, None], "4 sete çıkınca normal set eklenir")
    # değiştir: ısınma taşınmaz
    pg.evaluate("swapExercise(0, 'Incline Dumbbell Press')")
    check(sets(pg, "tp") == [None] * 4, "hareketi değiştirince ısınma ve türler temiz")
    # süperset: önce ısınmalar
    pg.evaluate("""() => { const d = activeDay(); d.exercises.forEach((x, i) => { x.kind = 'weight'; x.ss = 'g'; x.sets = [{ kg: 20, reps: 10, target: '8', done: false, tp: 'w' }, { kg: 50, reps: 8, target: '8', done: false }, { kg: 50, reps: 8, target: '8', done: false }]; }); renderAll(); }""")
    seq = []
    for _ in range(6):
        q = pg.evaluate("nextSetPtr(activeDay())"); seq.append((q["e"], q["s"])); pg.evaluate("q => toggleSetDone(q.e, q.s)", q)
    check(seq == [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)], f"süperset sırası ısınmayla: {seq}")

    # ===== 6) eski / bozuk kayıt =====
    old = pg.evaluate("""() => { const s = JSON.parse(JSON.stringify(window.AYK_TEST_SEED)); const ex = s.workoutDays[0].exercises[0];
      s.exerciseHistory = { [exKey(ex.name)]: [{ ts: 1, logId: 'a', kind: 'weight', name: ex.name, sets: [{ kg: 50, reps: 5, e: 2 }] }] };
      const n = normalizeState(JSON.parse(JSON.stringify(s))); return { same: JSON.stringify(n.workoutDays[0].exercises[0].sets.map(x => Object.keys(x))) , h: n.exerciseHistory, before: s.exerciseHistory }; }""")
    check(old["h"] == old["before"] and "tp" not in old["same"], "eski kayıtta set ve geçmiş aynen, yeni alan eklenmez")
    r = pg.evaluate("""() => { const s = JSON.parse(JSON.stringify(state)), d = s.workoutDays[0].exercises; d[0].sets[0].tp = '<img src=x onerror=alert(1)>'; d[0].sets[1].tp = 'constructor'; d[0].sets[2].tp = 'd'; d[1].kind = 'time'; d[1].sets = [{ sec: 30, tp: 'w' }];
      s.exerciseHistory = { a: [{ ts: 5, kind: 'weight', name: 'a', sets: [{ kg: 1, reps: 1 }], warm: 'bozuk' }], b: [{ ts: 5, kind: 'weight', name: 'b', sets: [{ kg: 1, reps: 1 }], warm: [null, 3, { kg: 20, reps: 5 }] }] };
      const n = normalizeState(s); return { tp: n.workoutDays[0].exercises[0].sets.map(x => x.tp || ''), t: n.workoutDays[0].exercises[1].sets[0].tp || '', a: n.exerciseHistory.a[0].warm || null, b: n.exerciseHistory.b[0].warm }; }""")
    check(r == {"tp": ["", "", "d"], "t": "", "a": None, "b": [{"kg": 20, "reps": 5}]}, f"bozuk tür ve ısınma alanları temizlenir: {r}")

    # ===== 8) plaka aracı → ısınma ekle, Önceki'ye dokun =====
    H2 = {**H, "warm": None}; H2.pop("warm")
    pg.evaluate(SETUP, {"hist": H2, "sets": [W(100, 5), W(100, 5)]})
    pg.evaluate("openPlateTool(0)"); pg.click("#warmAddBtn")
    s1 = pg.evaluate("activeDay().exercises[0].sets")
    wn = sum(1 for s in s1 if s.get("tp") == "w")
    check(wn >= 3 and all(s.get("tp") == "w" for s in s1[:wn]) and [s["kg"] for s in s1[wn:]] == [100, 100] and s1[0]["kg"] < s1[wn - 1]["kg"] < 100, f"{wn} ısınma seti başa eklendi: {[s['kg'] for s in s1]}")
    pg.evaluate("openPlateTool(0)"); check(pg.input_value("#ptKg") == "100", "araç çalışma kilosunu açar (ısınmayı değil)"); pg.click("#warmAddBtn")
    check(len(sets(pg)) == wn + 2, "ikinci kez eklemek çoğaltmaz, yeniler")
    pg.locator(".toast-wrap button", has_text="Geri al").last.click(); check(len(sets(pg)) == wn + 2, "Geri al")
    pg.click(f"[data-prev='0-{wn}']")
    check(pg.evaluate(f"(s => [s.kg, s.reps])(activeDay().exercises[0].sets[{wn}])") == [80, 8], "Önceki'ye dokununca 80×8 yazılır")
    b44 = pg.evaluate("[...document.querySelectorAll('#exCard_0 [data-set-no], #exCard_0 [data-prev], #gymTimerBtn')].filter(x => { const r = x.getBoundingClientRect(); return r.width < 44 || r.height < 44 }).map(x => x.outerHTML.slice(0, 60))")
    check(not b44, f"dokunma alanları en az 44 px: {b44}")

    # ===== 9) lb =====
    pg.evaluate("setUnits('imperial')"); pg.evaluate(SETUP, {"sets": [W(20, 8), W(20, 8), W(20, 8)]})
    kg(pg, 0).tap(); ph = kg(pg, 0).get_attribute("placeholder"); pg.keyboard.type(ph.replace(",", ",")); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [20, 20, 20], f"lb: gösterilen değer ({ph}) yeniden yazılınca kayıt kaymaz")
    kg(pg, 0).tap(); pg.keyboard.type("135"); pg.evaluate("document.activeElement.blur()")
    v = sets(pg); check(v[0] == v[1] == v[2] and kg(pg, 2).input_value() == "135", f"lb: 135 üç sette de: {v}")
    pg.evaluate("setUnits('metric')")

    # ===== 10) bağımsız sayaç =====
    pg.evaluate(SETUP); check(pg.locator("#gymTimerBtn").is_visible(), "antrenmanda üst çubukta sayaç düğmesi")
    pg.click("#gymTimerBtn"); pg.click("[data-quick-sec='120']")
    check(pg.evaluate("timer.running && Math.round((timer.endAt - Date.now()) / 1000)") in (119, 120) and pg.inner_text("#restPillLabel").strip().upper().startswith("SAYA"), "2:00 sayaç başladı")
    check(not any(sets(pg, "done")), "sayaç set işaretlemez")
    pg.evaluate("switchTab('nutrition')"); check(not pg.locator("#gymTimerBtn").is_visible(), "başka sekmede düğme yok")
    pg.evaluate("stopTimer(); switchTab('gym')")
    # ===== 12) kilit ekranı metni =====
    pg.evaluate(SETUP, {"sets": [W(80, 8), W(80, 7)]}); pg.evaluate("toggleSetDone(0, 0)")
    check(pg.evaluate("ntNextText()") == "Sıradaki: 2. set · 80 kg × 7", "kilit ekranı: " + pg.evaluate("ntNextText()"))
    pg.evaluate("toggleSetDone(0, 1)"); nx = pg.evaluate("[ntNextText(), exNameL(activeDay().exercises[1].name)]")
    check(nx[1][:20] in nx[0] and len(nx[0]) <= 60, "sıradaki başka hareketse adı da yazar: " + nx[0])
    pg.evaluate("stopTimer(); state.gymActive = false; renderAll()"); check(pg.evaluate("ntNextText()") == "", "antrenman yoksa boş")
    # ===== profesyonel kullanıcı denemesi =====
    pg.evaluate("state.gymActive = true"); pg.evaluate(SETUP, {"sets": [W(20, 10, tp="w"), W(30, 8, tp="w"), W(50, 5, tp="w"), W(65, 3, tp="w"), W(80, 8), W(80, 8), W(80, 8)]})
    pg.evaluate("activeDay().exercises[0].rest = 120; window.scrollTo(0, 0)")
    kapali = []
    for i in range(6):
        pg.evaluate("i => toggleSetDone(0, i)", i)
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        if not pg.evaluate("i => { const r = document.querySelector(`[data-set-row='0-${i}'] .sw-row`).getBoundingClientRect(), p = $('restPillInner').getBoundingClientRect(); return r.bottom <= p.top && r.top > 60 }", i + 1): kapali.append(i + 1)
    check(not kapali, f"✓ sonrası sıradaki set sayacın arkasında kalmaz: {kapali}")
    pg.evaluate("stopTimer(); openSetSheet(0, 5)")
    r = pg.evaluate("[...document.querySelectorAll('[data-set-type]')].map(b => { const o = b.getBoundingClientRect(), k = b.children[1].getBoundingClientRect(); return Math.min(k.top - o.top, o.bottom - k.bottom) })")
    check(min(r) >= 6, f"set türü satırlarında yazı kenara yapışmaz: {r}"); pg.evaluate("closeModal('exSheet')")
    pg.evaluate("state.weight = 105; switchTab('progress')"); pg.click("#pWeighBtn")
    check(pg.input_value("#uiDlgInput") == "" and pg.get_attribute("#uiDlgInput", "placeholder") == "105" and pg.get_attribute("#uiDlgInput", "inputmode") == "decimal", "tartı: eski kilo silik, sayı klavyesi")
    pg.keyboard.type("104,3"); pg.click("#uiDlgOk"); pg.wait_for_function("state.weight === 104.3")
    check(True, "tartı: silmeden yazılan kilo kaydedildi")
    pg.click("#pWeighBtn"); pg.keyboard.press("Enter"); pg.wait_for_function("!uiDlg")
    check(pg.evaluate("state.weight") == 104.3, "tartı: yazmadan Kaydet eski kiloyu kaydeder")
    pg.evaluate("void uiAsk({ title: 'a', input: { value: 'Ad' } })")
    check(pg.input_value("#uiDlgInput") == "Ad" and pg.get_attribute("#uiDlgInput", "inputmode") == "text", "ad sorulan pencerede metin aynen durur"); pg.evaluate("uiDialogDone(false); switchTab('gym')")
    # ===== onaylanan öneriler: + Isınma, bugünlük değiştirme =====
    pg.evaluate("window.scrollTo(0, 0); Object.assign(activeDay().exercises[0], { kind: 'weight', name: 'Barbell Bench Press', equip: 'plates' })")
    pg.evaluate(SETUP, {"sets": [W(80, 8), W(80, 8), W(80, 8)]})
    pg.click("[data-warm-add='0']")
    check(sets(pg, "tp")[:4] == ["w"] * 4 and sets(pg)[4:] == [80, 80, 80] and sets(pg)[0] == 20, f"+ Isınma: tek dokunuşla önerilen setler {sets(pg)}")
    pg.click("[data-warm-add='0']"); check(sets(pg, "tp") == ["w"] * 5 + [None] * 3 and sets(pg)[4] == sets(pg)[3], "+ Isınma yeniden: bir tane daha")
    pg.evaluate("toggleSetDone(0, 5)"); check(pg.locator("[data-warm-add='0']").count() == 0, "çalışma seti yapılınca + Isınma kalkar")
    pg.evaluate("stopTimer()"); pg.evaluate(SETUP); pg.click("[data-warm-add='0']")
    check(sets(pg, "tp") == ["w", None, None, None] and sets(pg)[0] == 0, "kilo boşsa tek boş ısınma seti")
    check(pg.locator("[data-set-no='0-1'] .set-car").count() == 1, "set numarasında ok")
    names = lambda: pg.evaluate("activeDay().exercises.map(x => [x.name, x.sets.length])")
    flags = lambda: pg.evaluate("activeDay().exercises.some(x => x.sw || x.swR) || !!activeDay().swaps")
    def bitir(cevap):
        pg.evaluate("() => { window.__gun = state.activeWorkoutDayIdx; }")
        pg.evaluate("void finishAndLogWorkout()"); pg.wait_for_function("uiDlg && $('uiDlgOk').textContent === 'Kaydet'"); pg.click("#uiDlgOk")
        soru = ""
        for cevap in ([cevap] if isinstance(cevap, str) and cevap else cevap or []):
            pg.wait_for_function("uiDlg && $('uiDlgOk').textContent === 'Programda kalsın'"); soru = pg.inner_text("#uiDlgMsg")
            pg.evaluate("window.__d = uiDlg"); pg.click("#uiDlgCancel" if cevap == "bugun" else "#uiDlgOk"); pg.wait_for_function("uiDlg !== window.__d")
        pg.wait_for_selector("#finBody #finSets"); pg.evaluate("closeModal('finishModal'); state.activeWorkoutDayIdx = window.__gun; state.gymActive = true; renderAll()")   # v98: biten güne dön
        return soru
    CR = "Cable Seated Row"; CR = pg.evaluate("Object.keys(EX_IMG).find(n => /Cable/.test(n) && /Row/.test(n))")
    ss0 = {"sets": [W(60, 8), W(60, 8), W(60, 8)]}
    pg.evaluate(SETUP, ss0); pg.evaluate("activeDay().exercises[0].rest = 111"); n0 = names()
    pg.evaluate("n => swapExercise(0, n)", CR); pg.evaluate("toggleSetDone(0, 0)")
    pg.evaluate("window.__r = JSON.stringify(normalizeState(JSON.parse(JSON.stringify(state))).workoutDays)")
    check(pg.evaluate("window.__r === JSON.stringify(state.workoutDays)"), "uygulama kapanıp açılınca asıl hareket hatırlanır")
    q = bitir("bugun")
    check("Barbell Bench Press yerine" in q and names() == n0 and not flags() and pg.evaluate("activeDay().exercises[0].rest") == 111, f"Sadece bugün: program aslına döner {names()} · {q}")
    check(pg.evaluate("n => historyFor(n).length", CR) == 1, "bugün yapılan hareket geçmişte durur")
    pg.evaluate(SETUP, ss0); pg.evaluate("toggleSetDone(0, 0)"); pg.evaluate("n => swapExercise(0, n)", CR); pg.evaluate("toggleSetDone(1, 0)")
    check(names()[:2] == [["Barbell Bench Press", 1], [CR, 2]], "yarıda değiştirme: iki satır"); bitir("bugun")
    check(names() == n0 and not flags(), f"yarıda değişti + Sadece bugün: tek satır, 3 set {names()}")
    pg.evaluate(SETUP, ss0); pg.evaluate("toggleSetDone(0, 0)"); pg.evaluate("n => swapExercise(0, n)", CR); pg.evaluate("toggleSetDone(1, 0)"); bitir("kalsin")
    check(names() == [[CR, 3], n0[1]] and not flags(), f"yarıda değişti + Programda kalsın: yenisi 3 setle yerine geçer {names()}")
    pg.evaluate("Object.assign(activeDay().exercises[0], { name: 'Barbell Bench Press', equip: 'plates' })"); pg.evaluate(SETUP, ss0)
    pg.evaluate("n => swapExercise(0, n)", CR); pg.evaluate("toggleSetDone(0, 0); swapExercise(0, 'Push-Up (Şınav) / Weighted Push-Up'); toggleSetDone(1, 0)"); bitir("bugun")
    check(names() == n0 and not flags(), f"iki kez değiştirme + Sadece bugün: asıl program {names()}")
    pg.evaluate(SETUP, ss0); pg.evaluate("n => { swapExercise(0, n); swapExercise(0, 'Barbell Bench Press'); }", CR)
    check(names() == n0 and not flags() and sets(pg) == [60, 60, 60], "vazgeçip aslına dönünce setler aynen, soru yok"); pg.evaluate("toggleSetDone(0, 0)"); bitir("")
    pg.evaluate("n => { state.gymActive = false; swapExercise(0, n); }", CR); check(not flags(), "antrenman dışında değiştirmek doğrudan programı değiştirir")
    pg.evaluate("state.gymActive = true; stopTimer(); Object.assign(activeDay().exercises[0], { name: 'Barbell Bench Press', equip: 'plates' }); renderAll()")
    x = pg.evaluate("""() => { const f = d => { const s = JSON.parse(JSON.stringify(state)); d(s.workoutDays[0]); return normalizeState(s).workoutDays[0]; };
      const a = f(d => { d.swaps = 'x'; d.exercises[0].sw = 'q'; d.exercises[0].swR = 'org'; d.exercises[1].swR = 5; }), k = d => JSON.stringify(d.exercises);
      const b = f(d => { d.swaps = [null, { id: 'a' }, { id: '<b>', org: { name: 'A' } }, { id: 'ok', at: 'z', org: { name: 'A', sets: 'bozuk', ss: 4, sw: 'q' }, add: 'x' }]; d.exercises[0].sw = 'ok'; d.exercises[0].swR = 'w'; });
      return [a.swaps === undefined, k(a) === JSON.stringify(state.workoutDays[0].exercises), b.swaps.length === 1, b.swaps[0].at === 0, Array.isArray(b.swaps[0].org.sets), b.swaps[0].org.ss === undefined, b.swaps[0].add === 0, b.exercises[0].sw === 'ok', b.exercises[0].swR === undefined]; }""")
    check(all(x), f"bozuk değiştirme alanları temizlenir, hareketler aynen {x}")
    # veri bekçisi bulguları
    PROG = """() => { stopTimer(); const st = kg => [0, 1, 2].map(() => ({ kg, reps: 8, target: '5–8', done: false })), d = activeDay(); delete d.swaps;
      d.exercises = [['Barbell Bench Press', 60, 'g1'], ['Lateral Raise (Dambıl)', 10, 'g1'], ['Barbell Bench Press', 30]].map(([name, kg, ss]) => ({ name, kind: 'weight', targetInfo: '3x5–8', note: '', rest: 90, sets: st(kg), ...(ss ? { ss } : {}) }));
      state.gymActive = true; renderAll(); window.__p0 = oz(); }"""
    pg.evaluate("window.oz = () => JSON.stringify(activeDay().exercises.map(x => [x.name, x.sets.length, x.sets[0].kg, x.ss || '', x.rest]))")
    PU, KO = "Push-Up (Şınav) / Weighted Push-Up", "Treadmill Run (Koşu Bandı)"
    ayni = lambda: pg.evaluate("oz() === window.__p0") and not flags()
    def sen(ad, js, cevap, kosul=None):
        pg.evaluate(PROG); pg.evaluate("([js, CR, PU, KO]) => new Function('CR', 'PU', 'KO', js)(CR, PU, KO)", [js, CR, PU, KO]); bitir(cevap)
        check((kosul or ayni)(), f"{ad}: {pg.evaluate('oz()')}")
    say = lambda *b: (lambda: pg.evaluate("activeDay().exercises.map(x => [x.name, x.sets.length, x.ss ? 1 : 0])") == [list(i) for i in b] and not flags())
    LR = "Lateral Raise (Dambıl)"; BB = "Barbell Bench Press"
    sen("süperset geri gelir", "swapExercise(0, CR); toggleSetDone(0, 0)", "bugun")
    sen("süperset yarıda da geri gelir", "toggleSetDone(0, 0); swapExercise(0, CR); toggleSetDone(1, 0)", "bugun")
    sen("süperset araya kardiyo girince de geri gelir", "swapExercise(0, KO); toggleSetDone(0, 0)", "bugun")
    sen("süperset programda kalsın", "toggleSetDone(0, 0); swapExercise(0, CR); toggleSetDone(1, 0)", "kalsin", say([CR, 3, 1], [LR, 3, 1], [BB, 3, 0]))
    sen("ısınmaya çevrilen son set donma yapmaz", "toggleSetDone(0, 0); swapExercise(0, CR); activeDay().exercises[1].sets[1].tp = 'w'; toggleSetDone(1, 0)", "kalsin", lambda: names()[0] == [CR, 3] and not flags())
    sen("yenisi kaldırılınca asıl kaybolmaz", "swapExercise(0, CR); removeExercise(0); toggleSetDone(0, 0)", "")
    sen("yarıda, yenisi kaldırılınca asıl 3 set", "toggleSetDone(0, 0); swapExercise(0, CR); removeExercise(1)", "")
    sen("iki değişiklik, sonuncusu kaldırılınca asıl kalır", "swapExercise(0, CR); toggleSetDone(0, 0); swapExercise(0, PU); removeExercise(1)", "")
    sen("iki değişiklik + programda kalsın 3 set", "swapExercise(0, CR); toggleSetDone(0, 0); swapExercise(0, PU); toggleSetDone(1, 0)", "kalsin", say([PU, 3, 1], [LR, 3, 1], [BB, 3, 0]))
    sen("aynı hareket iki kez: öteki satıra dokunulmaz", "toggleSetDone(2, 0); swapExercise(2, CR); removeExercise(2); toggleSetDone(2, 0)", "bugun")
    sen("çıkıp Programım'dan değiştirme de korunur", "toggleSetDone(0, 0); state.gymActive = false; swapExercise(0, CR); state.gymActive = true; toggleSetDone(1, 0)", "bugun")
    sen("bitmiş eski satırdan değiştirme programa girmez", "toggleSetDone(0, 0); swapExercise(0, CR); swapExercise(0, PU); toggleSetDone(1, 0)", "bugun")
    PL = "Plank / RKC Plank"; TM = "{ name: '%s', kind: 'time', targetInfo: '3x45 sn', note: '', rest: 60, sets: [0, 1, 2].map(() => ({ sec: 45, target: '45 sn', done: false })) }" % PL
    say2 = lambda *b: (lambda: pg.evaluate("activeDay().exercises.map(x => [x.name, x.sets.length])") == [list(i) for i in b] and not flags())
    sen("süreli harekete geçince set silinmez", f"swapExercise(0, '{PL}'); toggleSetDone(0, 0)", "kalsin", say2([PL, 3], [LR, 3], [BB, 3]))
    sen("süreli hareket yarıda", f"toggleSetDone(0, 0); swapExercise(0, '{PL}'); toggleSetDone(1, 0)", "kalsin", say2([PL, 3], [LR, 3], [BB, 3]))
    sen("tikler sıfırlanınca da 3 set", "toggleSetDone(0, 0); swapExercise(0, CR); activeDay().exercises[0].sets[0].done = false; toggleSetDone(1, 0)", "kalsin", say2([CR, 3], [LR, 3], [BB, 3]))
    sen("asıl satır kaldırılınca da 3 set", "toggleSetDone(0, 0); swapExercise(0, CR); removeExercise(0); toggleSetDone(0, 0)", "kalsin", say2([CR, 3], [LR, 3], [BB, 3]))
    sen("kardiyodan geri: 3 set, süperset durur", "swapExercise(0, KO); swapExercise(0, CR); toggleSetDone(0, 0)", "kalsin", say([CR, 3, 1], [LR, 3, 1], [BB, 3, 0]))
    sen("alttaki aynı adlı hareket süpersete girmez", "swapExercise(1, CR); toggleSetDone(1, 0)", "bugun")
    sen("süperset üyesi kardiyo, öteki değişti", "swapExercise(0, KO); swapExercise(1, CR); toggleSetDone(1, 0); toggleSetDone(0, 0)", ["bugun", "kalsin"], say([BB, 3, 1], [CR, 3, 1], [BB, 3, 0]))
    sen("elle çözülen süperset geri gelmez", "swapExercise(0, CR); ssUnlink(0); toggleSetDone(0, 0)", "kalsin", say([CR, 3, 0], [LR, 3, 0], [BB, 3, 0]))
    sen("yenisi kaldırılıp eski satırdan yeniden seçilince sorulur", "toggleSetDone(0, 0); swapExercise(0, CR); removeExercise(1); swapExercise(0, PU); toggleSetDone(1, 0)", "kalsin", say([PU, 3, 1], [LR, 3, 1], [BB, 3, 0]))
    pg.evaluate(PROG); pg.evaluate("n => { swapExercise(0, n); removeExercise(0); }", CR); check(ayni() and pg.locator(".toast-note").count() == 1, "yenisi kaldırılınca asıl hemen görünür, bildirimde yazar")
    n1 = pg.evaluate("n => historyFor(n).length", BB)
    sen("bütün setleri yapılmış hareket değişince setler kaybolmaz", "[0, 1, 2].forEach(i => toggleSetDone(0, i)); swapExercise(0, CR); toggleSetDone(1, 0)", "bugun")
    check(pg.evaluate("n => historyFor(n).slice(-1)[0].sets.length", BB) == 3 and pg.evaluate("n => historyFor(n).length", BB) == n1 + 1, "…ve geçmişe yazılır")
    sen("yarıda değişince antrenmanda ayarlanan dinlenme kalır", "toggleSetDone(0, 0); swapExercise(0, CR); activeDay().exercises[0].rest = 200; toggleSetDone(1, 0)", "bugun", lambda: pg.evaluate("activeDay().exercises[0].rest") == 200)
    pg.evaluate(PROG); pg.evaluate("n => { toggleSetDone(0, 0); swapExercise(0, n); void copyWorkoutDay(); }", CR); pg.wait_for_function("uiDlg && $('uiDlgOk').textContent === 'Kopyala'"); pg.click("#uiDlgOk")
    pg.wait_for_function("state.workoutDays[state.workoutDays.length - 1] === activeDay() && /kopya/.test(activeDay().name)")
    check([x[:1] + x[1:3] for x in json.loads(pg.evaluate("oz()"))] == [[BB, 3, 60], [LR, 3, 10], [BB, 3, 30]] and not flags(), "günü kopyalama asıl programı kopyalar")
    pg.evaluate("state.workoutDays.pop(); state.activeWorkoutDayIdx = 0"); pg.evaluate(PROG); pg.evaluate(SETUP)
    # ===== 0 kg: "Vücut" / geçen seferki kilo =====
    ZERO = """([ad, hist, equip]) => { stopTimer(); const d = activeDay(); delete d.swaps; state.exerciseHistory = {}; if (hist) state.exerciseHistory[exKey(ad)] = [{ ts: Date.now() - 1e8, logId: 'z', kind: 'weight', name: ad, sets: hist.map(kg => ({ kg, reps: 8 })) }];
      d.exercises[0] = { name: ad, kind: 'weight', targetInfo: '3x8', note: '', rest: 0, ...(equip ? { equip } : {}), sets: [0, 1, 2].map(() => ({ kg: 0, reps: 8, target: '8', done: false })) }; state.gymActive = true; renderAll(); }"""
    box = lambda i: pg.evaluate("i => { const e = document.querySelector(`[data-fk='w-0-${i}-kg']`); return [e.value, e.placeholder]; }", i)
    BS = "Bulgarian Split Squat (Dumbbell / Barbell)"
    pg.evaluate(ZERO, [BS, [20, 20], ""])
    check(box(0) == ["", "Vücut"], f"split squat 0 kg: kutuda Vücut {box(0)}")
    pg.evaluate("toggleSetDone(0, 0)"); check(sets(pg) == [0, 0, 0] and box(0) == ["", "Vücut"], "✓: 0 kg kaydedilir, geçen seferki 20 zorla yazılmaz")
    kg(pg, 1).click(); pg.keyboard.type("16"); pg.click("[data-set-row='0-1'] [aria-label='Seti tamamla']")
    check(sets(pg) == [0, 16, 16] and box(1)[0] == "16", f"dambıl alınca kilo yazılır, sonrakine geçer {sets(pg)}")
    kg(pg, 2).click(); pg.keyboard.type("0"); pg.evaluate("document.activeElement.blur()"); check(sets(pg)[2] == 0 and box(2) == ["", "Vücut"], f"0 yazınca yine Vücut {box(2)}")
    kg(pg, 2).click(); check(box(2) == ["", "Vücut"], "dokununca silik Vücut"); pg.evaluate("document.activeElement.blur()"); check(sets(pg)[2] == 0, "yazmadan çıkınca değişmez")
    check(pg.evaluate("sessionSummary({ kind: 'weight', name: 'Push-Up (Şınav) / Weighted Push-Up', sets: [{ kg: 0, reps: 12 }, { kg: 5, reps: 8 }] })") == "Vücut×12 · 5×8", "özette Vücut×12")
    pg.evaluate(ZERO, ["Barbell Bench Press", [60, 55], ""])
    check([box(i) for i in range(3)] == [["", "60"], ["", "55"], ["", "55"]], "bench boşken geçen seferki kilo silik")
    pg.click("[data-set-row='0-0'] [aria-label='Seti tamamla']"); check(sets(pg) == [60, 0, 0] and box(0)[0] == "60", f"✓: silik kilo kaydedilir {sets(pg)}")
    kg(pg, 1).click(); pg.keyboard.type("0"); pg.click("[data-set-row='0-1'] [aria-label='Seti tamamla']")
    check(sets(pg) == [60, 0, 0] and box(1)[0] == "0" and box(2)[0] == "0", f"elle 0 yazılırsa 0 kalır, sonrakine de geçer {sets(pg)}")
    check(pg.evaluate("normalizeState(JSON.parse(JSON.stringify(state))).workoutDays[0].exercises[0].sets[1].z") == 1, "elle yazılan 0 yeniden açılınca da hatırlanır")
    pg.evaluate("state.workoutStartedAt = Date.now()"); bitir(""); check(pg.evaluate("activeDay().exercises[0].sets.every(s => s.z === undefined)") and pg.evaluate("historyFor('Barbell Bench Press').slice(-1)[0].sets.map(s => s.kg)") == [60, 0], "bitince geçmiş doğru, işaret silinir")
    pg.evaluate(ZERO, ["Barbell Bench Press", None, ""]); check(box(0) == ["0", ""], "geçmiş yoksa 0"); pg.evaluate("toggleSetDone(0, 0)"); check(sets(pg)[0] == 0, "geçmiş yoksa ✓ engellenmez")
    pg.evaluate(ZERO, ["Zıpzıp özel", [10], "bodyweight"]); check(box(0) == ["", "Vücut"], "ekipmanı vücut ağırlığı seçilen özel hareket")
    x = pg.evaluate("['Assisted Chest Dips', 'Triceps Dip Machine', 'Barbell Hip Thrust', 'Goblet Squat', 'Crunch Machine', 'Kneeling Cable Crunch (Halatla)', 'Standing Calf Raise (Makine veya Smith)', 'Barbell Back Squat (High-Bar / Low-Bar)', 'Dumbbell Lateral Raise'].filter(bwName).concat(['Walking Lunges', 'Bench Dips', 'Sit-Up', 'Chin-up (Avuç İçi Bakan Barfiks)', 'Hanging Leg Raise', 'Step-Up (Dumbbell / Box)', 'Nordic Hamstring Curl'].filter(n => !bwName(n)))")
    check(x == [], f"hangi hareket ağırlıksız yapılabilir: {x}")
    pg.evaluate("state.exerciseHistory = {}"); pg.evaluate(PROG); pg.evaluate(SETUP)
    # ===== inceleme bulguları =====
    pg.evaluate("state.gymActive = true"); pg.evaluate(SETUP, {"sets": [W(1, 8), W(2, 8), W(3, 8)]})
    pg.evaluate("deleteSet(0, 2)"); kg(pg, 0).tap(); pg.keyboard.type("99"); pg.evaluate("document.activeElement.blur(); toggleSetDone(0, 0)")
    pg.locator(".toast-wrap button", has_text="Geri al").click()
    check(sets(pg) == [99, 2, 3] and sets(pg, "done") == [True, False, False], f"silmeyi geri almak arada yazılan kiloyu ve ✓'yi bozmaz: {sets(pg)}")
    pg.evaluate("deleteSet(0, 2); deleteSet(0, 1)")
    check(pg.locator(".toast-wrap button", has_text="Geri al").count() == 1, "yalnız son işlemin Geri al'ı durur")
    pg.locator(".toast-wrap button", has_text="Geri al").click(); check(sets(pg) == [99, 2], "Geri al son silineni getirir")
    pg.evaluate("snapshot(); offerUndo('x'); toggleSetDone(0, 1)")
    check(pg.locator("[data-undo]").count() == 0, "✓ sonrası eski Geri al kalkar (işareti silemez)")
    pg.evaluate("stopTimer()"); pg.evaluate(SETUP, {"sets": [W(1, 8), W(2, 8), W(3, 8)]})
    pg.evaluate("() => new Promise(r => { let y = -1, n = 0; const f = () => { n = scrollY === y ? n + 1 : 0; y = scrollY; n > 12 ? r() : requestAnimationFrame(f); }; f(); })")   # ✓ sonrası yumuşak kaydırma bitsin
    kg(pg, 0).scroll_into_view_if_needed(); pg.evaluate("window.scrollTo(0, 0)")
    bx = kg(pg, 0).bounding_box(); x, y = bx["x"] + 40, bx["y"] + 20
    pg.mouse.move(x + 60, y); pg.mouse.down(); pg.mouse.move(x - 60, y, steps=5); pg.mouse.move(x - 190, y, steps=5); pg.mouse.up()
    check(sets(pg) == [2, 3] and pg.evaluate("document.activeElement.tagName") != "INPUT", "kutunun üstünden kaydırıp silmek sonraki sette klavye açmaz")
    pg.evaluate("""() => { const r = document.querySelector("[data-set-row='0-0'] .sw-row"), f = (n, id, x) => r.dispatchEvent(new PointerEvent(n, { bubbles: true, pointerId: id, isPrimary: id === 1, clientX: x, clientY: 300 }));
      f('pointerdown', 1, 330); f('pointermove', 1, 312); f('pointermove', 2, 10); f('pointerup', 2, 10); }""")
    check(sets(pg) == [2, 3] and pg.evaluate("setSw.on"), "ikinci parmak set silemez")
    pg.evaluate("document.dispatchEvent(new PointerEvent('pointercancel', { pointerId: 1 }))")
    pg.evaluate("() => { const e = activeDay().exercises[0]; e.kind = 'time'; e.sets = [{ sec: 45, target: '45', done: false }, { sec: 40, target: '40', done: false }]; activeDay().exercises[1].sets[0].done = true; renderAll(); }")
    pg.locator("[data-fk='t-0-0']").tap(); pg.keyboard.type("90"); pg.evaluate("document.querySelector('[onclick=\"startSetTimer(0, 0)\"]').click()")
    check(pg.evaluate("Math.round((timer.endAt - Date.now()) / 1000)") in (89, 90) and pg.evaluate("activeDay().exercises[0].sets[0].sec") == 90, "süreyi yazıp Başlat: yeni süreyle başlar")
    check(pg.evaluate("ntNextText()") == "Sıradaki: 2. set · 40 sn", "süreli set çalışırken sıradaki bir sonraki settir: " + pg.evaluate("ntNextText()"))
    # ===== veri bekçisi bulguları =====
    UNDO = ".toast-wrap button"
    pg.evaluate("stopTimer(); Object.assign(activeDay().exercises[0], { kind: 'weight', name: 'Barbell Bench Press', equip: 'plates' })"); pg.evaluate(SETUP, {"sets": [W(10, 8), W(20, 8), W(30, 8), W(40, 8)]})
    pg.evaluate("deleteSet(0, 0)"); pg.click("[data-set-no='0-1']")   # 30'luk set
    pg.locator(UNDO, has_text="Geri al").click(); pg.click("[data-set-type='w']")
    check(sets(pg) == [10, 20, 30, 40] and sets(pg, "tp") == [None, None, "w", None], f"pencere açıkken sıra değişse de tür doğru sete yazılır: {sets(pg, 'tp')}")
    pg.click("[data-set-no='0-3']"); pg.evaluate("activeDay().exercises[0].sets.pop(); renderAll()"); pg.click("[data-set-del]")
    check(sets(pg) == [10, 20, 30], "penceredeki set artık yoksa başka set silinmez")
    pg.evaluate(SETUP, {"sets": [W(60, 8), W(70, 8), W(80, 8)]})
    for v in ("70", "60"): kg(pg, 0).tap(); pg.keyboard.type(v); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [60, 70, 80], f"yanlış yazıp düzeltmek farklı kilodaki sonraki seti bozmaz: {sets(pg)}")
    pg.evaluate(SETUP, {"sets": [W(60, 8), W(60, 8), W(60, 8)]})
    for v in ("70", "65"): kg(pg, 0).tap(); pg.keyboard.type(v); pg.evaluate("document.activeElement.blur()")
    check(sets(pg) == [65, 65, 65], "taşınan setler ikinci düzeltmeyi de izler")
    pg.evaluate("openPlateTool(0)"); pg.click("#warmAddBtn"); pg.wait_for_function("undoBase !== ''")
    pg.evaluate("setGymView('program'); setGymView('today')")
    check(pg.locator(UNDO, has_text="Geri al").count() == 1, "ekran değiştirmek Geri al'ı kaldırmaz")
    n = len(sets(pg)); kg(pg, n - 1).tap(); pg.keyboard.type("105"); pg.evaluate("document.activeElement.blur()")
    check(pg.locator(UNDO, has_text="Geri al").count() == 0 and sets(pg)[-1] == 105, "araya kilo yazılınca bütün kaydı geri alan düğme kalkar")
    pg.evaluate("setSetType(0, 0, ''); toggleSetDone(0, 0); setSetType(0, 0, 'f')"); a = sets(pg, "e")[0]; pg.evaluate("setSetType(0, 0, '')")
    check(a == 4 and sets(pg, "e")[0] is None, "tükeniş türü kalkınca kendiliğinden yazılan zorluk da kalkar")
    pg.locator("#exCard_0 input.t-note").tap(); pg.keyboard.type("koltuk 4")
    pg.evaluate("document.querySelector('[onclick=\"toggleSetDone(0, 1)\"]').dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }))")
    check(pg.evaluate("exNote(activeDay().exercises[0].name)") == "koltuk 4" and sets(pg, "done")[1], "not yazıp hemen ✓: not kaybolmaz")
    pg.evaluate("setExNote(activeDay().exercises[0].name, ''); deleteSet(0, 0); uncheckAllSets()")
    check(pg.locator(UNDO, has_text="Geri al").count() == 0, "tikleri sıfırlayınca silinen ✓'li setin Geri al'ı kalkar")
    pg.evaluate("stopTimer()")
    pg.context.close()

    # ===== 11) iki poz + animasyon açık silme =====
    pg = fresh(b, init=TEST_INIT.replace(NO_ANIM_FLAG, ""))
    pg.evaluate(SETUP, {"sets": [W(1, 8), W(2, 8), W(3, 8)]})
    pg.evaluate("openExSheet(0)"); pg.wait_for_selector("#exSheetImg[data-pose]")
    pg.wait_for_function("[...document.querySelectorAll('#exSheetImg img')].every(i => i.complete && i.naturalWidth)")
    r = pg.evaluate("""() => { const a = [...document.querySelectorAll('#exSheetImg img')], g = i => getComputedStyle(i);
      const an = document.getAnimations().filter(x => /^po[AB]$/.test(x.animationName)); an.forEach(x => { x.pause(); x.currentTime = 200; }); const o1 = a.map(i => +g(i).opacity);
      an.forEach(x => { x.currentTime = 1800; }); const o2 = a.map(i => +g(i).opacity); an.forEach(x => x.play()); return { n: a.length, o1, o2 }; }""")
    check(r["n"] == 2 and r["o1"] == [1, 0] and r["o2"] == [0, 1], f"iki poz sırayla görünür: {r}")
    pg.click("#exSheetImg"); check(pg.evaluate("getComputedStyle(document.querySelector('.po-2')).opacity") == "1" and pg.evaluate("getComputedStyle(document.querySelector('.po-1')).animationName") == "none", "dokununca yan yana, sabit")
    pg.evaluate("closeModal('exSheet')")
    check(pg.evaluate("Object.keys(EX_IMG).every(n => { const p = exPoseOf(exImgNo(n)); return !p || (p.length === 3 && p[0] > 330 && p[0] < 694 && Math.abs(p[1]) < 512 && Math.abs(p[2]) < 512); })"), "poz tablosu geçerli")
    pg.wait_for_timeout(400)
    swipe(pg, 1, 260); pg.wait_for_function("activeDay().exercises[0].sets.length === 2"); pg.wait_for_timeout(350)
    check(sets(pg) == [1, 3] and pg.evaluate("document.querySelectorAll('#exCard_0 .sw-on').length") == 0, "animasyonlu silme bir kez siler")
    pg.context.close()

    # ===== 13) İngilizce, dar ekran =====
    pg = fresh(b, lang="en-US", w=320); pg.evaluate("setLang('en')"); pg.evaluate(SETUP, {"sets": [W(40, 10, tp="w"), W(80, 8), W(80, 8, tp="f"), W(60, 8, tp="d")]})
    pg.click("[data-set-no='0-0']"); txt = pg.inner_text("#exSheetBody")
    check("Warm-up 1" in txt and "Failure" in txt and "Delete set" in txt and not any(ch in txt for ch in "ışğİ"), "İngilizce set penceresi"); pg.evaluate("closeModal('exSheet')")
    check(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), "320 px'te taşma yok")
    pg.evaluate("switchTab('nutrition'); switchTab('gym')"); check(pg.evaluate("getComputedStyle($('brandTag')).display") == "none", "sekme değişince açılış logosu yeniden oynamaz")
    pg.evaluate("() => { const x = activeDay().exercises[0]; state.exerciseHistory[exKey(x.name)] = [{ ts: Date.now() - 1e8, logId: 'pv', kind: 'weight', name: x.name, sets: x.sets.map(() => ({ kg: 102.5, reps: 12 })) }]; renderAll(); }")
    check(pg.evaluate("(p => p.length > 0 && p.every(x => { const r = document.createRange(); r.selectNodeContents(x); return r.getBoundingClientRect().right <= x.closest('button, .truncate').getBoundingClientRect().right + 0.5; }))([...document.querySelectorAll('.pv')])"), "320 px'te Önceki değeri kesilmez")
    check(pg.evaluate("(() => { const h = $('tabTitle'); return h.scrollWidth <= h.clientWidth && getComputedStyle($('brandTag')).display === 'none' })()"), "antrenmanda başlık tam okunur, logo yarım kalmaz")
    pg.evaluate("activeDay().exercises[0].sets.forEach(s => { s.kg = 102.5; }); renderAll()")
    check(pg.evaluate("[...document.querySelectorAll('#exCard_0 .sw-row input')].every(i => i.scrollWidth <= i.clientWidth + 1)"), "320 px'te 102,5 kutuya sığar")
    pg.screenshot(path=os.path.join(SHOTS, "v96-set-en-320.png"))
    b.close()
finally:
    srv.kill()
if errs: print("SAYFA HATALARI:", errs[:5])
print("SONUÇ:", "BAŞARISIZ " + str(fails) if fails or errs else "HEPSİ GEÇTİ")
sys.exit(1 if fails or errs else 0)
