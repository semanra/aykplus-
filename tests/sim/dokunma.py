# AYK+ — DOKUNMALI sanal kullanıcı (30 Kasım 2026). simulasyon.py'den farkı: uygulama fonksiyonlarını çağırmaz, ekrandaki
# görünür öğelere parmakla basar (Playwright tap/fill/type, iPhone boyutu, dokunmatik). Durum yalnız DENETİM için okunur.
# Her dokunuşta denetlenir: basılabiliyor mu (başka katman örtüyor mu = "ÖRTÜLÜ"), dokunma alanı ≥ 44 px, yatay taşma yok,
# sayfa hatası yok; her akıştan sonra: beklenen sonuç oldu mu (yedim → yenen değişti, set tik aldı, su arttı, besin eklendi,
# antrenman kaydı +1, mobilite tik, Profil kilo kaydı, öğün sürükle-bırak sırası); yazarken odak kaybolmadı mı (iPhone'da klavye
# kapanır); kapatıp açınca veri birebir aynı mı. Yarı kullanıcı yeni kurulumu (#onboard, 7 adım) dokunarak geçer.
# Kullanım:  python tests/sim/dokunma.py [--users 12] [--days 4] [--seed 1] [--webkit]
# Rapor: build/sim/DOKUNMA.md (+ build/sim/dokunma/*.png bulgu ekran görüntüleri)
import os, sys, json, time, random, argparse, subprocess, datetime as dt, traceback, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak_tohum import TEST_INIT, SPLASH_OFF
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--users", type=int, default=12)
ap.add_argument("--days", type=int, default=4)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--webkit", action="store_true")
ap.add_argument("--port", type=int, default=8891)
ap.add_argument("--only", type=int, action="append", help="yalnız bu numaralı kullanıcı (bulguyu yeniden denemek için; rapor yazılmaz)")
A = ap.parse_args()
ENG = "webkit" if A.webkit else "chromium"
URL = f"http://localhost:{A.port}/index.html"
START = dt.datetime(2026, 3, 2, 9, 0, 0)
SHOTS = os.path.join(REPO, "build", "sim", "dokunma")
# Gerçek Profil düzeni (bölümler alt sayfa) için AYK_PF_FLAT KAPALI; animasyonlar kapalı (AYK_NO_ANIM), açılış ekranı yok.
INIT_SEED = TEST_INIT.replace("window.AYK_PF_FLAT = true;", "")
INIT_FRESH = SPLASH_OFF.replace("window.AYK_PF_FLAT = true;", "")
JS_STABLE = """() => { const s = JSON.parse(JSON.stringify(state)); delete s.activeTab; delete s.nutriView; delete s.gymView; delete s.activeWorkoutDayIdx; return JSON.stringify(s); }"""

def first_diff(a, b, path=""):
    if type(a) != type(b): return f"{path}: {json.dumps(a, ensure_ascii=False)[:80]} → {json.dumps(b, ensure_ascii=False)[:80]}"
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: return f"{path}.{k}: {'yok' if k not in a else 'var'} → {'yok' if k not in b else 'var'}"
            r = first_diff(a[k], b[k], f"{path}.{k}")
            if r: return r
        return None
    if isinstance(a, list):
        if len(a) != len(b): return f"{path}: {len(a)} öğe → {len(b)} öğe"
        for i, (x, y) in enumerate(zip(a, b)):
            r = first_diff(x, y, f"{path}[{i}]")
            if r: return r
        return None
    return None if a == b else f"{path}: {json.dumps(a, ensure_ascii=False)[:80]} → {json.dumps(b, ensure_ascii=False)[:80]}"

class U:
    def __init__(self, uid, r):
        self.uid, self.r = uid, r
        self.fresh = r.random() < 0.5
        self.lang = "en" if r.random() < 0.4 else "tr"
        self.scheme = r.choice(["dark", "light"])
        self.issues = []; self.seen = set(); self.shots = 0
        self.stats = {"taps": 0, "types": 0, "workouts": 0, "foods": 0, "drags": 0, "reloads": 0, "days": 0}

