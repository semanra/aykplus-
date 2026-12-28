# v98: cam alt menü (60-cam-menu.js) ve Apple Sağlık satırı (59-saglik.js); iPhone tarafı taklitle
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8900
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def fake(ios=26, health=True):
    return """(() => {
  const F = window.__g = { on: null, shows: [], hides: 0, cb: null, height: 83, boom: false, kcal: 412.4, ask: false, denied: false, asked: 0, reads: 0 };
  window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykTabs: { addListener: (n, cb) => { F.cb = cb; }, show: async o => { if (F.boom) throw new Error('cam'); if (%d < 26) return { ok: false }; F.shows.push(o); F.on = o.selected; return { ok: true, height: F.height }; }, hide: async () => { F.hides++; F.on = null; } },
    AykHealth: { available: async () => ({ available: %s }), request: async () => { F.asked++; if (F.denied) throw new Error('x'); }, today: async () => { F.reads++; return F.ask ? { ask: true } : F.kcal == null ? {} : { kcal: F.kcal }; } } } };
})();""" % (ios, "true" if health else "false")
eng = "webkit" if "--webkit" in sys.argv else "chromium"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(200)
BOX = "sel => { const r = document.querySelector(sel).getBoundingClientRect(); return [Math.round(innerHeight - r.bottom), Math.round(innerHeight - r.top)]; }"
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch()
    def page(f, scheme="dark", lang="tr-TR", w=390, h=844):
        c = b.new_context(color_scheme=scheme, viewport={"width": w, "height": h}, locale=lang); c.add_init_script(f); c.add_init_script(TEST_INIT)
        g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.goto(URL); boot(g); return c, g
    def on(g, v, label):
        try: g.wait_for_function("v => (window.__g.on || '') === v", arg=v, timeout=2500); check(True, label)
        except Exception: check(False, label + " · şu an: " + str(g.evaluate("window.__g.on")))
    # ===== 1) Cam menü açılır =====
    c, pg = page(fake()); pg.evaluate("switchTab('nutrition')"); on(pg, "nutrition", "cam menü açıldı")
    s = pg.evaluate("__g.shows[__g.shows.length - 1]")
    check([x["title"] for x in s["items"]] == ["Beslenme", "Antrenman", "Mobilite", "İlerleme"] and s["tint"] == "#22c55e" and s["light"] is False, "dört sekme, Beslenme yeşili: " + s["tint"])
    check(all(len(x["icon"]) > 300 and x["icon"] != x["iconOn"] for x in s["items"]) and len({x["icon"] for x in s["items"]}) == 4, "simgeler uygulamanın kendi simgeleri")
    r = pg.evaluate("() => { const n = document.querySelector('.bottom-nav'); return [document.documentElement.classList.contains('glass-nav'), Math.round(n.getBoundingClientRect().height), getComputedStyle($('navBtnGym')).visibility, getComputedStyle(n).backdropFilter || getComputedStyle(n).webkitBackdropFilter]; }")
    check(r[0] and r[1] == 83 and r[2] == "hidden" and r[3] == "none", "HTML menü görünmez: " + str(r))
    pg.mouse.click(150, 844 - 95); pg.wait_for_timeout(100); check(pg.evaluate("state.activeTab") == "nutrition", "camın üstündeki boşluğa dokunmak sekme değiştirmez")
    for tab, col in (("gym", "#1fd1c1"), ("mobility", "#a364ff"), ("progress", "#f4f4f5")):
        pg.evaluate("k => __g.cb({ key: k })", tab); on(pg, tab, f"camdan {tab} sekmesine geçilir"); check(pg.evaluate("[state.activeTab, __g.shows[__g.shows.length - 1].tint]") == [tab, col], f"{tab} rengi {col}")
    n = pg.evaluate("__g.shows.length"); pg.evaluate("() => { for (let i = 0; i < 4; i++) renderAll(); }"); pg.wait_for_timeout(250); check(pg.evaluate("__g.shows.length") == n, "değişmeyen menü yeniden gönderilmez")
    pg.evaluate("__g.cb({ key: 'yok' })"); check(pg.evaluate("state.activeTab") == "progress", "bilinmeyen sekme yok sayılır")
    # ===== 2) Üstüne bir şey gelince gizlenir, kapanınca döner =====
    pg.evaluate("switchTab('gym')"); on(pg, "gym", "Antrenman")
    for name, op, cl in (("Profil", "openProfile()", "closeProfile()"), ("hareket ekle", "openModal('exerciseModal')", "closeModal('exerciseModal')"), ("yemek modu", "openModal('recapModal')", "closeModal('recapModal')"),
                         ("soru penceresi", "void uiAsk({ title: 'x', msg: 'y' })", "uiDialogDone(false)"), ("klavye", "document.documentElement.classList.add('kb-open')", "document.documentElement.classList.remove('kb-open')")):
        pg.evaluate("() => { " + op + "; }"); on(pg, "", name + " açılınca menü gizlenir"); pg.evaluate("() => { " + cl + "; }"); on(pg, "gym", name + " kapanınca menü döner")
    pg.evaluate("() => { switchTab('mobility'); }"); on(pg, "mobility", "Mobilite")
    pg.evaluate("() => { $('mobTimer').classList.remove('hidden'); }"); on(pg, "", "mobilite sayacı açılınca gizlenir"); pg.evaluate("() => { $('mobTimer').classList.add('hidden'); }"); on(pg, "mobility", "mobilite sayacı kapanınca döner")
    pg.evaluate("() => { const d = document.createElement('div'); d.id = 'yeniKatman'; d.style.cssText = 'position:fixed;inset:0;z-index:99'; document.body.append(d); }"); on(pg, "", "sonradan eklenen katman da menüyü gizler"); pg.evaluate("() => $('yeniKatman').remove()"); on(pg, "mobility", "katman kalkınca döner")
    # ===== 3) Sayaç ve bildirim camın üstünde =====
    pg.evaluate("() => { switchTab('gym'); startTimer(90, 'Dinlenme'); toast('Deneme bildirimi'); }"); pg.wait_for_timeout(700)
    pill, tw = pg.evaluate(BOX, "#restPillInner"), pg.evaluate(BOX, "#toastWrap")
    check(pill[0] == 93 and tw[0] >= pill[1], f"sayaç camın 10 px üstünde, bildirim sayacın üstünde: {pill} {tw}"); on(pg, "gym", "sayaç ve bildirim menüyü gizlemez"); pg.evaluate("stopTimer()")
    pg.evaluate("() => { openProfile(); toast('Profil bildirimi'); }"); pg.wait_for_timeout(300); check(pg.evaluate(BOX, "#toastWrap")[0] == 16, "Profil'de bildirim yeri değişmedi"); pg.evaluate("closeProfile()")
    # tema ve dil
    pg.evaluate("() => { state.settings.theme = 'light'; renderAll(); }"); pg.wait_for_timeout(200); light = pg.evaluate("[themeIsLight(), __g.shows[__g.shows.length - 1].light, __g.shows[__g.shows.length - 1].tint]")
    check(light[0] == light[1] and (not light[0] or light[2] == "#0e7c72"), "tema değişince cam da değişir: " + str(light))
    pg.evaluate("() => { setLang('en'); }"); pg.wait_for_timeout(250); check([x["title"] for x in pg.evaluate("__g.shows[__g.shows.length - 1].items")] == ["Nutrition", "Training", "Mobility", "Progress"], "İngilizce adlar")
    c.close()
    # ===== 4) Cam açılamazsa bugünkü menü =====
    for nm, f, pre in (("eski iPhone", fake(ios=18), ""), ("hata", fake().replace("boom: false", "boom: true"), ""), ("yükseklik 0", fake().replace("height: 83", "height: 0"), "")):
        c, pg = page(f); pg.wait_for_timeout(200)
        r = pg.evaluate("() => { const b = $('navBtnGym').getBoundingClientRect(), e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return [document.documentElement.classList.contains('glass-nav'), !!e.closest('#navBtnGym')]; }")
        pg.click("#navBtnGym"); check(r == [False, True] and pg.evaluate("state.activeTab") == "gym" and pg.evaluate("__g.on") is None, nm + ": bugünkü menü görünür ve çalışır")
        c.close()
    # ===== 5) Apple Sağlık =====
    c, pg = page(fake(ios=18)); pg.evaluate("switchTab('progress')"); pg.wait_for_timeout(150)
    check(pg.evaluate("[!!$('pHealth'), __g.asked, __g.reads, state.settings.healthEnergy]") == [True, 0, 0, False] and 'Apple Sağlık' in pg.inner_text('#pHealth') and pg.is_visible('#pHealthOn'), "kapalı başlar: Apple Sağlık satırı ve Aç görünür, izin sorulmaz, okunmaz")
    before = pg.evaluate("JSON.stringify(getTargets())"); pg.evaluate("() => { window.AYK_PF_FLAT = false; openProfile(); pfOpen('data'); }")
    check(pg.is_visible("#pfHealth") and not pg.is_visible("#pfHealthNote") and pg.is_visible("#pfH6"), "Profil → Veri ve yedekleme: bölüm en üstte, not gizli")
    pg.click("label:has(#setHealth)"); pg.wait_for_function("__g.asked === 1 && __g.reads >= 1", timeout=3000); check(pg.is_visible("#pfHealthNote") and pg.evaluate("state.settings.healthEnergy"), "açınca iPhone izni sorulur, not görünür")
    pg.evaluate("closeProfile()"); pg.wait_for_function("$('pHealth') && $('pHealth').textContent.includes('412')", timeout=3000)
    tx = " ".join(pg.inner_text("#pHealth").split()); check(tx == "Aktif enerji Bugün · Apple Sağlık 412 kcal", "satır: " + tx)
    check(pg.evaluate("$('pHealth').previousElementSibling.className") == "p-tiles", "dört kutunun hemen altında")
    check(pg.evaluate("JSON.stringify(getTargets())") == before, "kalori hedefi değişmez"); check("412" not in pg.evaluate("JSON.stringify(state)") or pg.evaluate("!JSON.stringify([state.settings, state.dailyLogs]).includes('412')"), "okunan sayı kayda girmez")
    n = pg.evaluate("__g.reads"); pg.evaluate("() => { for (let i = 0; i < 5; i++) renderAll(); }"); pg.wait_for_timeout(150); check(pg.evaluate("__g.reads") == n, "her çizimde yeniden okunmaz")
    pg.evaluate("() => { __g.kcal = null; healthAt = 0; renderAll(); }"); pg.wait_for_function("$('pHealth').textContent.includes('—')", timeout=3000); check("Henüz veri yok" in pg.inner_text("#pHealth") and "kcal" not in pg.inner_text("#pHealth"), "veri yoksa çizgi, sıfır değil")
    check(pg.evaluate("() => { const s = clone(state); s.settings.healthEnergy = 'evet'; return normalizeState(s).settings.healthEnergy; }") is False, "bozuk ayar kapalı sayılır")
    pg.evaluate("() => { __g.ask = true; healthAt = 0; renderAll(); }"); pg.wait_for_function("$('pHealthOn') && !state.settings.healthEnergy", timeout=3000); check(True, "izin hiç sorulmamış telefonda (yedekten dönüş) ayar kapanır")
    pg.evaluate("() => { __g.ask = false; __g.denied = true; openProfile(); pfOpen('data'); }"); pg.click("label:has(#setHealth)"); pg.wait_for_function("!state.settings.healthEnergy && !$('setHealth').checked", timeout=3000); check("Apple Sağlık açılamadı" in pg.inner_text("#toastWrap"), "Sağlık açılamazsa söylenir, ayar kapanır")
    pg.evaluate("() => { __g.denied = false; __g.kcal = 300; __g.asked = 0; pfHome(); }"); check("Apple Sağlık" in pg.inner_text("#pfNavDataSub"), "Profil listesinde Apple Sağlık yazar")
    pg.evaluate("closeProfile()"); pg.evaluate("healthAt = 0"); pg.click("#pHealthOn"); pg.wait_for_function("__g.asked === 1 && $('pHealth').textContent.includes('300')", timeout=3000); check(pg.evaluate("state.settings.healthEnergy"), "İlerleme'deki Aç: izin sorar, sayı aynı satıra gelir")
    pg.evaluate("() => { openProfile(); pfHome(); $('pfSearch').value = 'sağlık'; pfSearchInput(); }"); check("Aktif enerjiyi göster" in pg.inner_text("#pfSearchRes"), "ayar aramada bulunur"); c.close()
    c, pg = page(fake(ios=18, health=False)); pg.evaluate("() => { state.settings.healthEnergy = true; switchTab('progress'); openProfile(); pfOpen('data'); }"); check(not pg.is_visible("#pfHealth") and not pg.evaluate("!!$('pHealth')"), "Sağlık olmayan iPad: bölüm ve satır yok"); c.close()
    # 320 px, büyük yazı, İngilizce
    c, pg = page(fake(ios=18), "light", "en-US", 320, 640); pg.evaluate("() => { state.settings.lang = 'en'; state.settings.textSize = 'xlarge'; state.settings.healthEnergy = true; switchTab('progress'); }"); pg.wait_for_function("$('pHealth') && $('pHealth').textContent.includes('412')", timeout=3000)
    check(pg.evaluate("() => { const e = $('pHealth'); return e.scrollWidth <= e.clientWidth + 1 && document.documentElement.scrollWidth <= 320; }") and "Today · Apple Health" in pg.inner_text("#pHealth"), "320 px İngilizce taşma yok"); c.close()
    # web: hiçbiri yok
    c = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR"); c.add_init_script(TEST_INIT); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("() => { state.settings.healthEnergy = true; switchTab('progress'); openProfile(); pfOpen('data'); }"); check(pg.evaluate("[document.documentElement.classList.contains('glass-nav'), !!$('pHealth')]") == [False, False] and not pg.is_visible("#pfHealth"), "web sürümünde cam menü ve Sağlık yok"); c.close(); b.close()
finally: srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print("SONUC:", "BAŞARISIZ " + str(fails) if fails else "hepsi geçti"); sys.exit(1 if fails else 0)
