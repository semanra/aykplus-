# v97: hareketlerin yapılış adımları — kapsam (187/187 TR + EN), adla ve görselle eşleşme, metin sınırları.
import os, sys, subprocess, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8873
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    lib = pg.evaluate("Object.keys(EXERCISE_LIBRARY).filter(k => !k.startsWith('11.')).flatMap(k => EXERCISE_LIBRARY[k].map(n => n.trim()))")
    G = pg.evaluate("EX_GUIDE")
    check(len(lib) == 187 and set(lib) == set(G), "187 hareketin hepsinde rehber var, fazlası yok")
    bad = []
    for n, v in G.items():
        if len(v["tr"]) != len(v["en"]) or not 3 <= len(v["tr"]) <= 4: bad.append((n, "adım sayısı"))
        if any(not s.strip() or len(s) > 155 for s in v["tr"] + v["en"]) or any(not s.strip() or len(s) > 175 for s in (v["trw"], v["enw"])): bad.append((n, "uzunluk"))
        if re.search("[ğışçöüİĞŞÇÖÜ]", " ".join(v["en"] + [v["enw"]])): bad.append((n, "İngilizcede Türkçe harf"))
        if re.search("[—<>]", " ".join(v["tr"] + v["en"] + [v["trw"], v["enw"]])): bad.append((n, "işaret"))
    check(not bad, "metinler sınırlar içinde " + str(bad[:3]))
    check(pg.evaluate("Object.keys(EX_IMG).filter(n => EX_IMG[n] < 175 && !exGuide(n))   /* 175+ kardiyo ve mobilite */") == [], "görseli olan her kısa ad da rehberini bulur")
    check(pg.evaluate("exGuide('lat pulldown').steps[0] === EX_GUIDE['Lat Pulldown (Wide Grip / Geniş Tutuş)'].tr[0]"), "kısa ad ve küçük harf eşleşir")
    check(pg.evaluate("exGuide('Benim hareketim') === null && exGuide('__proto__') === null && exGuide('') === null && exGuide('Treadmill Run (Koşu Bandı)') === null"), "özel ad ve kardiyoda rehber yok")
    check(pg.evaluate("EXERCISE_LIBRARY && state.workoutDays.flatMap(d => d.exercises).filter(e => e.kind !== 'cardio' && !exGuide(e.name)).length") == 0, "eski varsayılan programdaki hareketlerin hepsinde var")
    check(pg.evaluate("['new', 'pro'].flatMap(l => samplePrograms(l)).flatMap(d => d.exercises).filter(e => !exGuide(e.name)).length") == 0, "örnek programların hepsinde var")
    pg.evaluate("setLang('en')"); pg.wait_for_timeout(50)
    check(pg.evaluate("exGuide('Barbell Bench Press').steps[0] === EX_GUIDE['Barbell Bench Press'].en[0]"), "İngilizcede İngilizce metin")
    c.close(); b.close()
finally:
    srv.kill()
check(not errs, "sayfa hatası yok " + str(errs[:2]))
print("SONUÇ:", "BAŞARILI" if not fails else f"{len(fails)} HATA: {fails}")
sys.exit(1 if fails else 0)