def run_user(browser, u):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=(ENG == "chromium"),
                              device_scale_factor=2, color_scheme=u.scheme, locale="en-US" if u.lang == "en" else "tr-TR")
    ctx.add_init_script(INIT_FRESH if u.fresh else INIT_SEED)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    where = ["açılış"]

    def note(kind, msg, shot=True, key=None):
        k = key or (kind + msg)[:200]
        if k in u.seen: return
        u.seen.add(k)
        path = ""
        if shot and u.shots < 12:
            os.makedirs(SHOTS, exist_ok=True)
            path = os.path.join(SHOTS, f"{ENG}_u{u.uid}_{u.shots}.png"); u.shots += 1
            try: pg.screenshot(path=path)
            except Exception: path = ""
        u.issues.append({"kind": kind, "msg": f"[{where[0]}] {msg}"[:500], "shot": os.path.relpath(path, REPO) if path else ""})

    def checks(label):
        if errs:
            for e in errs: note("HATA", f"{label}: {e}")
            errs.clear()
        ov = ev("() => Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
        if ov > 1: note("TAŞMA", f"{label}: sayfa {ov} px yatay taşıyor", key="TAŞMA" + where[0])

    def tap(sel, label=None, idx=0, need=True):
        label = label or sel
        loc = pg.locator(sel)
        try:
            n = loc.count()
        except Exception: n = 0
        vis = [i for i in range(n) if loc.nth(i).is_visible()]
        if len(vis) <= idx:
            if need: note("YOK", f"{label}: görünür öğe bulunamadı ({sel})")
            return False
        el = loc.nth(vis[idx])
        try: el.scroll_into_view_if_needed(timeout=2000)
        except Exception: pass
        bb = el.bounding_box()
        if bb and (bb["height"] < 43.5 or bb["width"] < 43.5):
            note("44PX", f"{label}: dokunma alanı {round(bb['width'])}×{round(bb['height'])} px", shot=False, key="44" + sel)
        try:
            el.tap(timeout=3000)
        except Exception as e:
            m = str(e)
            if "intercepts pointer events" in m:
                line = next((x.strip(" -") for x in m.splitlines() if "intercepts pointer events" in x), m[:200])
                ids = ev("""() => [...document.querySelectorAll('#toastWrap, .toast-wrap')].filter(e => e.offsetParent && e.innerText.trim()).map(e => e.innerText.trim().slice(0, 80))""")
                note("ÖRTÜLÜ", f"{label}: başka katman üstüne binmiş, basılamıyor — {line[:220]}" + (f" | açık bildirim: {ids}" if ids else ""))
                # geçici mi (bildirim kaybolunca)? 7 sn bekleyip yeniden dene; kalıcıysa ayrıca yaz
                pg.wait_for_timeout(7000)
                try:
                    el.tap(timeout=3000); u.stats["taps"] += 1; pg.wait_for_timeout(120); checks(label); return True
                except Exception:
                    note("ÖRTÜLÜ-KALICI", f"{label}: 7 sn sonra da basılamıyor")
            else:
                note("BASILAMADI", f"{label}: " + " | ".join(x.strip() for x in m.splitlines() if x.strip())[:900 if A.only else 200])
            return False
        u.stats["taps"] += 1
        pg.wait_for_timeout(120)
        checks(label)
        return True

    def type_in(sel, text, label):
        """Kutuya dokun, içeriği sil, harf harf yaz. Yazarken odak kutuda kalmalı ve değer yazılan olmalı."""
        if not tap(sel, label): return False
        loc = pg.locator(sel).first
        try:
            loc.select_text(timeout=1000)
            pg.keyboard.press("Backspace")
        except Exception: loc.fill("")
        pg.keyboard.type(text, delay=25)
        u.stats["types"] += 1
        pg.wait_for_timeout(150)
        ok = ev("(s) => { const e = document.querySelector(s); return !!e && document.activeElement === e; }", sel)
        val = loc.input_value() if ok else None
        if not ok:
            ae = ev("() => { const a = document.activeElement; return a ? a.tagName + '#' + (a.id || a.getAttribute('data-fk') || '') : '-'; }")
            note("ODAK", f"{label}: yazarken odak kutudan çıktı (iPhone'da klavye kapanır); odak: {ae}")
        elif val != text:
            note("YAZMA", f"{label}: yazılan '{text}', kutuda '{val}'")
        return ok

    def boot():
        pg.wait_for_function("window.aykBooted === true", timeout=20000)
        pg.wait_for_timeout(300)

    def reload_check():
        where[0] = "kapatıp açma"
        pg.wait_for_timeout(2600)   # ayna yazması (2 sn sessizlik)
        before = ev(JS_STABLE)
        pg.reload(); boot()
        after = ev(JS_STABLE)
        u.stats["reloads"] += 1
        if json.loads(before) != json.loads(after):
            note("VERİ", "kapatıp açınca farklı: " + str(first_diff(json.loads(before), json.loads(after))), shot=False)

    def dec(x):   # kullanıcının yazacağı ondalık: Türkçe virgül, İngilizce nokta
        s = f"{x:g}"
        return s.replace(".", ",") if ev("curLang()") == "tr" else s

    # ---------------- akışlar ----------------
    def onboarding():
        where[0] = "kurulum"
        if not pg.is_visible("#onboard"): note("KURULUM", "yeni kayıtta kurulum açılmadı"); return False
        tap(f"#onboard [data-lang-opt={u.lang}]", "dil seçimi", need=False)
        tap("#obStart", "Başlayalım")
        tap(u.r.choice(["#obSexMale", "#obSexFemale"]), "cinsiyet")
        type_in("#obAge", str(u.r.randint(18, 60)), "yaş")
        imperial = pg.is_visible("#obHeightFt")
        if imperial: type_in("#obHeightFt", "5", "boy ft"); type_in("#obHeightIn", "9", "boy in"); w = 190
        else: type_in("#obHeight", str(u.r.randint(155, 195)), "boy"); w = u.r.choice([62.5, 78.4, 91.0, 104.6])
        type_in("#obWeight", dec(w), "kilo")
        tap("#obNext", "İleri (2)")
        goal = u.r.choice(["Lose", "Keep", "Gain"])
        tap(f"#obGoal{goal}", "hedef")
        if goal != "Keep":
            type_in("#obTarget", dec(round(w * (0.9 if goal == "Lose" else 1.08), 1)), "hedef kilo")
            tap(u.r.choice(["#obPaceSlow", "#obPaceMid", "#obPaceFast"]), "hız", need=False)
        tap("#obNext", "İleri (3)")
        tap(u.r.choice(["#obActLow", "#obActMid", "#obActHigh"]), "hareketlilik")
        tap("#obNext", "İleri (4)")
        tap(u.r.choice(["#obExpNew", "#obExpPro"]), "deneyim")
        tap("#obNext", "İleri (5)")
        tap("#obNext", "İleri (6)")
        st = ev("obStep")
        if st != 7: note("KURULUM", f"7. adıma gelinmedi (adım {st}): {pg.inner_text('#obErr') if pg.is_visible('#obErr') else ''}")
        tap("#obFinish", "Bitir")
        pg.wait_for_timeout(300)
        if not ev("state.settings.onboarded"): note("KURULUM", "Bitir'e basıldı ama kurulum bitmedi"); return False
        return True

    def nutrition_today():
        where[0] = "Beslenme / Bugün"
        tap("#navBtnNutrition", "Beslenme sekmesi")
        tap("#nutriNav button[onclick=\"setNutriView('today')\"]", "Bugün")
        n = ev("dayMeals().length")
        if not n: return
        i = u.r.randrange(n)
        before = ev("i => [dayMeals()[i].done, Math.round(eatenTotals().cal)]", i)
        if tap(f"[data-today-meal='{i}'] button[onclick='toggleMealDone({i})']", "Yedim", need=False):
            after = ev("i => [dayMeals()[i].done, Math.round(eatenTotals().cal)]", i)
            if after[0] == before[0]: note("SONUÇ", f"'Yedim'e basıldı, öğün {i} durumu değişmedi")
            elif ev("i => dayMeals()[i].items.length", i) and after[1] == before[1]: note("SONUÇ", f"'Yedim' sonrası yenen kcal değişmedi ({before[1]})")
        # su
        k = u.r.randint(1, 4)
        w0 = ev("Math.round(num(state.waterLiters,0)*100)")
        for _ in range(k): tap("#waterCard button[onclick='addWater(0.25)']", "+250 ml")
        w1 = ev("Math.round(num(state.waterLiters,0)*100)")
        if w1 - w0 != 25 * k: note("SONUÇ", f"{k} × +250 ml: su {w0/100} → {w1/100}")

    def food_add():
        where[0] = "Beslenme / besin ekle"
        n = ev("dayMeals().length")
        if not n: return
        i = u.r.randrange(n)
        cnt0 = ev("i => dayMeals()[i].items.length", i)
        sum0 = ev("i => dayMeals()[i].items.reduce((a, x) => a + num(x.amount, 0), 0)", i)
        if not tap(f"[data-today-meal='{i}'] button[onclick=\"goAddFood({i}, 'day')\"]", "Besin (öğüne ekle)", need=False): return
        q = u.r.choice(["mercimek", "tavuk", "yulaf", "muz", "pirinç"] if ev("curLang()") == "tr" else ["chicken", "oats", "banana", "lentil", "rice"])
        if not type_in("#foodSearch", q, "besin arama"): return
        pg.wait_for_timeout(400)
        # gram cinsinden bir besin seç (u<fdcId> USDA); yoksa ilki
        sel = "#foodList [data-food^='u']" if pg.locator("#foodList [data-food^='u']").count() else "#foodList [data-food]"
        if not tap(sel, f"arama sonucu ({q})"): return
        amt = u.r.choice([125.5, 80, 42.5, 210])
        type_in("#foodAmt", dec(amt), "miktar")
        kc = pg.inner_text("#foodAddBtn") if pg.is_visible("#foodAddBtn") else ""
        if not tap("#foodAddBtn", "Öğüne ekle"): return
        pg.wait_for_timeout(250)
        # aynı besin öğünde varsa miktarı eklenir (quickAdd birleştirir); yoksa yeni kalem. Toplam miktar artmalı.
        cnt1 = ev("i => dayMeals()[i].items.length", i)
        sum1 = ev("i => dayMeals()[i].items.reduce((a, x) => a + num(x.amount, 0), 0)", i)
        if cnt1 < cnt0 or sum1 <= sum0 + 0.01:
            note("SONUÇ", f"'Öğüne ekle' ({kc}) sonrası öğün {i}: kalem {cnt0} → {cnt1}, toplam miktar {round(sum0,1)} → {round(sum1,1)}")
        else: u.stats["foods"] += 1
        tap("#navBtnNutrition", "Beslenme sekmesi")

    def workout():
        where[0] = "Antrenman"
        tap("#navBtnGym", "Antrenman sekmesi")
        tap("#gymRoot nav button[onclick=\"setGymView('today')\"]", "Antrenman / Bugün", need=False)
        if not ev("!!(activeDay() && activeDay().exercises.length)"): return
        logs0 = ev("state.workoutLogs.length")
        if not ev("!!state.gymActive"):
            if not tap("#gymRoot button[onclick='startWorkout()']", "Antrenmanı Başlat"): return
        where[0] = "Antrenman / aktif"
        exs = ev("activeDay().exercises.map(e => [e.kind, e.sets.length])")
        did = 0
        for ei, (kind, ns) in enumerate(exs[:u.r.randint(2, 3)]):
            for si in range(min(ns, 3)):
                if kind == "weight":
                    kg = u.r.choice([20, 42.5, 62.5, 7.5, 101.25])
                    type_in(f"[data-fk='w-{ei}-{si}-kg']", dec(kg) if not ev("isImperial()") else str(int(kg * 2)), f"hareket {ei+1} set {si+1} kilo")
                    # ikinci kutuya doğrudan dokun: ilk kutunun change olayı tam yeniden çizim yapar, odak YENİ kutuda olmalı
                    type_in(f"[data-fk='w-{ei}-{si}-reps']", str(u.r.randint(5, 12)), f"hareket {ei+1} set {si+1} tekrar")
                b = f"#exCard_{ei} button[onclick='toggleSetDone({ei}, {si})']"
                if ev("([e, s]) => activeDay().exercises[e].sets[s].done", [ei, si]): continue
                if tap(b, f"hareket {ei+1} set {si+1} tamamla"):
                    pg.wait_for_timeout(150)
                    if not ev("([e, s]) => activeDay().exercises[e].sets[s].done", [ei, si]): note("SONUÇ", f"set tamamla'ya basıldı, set {ei}/{si} tik almadı")
                    else:
                        did += 1
                        if kind == "weight":
                            got = ev("([e, s]) => [num(activeDay().exercises[e].sets[s].kg), num(activeDay().exercises[e].sets[s].reps)]", [ei, si])
                            if got[0] <= 0 or got[1] <= 0: note("SONUÇ", f"set {ei}/{si} yazılan kilo/tekrar kayda geçmedi: {got}")
                        if pg.is_visible("#restPill"):
                            x = u.r.random()
                            if x < 0.3: tap("#restPill button[onclick='adjustTimer(15)']", "dinlenme +15")
                            elif x < 0.5: tap("#restPill button[onclick='adjustTimer(-15)']", "dinlenme −15")
                            elif x < 0.8: tap("#restPill button[onclick='stopTimer()']", "dinlenme Atla")
                        else: note("SONUÇ", "set tamamlandı ama dinlenme sayacı görünmedi", key="restpill")
        if not did: return
        where[0] = "Antrenman / bitir"
        if pg.is_visible("#restPill"): tap("#restPill button[onclick='stopTimer()']", "dinlenme Atla")
        if not tap("#gymRoot button[onclick='finishAndLogWorkout()']", "Bitir"): return
        pg.wait_for_timeout(200)
        if not tap("#uiDlgOk", "Kaydet (onay)"): return
        pg.wait_for_timeout(500)
        if ev("state.workoutLogs.length") != logs0 + 1: note("SONUÇ", f"antrenman kaydı {logs0} → {ev('state.workoutLogs.length')}")
        else: u.stats["workouts"] += 1
        if pg.is_visible("#finishModal"): tap("#finClose", "Bitiş özeti Kapat")
        if ev("!!state.gymActive"): tap("#gymRoot button[onclick='exitActiveWorkout()']", "Antrenmandan çık", need=False)

    def mobility():
        where[0] = "Mobilite"
        tap("#navBtnMobility", "Mobilite sekmesi")
        if not tap("[data-mob-openr]", "Rutini aç", need=False): return
        ids = ev("[...document.querySelectorAll('[data-mob-check]')].filter(e => e.offsetParent).map(e => e.getAttribute('aria-pressed'))")
        for k in range(min(len(ids), u.r.randint(1, 4))):
            was = pg.locator("[data-mob-check]").nth(k).get_attribute("aria-pressed")
            if tap("[data-mob-check]", f"mobilite tik {k+1}", idx=k):
                now = pg.locator("[data-mob-check]").nth(k).get_attribute("aria-pressed")
                if now == was: note("SONUÇ", f"mobilite tik {k+1}: aria-pressed değişmedi ({was})")
        tap("#mobDtBack, #mobRoot button[aria-label='Geri'], #mobRoot button[onclick*='mobHome'], #mobRoot button[onclick*='mobBack']", "Mobilite geri", need=False)

    def profile_weight():
        where[0] = "Profil / kilo"
        if not tap("#profileBtn", "Profil"): return
        if not tap("#pfNav [data-pf-open=body]", "Hedef ve vücut bölümü"): return
        w = round(u.r.uniform(60, 110), 1)
        imp = ev("isImperial()")
        txt = str(round(w * 2.20462, 1)) if imp else dec(w)
        if ev("curLang()") == "tr" and imp: txt = txt.replace(".", ",")
        type_in("#pfWeight", txt, "Profil güncel kilo")
        pg.wait_for_timeout(1100)   # yazmayı bırakınca 0,9 sn'de sessiz kayıt
        tap("#profilePage button[onclick='pfBack()']", "Profil Geri (bölüm)")
        tap("#profilePage button[onclick='pfBack()']", "Profil Geri (kapat)")
        pg.wait_for_timeout(300)
        got = ev("state.weight")
        exp = w if not imp else round(round(w * 2.20462, 1) / 2.20462, 1)
        if abs(got - exp) > 0.06: note("SONUÇ", f"Profil'de kilo {txt} yazıldı, kayıtta {got} (beklenen ≈{exp})")
        if pg.is_visible("#profilePage"): note("SONUÇ", "iki kez Geri'ye basıldı, Profil kapanmadı")

    def drag_meals():
        where[0] = "Beslenme / Menülerim sürükle"
        tap("#navBtnNutrition", "Beslenme sekmesi")
        if not tap("#nutriNav button[onclick=\"setNutriView('menus')\"]", "Menülerim"): return
        hs = pg.locator("#mealsContainer .drag-handle[data-midx]")
        if hs.count() < 2: return
        names0 = ev("curMeals().map(m => m.id + ':' + m.title)")
        h = hs.nth(0); h.scroll_into_view_if_needed()
        bb = h.bounding_box(); tb = pg.locator("#mealsContainer [data-meal-card]").nth(1).bounding_box()
        if not bb or not tb: return
        x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
        ty = tb["y"] + tb["height"] * 0.75
        pg.mouse.move(x, y); pg.mouse.down()
        for k in range(1, 13): pg.mouse.move(x, y + (ty - y) * k / 12); pg.wait_for_timeout(16)
        pg.mouse.up(); pg.wait_for_timeout(250)
        checks("sürükle-bırak")
        names1 = ev("curMeals().map(m => m.id + ':' + m.title)")
        u.stats["drags"] += 1
        if names1 == names0: note("SONUÇ", "öğün kartı 1. sıradan 2. sıraya sürüklendi, sıra değişmedi")
        elif sorted(names1) != sorted(names0): note("VERİ", f"sürükle-bırak öğün kaybettirdi/çoğalttı: {names0} → {names1}")
        tap("#nutriNav button[onclick=\"setNutriView('today')\"]", "Bugün")

    try:
        pg.clock.install(time=START + dt.timedelta(minutes=u.uid * 11))
        pg.goto(URL); boot()
        checks("açılış")
        if u.fresh:
            if not onboarding(): return
        elif u.lang == "en":
            where[0] = "Profil / dil"
            tap("#profileBtn", "Profil"); tap("#pfNav [data-pf-open=app]", "Uygulama bölümü")
            tap("#profilePage [data-lang-opt=en]", "English"); tap("#profilePage button[onclick='pfBack()']", "Geri"); tap("#profilePage button[onclick='pfBack()']", "Geri")
        for d in range(A.days):
            if d:
                pg.clock.set_system_time(START + dt.timedelta(days=d, minutes=u.uid * 11))
                pg.reload(); boot()
            u.stats["days"] += 1
            flows = [nutrition_today, food_add, workout, mobility, profile_weight, drag_meals]
            u.r.shuffle(flows)
            for f in flows:
                try: f()
                except Exception as e:
                    note("SİMÜLASYON", f"{f.__name__}: " + "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
            checks("gün sonu")
            if u.r.random() < 0.6: reload_check()
        reload_check()
        checks("son")
    except Exception as e:
        note("SİMÜLASYON", "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
    finally:
        ctx.close()

def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(A.port)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    master = random.Random(A.seed)
    users = [U(i, random.Random(master.random())) for i in range(A.users)]
    if A.only: users = [u for u in users if u.uid in A.only]
    t0 = time.time()
    try:
        with sync_playwright() as p:
            b = (p.webkit if A.webkit else p.chromium).launch()
            for k, u in enumerate(users):
                run_user(b, u)
                print(f"[{k+1}/{len(users)}] kullanıcı {u.uid} ({'yeni' if u.fresh else 'eski'} {u.lang}/{u.scheme}) {'SORUN ' + str(len(u.issues)) if u.issues else 'ok'} · {u.stats['taps']} dokunuş", flush=True)
            b.close()
    finally:
        srv.terminate()
    if A.only:
        for u in users:
            for i in u.issues: print(i["kind"], i["msg"])
    else: write_report(users, time.time() - t0)
    bad = [u for u in users if u.issues]
    print(f"\n{len(users) - len(bad)}/{len(users)} kullanıcı sorunsuz · rapor build/sim/DOKUNMA{'_webkit' if A.webkit else ''}.md")
    sys.exit(1 if bad else 0)

def write_report(users, secs):
    os.makedirs(os.path.join(REPO, "build", "sim"), exist_ok=True)
    groups = {}
    for u in users:
        for i in u.issues:
            k = i["kind"] + ": " + re.sub(r"\d+(?:[.,]\d+)?", "#", i["msg"])[:170]
            groups.setdefault(k, []).append((u.uid, i))
    tot = lambda k: sum(u.stats[k] for u in users)
    L = ["# Dokunmalı simülasyon raporu", "",
         f"- {len(users)} kullanıcı × {A.days} gün, {ENG}, tohum {A.seed}, süre {secs/60:.1f} dk",
         f"- Dokunuş: {tot('taps')} · yazma: {tot('types')} · antrenman: {tot('workouts')} · besin ekleme: {tot('foods')} · sürükleme: {tot('drags')} · kapatıp açma: {tot('reloads')}", "",
         "## Bulgular (benzerleri gruplu)", ""]
    if not groups: L.append("Bulgu yok.")
    for k, lst in sorted(groups.items(), key=lambda x: (x[0].split(":")[0] in ("44PX",), -len(x[1]))):
        ex = lst[0][1]
        L.append(f"- **{len(lst)}×** {ex['kind']}: {ex['msg']} (kullanıcılar {', '.join(str(x) for x in sorted({a for a, _ in lst}))})" + (f" — görüntü `{ex['shot']}`" if ex["shot"] else ""))
    L += ["", "## Kullanıcılar", "", "| # | kayıt | dil | tema | gün | dokunuş | antrenman | besin | bulgu |", "|---|---|---|---|---|---|---|---|---|"]
    for u in users:
        L.append(f"| {u.uid} | {'yeni' if u.fresh else 'eski'} | {u.lang} | {u.scheme} | {u.stats['days']} | {u.stats['taps']} | {u.stats['workouts']} | {u.stats['foods']} | {len(u.issues)} |")
    open(os.path.join(REPO, "build", "sim", f"DOKUNMA{'_webkit' if A.webkit else ''}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

if __name__ == "__main__":
    main()
