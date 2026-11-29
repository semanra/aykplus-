# v87 (Aşama B2): iCloud yedeği — sahte window.Capacitor.Plugins.AykICloud ile.
# Kurallar: kurulum bitmemişse yazmaz; başka kurulumun yedeğinin üzerine kullanıcı karar vermeden yazmaz;
# geri yükleme onaylı ve iç yedekli; hata açıkça görünür; web uygulamasında hiçbir şey değişmez.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8843
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)
# Sahte iCloud: window.__ic = { text, mod (dosya zamanı), available, unknown (liste gelmedi), uploaded, uploadError, fail (yazma hata kodu), writes }
FAKE_IC = """(() => {
  const saved = sessionStorage.getItem('__ic');
  window.__ic = saved ? JSON.parse(saved) : { text: null, mod: 0, available: true, unknown: false, uploaded: true, uploadError: '', fail: '', writes: 0 };
  const keep = () => sessionStorage.setItem('__ic', JSON.stringify(window.__ic));
  const err = c => { const e = new Error(c); e.code = c; return e; };
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: {
      status: async () => ({ available: window.__ic.available, exists: window.__ic.unknown ? 'unknown' : window.__ic.text != null,
        modified: window.__ic.mod || 0, uploaded: window.__ic.uploaded, uploadError: window.__ic.uploadError }),
      write: async o => { if (!window.__ic.available) throw err('unavailable'); if (window.__ic.fail) throw err(window.__ic.fail);
        window.__ic.text = o.text; window.__ic.mod = Date.now(); window.__ic.writes++; keep();
        return { ok: true, modified: window.__ic.mod, uploaded: window.__ic.uploaded }; },
      read: async () => { if (!window.__ic.available) throw err('unavailable'); if (window.__ic.text == null) throw err('notfound'); return { text: window.__ic.text }; }
    } } };
})();"""
def ic(pg): return pg.evaluate("window.__ic")
def wrap(pg): t = ic(pg)["text"]; return json.loads(t) if t else None
def ok_dialog(pg): pg.wait_for_selector("#uiDlgOk", state="visible"); pg.click("#uiDlgOk"); pg.wait_for_timeout(250)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()

    # ===== 1) Web uygulaması: iCloud yok, hiçbir şey değişmez =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    check(pg.evaluate("icloudPlugin()") is None, "web: iCloud eklentisi yok")
    check(pg.evaluate("icloudSync(true)") == "skip", "web: yedekleme yapılmaz")
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(100)
    check(pg.evaluate("$('pfICloud').classList.contains('hidden') && $('pfICloud').innerHTML === ''"), "web: iCloud satırı görünmez")
    check(pg.evaluate("localStorage.getItem('ayk_icloud')") is None, "web: iCloud durum kaydı yok")
    c.close()

    # ===== 2) Uygulama, iCloud boş: açılıştan sonra kendiliğinden yazar =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.wait_for_function("window.__ic.writes >= 1", timeout=8000)
    w = wrap(pg)
    check(w["app"] == "AYK+" and w["v"] == 1 and w["device"] == pg.evaluate("icloudDeviceId()") and w["at"] > 0, "dosya başlığı: uygulama, sürüm, cihaz, zaman")
    check(json.dumps(w["state"], sort_keys=True) == json.dumps(pg.evaluate("JSON.parse(JSON.stringify(state))"), sort_keys=True), "dosyadaki veri = uygulamadaki veri")
    check(list(json.loads(ic(pg)["text"]).keys())[:4] == ["app", "v", "device", "at"], "başlık alanları dosyanın başında")
    check("ayk_icloud" not in json.dumps(pg.evaluate("aykStoredState()")) and "icloud" not in json.dumps(w["state"]).lower(), "iCloud durumu kullanıcı kaydına girmiyor")
    check(pg.evaluate("icloudSync()") == "wait", "10 dakika dolmadan tekrar yazmaz")
    pg.evaluate("icloudSetMeta({ at: Date.now() - 11 * 60000 })")
    check(pg.evaluate("icloudSync()") == "same", "veri değişmediyse yazmaz")
    n0 = ic(pg)["writes"]
    pg.evaluate("state.water = (state.water || 0) + 0.25; saveState(); icloudSetMeta({ at: Date.now() - 11 * 60000 })")
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")   # görünür: tetiklemez
    pg.evaluate("Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' }); document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_function(f"window.__ic.writes > {n0}", timeout=4000)
    pg.evaluate("delete document.visibilityState")
    check(wrap(pg)["state"]["water"] == pg.evaluate("state.water"), "arka plana geçince değişen veri yazılır")
    # Profil satırı
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    check(pg.is_visible("#pfICloud") and "iCloud yedeği" in pg.inner_text("#pfICloud") and "Az önce" in pg.inner_text("#pfBkICloud"), "Profil: iCloud yedeği · Az önce")
    check(pg.evaluate("backupLevel()") == "ok", "iCloud son 2 günde → yedek durumu iyi")
    # Afiş: dosya yedeği çok eski ama iCloud yeni → uyarı yok
    pg.evaluate("if (!hasMeaningfulData()) state.weightLogs.push({ ts: Date.now() - 2 * DAY_MS, w: 80 }, { ts: Date.now() - DAY_MS, w: 79.5 }); state.lastBackupAt = Date.now() - 40 * DAY_MS; state.backupSnoozeUntil = 0; renderBanner()")
    check(pg.evaluate("hasMeaningfulData()") and pg.evaluate("$('backupBanner').classList.contains('hidden')"), "iCloud yeniyken 'yedek al' afişi çıkmaz")
    pg.evaluate("icloudSetMeta({ at: Date.now() - 10 * DAY_MS, up: Date.now() - 10 * DAY_MS }); renderBanner()")
    check(not pg.evaluate("$('backupBanner').classList.contains('hidden')"), "iCloud 10 gün eskiyse afiş yine çıkar")
    # Şimdi yedekle
    n0 = ic(pg)["writes"]
    pg.click("[data-icloud-now]"); pg.wait_for_function(f"window.__ic.writes > {n0}", timeout=3000); pg.wait_for_timeout(100)
    check("iCloud'a yedeklendi" in pg.inner_text("body"), "Şimdi yedekle → bildirim")
    # Hata: dolu
    pg.evaluate("window.__ic.fail = 'full'; icloudSetMeta({ warnAt: 0 })")
    check(pg.evaluate("icloudSync(true)") == "full", "iCloud dolu → hata kodu")
    pg.wait_for_timeout(100)
    check("iCloud dolu" in pg.inner_text("#pfICloud") and "iCloud dolu" in pg.inner_text(".toast-wrap"), "iCloud dolu: Profil'de ve bildirimde görünür")
    check(pg.evaluate("backupLevel()") != "ok" or pg.evaluate("icloudRecent()"), "başarısız deneme 'iyi' saymaz (son başarılı zamana göre)")
    pg.evaluate("window.__ic.fail = ''")
    check(pg.evaluate("icloudSync(true)") == "written" and pg.evaluate("icloudMeta().err") == "", "hata düzelince yazar, uyarı kalkar")
    # Bozuk iCloud dosyasından geri yükleme: veri değişmez
    before = pg.evaluate("JSON.stringify(state)")
    pg.evaluate("window.__ic.text = '{bozuk'")
    pg.evaluate("void icloudRestore()"); pg.wait_for_selector("#uiDlgOk", state="visible")
    check("Geçersiz" in pg.inner_text("#uiDlgTitle") or "Geçersiz" in pg.inner_text("#uiDlgMsg"), "bozuk iCloud dosyası → uyarı")
    pg.click("#uiDlgOk"); pg.wait_for_timeout(100)
    check(pg.evaluate("JSON.stringify(state)") == before, "bozuk dosyada mevcut veri değişmedi")
    c.close()

    # ===== 2b) İnceleme bulguları: liste gelmedi (F1), başka cihaz sonradan yazdı (F2), küçülme (F3), yükleme (F4), sıfırlama =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("localStorage.removeItem('ayk_icloud'); window.__ic.unknown = true; window.__ic.writes = 0; window.__ic.text = null")
    pg.wait_for_timeout(3300)
    check(pg.evaluate("icloudSync(true)") == "skip" and ic(pg)["writes"] == 0 and not pg.evaluate("icloudMeta().adopted"), "F1: iCloud listesi gelmediyse yazmaz, sahiplenmez")
    pg.evaluate("window.__ic.unknown = false")
    check(pg.evaluate("icloudSync(true)") == "written", "liste gelince yazar")
    # F2: başka cihaz sonradan yazdı
    other2 = pg.evaluate("(() => { const s = JSON.parse(JSON.stringify(state)); s.water = 7; return JSON.stringify({ app: 'AYK+', v: 1, device: 'ikinci-cihaz', at: Date.now(), state: s }); })()")
    pg.evaluate("t => { window.__ic.text = t; window.__ic.mod = Date.now() + 60000; window.__ic.writes = 0; }", other2)
    pg.evaluate("state.water = 1.5; saveState()")
    check(pg.evaluate("icloudSync(true)") == "conflict" and ic(pg)["text"] == other2, "F2: başka cihaz sonradan yazdıysa üzerine yazmaz, sorar")
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    check("başka bir cihazda güncellenmiş" in pg.inner_text("#pfICloud"), "F2: açıklama")
    pg.click("[data-icloud-keep]"); ok_dialog(pg); pg.wait_for_timeout(200)
    check(wrap(pg)["device"] == pg.evaluate("icloudDeviceId()") and wrap(pg)["state"]["water"] == 1.5, "Bu telefondakini kullan → yazıldı")
    # kendi yazdığımızın zamanı ileri gitse bile (aynı cihaz) sorun yok
    pg.evaluate("window.__ic.mod += 30000; state.water = 1.75; saveState()")
    check(pg.evaluate("icloudSync(true)") == "written", "kendi dosyamız: sormadan yazar")
    # F3: büyük kayıt yarıdan fazla küçülürse sor
    pg.evaluate("icloudSetMeta({ len: 400000 })")
    check(pg.evaluate("icloudSync(true)") == "conflict" and pg.evaluate("icloudMeta().conflict.kind") == "shrink", "F3: veri yarıdan fazla küçüldüyse sorar")
    pg.evaluate("icloudRender()")
    check("yarısından az" in pg.inner_text("#pfICloud"), "F3: açıklama")
    pg.evaluate("icloudSetMeta({ conflict: null })")
    n0 = ic(pg)["writes"]
    pg.evaluate("void icloudNow({ override: true })"); pg.wait_for_function(f"window.__ic.writes > {n0}", timeout=3000)
    check(pg.evaluate("icloudMeta().len") < 400000 and not pg.evaluate("icloudMeta().conflict"), "onaydan sonra küçük veri yazıldı, ölçü güncellendi")
    # F4: yüklenmediyse başarılı sayılmaz
    pg.evaluate("window.__ic.uploaded = false; icloudSetMeta({ up: 0 }); state.water = 2; saveState()")
    check(pg.evaluate("icloudSync(true)") == "written" and pg.evaluate("icloudRecent()") is False, "F4: iCloud'a yüklenmeden 'yedek var' sayılmaz")
    pg.evaluate("icloudRender()")
    check("Yükleniyor" in pg.inner_text("#pfBkICloud"), "F4: 'Yükleniyor' görünür")
    pg.evaluate("window.__ic.uploaded = true; icloudSetMeta({ at: Date.now() - 11 * 60000 })")
    check(pg.evaluate("icloudSync()") == "same" and pg.evaluate("icloudRecent()") is True, "F4: yüklenince doğrulanır")
    pg.evaluate("window.__ic.uploaded = false; window.__ic.uploadError = 'full'; state.water = 2.5; saveState()")
    pg.evaluate("icloudSync(true)"); pg.evaluate("icloudSetMeta({ at: Date.now() - 11 * 60000, up: 0 })")
    pg.evaluate("icloudSync()"); pg.wait_for_timeout(50)
    check(pg.evaluate("icloudMeta().err") == "full", "F4: yükleme hatası (iCloud dolu) görünür")
    pg.evaluate("window.__ic.uploaded = true; window.__ic.uploadError = ''")
    # Fabrika ayarları: yeni kurulum sayılır → iCloud'daki eski yedeğin üzerine sormadan yazmaz
    pg.evaluate("icloudSync(true)")
    good = ic(pg)["text"]
    pg.evaluate("void resetToDefaults()"); ok_dialog(pg); ok_dialog(pg); pg.wait_for_timeout(300)
    pg.evaluate("state.settings.onboarded = true; saveState()")
    check(pg.evaluate("icloudSync(true)") == "conflict" and ic(pg)["text"] == good, "fabrika ayarından sonra eski iCloud yedeği korunur, sorulur")
    c.close()

    # ===== 3) Başka kurulumun yedeği var (yeniden yükleme / yeni telefon): üzerine yazmaz, sorar =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); boot(pg)
    pg.evaluate("localStorage.removeItem('ayk_icloud')")
    other = pg.evaluate("(() => { const s = JSON.parse(JSON.stringify(state)); s.weight = 88.8; s.water = 9; return JSON.stringify({ app: 'AYK+', v: 1, device: 'eski-telefon', at: 1700000000000, state: s }); })()")
    pg.evaluate("t => { window.__ic.text = t; window.__ic.mod = 1700000000000; window.__ic.writes = 0; sessionStorage.setItem('__ic', JSON.stringify(window.__ic)); }", other)
    check(pg.evaluate("icloudSync(true)") == "conflict" and ic(pg)["text"] == other and ic(pg)["writes"] == 0, "başka kurulumun yedeği: üzerine yazılmadı")
    check(pg.evaluate("icloudSync()") == "conflict", "karar verilene dek otomatik yedek durur")
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    txt = pg.inner_text("#pfICloud")
    check("Karar bekliyor" in txt and "başka bir kurulumdan" in txt and pg.is_visible("[data-icloud-restore]") and pg.is_visible("[data-icloud-keep]"), "Profil: karar düğmeleri")
    # Geri yükle → onay → eski telefonun verisi
    pg.click("[data-icloud-restore]"); ok_dialog(pg)
    check(pg.evaluate("state.weight") == 88.8 and pg.evaluate("state.water") == 9, "iCloud'daki yedek geri yüklendi")
    check(pg.evaluate("!icloudMeta().conflict && icloudMeta().adopted === true"), "geri yüklemeden sonra çakışma kalktı")
    check(pg.evaluate("icloudSync()") == "written" and wrap(pg)["device"] == pg.evaluate("icloudDeviceId()") and wrap(pg)["state"]["weight"] == 88.8, "sonraki yedek bu cihaz adına yazılır")
    snaps = pg.evaluate("aykSnapList().then(l => l.map(x => x.kind))")
    check("safe" in snaps, "geri yüklemeden önceki hâl iç yedekte")
    c.close()

    # ===== 4) Başka kurulumun yedeği: "Bu telefondakini kullan" =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); boot(pg)
    pg.evaluate("localStorage.removeItem('ayk_icloud')")
    pg.evaluate("t => { window.__ic.text = t; window.__ic.writes = 0; }", other)
    check(pg.evaluate("icloudSync(true)") == "conflict", "çakışma")
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    pg.click("[data-icloud-keep]"); pg.wait_for_selector("#uiDlgOk", state="visible")
    check("üzerine" in pg.inner_text("#uiDlgMsg"), "üzerine yazmadan önce onay")
    pg.click("#uiDlgOk"); pg.wait_for_function("window.__ic.writes >= 1", timeout=3000)
    check(wrap(pg)["device"] == pg.evaluate("icloudDeviceId()") and wrap(pg)["state"]["weight"] != 88.8, "onaydan sonra bu telefondaki veri yazıldı")
    # Okunamayan (AYK+ olmayan) dosya da başka kurulum sayılır
    pg.evaluate("localStorage.removeItem('ayk_icloud'); window.__ic.text = 'merhaba'; window.__ic.writes = 0")
    check(pg.evaluate("icloudSync(true)") == "conflict" and ic(pg)["text"] == "merhaba", "tanınmayan dosyanın üzerine de sormadan yazmaz")
    c.close()

    # ===== 5) Yeni kurulum (boş kayıt): kurulum bitene dek ASLA yazmaz =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC)
    c.add_init_script("window.AYK_NO_ANIM = true;")
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true")
    check(pg.evaluate("state.settings.onboarded") is False, "yeni kurulum açıldı")
    pg.evaluate("t => { window.__ic.text = t; window.__ic.writes = 0; }", other)
    pg.wait_for_timeout(3500)
    check(pg.evaluate("icloudSync(true)") == "skip" and ic(pg)["writes"] == 0 and ic(pg)["text"] == other, "kurulum bitmeden iCloud'a yazılmaz")
    c.close()

    # ===== 6) iCloud kapalı =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); boot(pg)
    pg.evaluate("localStorage.removeItem('ayk_icloud'); window.__ic.available = false; window.__ic.text = null")
    check(pg.evaluate("icloudSync(true)") == "unavailable", "iCloud kapalı → hata kodu")
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    check("Kapalı" in pg.inner_text("#pfBkICloud") and "iCloud Drive açık olmalı" in pg.inner_text("#pfICloud"), "iCloud kapalı: ne yapılacağı yazıyor")
    pg.evaluate("void icloudRestore()"); pg.wait_for_selector("#uiDlgOk", state="visible")
    check("kapalı" in pg.inner_text("#uiDlgMsg"), "kapalıyken geri yükleme: açık uyarı")
    pg.click("#uiDlgOk")
    c.close()

    # ===== 7) İngilizce =====
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="en-US")
    c.add_init_script(FAKE_IC); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); boot(pg)
    pg.evaluate("setLang('en')"); pg.wait_for_timeout(100)
    pg.wait_for_function("window.__ic.writes >= 1", timeout=8000)
    pg.evaluate("openProfile('data')"); pg.wait_for_timeout(150)
    t = pg.inner_text("#pfICloud")
    check("iCloud backup" in t and "Just now" in t and "Back up now" in t and "Restore from iCloud" in t, "İngilizce iCloud satırı")
    c.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok " + (" | ".join(errs[:3]) if errs else ""))
print("\n" + ("BAŞARILI" if not fails else f"{len(fails)} HATA"))
sys.exit(1 if fails else 0)
