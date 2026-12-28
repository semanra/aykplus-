# v100: uygulamada ara. Her özellik gerçekten açılır, kısa kelime doğru süzülür, bulunamayan eklenir, başlık her genişlikte sığar.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8873'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
shots = os.environ.get("AYK_CEKIM")
ADLAR = "(q => { const r = araSearch(q); return { f: r.f.map(x => x.id), set: r.set.map(x => x.ad), ex: r.ex.map(x => x.n), food: r.food.map(id => foodNameL(getFoodDB()[id])) }; })"
KAPAT = "() => { document.querySelectorAll('[id$=\"Modal\"].flex, #exSheet.flex').forEach(m => ({ barcodeModal: closeBarcode, shareModal: closeShare })[m.id] ? ({ barcodeModal: closeBarcode, shareModal: closeShare })[m.id]() : closeModal(m.id)); if (uiDlg) uiDialogDone(false); if (profileIsOpen()) closeProfile(); }"
# özellik → açılınca doğru olması gereken
BEKLE = {
  **{"yz-" + s: "state.activeTab === '%s' && !yzModal.classList.contains('hidden')" % s for s in ("gym", "nutrition", "mobility", "progress")},   # v101
  "foto": "state.progressView === 'kilo' && state.activeTab === 'progress' && !!document.querySelector('#ftCard button')",
  "barcode": "!barcodeModal.classList.contains('hidden')", "food": "state.nutriView === 'foods' && state.activeTab === 'nutrition'", "own": "!customFoodModal.classList.contains('hidden')",
  "out": "!freeMealModal.classList.contains('hidden')", "water": "state.nutriView === 'today' && waterCard.classList.contains('pf-flash')", "supp": "suppCard.classList.contains('pf-flash')",
  "recipe": "!recipeModal.classList.contains('hidden')", "shop": "!shopModal.classList.contains('hidden')", "menus": "state.nutriView === 'menus'", "nhist": "state.nutriView === 'history'",
  "start": "state.activeTab === 'gym' && state.gymActive", "plate": "!chartModal.classList.contains('hidden')", "timer": "!!document.getElementById('quickTimes') && !exSheet.classList.contains('hidden')",
  "prog": "state.gymView === 'program' && !state.gymActive", "psend": "!programModal.classList.contains('hidden')", "padd": "window.__secildi === 1", "lib": "state.gymView === 'library'",
  "cal": "!calModal.classList.contains('hidden')", "share": "!shareModal.classList.contains('hidden') && !!document.querySelector('#shareTrack img[src]')", "mob": "state.activeTab === 'mobility'", "mnew": "state.activeTab === 'mobility' && !!uiDlg",
  "weight": "state.progressView === 'kilo' && state.activeTab === 'progress'", "strength": "state.progressView === 'guc'", "measure": "!chartModal.classList.contains('hidden') && !!document.getElementById('ms_bel')", "recap": "!recapModal.classList.contains('hidden')",
  "say": "state.activeTab === 'nutrition' && !!document.getElementById('nyInp') && !yzModal.classList.contains('hidden')", "short": "!exSheet.classList.contains('hidden') && exSheet.textContent.includes('dk')", "gyms": "profileIsOpen() && pfSec === 'train'", "flex": "state.activeTab === 'mobility' && !flexModal.classList.contains('hidden')",   # v104
  "target": "profileIsOpen() && pfSec === 'body'", "lang": "pfSec === 'app' && pfLang.classList.contains('pf-flash')", "backup": "profileIsOpen() && pfSec === 'data'", "restore": "pfSec === 'data'", "csv": "pfSec === 'data' && pfCsv.classList.contains('pf-flash')", "theme": "pfSec === 'app' && pfTheme.classList.contains('pf-flash')" }
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    def ac(loc="tr-TR", w=390, h=844, scheme="dark", ek=""):
        c = b.new_context(locale=loc, color_scheme=scheme, viewport={"width": w, "height": h}, has_touch=True); c.add_init_script(TEST_INIT + ";window.AYK_PF_FLAT=false;" + ek)
        pg = c.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://localhost:8873/index.html"); pg.wait_for_function("window.aykBooted === true")
        if loc == "en-US": pg.evaluate("() => { state.settings.lang = 'en'; i18nTouched = true; applyStaticI18n(null, true); renderAll(); return loadFoodsEn(); }")
        return pg
    def yaz(pg, q): pg.fill("#araInp", q); pg.evaluate("clearTimeout(araT); araDraw()")

    # 1. Açılış, boş ekran, kapanış
    pg = ac(); pg.click("#araBtn")
    check(pg.evaluate("document.activeElement.id") == "araInp" and pg.locator(".ar-tile").count() == 8, "büyüteç: kutu hazır, 8 kısayol")
    check(pg.evaluate("[...document.querySelectorAll('.ar-tile')].every(x => x.dataset.ara !== 'label' && x.dataset.ara !== 'rwater')"), "webde olmayan özellik (etiket okuma, hatırlatma) gösterilmez")
    if shots: pg.screenshot(path=os.path.join(shots, "bos.png"))
    pg.click(".ar-cancel"); check(pg.is_hidden("#araPage") and not pg.evaluate("document.body.classList.contains('ara-open')"), "Vazgeç kapatır")
    # 2. Arama sonuçları
    r = pg.evaluate(ADLAR + "('su')"); check(r["f"][0] == "water" and "timer" not in r["f"] and "supp" not in r["f"] and "start" not in r["f"], "'su': Su ekle önce; süre ve supplement yok %s" % r["f"])
    check(any(x.startswith("Su hedefi") for x in r["set"]) and r["food"][0].lower().startswith("su"), "'su': Su hedefi ayarı ve su besini %s %s" % (r["set"], r["food"][:3]))
    for q, f in (("yedek", "backup"), ("plaka", "plate"), ("karanlık", "theme"), ("koyu tema", "theme"), ("kronometre", "timer"), ("dark mode", "theme"), ("tartı", "weight"), ("rekor", "strength"), ("restoran", "out"), ("instagram", "share"), ("esneme", "mob"), ("excel", "csv"), ("YEDEK AL", "backup"), ("takvim", "cal")):
        x = pg.evaluate(ADLAR + "(q)".replace("q", "'%s'" % q)); check(f in x["f"][:2], "'%s' → %s %s" % (q, f, x["f"][:3]))
    x = pg.evaluate(ADLAR + "('bench')"); check(len(x["ex"]) > 3 and all("ench" in n for n in x["ex"][:5]), "'bench': hareketler")
    x = pg.evaluate(ADLAR + "('yazı')"); check(any("azı" in s for s in x["set"]), "'yazı': ayar %s" % x["set"])
    x = pg.evaluate("araSettings([]).map(x => x.ad)"); check(len(x) > 20 and all(2 < len(s) < 49 for s in x), "ayar adları düzgün: %s" % x)
    for q in ("karın", "bacak"): x = pg.evaluate(ADLAR + "('%s')" % q); check(len(x["ex"]) > 8, "'%s': kas adıyla hareketler (%d)" % (q, len(x["ex"])))
    for q in ("tavk", "yumrta"): x = pg.evaluate(ADLAR + "('%s')" % q); check(len(x["food"]) > 5, "'%s': yazım hatası Besinler'deki gibi (%d)" % (q, len(x["food"])))
    x = pg.evaluate(ADLAR + "('yumurta')"); check("dondurulmuş" not in x["food"][0], "'yumurta': ilk sonuç sade yumurta: " + x["food"][0])
    check(pg.evaluate("araSettings(['dil']).length") == 1, "Dil ayarı Profil hiç açılmadan bulunur")
    # 3. Her özellik açılır
    pg.evaluate("() => { window.__secildi = 0; document.getElementById('progFile').click = () => { window.__secildi = 1; }; state.workoutLogs = [{ id: 'w1', ts: Date.now() - 864e5, volume: 1000, sets: 3 }]; state.exerciseHistory[exKey('Back Squat')] = [{ ts: Date.now() - 864e5, logId: 'w1', kind: 'weight', name: 'Back Squat', sets: [{ kg: 100, reps: 5 }] }]; renderAll(); }")
    ids = pg.evaluate("araFeats().map(x => x.id)"); check(set(ids) == set(BEKLE), "bütün özelliklerin denemesi var: %s" % (set(ids) ^ set(BEKLE)))
    for i in ids:
        pg.evaluate("switchTab('nutrition')"); pg.click("#araBtn"); ad = pg.evaluate("i => araFeats().find(x => x.id === i).ad", i); yaz(pg, ad)
        pg.locator(".ar-row", has=pg.locator("b", has_text=ad)).filter(has_text=pg.evaluate("i => { const d = document.createElement('div'); d.innerHTML = araFeats().find(x => x.id === i).yer || ''; return d.textContent; }", i)).first.click()
        try: pg.wait_for_function("() => !araIsOpen() && (" + BEKLE[i] + ")", timeout=4000); ok = True
        except Exception: ok = False
        check(ok, "açılır: " + ad); pg.evaluate(KAPAT); pg.evaluate("state.gymActive = false")
    # 4. Hareket, besin, ayar satırı ve "tümünü gör"
    pg.click("#araBtn"); yaz(pg, "lat pulldown"); pg.locator("#araBody .ar-card", has_text="Lat Pulldown").locator(".ar-row").first.click(); check(pg.is_visible("#exInfoTitle") and "Pulldown" in pg.inner_text("#exInfoTitle"), "hareket satırı bilgisini açar"); pg.evaluate(KAPAT)
    pg.click("#araBtn"); yaz(pg, "bench"); pg.click("text=Hareketlerde tümünü gör"); check(pg.evaluate("state.gymView === 'library' && libSearchQ === 'bench'") and pg.locator("#libList [data-lib-row]").count() > 3, "hareketlerde tümünü gör")
    pg.wait_for_timeout(200); check(pg.evaluate("() => { const h = document.querySelector('.sticky-bar').getBoundingClientRect().bottom, s = document.querySelector('#gymRoot [data-kb-search]').getBoundingClientRect().top, f = document.querySelector('#libList [data-lib-row]').getBoundingClientRect(); return s >= h - 1 && f.top > s && f.bottom < innerHeight - 70; }"), "tümünü gör: arama kutusu ve ilk sonuç görünür")
    pg.click("#araBtn"); yaz(pg, "tavuk"); ad = pg.locator("#araBody .ar-card").last.locator("b").first.inner_text(); pg.locator("#araBody .ar-card").last.locator(".ar-row").first.click()
    check(pg.is_visible("#foodSelCard") and ad in pg.inner_text("#foodSelCard"), "besin satırı miktar kartını açar: " + ad)
    pg.wait_for_timeout(700); x = pg.evaluate("() => { const b = [...foodSelCard.querySelectorAll('button')].find(b => /Öğüne ekle|Güne ekle|ekle$/i.test(b.textContent.trim()) && b.offsetHeight > 43); const r = b.getBoundingClientRect(); return document.elementFromPoint(r.left + r.width / 2, r.bottom - 4)?.closest('button') === b ? '' : b.textContent + ' ' + r.bottom; }"); check(not x, "Öğüne ekle düğmesi menünün arkasında kalmaz " + x)
    pg.click("#araBtn"); yaz(pg, "tavuk"); pg.click("text=Besinlerde tümünü gör"); pg.wait_for_function("document.querySelectorAll('#foodList [data-food]').length > 3"); check(pg.input_value("#foodSearch") == "tavuk", "besinlerde tümünü gör")
    pg.click("#araBtn"); yaz(pg, "su hedefi"); pg.locator(".ar-row", has_text="Su hedefi").first.click(); check(pg.evaluate("profileIsOpen() && pfSec === 'body'") and pg.is_visible("#setWater"), "ayar satırı Profil'de yerini açar")
    pg.evaluate(KAPAT)
    # 5. Bulunamayan: metin HTML olmaz, eklenir
    kotu = "<img src=x onerror=window.__x=1>zz"
    pg.click("#araBtn"); yaz(pg, kotu); check(kotu in pg.inner_text(".ar-none") and pg.evaluate("window.__x") is None, "yazılan metin düz metin")
    if shots: yaz(pg, "glutamin"); pg.screenshot(path=os.path.join(shots, "yok.png")); yaz(pg, kotu)
    pg.click("text=Besin olarak ekle"); check(pg.input_value("#cfName") == kotu, "besin olarak ekle: ad hazır"); pg.evaluate(KAPAT)
    pg.click("#araBtn"); yaz(pg, "Zıpzıp çekişi"); pg.click("text=Hareket olarak ekle"); check(pg.is_visible("#exerciseModal") and "Zıpzıp çekişi" in pg.evaluate("[...exerciseModal.querySelectorAll('input')].map(i => i.value)"), "hareket olarak ekle: ad hazır"); pg.evaluate(KAPAT)
    # 6. Kayıt değişmez, boş program ve boş geçmiş
    pg.evaluate("() => { state.workoutLogs = []; state.workoutDays = [{ id: 'd', name: '1. Gün', exercises: [] }]; state.activeWorkoutDayIdx = 0; renderAll(); }")
    for q in ("plaka hesabı", "paylaşım kartı"):
        pg.click("#araBtn"); yaz(pg, q); pg.locator(".ar-row").first.click(); check(pg.evaluate("!!uiDlg"), q + ": yapılamıyorsa nedeni söylenir"); pg.evaluate(KAPAT)
    pg.context.close()
    # 7. Uygulamada: etiket ve hatırlatma da var
    pg = ac(ek="window.Capacitor = { isNativePlatform: () => true, Plugins: { AykOcr: { scan: () => Promise.reject(new Error('cancel')) } } };")
    check(pg.evaluate(ADLAR + "('etiket')")["f"][0] == "label" and pg.evaluate("araFeats().some(x => x.id === 'rwater')"), "iPhone uygulamasında 'etiket' → Etiketten besin ekle")
    pg.click("#araBtn"); yaz(pg, "etiket"); pg.locator(".ar-row").first.click(); check(pg.is_visible("#customFoodModal") and pg.is_visible("#cfOcr"), "etiket düğmesi olan form açılır"); pg.evaluate(KAPAT)
    pg.click("#araBtn"); yaz(pg, "su hatırlatması"); pg.locator(".ar-row").first.click(); check(pg.evaluate("pfSec") == "rem" and pg.is_visible('#remBox [data-rem="water"]'), "su hatırlatması yerini açar"); pg.evaluate(KAPAT)
    pg.click("#araBtn"); pg.evaluate("quickRun('nutrition')"); check(pg.is_hidden("#araPage"), "widget / kısayol aramayı kapatır"); pg.context.close()
    pg = ac("en-US"); check(pg.evaluate(ADLAR + "('water')")["f"][0] == "water" and pg.evaluate("araFeats().map(x => x.ad + x.yer).filter(s => /[ığşçöüİĞŞÇÖÜ]/.test(s))") == [], "İngilizcede adlar ve yerler İngilizce")
    x = pg.evaluate(ADLAR + "('chicken')"); check(len(x["food"]) > 3 and all("hicken" in n for n in x["food"][:3]), "İngilizce besin adı bulunur %s" % x["food"][:3]); pg.context.close()
    pg = ac("en-US", ek="window.Capacitor = { isNativePlatform: () => true, Plugins: {} };")
    for q, f in (("water", "water"), ("backup", "backup")): x = pg.evaluate(ADLAR + "('%s')" % q); check(x["f"][0] == f, "İngilizce uygulamada '%s' → %s" % (q, x["f"][:3]))
    pg.context.close()
    pg = ac(w=1180, h=820); pg.click("#araBtn"); check(pg.evaluate("document.querySelector('.ar-grid').getBoundingClientRect().width") <= 512, "iPad: ortada, en çok 512 px"); pg.context.close()
    # 8. Başlık ve ekran her genişlikte sığar, 44 px, iki dil, iki tema, büyük yazı
    OLC = """() => { const bad = [], v = innerWidth; const box = araIsOpen() ? araPage : document.querySelector('.sticky-bar');
      box.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && !e.closest('#brandTag') && (r.right > v + .5 || r.left < -.5)) bad.push('taşma ' + e.className); });
      box.querySelectorAll('button').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.width < 43.9 || r.height < 43.9)) bad.push('küçük ' + (e.id || e.className)); });
      if (!araIsOpen() && tabTitle.scrollWidth > tabTitle.clientWidth + 1) bad.push('kesik ' + tabTitle.textContent); return bad; }"""
    for loc in ("tr-TR", "en-US"):
        for w in (320, 375, 390):
            pg = ac(loc, w, 700, "light" if w == 375 else "dark"); bad = []
            for fs in (None, "xl" if w == 320 else None):
                if fs: pg.evaluate("() => { const o = [...document.querySelectorAll('#pfTextSize button')].pop(); o.click(); }")
                for tab in ("nutrition", "gym", "mobility", "progress"): pg.evaluate("t => { state.gymActive = t === 'gym'; switchTab(t); }", tab); bad += pg.evaluate(OLC)
                for q in ("", "su", "bench", "zzqq"): pg.click("#araBtn"); yaz(pg, q); bad += pg.evaluate(OLC); pg.click(".ar-cancel")
            check(not bad, "%s %d px: başlık ve arama sığıyor %s" % (loc, w, bad[:4]))
            if shots: pg.evaluate("switchTab('nutrition')"); pg.screenshot(path=os.path.join(shots, "baslik-%s-%d.png" % (loc, w))); pg.click("#araBtn"); yaz(pg, "su" if loc == "tr-TR" else "water"); pg.screenshot(path=os.path.join(shots, "ara-%s-%d.png" % (loc, w)))
            pg.context.close()
    b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok %s" % errs[:3])
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails)); sys.exit(1 if fails else 0)
