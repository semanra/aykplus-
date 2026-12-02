# v93: Gizlilik / destek sayfaları uygulamanın kendi penceresinde (#docModal, iframe). Eskiden ana ekran uygulamasında
# sayfa uygulamanın yerine açılıyordu ve geri dönüş yoktu (uygulamayı kapatıp açmak gerekiyordu).
# 1) Web ve uygulama (Capacitor taklidi): bağlantıya dokununca sayfa değişmez, pencere açılır, içinde doğru sayfa/dil,
#    uygulamanın teması (koyu/aydınlık), üst bilgi gizli, "Uygulamaya dön" gizli; Kapat ve arka plana dokunma kapatır
# 2) Sayfa doğrudan ana ekran uygulamasında açılırsa (navigator.standalone) "Uygulamaya dön" görünür ve uygulamaya döner;
#    normal tarayıcıda görünmez
# 3) Sayfalardaki dış bağlantılar target="_blank" (pencerede değil Safari'de açılsın); sw.js iki sayfayı önbelleğe alır
import os, sys, subprocess, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(REPO, "tests", "shots"); os.makedirs(SHOTS, exist_ok=True)
PORT = 8849
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
BASE = f"http://localhost:{PORT}/"
URL = BASE + "index.html"
FAKE_NATIVE = """window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} } } };"""
STANDALONE = "Object.defineProperty(navigator, 'standalone', { get: () => true });"

