# v97: hatırlatmalar (antrenman günü, tartılma, takviye) — sahte bildirim eklentisiyle.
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
      schedule: async o => { N.calls++; o.notifications.forEach(x => { N.pending[x.id] = { ...x, at: x.schedule.at.getTime() }; }); return {}; },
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
    check([d[k]["on"] for k in ("workout", "weigh", "supp")] == [False] * 3 and d["workout"]["days"] == [1, 3, 5] and d["supp"]["at"] == "09:00", "varsayılan: üçü de kapalı")
    bad = pg.evaluate("normReminders({ workout: { on: 'x', days: [9, '1', 2, 2], at: '25:00' }, weigh: 5, supp: { on: true, days: [], at: '<img>' }, __proto__: { a: 1 } })")
    check(bad == {"workout": {"on": False, "days": [2], "at": "18:00"}, "weigh": {"on": False, "days": [1], "at": "08:00"}, "supp": {"on": True, "days": [1, 2, 3, 4, 5, 6, 7], "at": "09:00"}}, "bozuk ayar varsayılana döner")
    pg.evaluate(REM, {"supp": {"on": True}}); pg.evaluate("renderAll()"); sync(pg)
    check(pg.evaluate("remSig") is None, "web: hiçbir şey kurulmaz")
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
    check(P[0]["title"] == "Bugün antrenman günü" and P[0]["extra"]["rem"] == "workout" and all(7100 <= x["id"] < 7156 for x in P), "metin ve kimlik aralığı doğru")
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
    pg.evaluate(REM, {"weigh": {"on": True, "days": [3], "at": "20:00"}, "supp": {"on": True, "at": "21:00"}}); sync(pg)
    P = pend(pg)
    check([x["extra"]["rem"] for x in P[:2]] == ["weigh", "supp"], "tartılma ve takviye birlikte")
    pg.evaluate("logCurrentWeight()"); sync(pg)
    check(pend(pg)[0]["extra"]["rem"] == "supp", "tartılınca bugünkü tartı hatırlatması iptal")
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
    check(pg.evaluate("remSig !== null"), "56 dolu iken boş silme listesi gönderilmez")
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
    pg.evaluate("setLang('tr')")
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
