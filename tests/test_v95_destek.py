# v95: destek sayfası App Store uygulamasına göre
# 1) TR ve EN: yanlış eski cevaplar yok; App Store'dan güncelleme, bildirim ayarları ve iCloud yedeği anlatılıyor
# 2) Sayfada adı geçen ayarlar uygulamada gerçekten o adla var (iki dilde)
# 1b) Destek e-postası iki dilde: düğme (mailto, target=_blank → uygulamada posta uygulaması açılır) + kopyalanabilir adres
# 3) Uygulama penceresinde (Capacitor taklidi) yeni metin açılıyor, yatay taşma yok
import os, sys, subprocess, time, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(REPO, "tests", "shots"); os.makedirs(SHOTS, exist_ok=True)
PORT = 8851
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
FAKE_NATIVE = """window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} } } };"""
sayfa = open(os.path.join(REPO, "support.html"), encoding="utf8").read()
bolum = {l: html.unescape(re.sub(r"<[^>]+>", "", re.search(rf'<section id="{l}".*?</section>', sayfa, re.S).group(0))) for l in ("tr", "en")}

# ===== 1) Metin =====
for l, yanlis, dogru in (
    ("tr", ["iOS buna izin vermiyor", "ana ekrandan kaldır", "yalnızca cihazında durur"], ["App Store'u aç", "Ayarlar → Bildirimler → AYK+", "iCloud'dan geri yükle"]),
    ("en", ["iOS doesn't allow this", "from your Home Screen", "stays only on your device"], ["Open the App Store", "Settings → Notifications → AYK+", "Restore from iCloud"])):
    for x in yanlis: check(x not in bolum[l], f"{l}: eski cevap yok ({x})")
    for x in dogru: check(x in bolum[l], f"{l}: yeni cevap var ({x})")
check(all(re.search(rf'<section id="{l}".*?</section>', sayfa, re.S).group(0).count("<details") == 15 for l in ("tr", "en")), "iki dilde 15'er soru")   # v98: kilit ekranı, widget/Siri, Sağlık; hatırlatma, program gönderme
MAIL = "aykplusapp@gmail.com"
for l in ("tr", "en"):
    h = re.search(rf'<section id="{l}".*?</section>', sayfa, re.S).group(0)
    check(re.search(rf'<a class="cta" target="_blank" href="mailto:{re.escape(MAIL)}\?subject=[^"]+"', h) and MAIL in bolum[l], f"{l}: e-posta düğmesi ve adres")
gizlilik = open(os.path.join(REPO, "privacy.html"), encoding="utf8").read()
check("Destek e-postası:" in gizlilik and "Support email:" in gizlilik, "gizlilik sayfası destek e-postasını anlatıyor (TR + EN)")

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    for l, loc in (("tr", "tr-TR"), ("en", "en-US")):
        ctx = b.new_context(locale=loc, color_scheme="dark", viewport={"width": 390, "height": 844})
        ctx.add_init_script(FAKE_NATIVE); ctx.add_init_script(TEST_INIT)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://localhost:{PORT}/index.html"); pg.wait_for_function("window.aykBooted === true")
        if l == "en": pg.evaluate("setLang('en')")
        # ===== 2) Adı geçen ayarlar =====
        adlar = pg.evaluate("""['Saatten gelenler', 'Veri ve yedekleme', 'Antrenman ve mobilite', 'Dinlenme bildirimi ve kilit ekranı kartı', "iCloud'dan geri yükle", 'Yedek dosyası kaydet', 'Dosyadan geri yükle', 'Fabrika ayarlarına sıfırla', 'Aktif enerjiyi göster', 'Genel', 'İlerleme'].map(x => t(x))""")
        for a in adlar: check(a in bolum[l], f"{l}: '{a}' uygulamadaki adıyla geçiyor")
        # ===== 3) Uygulama penceresi =====
        pg.evaluate("openProfile('about')"); pg.click("#pfSupportLink")
        pg.wait_for_function("(() => { const d = document.getElementById('docFrame').contentDocument; return d && d.readyState === 'complete' && d.querySelectorAll('details').length === 30; })()")
        fr = next(f for f in pg.frames if "support.html" in f.url)
        fr.evaluate(f"document.querySelector('#{l}').scrollIntoView()"); pg.screenshot(path=os.path.join(SHOTS, f"v95_eposta_{l}.png"))
        kutu = fr.evaluate(f"(() => {{ const r = document.querySelector('#{l} .cta').getBoundingClientRect(); return [r.height, r.right <= innerWidth]; }})()")
        check(kutu[0] >= 44 and kutu[1], f"{l}: e-posta düğmesi en az 44 px ve ekrana sığıyor")
        fr.evaluate("document.querySelectorAll('details').forEach(d => { d.open = true; })")
        check(fr.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"), f"{l}: pencerede yatay taşma yok")
        fr.evaluate(f"document.querySelector('#{l} details').scrollIntoView()"); pg.screenshot(path=os.path.join(SHOTS, f"v95_destek_{l}.png"))
        # v98: Hakkında → "Widget, Siri ve Denetim Merkezi" o soruyu açık ve en üstte getirir; Profil aramasında da bulunur
        pg.evaluate("closeDocPage()"); pg.click("#pfWidgetHelp")
        pg.wait_for_function("l => { const d = $('docFrame').contentDocument, e = d && d.getElementById('widget-' + l); return e && e.open && Math.abs(e.getBoundingClientRect().top - 8) < 3; }", arg=l, timeout=6000)
        check(pg.inner_text("#docTitle") == pg.evaluate("t('Widget, Siri ve Denetim Merkezi')"), f"{l}: widget yardımı doğru yerde açıldı"); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(SHOTS, f"v98_yardim_{l}.png"))
        pg.evaluate("() => { closeDocPage(); pfOpen(''); }")
        for q in ("widget", "siri"):
            pg.evaluate("q => { const i = $('pfSearch'); i.value = q; i.dispatchEvent(new Event('input', { bubbles: true })); }", q); pg.wait_for_timeout(80)
            check("Widget, Siri" in pg.inner_text("#pfSearchRes"), f"{l}: Profil aramasında '{q}' bulunur")
        ctx.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok" + (": " + "; ".join(errs[:3]) if errs else ""))
print("\nSONUÇ:", "HEPSİ GEÇTİ" if not fails else f"{len(fails)} HATA")
sys.exit(1 if fails else 0)
