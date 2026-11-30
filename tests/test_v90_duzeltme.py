# v90: simülasyon bulguları — (1) "Yeni gün"den sonra yenenler kaybolmaz, (2) bildirim üst şeridi kapatmaz,
# (3) gün geçişi saati yaz/kış saati gecesinde kaymaz. Eski (v36–v89) "manual" kayıtta eski kural (büyük olan) sürer.
import os, sys, subprocess, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8846
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
T = datetime.datetime.fromisoformat
def st(pg): return pg.evaluate("aykStoredState()")
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(120)
def ok(pg): pg.wait_for_timeout(100); pg.click("#uiDlgOk"); pg.wait_for_timeout(120)
def vis(pg): pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(80)
EATEN = "Math.round(eatenTotals().cal)"

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def page(t0, tz=None):
        kw = dict(locale="tr-TR", color_scheme="dark", viewport={"width": 390, "height": 844})
        if tz: kw["timezone_id"] = tz
        ctx = b.new_context(**kw); ctx.add_init_script(TEST_INIT)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.clock.install(time=T(t0)); pg.goto(URL); boot(pg)
        return ctx, pg

    # ===== 1) "YENİ GÜN" SONRASI YENENLER EKLENİR (çift sayım yok) =====
    ctx, pg = page("2026-06-01T18:00:00")
    pg.evaluate("toggleMealDone(0); toggleMealDone(1); addWater(1)")
    a = pg.evaluate(EATEN)
    pg.evaluate("void manualNewDay()"); ok(pg)
    d = st(pg)["dailyLogs"]["2026-06-01"]
    check(d["eatenKcal"] == a and d.get("split"), f"1. basış: yenen {a} kcal arşivlendi")
    pg.evaluate("toggleMealDone(2); addWater(0.5)")
    bb = pg.evaluate(EATEN)
    check(bb > 0, f"Yeni gün sonrası {bb} kcal yendi")
    pg.clock.set_system_time(T("2026-06-02T07:00:00")); vis(pg)
    s = st(pg); d = s["dailyLogs"]["2026-06-01"]
    check(s["today"] == "2026-06-02", "gece yarısı yeni güne geçildi")
    check(d["eatenKcal"] == a + bb, f"gece yarısı: iki yarı toplandı ({d['eatenKcal']} = {a} + {bb})")
    check(abs(d["water"] - 1.5) < 1e-9 and d["mealsDone"] == 3, f"su ve öğün de toplandı ({d['water']} L, {d['mealsDone']} öğün)")
    check(not d.get("split") and d.get("manual"), "birleşen özet bir daha eklenmez (split kalktı)")
    # aynı gün yeniden arşivlenirse (ör. saat geri alınıp ileri gelirse) ikinci kez EKLENMEZ
    pg.evaluate("archiveDay('2026-06-01')")
    d2 = pg.evaluate("state.dailyLogs['2026-06-01']")
    check(d2["eatenKcal"] >= a + bb and d2["eatenKcal"] < 2 * (a + bb), f"yeniden arşivde çift sayım yok ({d2['eatenKcal']})")
    ctx.close()

    # ===== 1b) İki kez "Yeni gün" + gece yarısı: üç yarı toplanır =====
    ctx, pg = page("2026-06-01T09:00:00")
    pg.evaluate("toggleMealDone(0)"); x1 = pg.evaluate(EATEN)
    pg.evaluate("void manualNewDay()"); ok(pg)
    pg.evaluate("toggleMealDone(1)"); x2 = pg.evaluate(EATEN)
    pg.evaluate("void manualNewDay()"); ok(pg)
    pg.evaluate("toggleMealDone(2)"); x3 = pg.evaluate(EATEN)
    pg.clock.set_system_time(T("2026-06-02T07:00:00")); vis(pg)
    d = st(pg)["dailyLogs"]["2026-06-01"]
    check(d["eatenKcal"] == x1 + x2 + x3, f"üç yarı toplandı ({d['eatenKcal']} = {x1}+{x2}+{x3})")
    ctx.close()

    # ===== 1c) ESKİ KAYIT: v89'da "manual" yazılmış (split yok) özet — eski kural (büyük olan) =====
    ctx, pg = page("2026-06-01T20:00:00")
    pg.evaluate("state.dailyLogs['2026-06-01'] = { eatenKcal: 900, eatenP: 50, water: 2, mealsDone: 2, mealsTotal: 4, supps: 0, manual: true }; toggleMealDone(0); renderAll()")
    c = pg.evaluate(EATEN)
    pg.clock.set_system_time(T("2026-06-02T07:00:00")); vis(pg)
    d = st(pg)["dailyLogs"]["2026-06-01"]
    check(d["eatenKcal"] == max(900, c) and d["water"] == 2, f"eski manual özet: büyük olan tutuldu ({d['eatenKcal']})")
    ctx.close()

    # ===== 2) BİLDİRİM ÜST ŞERİDİ KAPATMAZ =====
    ctx, pg = page("2026-06-01T10:00:00")
    pg.evaluate("toast('Uzun bir bildirim metni: 42,5 g Muz → 1. Öğün: Kahvaltı (Yulaf + Yumurta + Yeşillik) (yalnızca bugün)', 'ok', { label: t('Menüye de kaydet'), fn: () => {} })")
    pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box()
    pb = pg.locator("#profileBtn").bounding_box()
    nav = pg.locator(".bottom-nav").bounding_box()
    check(tb["y"] > pb["y"] + pb["height"] + 100, f"bildirim başlığın altında, aşağıda (y={int(tb['y'])})")
    check(tb["y"] + tb["height"] <= nav["y"] + 1, "bildirim alt menünün üstünde, menüyü kapatmıyor")
    check(tb["height"] < 110, f"uzun metin 2 satıra kısaldı (yükseklik {int(tb['height'])})")
    pg.click("#profileBtn", timeout=2000); pg.wait_for_timeout(250)
    check(pg.is_visible("#profilePage"), "bildirim açıkken Profil düğmesine basılabildi")
    pg.evaluate("closeProfile()"); pg.wait_for_timeout(100)
    # dinlenme sayacı açıkken bildirim onun üstünde
    pg.evaluate("switchTab('gym'); startTimer(90)"); pg.wait_for_timeout(150)
    pg.evaluate("toast('Geri alınabilir', 'ok', { label: t('Geri al'), fn: () => {} })"); pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box(); rp = pg.locator("#restPillInner").bounding_box()
    check(tb["y"] + tb["height"] <= rp["y"] + 1, "dinlenme sayacı açıkken bildirim sayacın üstünde")
    ctx.close()

    # ===== 3) GÜN GEÇİŞİ 03:00 + YAZ/KIŞ SAATİ (New York) =====
    for when, exp, lab in [("2027-03-14T03:30:00-04:00", "2027-03-14", "ilkbahar 03:30 → yeni gün"),
                           ("2027-03-14T01:59:00-05:00", "2027-03-13", "ilkbahar 01:59 → önceki gün"),
                           ("2026-11-01T02:30:00-05:00", "2026-10-31", "sonbahar 02:30 → hâlâ önceki gün"),
                           ("2026-11-01T03:05:00-05:00", "2026-11-01", "sonbahar 03:05 → yeni gün")]:
        ctx, pg = page(when, tz="America/New_York")
        pg.evaluate("state.settings.dayStartHour = 3")
        got = pg.evaluate("logicalToday()")
        check(got == exp, f"{lab} ({got})")
        ctx.close()
    ctx, pg = page("2026-06-01T02:30:00")
    pg.evaluate("state.settings.dayStartHour = 3")
    check(pg.evaluate("logicalToday()") == "2026-05-31", "İstanbul 02:30, gün geçişi 03:00 → önceki gün (eski davranış aynı)")
    pg.evaluate("state.settings.dayStartHour = 0")
    check(pg.evaluate("logicalToday()") == "2026-06-01", "gün geçişi 00:00 → takvim günü")
    ctx.close()
    b.close()
finally:
    srv.terminate()
check(not errs, f"sayfa hatası yok {errs[:3]}")
print("\n" + ("BAŞARISIZ: " + str(len(fails)) if fails else "HEPSİ GEÇTİ"))
sys.exit(1 if fails else 0)
