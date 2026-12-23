# v97: hatırlatmalar (antrenman günü, tartılma, sabah / gün içi / akşam takviyesi, su) — sahte bildirim eklentisiyle.
# Plan hesabı, o gün yapıldıysa gelmemesi, gün geçişi saati, yaz saati, 56 sınırı, izin, web'de hiçbir şey olmaması.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8871
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)
FAKE = """(() => {
  window.__n = { perm: 'granted', answer: 'granted', asked: 0, pending: {}, calls: 0, cb: null, low: 99 };
  const N = window.__n;
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    LocalNotifications: {
      checkPermissions: async () => ({ display: N.perm }),
      requestPermissions: async () => { N.asked++; N.perm = N.answer; return { display: N.perm }; },
      schedule: async o => { N.calls++; N.last = o.notifications.length; o.notifications.forEach(x => { N.pending[x.id] = { ...x, at: x.schedule.at.getTime() }; }); return {}; },
      cancel: async o => { if (!o.notifications.length) throw new Error('boş liste'); o.notifications.forEach(x => { delete N.pending[x.id]; }); N.low = Math.min(N.low, Object.keys(N.pending).filter(i => i >= 7100).length); },
      removeDeliveredNotifications: async () => {},
      addListener: (n, cb) => { N.cb = cb; return Promise.resolve({ remove() {} }); }
    } } };
})();"""
REM = "(o) => { const r = normReminders(o); state.settings.reminders = r; }"
def pend(pg): return pg.evaluate("Object.values(window.__n.pending).filter(x => x.id >= 7100).sort((a, b) => a.at - b.at)")
def sync(pg): pg.evaluate("remSync()")
def page(b, tz="Europe/Istanbul", at=None, native=True, locale="tr-TR"):
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale=locale, timezone_id=tz)
    if native: c.add_init_script(FAKE)
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    if at: pg.clock.set_fixed_time(at)
    pg.goto(URL); boot(pg)
    return c, pg
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    # 1) Web + kayıt doğrulama
    c, pg = page(b, native=False)
    d = pg.evaluate("state.settings.reminders")
    check(sorted(d) == sorted(["workout", "weigh", "am", "mid", "pm", "water"]) and not any(x["on"] for x in d.values()) and d["workout"]["days"] == [1, 3, 5] and d["am"]["at"] == "09:00" and d["pm"]["at"] == "22:00", "varsayılan: altısı da kapalı")
    bad = pg.evaluate("normReminders({ workout: { on: 'x', days: [9, '1', 2, 2], at: '25:00' }, weigh: 5, am: { on: true, days: [], at: '<img>', add: ['a', 5, 'a', null], skip: ['a', 'b'] }, water: { on: true, from: '21:00', to: '09:30', every: 0 }, __proto__: { a: 1 } })")
    ALL = [1, 2, 3, 4, 5, 6, 7]
    check(bad == {"workout": {"on": False, "days": [2], "at": "18:00"}, "weigh": {"on": False, "days": [1], "at": "08:00"}, "am": {"on": True, "days": ALL, "at": "09:00", "add": ["a"], "skip": ["b"]},
                  "mid": {"on": False, "days": ALL, "at": "17:00", "add": [], "skip": []}, "pm": {"on": False, "days": ALL, "at": "22:00", "add": [], "skip": []},
                  "water": {"on": True, "days": ALL, "from": "09:30", "to": "21:00", "every": 3}}, "bozuk ayar varsayılana döner " + str(bad))
    pg.evaluate(REM, {"am": {"on": True}, "water": {"on": True}}); pg.evaluate("renderAll()"); sync(pg)
    check(pg.evaluate("remSent") is None, "web: hiçbir şey kurulmaz")
    c.close()

    # 2) Plan (Çarşamba 23 Aralık 2026, 10:00 İstanbul)
    c, pg = page(b, at="2026-12-23T07:00:00Z")
    pg.wait_for_timeout(900)
    check(pend(pg) == [] and pg.evaluate("window.__n.asked") == 0, "kapalıyken bildirim ve izin sorusu yok")
    pg.evaluate("state.workoutLogs = []; state.weightLogs = [];")
    pg.evaluate(REM, {"workout": {"on": True, "days": [1, 3, 5], "at": "18:00"}}); sync(pg)
    P = pend(pg)
    loc = pg.evaluate("Object.values(window.__n.pending).sort((a, b) => a.at - b.at).slice(0, 4).map(x => new Date(x.at).toString().slice(0, 21))")
    check(loc == ["Wed Dec 23 2026 18:00", "Fri Dec 25 2026 18:00", "Mon Dec 28 2026 18:00", "Wed Dec 30 2026 18:00"], "Pzt-Çar-Cum 18:00: " + str(loc))
    check(P[0]["extra"]["rem"] == "workout" and P[0]["threadIdentifier"] == "ayk-workout" and all(7100 <= x["id"] < 7156 for x in P), "tür ve kimlik aralığı doğru")
    gun = pg.evaluate("(state.workoutDays[nextDayIdx()] || activeDay()).name").split(": ")[1]
    check(not any("GÜN" in x["body"] for x in P), "yazıda '1. GÜN:' öneki yok")
    check(all(gun in x["body"] and x["title"] in ("Bugün antrenman günü", "Antrenman zamanı") for x in P) and len({x["body"] for x in P[:8]}) >= 3, "antrenman yazısı sıradaki günü söyler ve güne göre değişir: " + P[0]["body"])
    n1 = pg.evaluate("window.__n.calls"); sync(pg)
    check(pg.evaluate("window.__n.calls") == n1, "değişiklik yoksa yeniden kurulmaz")
    # yapıldıysa bugünkü gelmez
    pg.evaluate("activeDay().exercises[0].sets[0].done = true; state.workoutStartedAt = Date.now()"); sync(pg)
    check(pend(pg)[0]["at"] > P[0]["at"], "antrenman sürerken bugünkü iptal")
    pg.evaluate("state.workoutStartedAt = Date.now() - 2 * 86400000"); sync(pg)
    check(pend(pg)[0]["at"] == P[0]["at"], "iki gün önce unutulan antrenman bugünkünü susturmaz")
    pg.evaluate("activeDay().exercises[0].sets[0].done = false; state.workoutStartedAt = 0"); sync(pg)
    check(pend(pg)[0]["at"] == P[0]["at"], "işaret kalkınca bugünkü geri gelir")
    pg.evaluate("state.workoutLogs.push({ id: 'x', ts: Date.now(), day: 'A', exercises: [] })"); sync(pg)
    check(pend(pg)[0]["at"] > P[0]["at"], "antrenman kaydı varsa bugünkü iptal")
    pg.evaluate("state.workoutLogs = []")
    pg.evaluate(REM, {"weigh": {"on": True, "days": [3], "at": "20:00"}, "am": {"on": True, "at": "21:00"}}); sync(pg)
    P = pend(pg)
    check([x["extra"]["rem"] for x in P[:2]] == ["weigh", "am"], "tartılma ve takviye birlikte")
    pg.evaluate("logCurrentWeight()"); sync(pg)
    check(pend(pg)[0]["extra"]["rem"] == "am", "tartılınca bugünkü tartı hatırlatması iptal")
    ad = pg.evaluate("state.supplementList.map(x => x.name.replace(EMOJI_LEAD, '').trim())")
    check(all(a in pend(pg)[0]["body"] for a in ad) and "⚡" not in pend(pg)[0]["body"], "takviye yazısı adları söyler, emoji yok: " + pend(pg)[0]["body"])
    pg.evaluate("state.supplements[state.supplementList[0].id] = true"); sync(pg)
    q = pend(pg)
    check(ad[0] not in q[0]["body"] and ad[1] in q[0]["body"] and ad[0] in [x for x in q if x["extra"]["rem"] == "am"][1]["body"], "bugünkü yazıda yalnız alınmamışlar, yarınkinde hepsi")
    pg.evaluate("state.supplementList.forEach(x => { state.supplements[x.id] = true; })"); sync(pg)
    q = pend(pg)
    check(pg.evaluate("x => new Date(x).getDate()", q[0]["at"]) == 24, "takviyeler işaretlenince bugünkü iptal")
    pg.evaluate("() => { switchTab('nutrition'); manualNewDay(); }"); pg.wait_for_function("!!uiDlg"); pg.evaluate("uiDialogDone(true)")
    pg.wait_for_function("Object.keys(state.supplements).length === 0"); sync(pg)
    check(pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"]) == 24, "elle yeni güne geçince aynı akşamın takviye hatırlatması geri gelmez")
    pg.evaluate("state.supplementList = []"); sync(pg)
    check(all(x["extra"]["rem"] == "weigh" for x in pend(pg)), "takviye listesi boşsa takviye hatırlatması yok")
    pg.evaluate(REM, {"workout": {"on": True, "days": [1, 2, 3, 4, 5, 6, 7]}, "weigh": {"on": True, "days": [1, 2, 3, 4, 5, 6, 7]}}); sync(pg)
    check(len(pend(pg)) == 56, "en çok 56 bildirim (iOS sınırı 64)")
    check(pg.evaluate("remSent.length") == 56, "56 dolu iken boş silme listesi gönderilmez")
    # yeniden kurarken hiçbir an hatırlatmasız kalınmaz; fazlalar silinir
    pg.evaluate("window.__n.low = 99"); pg.evaluate(REM, {"workout": {"on": True, "days": [1, 3, 5], "at": "17:00"}}); sync(pg)
    k = pg.evaluate("remPlan().length"); q = pend(pg)
    check(0 < k < 56 and len(q) == k and pg.evaluate("window.__n.low") == k and all(x["extra"]["rem"] == "workout" for x in q), "önce yenisi kurulur, sonra fazlası silinir")
    # değişiklikten hemen sonra telefon kilitlenirse beklemeden kurulur
    pg.evaluate("remSync().then(() => 0)")
    r = pg.evaluate("""async () => {
      state.workoutLogs.push({ id: 'y', ts: Date.now(), day: 'A', exercises: [] }); remSyncSoon();
      Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
      document.dispatchEvent(new Event('visibilitychange'));
      await remQueue; const n = Object.values(window.__n.pending).filter(x => x.id >= 7100).length, first = Math.min(...Object.values(window.__n.pending).filter(x => x.id >= 7100).map(x => x.at));
      delete document.visibilityState; state.workoutLogs = [];
      return [n, new Date(first).getDate()];
    }""")
    check(r[1] == 25, "işi yapıp hemen kilitleyince bugünkü hatırlatma iptal " + str(r))
    # dinlenme sayacı ayrı
    pg.evaluate("startTimer(60, 'Dinlenme')"); pg.wait_for_function("window.__n.pending[7001]")
    pg.evaluate("window.__n.pending[7001].kal = 1"); pg.evaluate(REM, {}); sync(pg)
    check(pend(pg) == [] and pg.evaluate("!!window.__n.pending[7001]"), "kapatınca hepsi silinir, dinlenme bildirimi durur")
    pg.evaluate("stopTimer()")
    # dil
    pg.evaluate(REM, {"weigh": {"on": True}}); pg.evaluate("setLang('en')"); sync(pg)
    check(pend(pg)[0]["title"] == "Time to weigh in", "İngilizcede metin İngilizce")
    pg.evaluate(REM, {k: {"on": True} for k in ("workout", "weigh", "am", "water")}); sync(pg)
    check(not any(any(ch in x["title"] + x["body"].replace(gun, "") for ch in "ğışçĞİŞ") for x in pend(pg)), "İngilizcede hiçbir yazıda Türkçe kalmaz")
    pg.evaluate("setLang('tr')")
    # ---- Sabah / gün içi / akşam: takviyenin kendi zamanına göre; elle taşınınca tek vakitte durur ----
    pg.evaluate("""() => { state.supplements = {}; state.supplementList = [{ id: 'm', name: 'Omega' }, { id: 'b', name: 'Magnezyum', time: 'bed' }, { id: 'p', name: 'Kreatin', time: 'post' }, { id: 'k', name: 'Demir', time: 'custom', timeLabel: 'Akşam yemeğiyle' }, { id: 'c', name: 'D3', time: 'custom', timeLabel: 'Kahvaltıda' }]; state.dailyLogs = {}; }""")
    pg.evaluate(REM, {"am": {"on": True, "at": "12:00"}, "mid": {"on": True}, "pm": {"on": True}}); sync(pg)
    q = [[x["title"], x["body"].split(".")[0]] for x in pend(pg)[:3]]
    check(q == [["Sabah takviyeleri", "Omega ve D3"], ["Gün içi takviyeleri", "Kreatin"], ["Akşam takviyeleri", "Magnezyum ve Demir"]], "her takviye kendi vaktinde " + str(q))
    pg.evaluate("remPick('pm', 0)"); sync(pg)
    check([x["body"].split(".")[0] for x in pend(pg)[:3]] == ["D3", "Kreatin", "Omega, Magnezyum ve Demir"], "elle akşama taşınan takviye sabahtan çıkar")
    pg.evaluate("remPick('pm', 0)")
    check(pg.evaluate("REM_SUPP_KEYS.map(k => remSupps(k).map(x => x.id).join(''))") == ["mc", "p", "bk"], "taşınan takviyenin işareti kalkınca kendi vaktine döner")
    pg.evaluate("remPick('pm', 3); remPick('mid', 3); void setSuppTime(3, 'custom')"); pg.wait_for_function("!!uiDlg"); pg.evaluate("uiDialogDone(true)"); pg.wait_for_timeout(60)
    check(pg.evaluate("remSupps('mid').map(x => x.id)") == ["p", "k"], "zaman etiketi aynı kalınca elle seçim durur")
    pg.evaluate("remPick('mid', 3); remPick('am', 0)")
    check(pg.evaluate("REM_SUPP_KEYS.map(k => remSupps(k).length)") == [1, 1, 2], "kendi vaktinde işareti kalkan takviye hatırlatılmaz")
    pg.evaluate("setSuppTime(0, 'pre')"); check(pg.evaluate("REM_SUPP_KEYS.some(k => remSuppIn(k, state.supplementList[0]))") is False, "kapatılan takviye, zamanı değişince kendiliğinden açılmaz")
    pg.evaluate("remPick('mid', 0); remPick('pm', 0); setSuppTime(0, 'bed'); setSuppTime(0, 'post')")
    check(pg.evaluate("remSupps('mid').map(x => x.id)") == ["m", "p"], "takviyenin zamanı değişince hatırlatması yeni vaktine geçer")
    pg.evaluate("state.supplements = { m: true, p: true }"); sync(pg)
    check([x["extra"]["rem"] for x in pend(pg)[:2]] == ["am", "pm"], "gün içi hepsi alındıysa yalnız o vaktin bildirimi gelmez")
    check(pg.evaluate("remListText(['A', 'B', 'C', 'D', 'E'])") == "A, B, C ve 2 takviye daha", "uzun liste kısalır")
    # ---- Su ----
    pg.evaluate("state.supplements = {}; state.waterLiters = 0;"); pg.evaluate(REM, {"water": {"on": True, "from": "09:00", "to": "20:00", "every": 4}}); sync(pg)
    q = pg.evaluate("Object.values(window.__n.pending).filter(x => x.id >= 7100).sort((a, b) => a.at - b.at).slice(0, 5).map(x => new Date(x.at).toString().slice(8, 21))")
    check(q == ["23 2026 13:00", "23 2026 17:00", "24 2026 09:00", "24 2026 13:00", "24 2026 17:00"], "su: 4 saatte bir, 09:00–20:00 " + str(q))
    pg.evaluate("window.__sify = () => [0, 1, 2, 3, 4].map(n => remTexts('water', Date.now(), true, n)[1])"); s0 = pg.evaluate("window.__sify()")
    q = [x["body"] for x in pend(pg)]
    check(q[0] in s0 and not any(x in s0 for x in q[2:]) and len(set(s0)) == 3, "su: bugünkü yazı bugünü anlatır, sonraki günler genel: " + q[0])
    check(all(len({x["body"] for x in pend(pg) if pg.evaluate("a => new Date(a).getDate()", x["at"]) == d}) == 3 for d in (24, 25, 26)), "su: aynı gün aynı cümle iki kez gelmez")
    pg.evaluate("addWater(1.25)"); sync(pg)
    check("1,25" in pend(pg)[0]["body"], "su eklenince yazı güncellenir: " + pend(pg)[0]["body"])
    pg.evaluate("addWater(waterTargetL())"); sync(pg)
    check(pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"]) == 24, "su hedefi dolunca bugün susar")
    pg.evaluate("state.waterLiters = 0"); pg.evaluate(REM, {"water": {"on": True, "from": "08:00", "to": "22:00", "every": 2}, "workout": {"on": True, "days": ALL}, "am": {"on": True}, "pm": {"on": True}}); sync(pg)
    q = [x["extra"]["rem"] for x in pend(pg)]
    check(len(q) == 56 and q.count("water") == 20 and q.count("workout") >= 11, "su öteki hatırlatmaların yerini yemez " + str({k: q.count(k) for k in set(q)}))
    pg.evaluate("addWater(0.25)"); sync(pg)
    check(1 <= pg.evaluate("window.__n.last") <= 7, "su eklenince yalnız bugünkü su yazıları yeniden kurulur: " + str(pg.evaluate("window.__n.last")))
    # ---- "Yeni gün" düğmesinden sonra: alınan takviye ve içilen su unutulmaz ----
    yeni = """async () => { manualNewDay(); while (!uiDlg) await new Promise(r => setTimeout(r, 5)); uiDialogDone(true); while (Object.keys(state.supplements).length) await new Promise(r => setTimeout(r, 5)); }"""
    pg.evaluate("state.dailyLogs = {}; state.supplementList = [{ id: 'm', name: 'Omega' }, { id: 'b', name: 'Magnezyum', time: 'bed' }, { id: 'k', name: 'Çinko', time: 'bed' }]; state.supplements = { b: true }; state.waterLiters = waterTargetL() - 0.5;")
    pg.evaluate(REM, {"pm": {"on": True}, "water": {"on": True}}); pg.evaluate(yeni); sync(pg)
    q = [x for x in pend(pg) if x["extra"]["rem"] == "pm"]
    check("Çinko" in q[0]["body"] and "Magnezyum" not in q[0]["body"] and "Magnezyum" in q[1]["body"], "yeni günden sonra alınmış takviye aynı akşam yeniden hatırlatılmaz: " + q[0]["body"])
    pg.evaluate("state.supplements = { k: true }; addWater(0.5)"); sync(pg)
    check({pg.evaluate("x => new Date(x).getDate()", x["at"]) for x in pend(pg)[:2]} == {24}, "yeni günden sonra kalan takviye ve su tamamlanınca bugün susar")
    pg.evaluate(yeni); sync(pg)
    check(sorted(pg.evaluate("state.dailyLogs[logicalToday()].suppIds")) == ["b", "k"] and pg.evaluate("x => new Date(x).getDate()", [x for x in pend(pg) if x["extra"]["rem"] == "pm"][0]["at"]) == 24, "ikinci kez yeni güne geçince de unutulmaz")
    check(pg.evaluate("JSON.stringify(normalizeState(JSON.parse(JSON.stringify(state))).dailyLogs) === JSON.stringify(state.dailyLogs)"), "özet doğrulamadan aynen geçer")
    pg.evaluate("state.supplementList = state.supplementList.filter(x => x.id !== 'b'); state.supplementList.push({ id: 'y', name: 'Melisa', time: 'bed' })"); sync(pg)
    check("Melisa" in [x for x in pend(pg) if x["extra"]["rem"] == "pm"][0]["body"] and pg.evaluate("x => new Date(x).getDate()", [x for x in pend(pg) if x["extra"]["rem"] == "pm"][0]["at"]) == 23, "sonradan eklenen, alınmamış takviye bu akşam hatırlatılır")
    # ---- Yazı ayrıntıları ----
    pg.evaluate("state.dailyLogs = {}; state.supplements = {}; state.supplementList = [{ id: 'w', name: '%100 Whey Protein' }, { id: 'u', name: 'Magnezyum Bisglisinat 400 mg + B6 vitamini kompleks' }]")
    pg.evaluate(REM, {"am": {"on": True, "at": "21:00"}}); sync(pg); x = pend(pg)[0]
    check("%" not in x["body"] and "\uFF05100 Whey Protein" in x["body"] and "Magnezyum Bisglisinat 400 mg… " in x["body"] and x["foreground"] is True, "yüzde işareti bozulmaz, uzun ad kelimeden kesilir, uygulama açıkken de görünür: " + x["body"])
    # ---- Antrenman başladı, henüz ✓ yok ----
    pg.evaluate("state.workoutLogs = []; state.workoutStartedAt = 0; state.gymActive = false; state.activeWorkoutDayIdx = 0"); pg.evaluate(REM, {"workout": {"on": True, "days": ALL}}); sync(pg)
    a0 = pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"]); pg.evaluate("startWorkout()"); sync(pg)
    check([a0, pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"])] == [23, 24], "antrenmana başlayınca (henüz ✓ yokken) bugünkü hatırlatma gelmez")
    pg.evaluate("exitActiveWorkout(); state.workoutStartedAt = 0")
    # ---- İzin kapanıp açılınca hepsi yeniden kurulur ----
    pg.evaluate("window.__n.perm = 'denied'; window.__n.pending = {}; document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_function("remPerm === 'denied'")
    pg.evaluate("window.__n.perm = 'granted'; document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_function("Object.keys(window.__n.pending).length > 10", timeout=4000); check(True, "izin geri gelince bildirimler yeniden kurulur")
    # ---- v96 yedeği hatırlatmaları sessizce kapatmaz; v97 yedeği kendi ayarını getirir ----
    r = pg.evaluate("""async () => {
      const geri = async o => { const p = restoreFromText(JSON.stringify(o)); while (!uiDlg) await new Promise(r => setTimeout(r, 5)); uiDialogDone(true); await p; return state.settings.reminders.workout.on; };
      const eski = JSON.parse(JSON.stringify(state)); delete eski.settings.reminders; const yeni = JSON.parse(JSON.stringify(state)); yeni.settings.reminders.workout.on = false;
      return [await geri(eski), await geri(yeni)];
    }""")
    check(r == [True, False], "eski yedekte ayar durur, yeni yedekte yedeğinki gelir")
    pg.evaluate("openProfile('train')"); pg.evaluate("window.__n.cb({ notification: { extra: { rem: 'water' } } })"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.activeTab === 'nutrition' && state.nutriView === 'today' && !profileIsOpen()"), "su bildirimine dokununca Beslenme → Bugün")
    # dokununca ilgili ekran
    pg.evaluate("openProfile('train')"); pg.evaluate("window.__n.cb({ notification: { extra: { rem: 'weigh' } } })"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.activeTab === 'progress' && state.progressView === 'kilo' && !profileIsOpen()"), "tartı bildirimine dokununca İlerleme → Kilo")
    # cevap bekleyen zorunlu soru ("Programda da kalsın mı?") bildirim veya kısayolla kapanmaz
    pg.evaluate("() => { switchTab('gym'); window.__r = 'bekliyor'; uiAsk({ title: 'x', dismissable: false }).then(r => { window.__r = r; }); remOpen('weigh'); quickRun('food'); quickRun('workout'); }"); pg.wait_for_timeout(60)
    check(pg.evaluate("[window.__r, !!uiDlg, state.activeTab, !!state.gymActive]") == ["bekliyor", True, "gym", False], "zorunlu soru açıkken ekran değişmez")
    pg.evaluate("uiDialogDone(true)")
    pg.evaluate("window.__n.cb({ notification: { extra: null } }); window.__n.cb({ notification: { extra: { rem: '<x>' } } })")
    c.close()

    # 3) Gün geçişi 03:00: gece 01:30 hatırlatması önceki günün işine bakar
    c, pg = page(b, at="2026-12-23T19:00:00Z")   # 22:00 İstanbul
    pg.evaluate("state.settings.dayStartHour = 3; state.weightLogs = [{ ts: Date.now(), weight: 80, date: 'x' }]")
    pg.evaluate(REM, {"weigh": {"on": True, "days": [4, 5], "at": "01:30"}}); sync(pg)
    check(pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"]) == 25, "gece 01:30 bugünün devamı sayılır; bugün tartıldıysa gelmez")
    c.close()

    # 3b) Gece yarısını geçen antrenman başladığı güne sayılır
    c, pg = page(b, at="2026-12-22T21:25:00Z")   # 23 Aralık 00:25 İstanbul
    pg.evaluate("state.workoutLogs = [{ id: 'z', ts: Date.now(), day: 'A', durationMin: 55, exercises: [] }]")
    pg.evaluate(REM, {"workout": {"on": True, "days": [3], "at": "18:00"}}); sync(pg)
    check(pg.evaluate("x => new Date(x).getDate()", pend(pg)[0]["at"]) == 23, "23:30'da başlayıp 00:25'te biten antrenman yeni günün hatırlatmasını silmez")
    c.close()

    # 4) Yaz saati (Berlin, 28 Mart 2027 02:00 → 03:00): duvar saati sabit kalır
    c, pg = page(b, tz="Europe/Berlin", at="2027-03-26T10:00:00Z")
    pg.evaluate(REM, {"workout": {"on": True, "days": [1, 2, 3, 4, 5, 6, 7], "at": "18:00"}}); sync(pg)
    hrs = pg.evaluate("Object.values(window.__n.pending).map(x => new Date(x.at).getHours() + ':' + new Date(x.at).getMinutes())")
    check(set(hrs) == {"18:0"} and len(hrs) == 56, "yaz saati geçişinde de hep 18:00")
    c.close()

    # 5) İzin
    c, pg = page(b, at="2026-12-23T07:00:00Z")
    pg.wait_for_timeout(500)   # v98: açılıştaki tek izin sorusunun anı geçsin
    pg.evaluate("window.__n.perm = 'prompt'; window.__n.answer = 'denied'")
    pg.evaluate(REM, {"weigh": {"on": True}}); sync(pg)
    check(pg.evaluate("window.__n.asked") == 0 and pend(pg) == [], "kendiliğinden izin sorulmaz, izin yokken kurulmaz")
    pg.evaluate("remAskPerm()"); pg.wait_for_timeout(100)
    check(pg.evaluate("[window.__n.asked, remPerm]") == [1, "denied"] and pend(pg) == [], "hatırlatma açılınca bir kez sorulur; ret → kurulmaz")
    pg.evaluate("window.__n.perm = 'granted'"); sync(pg)
    check(len(pend(pg)) > 0, "izin sonradan açılınca kurulur")
    c.close()
    b.close()
finally:
    srv.kill()
check(not errs, "sayfa hatası yok " + str(errs[:2]))
print("SONUÇ:", "BAŞARILI" if not fails else f"{len(fails)} HATA: {fails}")
sys.exit(1 if fails else 0)
