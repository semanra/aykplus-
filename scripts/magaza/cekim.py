# v1.3 mağaza paketi: gerçek uygulamadan ham ekranlar (TR + EN, telefon + iPad). Örnek veri ekranlar.py'deki SETUP + v104 özellikleri.
# Kullanım: python scripts/magaza/cekim.py [--dil tr] [--cihaz phone] [--ekran 04-ne-yedin]   → build/magaza/v6/ham/<dil>/<cihaz>/NN-ad.png
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ekranlar as E
from ortak import server, NO_ANIM
from playwright.sync_api import sync_playwright
OUT = os.path.join(E.REPO, "build", "magaza", "v6", "ham")
EK = """() => { const D = 864e5, now = Date.now();
  state.flexLog = [70, 56, 42, 28, 14, 0].map((g, i) => ({ d: todayStr(new Date(now - g * D)), reach: [16, 13.5, 11, 9, 6.5, 4][i], ankR: [7, 7.5, 8.5, 9, 10, 11][i], ankL: [6.5, 7, 8, 9, 10, 10.5][i], shR: [18, 16.5, 14, 12, 10.5, 9][i], shL: [21, 19, 17, 14.5, 13, 11][i] }));
  renderAll(); }"""
CUMLE = {"tr": "2 yumurta, 1 dilim ekmek, 100 g yoğurt, 1 muz", "en": "2 eggs, a slice of bread, 100 g yogurt and a banana"}
# Windows'ta sistem yazısı Segoe olur; iPhone'dakine en yakın Inter kullanılır (film de böyle)
INTER = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=block');body,button,input,textarea,select{font-family:Inter,sans-serif!important}"
KAPAT = "document.querySelectorAll('.fixed.inset-0').forEach(e => { if (e.id && !e.classList.contains('hidden') && typeof closeModal === 'function') { try { closeModal(e.id) } catch (x) {} } });"
SHOTS = [
  ("01-beslenme", "switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)"),
  ("02-ne-yedin", "nyOpen(%CUMLE%); nyCheck()"),
  ("03-besinler", "closeModal('yzModal'); setNutriView('foods'); window.scrollTo(0, 0)"),
  ("04-bugun", "switchTab('gym'); setGymView('today'); window.scrollTo(0, 0)"),
  ("05-vaktim-az", "openTrim(); trimPick(30)"),
  ("06-antrenman", "closeModal('exSheet'); startWorkout(); [[0,0],[0,1],[0,2]].forEach(([e,s]) => toggleSetDone(e,s)); state.workoutStartedAt = Date.now() - 52 * 60e3; startTimer(90); window.scrollTo(0, 0)"),
  ("07-kas", "activeDay().exercises.forEach((ex, e) => ex.sets.forEach((x, i) => { if (!x.done) toggleSetDone(e, i); })); stopTimer(); void finishAndLogWorkout(); return new Promise(r => setTimeout(() => { document.getElementById('uiDlgOk').click(); setTimeout(r, 900); }, 300))"),
  ("08-guc", "closeModal('finishModal'); switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0)"),
  ("09-genel", "setProgressView('genel'); window.scrollTo(0, 0)"),
  ("10-mobilite", "switchTab('mobility'); window.scrollTo(0, 0)"),
  ("11-esneklik", "document.getElementById('flexCard').scrollIntoView({ block: 'center' })"),
  ("12-olcum", "flexOpen(0, true)"),
  ("13-esneme", "closeModal('flexModal'); mobSesStart(mobRoutines()[0].id)"),
  ("14-gizlilik", "mobTimerClose(); await icloudSync(true); openProfile('data'); renderBackupStatus()"),
]
def cek(p, url, lang, view, yalniz=None):
    w, h, s = E.RAW_VIEW[view]; s = 4 if view == "phone" else 3; b = p.chromium.launch()
    cx = b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": w, "height": h}, device_scale_factor=s, has_touch=True)
    cx.add_init_script(E.FAKE_NATIVE); cx.add_init_script(NO_ANIM + ";window.AYK_PF_FLAT = false;")
    pg = cx.new_page(); hata = []; pg.on("pageerror", lambda e: hata.append(str(e)))
    pg.goto(url); pg.wait_for_function("window.aykBooted === true"); pg.add_style_tag(content=INTER); assert pg.evaluate("Promise.all([400,500,600,700,800].map(w => document.fonts.load(w + ' 16px Inter', 'şğı0A'))).then(r => r.every(x => x.length))"), "Inter yüklenmedi"
    pg.evaluate(E.SETUP.replace('"Barbell Bench Press": 70', '"Barbell Bench Press": 67.5'), lang);   # saat görselleriyle aynı kilo: geçen 77,5, bugün 80
    pg.evaluate(EK); pg.wait_for_timeout(400)
    d = os.path.join(OUT, lang, view); os.makedirs(d, exist_ok=True)
    for ad, js in SHOTS:
        import json
        try: pg.evaluate("async () => { " + js.replace("%CUMLE%", json.dumps(CUMLE[lang])) + " }")
        except Exception as e: hata.append(ad + ": " + str(e)[:200])
        pg.wait_for_timeout(600); pg.evaluate("document.getElementById('toastWrap').innerHTML = ''; document.activeElement && document.activeElement.blur && document.activeElement.blur()")
        if not yalniz or ad in yalniz: pg.screenshot(path=os.path.join(d, ad + ".png"))
        if ad == "07-kas" and view == "phone" and (not yalniz or ad in yalniz):   # figür çok büyütülür: haritanın kendi tuvalini tam çözünürlükte al
            u = pg.evaluate("() => { const e = muscleMapCache[muscleMapCache.length - 1]; return e ? e.cv.toDataURL('image/png') : null }")
            if u: import base64; open(os.path.join(d, "07-figur.png"), "wb").write(base64.b64decode(u.split(",")[1]))
    b.close(); print(lang, view, "hata:", hata)
if __name__ == "__main__":
    yalniz = E.arg("--ekran", None)
    with server(E.REPO) as url, sync_playwright() as p:
        for lang in E.arg("--dil", ["tr", "en"]):
            for view in E.arg("--cihaz", ["phone", "ipad"]): cek(p, url, lang, view, yalniz)
