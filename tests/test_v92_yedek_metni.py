# v92: Profil → Veri ve yedekleme'deki ipucu. Web'de "Ara sıra yedek dosyası kaydedip iCloud Drive'a koy";
# iPhone uygulamasında iCloud yedeği otomatik olduğu için bu cümle görünmez, yerine "iCloud yedeği kapalıysa…" çıkar.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8848
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
FAKE_NATIVE = """window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
  AykICloud: { status: async () => ({ available: true, exists: false, modified: 0, uploaded: true, uploadError: '' }),
    write: async () => ({ ok: true, modified: Date.now(), uploaded: true }), read: async () => { const e = new Error('notfound'); e.code = 'notfound'; throw e; } } } };"""
WEB_TR = "Ara sıra yedek dosyası kaydedip iCloud Drive'a koy"
APP_TR = "iCloud yedeği kapalıysa ara sıra yedek dosyası kaydet"

def visible_text(pg):
    return pg.evaluate("[...document.querySelectorAll('[data-pf-sec=\"data\"] p')].filter(e => e.offsetParent).map(e => e.textContent).join(' | ')")

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    for native in (False, True):
      for loc in ("tr-TR", "en-US"):
        ctx = b.new_context(locale=loc, color_scheme="dark", viewport={"width": 390, "height": 844})
        if native: ctx.add_init_script(FAKE_NATIVE)
        ctx.add_init_script(TEST_INIT)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(150)
        if loc == "en-US": pg.evaluate("setLang('en')"); pg.wait_for_timeout(100)
        pg.evaluate("openProfile('data')"); pg.wait_for_timeout(200)
        txt = visible_text(pg); kind = "uygulama" if native else "web"
        if loc == "tr-TR":
            check((APP_TR in txt) == native and (WEB_TR in txt) == (not native), f"{kind} TR: doğru ipucu görünür")
        else:
            check(("If iCloud backup is off" in txt) == native and ("put it in iCloud Drive" in txt) == (not native), f"{kind} EN: doğru ipucu görünür")
        check(txt.count("Internal backups") + txt.count("İç yedekler") == 1, f"{kind} {loc}: ipucu tek kez")
        ctx.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok" + (": " + "; ".join(errs[:3]) if errs else ""))
print("\nSONUÇ:", "HEPSİ GEÇTİ" if not fails else f"{len(fails)} HATA")
sys.exit(1 if fails else 0)
