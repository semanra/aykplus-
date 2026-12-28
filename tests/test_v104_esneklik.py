# v104: esneklik ölçümü: üç ölçüm, gelişim yönü, düzeltme, silme, inç, eski ve bozuk kayıt
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOT = os.environ.get("AYK_SHOT")
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8888'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + str(label))
    if not cond: fails.append(label)
KUR = """() => { const g = n => { const d = new Date(); d.setDate(d.getDate() - n); return todayStr(d); };
  state.flexLog = [{ d: g(90), reach: 14, ankR: 6, ankL: 5, shR: 10, shL: 14 }, { d: g(60), reach: 11, ankR: 8, ankL: 7, shR: 9, shL: 13 }, { d: g(30), reach: 8, ankR: 9, ankL: 8, shR: 10, shL: 14 }]; renderAll(); window.scrollTo(0, 99999); }"""
try:
  with sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch()
    def ac(lang="tr", w=390, tema="dark", h=844):
        cx = b.new_context(viewport={"width": w, "height": h}, locale="tr-TR", has_touch=True, color_scheme=tema); cx.add_init_script(TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("requestfailed", lambda r: errs.append(r.url)); pg.goto("http://127.0.0.1:8888/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => setLang(l)", lang)
        pg.evaluate("switchTab('mobility')"); return pg
    pg = ac(); ev = pg.evaluate; txt = lambda s: pg.inner_text(s).replace("\u00a0", " ")
    yaz = lambda k, v: pg.fill(f"[data-flex-in={k}]", v)
    check(ev("normalizeState({}).flexLog.length") == 0 and pg.locator("#flexRow").count() == 1 and pg.locator("#flexCard").count() == 0, "ölçüm yokken tek satır")
    ev("window.scrollTo(0, 99999)")
    if SHOT: pg.screenshot(path=SHOT + "/es-bos.png")
    pg.tap("#flexRow"); check("1 / 3" in txt("#flexBody") and pg.locator(".es-st li").count() == 3 and pg.locator("[data-flex-in]").count() == 1, "1 / 3: öne uzanma, üç adım, tek kutu")
    pg.tap("#flexSave"); check("1 / 3" in txt("#flexBody") and not ev("state.flexLog.length"), "boş kaydedilmez"); yaz("reach", "250"); pg.tap("#flexSave"); check(not ev("state.flexLog.length"), "aşırı değer kaydedilmez"); yaz("reach", "abc"); pg.tap("#flexSave"); check(not ev("state.flexLog.length"), "yazı kaydedilmez")
    if SHOT: pg.screenshot(path=SHOT + "/es-1.png")
    yaz("reach", "14,5"); pg.tap("#flexSave"); check("2 / 3" in txt("#flexBody") and ev("state.flexLog[0].reach") == 14.5, "virgüllü sayı, sonraki ölçüme geçer")
    if SHOT: pg.screenshot(path=SHOT + "/es-2.png")
    pg.get_by_role("button", name="Geç", exact=True).tap(); check("3 / 3" in txt("#flexBody"), "Geç: kaydetmeden geçer"); yaz("shR", "0"); pg.tap("#flexSave")
    check(ev("flexModal.classList.contains('hidden')") and ev("JSON.stringify(Object.keys(state.flexLog[0]).sort())") == '["d","reach","shR"]' and ev("state.flexLog[0].shR") == 0, "tek taraf ve 0 kaydedilir")
    check("14,5" in txt("[data-flex=reach]") and "İlk ölçüm yapıldı" in txt("[data-flex=reach]") and "Henüz ölçülmedi" in txt("[data-flex=ankle]") and "0 · —" in txt("[data-flex=shoulder]") and "bugün" in txt(".es-ft"), "kart: değerler, ölçülmeyen, gün")
    # gelişim yönü
    ev(KUR); check("6 cm gelişti" in txt("[data-flex=reach]") and "3 cm gelişti" in txt("[data-flex=ankle]") and "İlk ölçümle aynı" in txt("[data-flex=shoulder]") and "30 gün önce" in txt(".es-ft") and "9 · 8" in txt("[data-flex=ankle]"), "azalan uzanma ve artan bilek gelişme sayılır")
    Y = "s => document.querySelector(`[data-flex=${s}] polyline`).getAttribute('points').split(' ').map(x => +x.split(',')[1])"
    a, c = ev(Y, "reach"), ev(Y, "ankle"); check(a[0] > a[-1] and c[0] > c[-1], "çizgide yukarı = daha esnek")
    if SHOT: pg.screenshot(path=SHOT + "/es-kart.png")
    pg.tap("[data-flex=ankle]"); check(pg.locator(".es-tl").count() == 2 and "3 cm gelişti" in txt(".es-tl") and pg.locator("[data-flex-in]").count() == 2, "satıra dokununca gelişim ve bugünkü ölçüm")
    if SHOT: pg.screenshot(path=SHOT + "/es-det.png")
    yaz("ankR", "9,5"); pg.tap("#flexSave"); check(ev("state.flexLog.length") == 4 and ev("JSON.stringify(state.flexLog[3])") == '{"d":"%s","ankR":9.5}' % ev("todayStr()"), "yalnız yazılan taraf kaydedilir")
    pg.tap("[data-flex=ankle]"); check(pg.input_value("[data-flex-in=ankR]") == "9,5", "aynı gün yeniden açınca düzeltilir"); yaz("ankR", "4"); pg.tap("#flexSave"); check(ev("state.flexLog.length") == 4 and ev("state.flexLog[3].ankR") == 4, "aynı gün tek kayıt")
    # geçmiş, silme, geri al
    pg.tap("[data-flex=reach]"); pg.get_by_text("Önceki ölçümler").tap(); check(pg.locator(".es-old").count() == 3 and "14 cm" in pg.locator(".es-old").last.inner_text(), "önceki ölçümler, en yenisi üstte")
    pg.locator(".es-old button").first.tap(); check(ev("state.flexLog[2].reach === undefined && state.flexLog[2].ankR") == 9 and pg.locator(".es-old").count() == 2, "yalnız o ölçüm silinir, günün öbürleri durur")
    pg.get_by_text("Geri al", exact=True).first.tap(); check(ev("state.flexLog[2].reach") == 8 and pg.locator(".es-old").count() == 3, "Geri al getirir, pencere yenilenir"); pg.locator(".es-x").tap()
    # gerileme
    ev("state.flexLog = [{ d: '2026-01-01', reach: 5 }, { d: '2026-02-01', reach: 12 }]; renderAll()"); check("İlk: 5 cm" in txt("[data-flex=reach]") and pg.locator("[data-flex=reach] small.up").count() == 0, "gerileme sakince: ilk değer yazar")
    # inç
    ev("state.settings.units = 'imperial'; state.flexLog = [{ d: todayStr(), reach: 14.3 }]; renderAll()"); check("5,6" in txt("[data-flex=reach]") and "in" in txt("[data-flex=reach]"), "inç gösterim"); pg.tap("[data-flex=reach]"); pg.tap("#flexSave"); check(ev("state.flexLog[0].reach") == 14.3, "dokunulmayan değer kaymaz")
    pg.tap("[data-flex=reach]"); yaz("reach", "2"); pg.tap("#flexSave"); check(ev("state.flexLog[0].reach") == 5.08, "inç cm olarak saklanır"); ev("state.settings.units = 'metric'")
    # kayıt
    n = ev("""() => [5, { a: 1 }, [null, { d: 'x', reach: 1 }, { d: '2026-01-02' }, { d: '2026-01-02', reach: '7' }, { d: '2026-01-02', reach: -1, ankR: 5 }, { d: '2026-01-01', reach: 3, kotu: '<b>' }, { d: '2026-01-02', reach: 6 }, { d: '2026-01-03', reach: 1e9 }]].map(v => normalizeState({ flexLog: v }).flexLog)""")
    check(n == [[], [], [{"d": "2026-01-01", "reach": 3}, {"d": "2026-01-02", "ankR": 5, "reach": 6}]], "bozuk kayıt temizlenir %s" % n)
    ev(KUR); a = ev("JSON.stringify(state.flexLog)"); check(ev("JSON.stringify(normalizeState(JSON.parse(JSON.stringify(state))).flexLog)") == a, "kayıttan okununca aynı")
    ev("saveState()"); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_function("window.aykBooted === true"); check(ev("JSON.stringify(state.flexLog)") == a, "uygulama yeniden açılınca durur")
    q = ac(); n = q.evaluate("() => { state.flexLog = [{ d: '2026-01-02', reach: 5 }, { d: '2026-02-02', reach: 7 }]; flexOpen(0, true); document.querySelector('#flexBody [data-flex-in]').value = '9,5'; flexDel('2026-01-02'); return [document.querySelector('#flexBody [data-flex-in]').value, state.flexLog.length]; }")
    check(n == ["9,5", 1], "eski ölçüm silinince kutuya yazılan durur %s" % n); q.close()
    for lang, w, tema, h, buyuk in (("tr", 320, "light", 568, 0), ("en", 320, "dark", 640, 1), ("tr", 390, "light", 844, 0)):
        q = ac(lang, w, tema, h)
        if buyuk: q.evaluate("setTextSize('xlarge')")
        q.evaluate(KUR)
        O = "() => { const bad = []; document.querySelectorAll('#flexCard, #flexCard *, #flexModal .sheet *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || e.closest('svg')) return; if (r.right > innerWidth + .5 || r.left < -.5) bad.push('taşma ' + e.className); if (e.tagName === 'BUTTON' && (r.height < 43.5 || r.width < 43.5)) bad.push('44 ' + e.className); if (e.scrollWidth > e.clientWidth + 1 && e.tagName === 'BUTTON') bad.push('kesik ' + e.textContent.trim().slice(0, 20)); }); return bad; }"
        a = q.evaluate(O)
        if SHOT: q.screenshot(path=SHOT + f"/es-b-{lang}-{w}.png")
        for i in (0, 1, 2):
            q.evaluate("i => flexOpen(i)", i); a += q.evaluate(O)
            if SHOT and (i == 2 or w < 390): q.screenshot(path=SHOT + f"/es-m{i}-{lang}-{w}.png")
        q.evaluate("flexOpen(1, true)"); a += q.evaluate(O); check(not a, "taşma yok, 44 px: %s %s %s" % (lang, w, a))
        if SHOT: q.screenshot(path=SHOT + f"/es-d-{lang}-{w}.png")
        q.close()
  check(not errs, "sayfa hatası yok %s" % errs[:3])
finally:
  srv.terminate()
print("SONUÇ:", "TEMİZ" if not fails else "HATA %s" % fails); sys.exit(1 if fails else 0)