def doc_frame(pg):
    pg.wait_for_function("(() => { const f = document.getElementById('docFrame'); return f && f.contentDocument && f.contentDocument.readyState === 'complete' && /\\.html/.test(f.contentWindow.location.href); })()")
    return next(f for f in pg.frames if f != pg.main_frame and re.search(r"(privacy|support).html", f.url))

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1) Uygulama penceresi =====
    for native in (False, True):
      for loc, scheme in (("tr-TR", "dark"), ("en-US", "light")):
        kind = ("uygulama" if native else "web") + " " + loc
        ctx = b.new_context(locale=loc, color_scheme=scheme, viewport={"width": 390, "height": 844})
        if native: ctx.add_init_script(FAKE_NATIVE)
        ctx.add_init_script(TEST_INIT)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(150)
        en = loc == "en-US"
        if en: pg.evaluate("setLang('en')"); pg.wait_for_timeout(100)
        pg.evaluate("openProfile('about')"); pg.wait_for_timeout(150)
        check(pg.get_attribute("#pfPrivacyLink", "href") == ("privacy.html#en" if en else "privacy.html"), f"{kind}: bağlantı uygulamadaki sayfaya (web adresi değil)")
        pg.click("#pfPrivacyLink"); pg.wait_for_timeout(200)
        check(pg.url == URL, f"{kind}: uygulama yerinde kaldı (sayfa değişmedi)")
        check(pg.is_visible("#docModal") and pg.evaluate("getComputedStyle(document.getElementById('docModal')).zIndex") == "50", f"{kind}: pencere Profil'in üstünde açıldı")
        check(pg.inner_text("#docTitle") == ("Privacy policy" if en else "Gizlilik politikası"), f"{kind}: pencere başlığı doğru dilde")
        fr = doc_frame(pg)
        check(re.search(r"/privacy\.html\?tema=(dark|light)" + ("#en" if en else "") + "$", fr.url), f"{kind}: pencerede gizlilik sayfası ({fr.url.split('/')[-1]})")
        cls = fr.evaluate("document.documentElement.className")
        light = scheme == "light"
        check("in-app" in cls and ("t-light" if light else "t-dark") in cls, f"{kind}: sayfa uygulamanın temasında ({cls})")
        check(fr.evaluate("getComputedStyle(document.querySelector('header')).display") == "none", f"{kind}: sayfadaki üst bilgi gizli")
        check(fr.evaluate("document.getElementById('backApp').hidden") is True, f"{kind}: pencerede 'Uygulamaya dön' yok")
        bh = pg.evaluate("document.getElementById('docFrame').getBoundingClientRect().height")
        check(bh > 600, f"{kind}: sayfa pencereyi dolduruyor ({bh:.0f} px)")
        cbox = pg.evaluate("(() => { const r = document.getElementById('docClose').getBoundingClientRect(); return [r.width, r.height]; })()")
        check(cbox[0] >= 44 and cbox[1] >= 44, f"{kind}: Kapat düğmesi en az 44 px")
        pg.screenshot(path=os.path.join(SHOTS, f"v93_belge_{'app' if native else 'web'}_{loc}.png"))
        pg.click("#docClose"); pg.wait_for_timeout(150)
        check(not pg.is_visible("#docModal") and pg.is_visible("#profilePage"), f"{kind}: Kapat → Profil'e dönüldü")
        check(pg.get_attribute("#docFrame", "src") == "about:blank", f"{kind}: kapanınca pencere boşaltıldı")
        # destek + arka plana dokunarak kapatma
        pg.click("#pfSupportLink"); fr = doc_frame(pg)
        check(re.search(r"/support\.html\?tema=(dark|light)" + ("#en" if en else "") + "$", fr.url) and pg.inner_text("#docTitle") == ("Support and contact" if en else "Destek ve iletişim"), f"{kind}: destek sayfası pencerede")
        pg.mouse.click(195, 20); pg.wait_for_timeout(150)
        check(not pg.is_visible("#docModal") and pg.url == URL, f"{kind}: arka plana dokununca kapandı")
        ctx.close()

    # ===== 2) Sayfa doğrudan açılırsa =====
    for standalone in (True, False):
      for f_ in ("privacy.html", "support.html"):
        ctx = b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width": 390, "height": 844})
        if standalone: ctx.add_init_script(STANDALONE)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + f_); pg.wait_for_timeout(150)
        vis = pg.is_visible("#backApp")
        if standalone:
            check(vis, f"ana ekran uygulaması {f_}: 'Uygulamaya dön' görünür")
            h = pg.evaluate("document.getElementById('backApp').getBoundingClientRect().height")
            check(h >= 44, f"{f_}: 'Uygulamaya dön' en az 44 px")
            if f_ == "privacy.html": pg.screenshot(path=os.path.join(SHOTS, "v93_uygulamaya_don.png"))
            pg.click("#backApp"); pg.wait_for_url(BASE)
            check(pg.url == BASE, f"{f_}: 'Uygulamaya dön' uygulamayı açar")
        else:
            check(not vis, f"tarayıcı {f_}: 'Uygulamaya dön' gizli")
            check(pg.evaluate("getComputedStyle(document.querySelector('header')).display") != "none", f"tarayıcı {f_}: üst bilgi görünür")
        ctx.close()
    b.close()

    # ===== 3) Dosyalar =====
    for f_ in ("privacy.html", "support.html"):
        s = open(os.path.join(REPO, f_), encoding="utf8").read()
        ext = re.findall(r"<a [^>]*href=\"https?://[^>]*>", s)
        check(ext and all('target="_blank"' in a for a in ext), f"{f_}: dış bağlantılar ({len(ext)}) Safari'de açılır")
    sw = open(os.path.join(REPO, "sw.js"), encoding="utf8").read()
    check("'./privacy.html'" in sw and "'./support.html'" in sw, "sw.js: iki sayfa önbellekte (internetsiz açılır)")
    srcs = " ".join(open(os.path.join(REPO, "src", "app", f_), encoding="utf8").read() for f_ in os.listdir(os.path.join(REPO, "src", "app")))
    check("github.io" not in srcs, "uygulama kodunda web adresine giden sayfa bağlantısı kalmadı")
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok" + (": " + "; ".join(errs[:3]) if errs else ""))
print("\nSONUÇ:", "HEPSİ GEÇTİ" if not fails else f"{len(fails)} HATA")
sys.exit(1 if fails else 0)
