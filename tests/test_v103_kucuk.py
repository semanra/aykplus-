# v103: esnemede daireye dokununca süre durur · Geçmiş'te kaydı olan günde küçük "+" · açık sekmeye yeniden dokununca başa dönüş
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOT = os.environ.get("AYK_SHOT")
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8884'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
try:
  with sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch()
    def ac(anim=False, lang="tr"):
        cx = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", has_touch=True, color_scheme="dark")
        cx.add_init_script(TEST_INIT.replace("AYK_NO_ANIM = true", "AYK_NO_ANIM = false") if anim else TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8884/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => setLang(l)", lang)
        return pg
    # Saat testin elinde: Date.now ileri sarılır, bekleme yok
    CLOCK = "() => { const o = Date.now.bind(Date); window.__add = 0; Date.now = () => o() + window.__add; window.wait = ms => { window.__add += ms; mobTimerTick(); }; window.left = () => Math.round((mobT.endAt - mobNow()) / 1000); }"
    SES = """() => { switchTab('mobility'); state.mobilityRoutine.routines = [{ id: 'r1', name: 'Deneme', items: [
      normMobItem({ id: 'a', name: 'Couch Stretch', type: 'static', region: 'hip', mode: 'time', sec: 40, sets: 1, sides: 2 }),
      normMobItem({ id: 'b', name: 'Cat-Cow', type: 'dynamic', region: 'spine', mode: 'reps', reps: 8, sets: 1, sides: 1 })] }]; renderAll(); mobSesStart('r1'); }"""

    # ---- 1) duraklatma
    pg = ac(); ev = pg.evaluate; ev(CLOCK); ev(SES)
    C = pg.locator("#mobTCircle")
    check(C.get_attribute("role") == "button" and C.get_attribute("aria-label") == "Duraklat", "daire düğme: Duraklat")
    ev("wait(mobT.endAt - Date.now() + 10)"); ev("wait(10000)"); l0 = ev("left()"); check(ev("mobT.phase") == "work" and l0 == 30, "tutuş sürüyor (%s sn kaldı)" % l0)
    C.tap()
    check(ev("!!mobT.hold") and pg.inner_text("#mobTBreath") == "Durdu" and C.get_attribute("aria-label") == "Devam et", "dokununca durdu")
    if SHOT: pg.screenshot(path=SHOT + "/durdu.png")
    ev("wait(300000)"); check(ev("left()") == 30 and ev("mobT.phase") == "work" and ev("mobT.idx") == 0, "5 dakika sonra süre aynı, taraf değişmedi")
    ev("mobTimerSound()"); check(pg.locator("#mobTCircle.held").count() == 1 and pg.inner_text("#mobTBreath") == "Durdu" and pg.inner_text("#mobTTime") in ("0:30", "0:29"), "yeniden çizilince de duruyor"); ev("mobTimerSound()")
    pg.locator("#mobTPlus").tap(); check(ev("left()") == 45 and pg.inner_text("#mobTTime") in ("0:45", "0:44"), "dururken +15 çalışır, süre başlamaz")
    pg.locator("#mobTMinus").tap(); pg.locator("#mobTMinus").tap(); pg.locator("#mobTMinus").tap(); pg.locator("#mobTMinus").tap(); check(ev("left()") == 1 and ev("!!mobT.hold"), "dururken −15 süreyi bitirmez (en az 1 sn)")
    pg.locator("#mobTPlus").tap(); C.tap()
    check(not ev("!!mobT.hold") and ev("left()") == 16 and pg.inner_text("#mobTBreath") in ("Nefes al", "Nefes ver"), "yeniden dokununca kaldığı yerden sürer")
    check(300000 <= ev("mobT.ses.off") < 310000, "duran süre seansın dakikasına sayılmaz")
    ev("wait(17000)"); check(ev("mobT.phase") == "switch", "süre bitince taraf değişir")
    C = pg.locator("#mobTCircle"); C.tap(); ev("wait(60000)"); check(ev("mobT.phase") == "switch" and ev("!!mobT.hold"), "hazırlanırken de durur"); C.focus(); pg.keyboard.press("Enter"); check(not ev("!!mobT.hold"), "klavyeyle de sürer")
    pg.locator("#mobTCircle").tap(); pg.locator("#mobTSkip").tap(); check(ev("mobT.phase") == "reps" and not ev("mobT.hold") and pg.locator("#mobTCircle").count() == 0, "dururken Atla sıradaki harekete geçer")
    ev("mobHoldToggle()"); check(not ev("mobT.hold"), "tekrarlı harekette duraklatma yok"); pg.locator("#mobTPrev").tap(); check(ev("mobT.phase") == "prep" and not ev("mobT.hold"), "Önceki: baştan ve sürüyor")
    ev("mobHoldToggle(); mobSesSkip(); mobSesSkip()"); check(ev("mobT.phase") == "fin", "dururken sonuna kadar atlanınca bitiş gelir"); ev("mobSesFinishClose()")
    # tek hareket sayacı: süre tam bittiği anda dokunuş durdurmaz, bitirir
    ev("mobOpenRoutine('r1'); mobTimerStart('a')"); check(ev("!!mobT"), "tek hareket sayacı açık"); pg.locator("#mobTCircle").tap(); check(ev("!!mobT.hold"), "tek sayaçta da durur"); pg.locator("#mobTSkip").tap(); check(not ev("mobT.hold") and ev("mobT.phase") == "switch", "dururken Atla")
    ev("window.__add += 500000; mobHoldToggle()"); check(ev("mobT === null") and ev("mobRoutine('r1').items[0].done"), "süresi geçmişken dokunuş: hareket biter, sayaç takılmaz")

    # ---- 2) geçmiş
    y, z = ev("[dateKeyOffset(-1), dateKeyOffset(-2)]")
    ev("""([y, z]) => { state.dailyLogs[y] = { kcal: 2000, p: 150, c: 200, f: 60, eatenKcal: 1800, eatenP: 140, mealsDone: 3, mealsTotal: 4, calTarget: 2200, proTarget: 160, dayType: 'train' };
      state.dailyLogs[z] = { dayType: 'rest', water: 1 }; switchTab('nutrition'); setNutriView('history'); renderAll(); }""", [y, z])
    P = pg.locator(f"[data-pd-open='{y}']"); bx = P.bounding_box()
    check(P.count() == 1 and P.inner_text() == "" and P.get_attribute("aria-label") == "Yediğini ekle" and bx["width"] >= 44 and bx["height"] >= 44, "kaydı olan gün: küçük + (%s×%s)" % (round(bx["width"]), round(bx["height"])))
    check(pg.locator(f"[data-pd-open='{z}']").count() == 1 and pg.inner_text(f"[data-pd-open='{z}']") == "Yediğini ekle", "kaydı olmayan gün: yazılı düğme")
    check(pg.locator("[data-history-day]").first.locator("[data-pd-open]").count() == 0, "bugünde yok")
    if SHOT:
        P.scroll_into_view_if_needed(); pg.screenshot(path=SHOT + "/gecmis.png"); ev("setTheme('light')"); pg.wait_for_timeout(100); pg.screenshot(path=SHOT + "/gecmis_acik.png"); ev("setTheme('dark')")
    P.tap(); check(pg.is_visible("#pastFoodModal"), "+ pencereyi açar"); ev("closeModal('pastFoodModal')")
    ev(f"pdUI.key = '{z}'; pdPush({{ n: 'Lahmacun', k: 500, p: 20, c: 60, f: 20 }})"); check(pg.inner_text(f"[data-history-day='{z}'] [data-pd-open]") == "", "yemek eklenince düğme küçülür")
    check(ev("document.documentElement.scrollWidth <= document.documentElement.clientWidth"), "taşma yok")

    # ---- 3) açık sekmeye yeniden dokununca başa dön
    ev("setNutriView('today'); window.scrollTo(0, 600)"); check(ev("scrollY") > 300, "aşağıda")
    pg.locator("#navBtnNutrition").tap(); check(ev("scrollY") == 0 and ev("state.nutriView") == "today", "aynı sekme: başa döndü, ekran aynı")
    ev("window.scrollTo(0, 600); switchTab('nutrition')"); check(ev("scrollY") > 300, "kodun çağırdığı switchTab kaydırmaz")
    pg.locator("#navBtnProgress").tap(); check(ev("state.activeTab") == "progress" and ev("scrollY") == 0, "başka sekme: eskisi gibi geçer")
    pg.context.close()
    pg = ac(True); ev = pg.evaluate; pg.wait_for_selector("#splash", state="detached"); ev("switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 600)"); pg.locator("#navBtnNutrition").tap()
    pg.wait_for_function("scrollY === 0", timeout=4000); check(True, "animasyon açıkken yumuşak kayıp başa ulaşır")
    # duran nefes dairesi donar
    ev(SES); ev("mobT.endAt = Date.now(); mobTimerTick()"); pg.wait_for_timeout(700); pg.locator("#mobTCircle").tap(); pg.wait_for_timeout(80); S = "getComputedStyle(document.querySelector('.m-breath .core')).transform"; a = ev(S); pg.wait_for_timeout(300); c1 = ev(S); pg.locator("#mobTCircle").tap(); pg.wait_for_timeout(300); c2 = ev(S)
    check(a == c1 and c1 != c2, "daire durunca donar, sürünce hareket eder %s" % [a, c1, c2]); pg.context.close()
    pg = ac(lang="en"); ev = pg.evaluate; ev(SES); pg.locator("#mobTCircle").tap(); check(pg.inner_text("#mobTBreath") == "Paused" and pg.get_attribute("#mobTCircle", "aria-label") == "Continue", "İngilizce")
    if SHOT: ev("setTheme('light')"); pg.wait_for_timeout(100); pg.screenshot(path=SHOT + "/durdu_en_acik.png"); pg.locator("#mobTCircle").tap(); pg.screenshot(path=SHOT + "/surer_en_acik.png")
    check(errs == [], "sayfa hatası yok %s" % errs[:3])
finally:
    srv.kill()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
