# v97: simge kısayolları (Antrenmanı başlat / Besin ekle / Su ekle) — sahte AykEntry eklentisiyle.
# Kapalıyken açılış, arka plandan dönüş, bir kez işleme, gece yarısı, açık pencereler, kurulum, dil; web'de hiçbir şey olmaz.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8870
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)
def fake(pending=""):
    return """(() => {
  window.__e = { items: [], pending: '%s', cb: null, takes: 0 };
  const E = window.__e;
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykEntry: {
      setItems: async o => { E.items.push(o.items); },
      take: async () => { E.takes++; const v = E.pending; E.pending = ''; return { type: v }; },
      addListener: (n, cb) => { if (n === 'entry') E.cb = cb; return Promise.resolve({ remove() {} }); }
    } } };
  window.__press = v => { E.pending = v; E.cb({}); };
})();""" % pending
def ctx(b, pending="", init=TEST_INIT, locale="tr-TR", native=True):
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale=locale)
    if native: c.add_init_script(fake(pending))
    if init: c.add_init_script(init)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL)
    return c, pg
def press(pg, v):
    pg.evaluate("v => window.__press(v)", v); pg.wait_for_function("window.__e.pending === ''"); pg.wait_for_timeout(80)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    # 1) Web: eklenti yok, hata yok
    c, pg = ctx(b, native=False); boot(pg)
    check(pg.evaluate("quickPlugin()") is None and pg.evaluate("quickSig") == "", "web: kısayol kodu hiçbir şey yapmaz")
    c.close()

    # 2) Açıkken
    c, pg = ctx(b); boot(pg)
    it = pg.evaluate("window.__e.items")
    check(len(it) == 1 and [x["type"] for x in it[0]] == ["workout", "food", "water"], "açılışta üç kısayol bir kez gönderildi")
    check([x["title"] for x in it[0]] == ["Antrenmanı başlat", "Besin ekle", "Su ekle"], "adlar Türkçe")
    pg.evaluate("switchTab('gym')"); pg.evaluate("renderAll()")
    check(len(pg.evaluate("window.__e.items")) == 1, "çizim tekrarında yeniden gönderilmez")
    w0 = pg.evaluate("state.waterLiters || 0")
    press(pg, "water")
    check(abs(pg.evaluate("state.waterLiters") - w0 - 0.25) < 1e-9, "su: 250 ml eklendi")
    check(pg.evaluate("state.activeTab") == "gym", "su: bulunulan ekran değişmez")
    check("250 ml su eklendi" in pg.inner_text("#toastWrap"), "su: bildirim çıkar")
    pg.evaluate("window.__e.cb({})"); pg.wait_for_timeout(80)
    check(abs(pg.evaluate("state.waterLiters") - w0 - 0.25) < 1e-9, "aynı istek ikinci kez işlenmez")
    pg.click("#toastWrap [data-undo] button"); pg.wait_for_timeout(80)
    check(abs(pg.evaluate("state.waterLiters") - w0) < 1e-9, "su: Geri al çalışır")

    # Besin: açık pencere ve Profil kapanır, Besinler açılır
    pg.evaluate("switchTab('gym'); openProfile('train')"); pg.wait_for_timeout(80)
    press(pg, "food")
    check(not pg.evaluate("profileIsOpen()") and pg.is_visible("#foodSearch"), "besin: Profil kapandı, arama kutusu görünür")
    check(pg.evaluate("foodUI.dest") == "day", "besin: bugüne eklenir")
    pg.evaluate("switchTab('gym'); openModal('calModal')"); press(pg, "food")
    check(not pg.is_visible("#calModal") and pg.is_visible("#foodSearch"), "besin: açık pencere kapandı")

    # Antrenman
    pg.evaluate("() => { uiAsk({title:'x', message:'y'}).then(v => { window.__ask = v; }); }")   # söz beklenmez: pencereyi kısayol kapatacak
    press(pg, "workout")
    check(pg.evaluate("window.__ask") is None and not pg.is_visible("#uiDialog"), "antrenman: soru penceresi vazgeçilerek kapandı")
    check(pg.evaluate("state.activeTab === 'gym' && state.gymActive === true && state.workoutStartedAt > 0"), "antrenman: başladı")
    st = pg.evaluate("state.workoutStartedAt")
    pg.evaluate("activeDay().exercises[0].sets[0].done = true; switchTab('nutrition')")
    press(pg, "workout")
    check(pg.evaluate("state.workoutStartedAt") == st and pg.evaluate("activeDay().exercises[0].sets[0].done") is True, "süren antrenman: aynı antrenmana döner, sıfırlanmaz")
    pg.evaluate("activeDay().exercises[0].sets[0].done = false; state.gymActive = false; activeDay().exercises = []; switchTab('nutrition')")
    press(pg, "workout")
    check(pg.evaluate("state.activeTab === 'gym' && !state.gymActive"), "boş gün: Antrenman sekmesi açılır, antrenman başlamaz")
    press(pg, "bilinmeyen")
    check(errs == [], "bilinmeyen istek: hata yok " + str(errs[:1]))

    # Gece yarısı: dünden kalan gün önce kapanır
    pg.evaluate("state.today = '2020-01-01'; state.waterLiters = 2")
    press(pg, "water")
    check(abs(pg.evaluate("state.waterLiters") - 0.25) < 1e-9 and pg.evaluate("state.today === logicalToday()"), "yeni gün: su yeni güne yazıldı")

    # Dil değişince adlar yenilenir
    pg.evaluate("setLang('en')"); pg.wait_for_timeout(80)
    last = pg.evaluate("window.__e.items[window.__e.items.length - 1]")
    check([x["title"] for x in last] == ["Start workout", "Add food", "Add water"], "dil değişince adlar İngilizce")
    c.close()

    # 3) Kapalıyken açılış
    c, pg = ctx(b, "food"); boot(pg); pg.wait_for_function("window.__e.takes > 0"); pg.wait_for_timeout(80)
    check(pg.is_visible("#foodSearch") and pg.evaluate("state.activeTab") == "nutrition", "kapalıyken 'Besin ekle' ile açılış")
    c.close()
    c, pg = ctx(b, "workout"); boot(pg); pg.wait_for_function("window.__e.takes > 0"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.activeTab === 'gym' && state.gymActive === true"), "kapalıyken 'Antrenmanı başlat' ile açılış")
    c.close()

    # 4) Yeni kullanıcı: kurulum bitmeden kısayol yok ve istek kurulumu bozmaz
    c, pg = ctx(b, "water", init=None); boot(pg); pg.wait_for_function("window.__e.takes > 0"); pg.wait_for_timeout(80)
    check(pg.is_visible("#onboard") and not pg.evaluate("state.waterLiters") and pg.evaluate("window.__e.items") == [[]], "kurulumda: kısayol listesi boş, istek yok sayılır")
    c.close(); b.close()
finally:
    srv.kill()
check(not errs, "sayfa hatası yok " + str(errs[:2]))
print("SONUÇ:", "BAŞARILI" if not fails else f"{len(fails)} HATA: {fails}")
sys.exit(1 if fails else 0)
