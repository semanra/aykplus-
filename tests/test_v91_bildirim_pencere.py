# v91: pencere (alttan açılan sayfa / onay penceresi) açıkken "Geri al" gibi düğmeli bildirim
# pencerenin alttaki düğmelerinin üstüne binmez: üste alınır; pencere kapanınca yine altta.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8847
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def overlap(a, b):
    return not (a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"])
UNDO = "toast('Silindi', 'ok', { label: t('Geri al'), fn: () => { window.__undo = 1 } })"

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width": 390, "height": 844})
    ctx.add_init_script(TEST_INIT)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(150)
    nav = pg.locator(".bottom-nav").bounding_box()

    # 1) Pencere yokken: bildirim altta (v90 davranışı)
    pg.evaluate(UNDO); pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box()
    check(tb["y"] > 500 and tb["y"] + tb["height"] <= nav["y"] + 1, f"pencere yokken bildirim altta (y={int(tb['y'])})")

    # 2) Onay penceresi açıkken: bildirim düğmelerin üstüne binmez, üstte
    pg.evaluate("void uiAsk({ title: 'Silinsin mi?', message: 'Deneme', ok: 'Sil', danger: true })"); pg.wait_for_timeout(300)
    pg.evaluate(UNDO); pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box()
    bb = pg.locator("#uiDlgBtns").bounding_box()
    check(not overlap(tb, bb), f"onay penceresinin düğmeleri açık (bildirim y={int(tb['y'])}, düğmeler y={int(bb['y'])})")
    check(tb["y"] < 150, "bildirim ekranın üstünde")
    pg.click("#uiDlgOk", timeout=2000); pg.wait_for_timeout(200)
    check(pg.is_hidden("#uiDialog"), "onay penceresinin düğmesine basılabildi")
    check(not pg.evaluate("$('toastWrap').classList.contains('toast-top')"), "pencere kapanınca bildirim yeri alta döndü")

    # 3) Alttan açılan hareket penceresi: "Geri al" bildirimi altta değil, tıklanabilir
    pg.evaluate("switchTab('gym')"); pg.wait_for_timeout(200)
    pg.evaluate("openExerciseModal({ kind: 'weight', name: 'Test Squat' })"); pg.wait_for_timeout(400)
    check(pg.is_visible("#exerciseModal"), "hareket penceresi açık")
    pg.evaluate(UNDO); pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box()
    check(tb["y"] < 150, f"hareket penceresi açıkken bildirim üstte (y={int(tb['y'])})")
    pg.locator("#toastWrap button").last.click(timeout=2000)
    check(pg.evaluate("window.__undo === 1"), "üstteki 'Geri al' çalışıyor")
    pg.evaluate("closeModal('exerciseModal')"); pg.wait_for_timeout(150)
    pg.evaluate(UNDO); pg.wait_for_timeout(250)
    tb = pg.locator("#toastWrap > div").last.bounding_box()
    check(tb["y"] > 500, "pencere kapalı: bildirim yine altta")
    pg.screenshot(path=os.path.join(REPO, "tests", "shots", "v91_bildirim_alt.png"))
    ctx.close(); b.close()
finally:
    srv.terminate()
check(not errs, f"sayfa hatası yok {errs[:3]}")
print("\n" + ("BAŞARISIZ: " + str(len(fails)) if fails else "HEPSİ GEÇTİ"))
sys.exit(1 if fails else 0)
