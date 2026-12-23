# v89 (Aşama 5): dinlenme sayacı bildirimi, titreşim, kilit ekranı sayacı (Live Activity) — sahte eklentilerle.
# Web'de hiçbir şey değişmez; uygulamada sayaç başlayınca bildirim kurulur, değişince yenilenir, durunca/bitince iptal edilir.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8845
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)
FAKE = """(() => {
  window.__n = { perm: 'prompt', askAnswer: 'granted', asked: 0, scheduled: [], cancelled: 0, live: [], liveEnd: 0, liveMode: 'ok', hap: [] };
  const N = window.__n;
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    LocalNotifications: {
      checkPermissions: async () => ({ display: N.perm }),
      requestPermissions: async () => { N.asked++; N.perm = N.askAnswer; return { display: N.perm }; },
      schedule: async o => { N.scheduled.push(o.notifications[0]); return {}; },
      cancel: async o => { if (o.notifications.some(x => x.id === 7001)) N.cancelled++; },   // hatırlatmaların temizliği (7100+) sayılmaz
      removeDeliveredNotifications: async () => { N.removed = (N.removed || 0) + 1; }
    },
    Haptics: { impact: async o => { N.hap.push('impact:' + o.style); }, notification: async o => { N.hap.push('notif:' + o.type); } },
    AykLive: {
      start: async o => { if (N.liveMode !== 'ok') { const e = new Error(N.liveMode); e.code = N.liveMode; throw e; } N.live.push(o); return { ok: true }; },
      end: async () => { N.liveEnd++; }
    } } };
})();"""
def n(pg): return pg.evaluate("window.__n")
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1) Web: değişiklik yok =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("startTimer(60, 'Dinlenme • Bench Press')"); pg.wait_for_timeout(100)
    check(pg.is_visible("#restPill"), "web: sayaç çalışıyor")
    pg.evaluate("stopTimer()")
    pg.evaluate("openProfile('train')"); pg.wait_for_timeout(100)
    check(not pg.is_visible("#setRestNotify") and not pg.is_visible("#setHaptic"), "web: bildirim/titreşim ayarları görünmez")
    check(pg.evaluate("state.settings.restNotify") is True and pg.evaluate("state.settings.haptic") is True, "varsayılan: ikisi de açık")
    check(pg.evaluate("normalizeState({ ...JSON.parse(JSON.stringify(state)), settings: { ...state.settings, restNotify: 'x', haptic: 0 } }).settings.restNotify") is True, "bozuk değer → açık (yalnız false kapatır)")
    c.close()

    # ===== 2) Uygulama =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.wait_for_timeout(150)
    check(n(pg)["liveEnd"] >= 1 and n(pg)["live"] == [], "açılışta önceki oturumdan kalan kilit ekranı sayacı temizlenir")
    E0 = n(pg)["liveEnd"]
    pg.evaluate("startTimer(90, 'Dinlenme • Bench Press')"); pg.wait_for_timeout(200)
    N = n(pg)
    check(N["asked"] == 1, "bildirim izni bir kez soruldu")
    check(len(N["scheduled"]) == 1, "bildirim kuruldu")
    s0 = N["scheduled"][0]
    end = pg.evaluate("timer.endAt")
    at = pg.evaluate("new Date(window.__n.scheduled[0].schedule.at).getTime()")
    check(s0["id"] == 7001 and abs(at - end) < 5 and "Bench Press" in s0["title"] and "bitti" in s0["title"], "bildirim: bitiş anında, hareket adıyla: " + s0["title"])
    check(len(N["live"]) == 1 and N["live"][0]["endsAt"] == end and "Bench Press" in N["live"][0]["title"] and N["live"][0]["done"] == "BİTTİ!", "kilit ekranı sayacı başladı")
    # süre uzatılınca yeniden kurulur
    c1 = N["cancelled"]; pg.evaluate("adjustTimer(15)"); pg.wait_for_timeout(150)
    N = n(pg)
    check(len(N["scheduled"]) == 2 and pg.evaluate("new Date(window.__n.scheduled[1].schedule.at).getTime()") == pg.evaluate("timer.endAt") and N["scheduled"][1]["id"] == 7001 and N["cancelled"] == c1, "+15 sn: aynı kimlikle yenisi kuruldu, arada bildirimsiz an yok (v98)")
    check(len(N["live"]) == 2 and N["live"][1]["endsAt"] == pg.evaluate("timer.endAt"), "kilit ekranı güncellendi")
    check(N["asked"] == 1, "izin tekrar sorulmadı")
    # durdurunca iptal
    c0 = N["cancelled"]
    pg.evaluate("stopTimer()"); pg.wait_for_timeout(150)
    N = n(pg)
    check(N["cancelled"] > c0 and N["liveEnd"] == E0 + 1 and N.get("removed", 0) >= 1, "durdurunca bildirim iptal (teslim edilen de silinir), kilit ekranı kapandı")
    # hızlı başlat → durdur: kilit ekranı sayacı başlamamalı / kalmamalı
    L0 = len(N["live"])
    pg.evaluate("startTimer(60, 'Dinlenme'); stopTimer()"); pg.wait_for_timeout(300)
    check(len(n(pg)["live"]) == L0, "hemen durdurulan sayaç kilit ekranında başlatılmaz")
    # bitince: iptal + titreşim
    pg.evaluate("startTimer(1, 'Dinlenme')"); pg.wait_for_timeout(1600)
    N = n(pg)
    check(not pg.evaluate("timer.running") and "notif:SUCCESS" in N["hap"] and N["liveEnd"] >= E0 + 2, "sayaç bitti: başarı titreşimi, kilit ekranı kapandı")
    # uygulamaya geç dönüş: sayaç çoktan bitmiş → ses/titreşim yok (bildirim zaten çaldı)
    h0 = n(pg)["hap"].count("notif:SUCCESS")
    pg.evaluate("startTimer(30, 'Dinlenme'); timer.endAt = Date.now() - 60000; tickTimer()"); pg.wait_for_timeout(150)
    check(not pg.evaluate("timer.running") and n(pg)["hap"].count("notif:SUCCESS") == h0, "geç dönüşte bitiş titreşimi tekrar çalmaz")
    # set tamamlanınca hafif titreşim
    pg.evaluate("switchTab('gym')"); pg.wait_for_timeout(100)
    ok = pg.evaluate("""() => { const d = activeDay(); if (!d || !d.exercises.length) return false;
        state.gymActive = true; renderAll(); const s = d.exercises[0].sets[0]; s.done = false; return true; }""")
    hap0 = len(n(pg)["hap"])
    if ok:
        pg.evaluate("toggleSetDone(0, 0)") if pg.evaluate("typeof toggleSetDone === 'function'") else None
    pg.wait_for_timeout(150)
    hap = n(pg)["hap"][hap0:]
    check(ok and "impact:LIGHT" in hap, "set tamamlanınca hafif titreşim " + str(hap))
    pg.evaluate("stopTimer()")
    # ayarlar: görünür, kapatınca bildirim/kilit ekranı yok, titreşim yok
    pg.evaluate("openProfile('train')"); pg.wait_for_timeout(120)
    check(pg.is_visible("#setRestNotify") and pg.is_visible("#setHaptic"), "uygulama: ayarlar görünüyor")
    pg.evaluate("$('setRestNotify').click(); $('setHaptic').click()"); pg.wait_for_timeout(150)
    check(pg.evaluate("state.settings.restNotify") is False and pg.evaluate("state.settings.haptic") is False, "kapatıldı, kaydedildi")
    pg.evaluate("closeProfile()"); pg.wait_for_timeout(80)
    N0 = n(pg)
    pg.evaluate("startTimer(30, 'Dinlenme')"); pg.wait_for_timeout(150)
    N = n(pg)
    check(len(N["scheduled"]) == len(N0["scheduled"]) and len(N["live"]) == len(N0["live"]), "kapalıyken bildirim / kilit ekranı yok")
    pg.evaluate("stopTimer(); startTimer(1, 'Dinlenme')"); pg.wait_for_timeout(1500)
    check(n(pg)["hap"].count("notif:SUCCESS") == N0["hap"].count("notif:SUCCESS"), "titreşim kapalıyken titremez")
    # sayaç çalışırken bildirim açılınca hemen kurulur
    pg.evaluate("startTimer(120, 'Dinlenme')"); pg.wait_for_timeout(100)
    s1 = len(n(pg)["scheduled"])
    pg.evaluate("openProfile('train')"); pg.wait_for_timeout(100)
    pg.evaluate("$('setRestNotify').click()"); pg.wait_for_timeout(200)
    check(len(n(pg)["scheduled"]) == s1 + 1, "çalışan sayaçta bildirim açılınca hemen kurulur")
    pg.evaluate("stopTimer(); closeProfile()")
    c.close()

    # ===== 3) İzin reddedildi / Live Activity kapalı: uygulama bozulmaz =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("window.__n.perm = 'denied'; window.__n.liveMode = 'disabled'")
    pg.evaluate("startTimer(60, 'Dinlenme')"); pg.wait_for_timeout(250)
    N = n(pg)
    check(len(N["scheduled"]) == 0 and N["asked"] == 0, "izin reddedilmişse bildirim kurulmaz, tekrar sorulmaz")
    check("Bildirimler kapalı" in pg.inner_text(".toast-wrap"), "bir kez nazikçe söylenir")
    check(pg.is_visible("#restPill") and pg.evaluate("timer.running"), "uygulamadaki sayaç normal çalışıyor")
    pg.evaluate("stopTimer(); startTimer(60, 'Dinlenme')"); pg.wait_for_timeout(200)
    check(pg.inner_text(".toast-wrap").count("Bildirimler kapalı") <= 1, "uyarı tekrarlanmaz")
    check(not any("canli-sayac" in json.dumps(x) for x in pg.evaluate("diagRead()")), "Live Activity kapalıysa hata kaydı yazılmaz")
    pg.evaluate("stopTimer()"); pg.evaluate("flushSave(true)"); pg.wait_for_timeout(200); pg.add_init_script("window.__n.perm = 'denied'"); pg.reload(); boot(pg)
    pg.evaluate("startTimer(60, 'Dinlenme')"); pg.wait_for_timeout(250)
    check("Bildirimler kapalı" not in pg.inner_text(".toast-wrap"), "uygulama yeniden açılınca uyarı yinelenmez (v98)"); pg.evaluate("stopTimer()")
    # izin ilk soruda reddedilirse
    c.close()
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("window.__n.askAnswer = 'denied'")
    pg.evaluate("startTimer(60, 'Dinlenme')"); pg.wait_for_timeout(200)
    pg.evaluate("stopTimer(); startTimer(70, 'Dinlenme')"); pg.wait_for_timeout(200)
    N = n(pg)
    check(N["asked"] == 1 and len(N["scheduled"]) == 0, "ilk soruda 'hayır' → bir daha sorulmaz, bildirim kurulmaz")
    pg.evaluate("stopTimer()")
    c.close()

    # v98: izin uygulama ilk açılınca bir kez sorulur; antrenman, dinlenme ve hatırlatma yeniden sormaz. Arka planda uyanınca sorulmaz, öne gelince sorulur
    for ans in ("granted", "denied"):
        c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(FAKE + f"window.__n.askAnswer = '{ans}';"); c.add_init_script(TEST_INIT)
        pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
        pg.wait_for_function("window.__n.asked === 1", timeout=4000)
        pg.evaluate("() => { switchTab('gym'); startWorkout(); startTimer(60, 'Dinlenme'); }"); pg.wait_for_timeout(200); pg.evaluate("remAskPerm()"); pg.wait_for_timeout(200)
        check(n(pg)["asked"] == 1 and (len(n(pg)["scheduled"]) > 0) == (ans == "granted"), f"ilk açılışta bir kez izin, sonra hiç ({ans})"); c.close()
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(FAKE + "Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => window.__v || 'hidden' });"); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg); pg.wait_for_timeout(700)
    pg.evaluate("startTimer(60, 'Dinlenme')"); pg.wait_for_timeout(250)
    check(n(pg)["asked"] == 0, "arka planda uyanınca izin sorulmaz, sayaç başlasa da")
    pg.evaluate("() => { window.__v = 'visible'; document.dispatchEvent(new Event('visibilitychange')); }"); pg.wait_for_function("window.__n.asked === 1", timeout=3000); pg.wait_for_timeout(250); check(n(pg)["asked"] == 1 and len(n(pg)["scheduled"]) > 0, "öne gelince bir kez sorulur, süren dinlenmenin bildirimi kurulur"); c.close()

    # ===== 4) İngilizce =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="en-US")
    c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("setLang('en')"); pg.wait_for_timeout(80)
    pg.evaluate("startTimer(60, 'Dinlenme • Bench Press')"); pg.wait_for_timeout(200)
    s0 = n(pg)["scheduled"][0]
    check(s0["title"].startswith("Rest") and "Bench Press" in s0["title"] and (s0["body"] == "Time for your next set." or s0["body"].startswith("Next: ")) and n(pg)["live"][0]["done"] == "DONE", "İngilizce bildirim: " + s0["title"])
    pg.evaluate("stopTimer(); openProfile('train')"); pg.wait_for_timeout(100)
    check("Rest alert and Lock Screen card" in pg.inner_text("#profilePage") and "Haptics" in pg.inner_text("#profilePage"), "İngilizce ayarlar")
    c.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok " + (" | ".join(errs[:3]) if errs else ""))
print("\n" + ("BAŞARILI" if not fails else f"{len(fails)} HATA"))
sys.exit(1 if fails else 0)
