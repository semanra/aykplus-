# v100: etiket okuma doğruluğu: 32 örnek etiket (eğik fotoğraf, binlik nokta, içindekiler satırı, ölçek sütunu, ABD …). Bir değer yanlışsa hata.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, ".."))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8872'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(locale="tr-TR", viewport={"width": 390, "height": 844}); c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.goto("http://localhost:8872/index.html"); pg.wait_for_function("window.aykBooted === true")
    r = pg.evaluate(open(os.path.join(HERE, "fixtures", "etiketler.js"), encoding="utf-8").read())
    for ad, hata in r: check(not hata, ad + (": " + hata if hata else ""))
    check(len(r) == 32, "32 etiketin hepsi denendi")
    msg = pg.evaluate("(() => { switchTab('nutrition'); openCustomFoodModal(); ocrApply({ basis: '100', serv: null, unit: 'g', k: 470, p: 6, c: 63, f: 2, found: ['k','p','c','f'], unsure: false, clash: true }); return document.getElementById('cfOcrMsg').textContent; })()")
    check("tutmuyor" in msg, "uyuşmayan değerde uyarı yazılır")
    b.close()
finally:
    srv.terminate()
print("SONUC:", "hepsi geçti" if not fails else "HATA %d" % len(fails))
sys.exit(1 if fails else 0)
