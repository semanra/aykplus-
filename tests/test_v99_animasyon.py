# v99: Sağlık satırında sayı sayarak artar (59-saglik.js → animNum); kilit ekranı kartının yazıları yumuşak değişir (Swift, yalnız kaynak denetlenir)
import os, re, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8901
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
FAKE = """(() => {
  window.__g = { kcal: 1412.4 };
  window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykHealth: { available: async () => ({ available: true }), request: async () => {}, today: async () => __g.kcal == null ? {} : { kcal: __g.kcal } } } };
})();"""
# Satırda görünen her sayıyı sırayla toplar
WATCH = """() => { window.__v = []; const f = () => { const e = document.querySelector('#pHealth .t-display'); const x = e ? e.textContent : ''; if (x && x !== __v[__v.length - 1]) __v.push(x); window.__w = requestAnimationFrame(f); }; f(); }"""
NUM = "__v.filter(x => x !== '—').map(x => +x.replace(/\\D/g, ''))"
eng = "webkit" if "--webkit" in sys.argv else "chromium"
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch(); c = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(f"http://localhost:{PORT}/index.html"); pg.wait_for_function("window.aykBooted === true")
    done = lambda v: pg.wait_for_function("v => { const e = document.querySelector('#pHealth .t-display'); return e && e.textContent === v && !Object.values(animNums).some(x => x.raf); }", arg=v, timeout=5000)
    pg.evaluate("() => new Promise(r => { let n = 0; const f = () => ++n < 5 ? requestAnimationFrame(f) : r(); f(); })")   # Chromium'un ilk karesi 1 sn gecikebilir, animasyon o arada biterdi
    pg.evaluate(WATCH); pg.evaluate("() => { window.AYK_NO_ANIM = false; state.settings.healthEnergy = true; switchTab('progress'); }"); done("1.412"); pg.wait_for_timeout(100)
    v = pg.evaluate(NUM); check(len(v) >= 3 and v == sorted(v) and v[-1] == 1412, "sayı gelince sayarak artar: " + str(v[:4]) + " … " + str(v[-1:]))
    pg.evaluate("() => { __v.length = 0; for (let i = 0; i < 3; i++) renderAll(); }"); pg.wait_for_timeout(300); check(pg.evaluate("__v") in ([], ["1.412"]), "yeniden çizimde oynamaz")
    pg.evaluate("() => { __v.length = 0; __g.kcal = 1500; healthAt = 0; healthLoad(true); }"); done("1.500"); pg.wait_for_timeout(100); v = pg.evaluate(NUM); check(len(v) >= 3 and min(v) >= 1412 and v[-1] == 1500, "yeni sayıya eskisinden sayar: " + str(v[:3]))
    # sayarken ekran yeniden çizilirse son yazı doğru kalır
    pg.evaluate("() => { __g.kcal = 1700; healthLoad(true).then(() => { renderAll(); setTimeout(renderAll, 120); }); }"); done("1.700"); check(True, "sayarken yeniden çizim son sayıyı bozmaz")
    # veri yok → çizgi; yeni gün sıfırdan sayar
    pg.evaluate("() => { __g.kcal = null; healthLoad(true); }"); done("—"); pg.evaluate("() => { __v.length = 0; __g.kcal = 90; healthLoad(true); }"); done("90"); pg.wait_for_timeout(100); v = pg.evaluate(NUM); check(len(v) >= 3 and v == sorted(v) and v[-1] == 90, "boşluktan sonra sıfırdan artar: " + str(v[:3]))
    # gün döndü ve okuma başarısız: çizgi kalır, dünün sayısı görünmez
    pg.evaluate("() => { __v.length = 0; healthDay = '2020-01-01'; window.__ok = Capacitor.Plugins.AykHealth.today; Capacitor.Plugins.AykHealth.today = async () => { throw new Error('x'); }; renderAll(); healthLoad(true); }"); pg.wait_for_timeout(700)
    check(pg.evaluate("__v") == ["—"], "okunamayınca dünün sayısı görünmez: " + str(pg.evaluate("__v"))); pg.evaluate("() => { Capacitor.Plugins.AykHealth.today = __ok; }")
    pg.evaluate("() => { window.AYK_NO_ANIM = true; __v.length = 0; __g.kcal = 640; healthLoad(true); }"); done("640"); check(pg.evaluate(NUM + ".filter(x => x !== 640 && x !== 90)") == [], "Hareketi azalt / Animasyonlar kapalı: hemen son sayı")
    b.close()
finally: srv.terminate()
# Kart: düğmenin kimliği değişmez (basarken kaybolmasın); widget'ta özel animasyon yok (kullanıcı kararı, 24 Aralık 2026)
d = os.path.join(REPO, "ios", "App", "AykSayac"); src = re.sub(r"//[^\n]*", "", open(os.path.join(d, "AykSayacWidget.swift"), encoding="utf-8").read())   # açıklamalar sayılmaz
check(src.count(".contentTransition(.numericText())") >= 4 and ".transition(.push(from:" in src, "kartta set yazıları geçişli")
check(not re.search(r"withAnimation|\.animation\(", src), "kartta sistemin yok saydığı animasyon çağrısı yok")
check(not re.search(r"Button\(intent[\s\S]{0,700}?\.id\(", src), "düğmelere kimlik verilmez")
check("numericText" not in open(os.path.join(d, "AykHomeWidget.swift"), encoding="utf-8").read(), "widget'a animasyon eklenmedi")
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
