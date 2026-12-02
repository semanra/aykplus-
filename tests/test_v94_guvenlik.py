# v94: güvenlik incelemesi düzeltmeleri (docs/ANALIZ-guvenlik.md madde 2–5)
# 1) Yedekteki profil fotoğrafı dış adresse (https://…) boşaltılır ve o adrese istek gitmez; cihazda küçültülmüş fotoğraf (data:image/) korunur
# 2) "constructor" / "__proto__" adlı besin kategorisi: tarif malzemesi seçici ve geçmiş güne ekleme penceresi açılır
# 3) "constructor" adlı hareket: bitmiş antrenmanı düzelt kaydedilir
# 4) ekipman "constructor" → otomatik ekipmana düşer, ekranda fonksiyon metni yok
# 5) 50 MB üstü yedek dosyası okunmaz, uyarı çıkar, veri değişmez
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8850
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
PHOTO = "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AN//Z"

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width": 390, "height": 844}, service_workers="block")
    c.add_init_script(TEST_INIT)
    outside = []
    c.route("**/*", lambda r: (outside.append(r.request.url), r.abort()) if "kotu.example" in r.request.url else r.continue_())
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(150)

    # ===== 1) Profil fotoğrafı =====
    check(pg.evaluate(f"normalizeState({{ customIconDataUrl: {json.dumps(PHOTO)} }}).customIconDataUrl") == PHOTO, "cihazda küçültülmüş fotoğraf korunur")
    for bad in ["https://kotu.example/x.gif", "//kotu.example/x.gif", "javascript:alert(1)", 42, None]:
        check(pg.evaluate(f"normalizeState({{ customIconDataUrl: {json.dumps(bad)} }}).customIconDataUrl") == "", f"fotoğraf alanı boşaltılır: {bad!r}")
    seed = pg.evaluate("JSON.parse(JSON.stringify(state))")
    seed["customIconDataUrl"] = "https://kotu.example/izle.gif"
    pg.evaluate(f"void restoreFromText({json.dumps(json.dumps(seed))})")
    pg.wait_for_selector("#uiDlgOk"); pg.click("#uiDlgOk")
    pg.wait_for_function("state.customIconDataUrl === '' && !document.getElementById('uiDlg')?.offsetParent")
    pg.reload(); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(300)
    check(pg.evaluate("state.customIconDataUrl") == "" and not outside, f"yedekteki dış adresli fotoğraf boşaltıldı, o adrese istek gitmedi ({outside})")

    # ===== 2) "constructor" / "__proto__" kategorili özel besin =====
    pg.evaluate("""() => { state.customFoods['u_x1'] = { name: 'Kurucu', cat: 'constructor', p: 1, c: 2, f: 3, def: 100, unit: 'g' };
      state.customFoods['u_x2'] = { name: 'Proto', cat: '__proto__', p: 1, c: 2, f: 3, def: 100, unit: 'g' }; renderAll(); }""")
    n = len(errs)
    pg.evaluate("switchTab('nutrition')"); pg.evaluate("openRecipeModal()"); pg.wait_for_timeout(100)
    pg.evaluate("rcAddIngredient()"); pg.wait_for_timeout(150)
    check(len(errs) == n and pg.locator("#pickerModal").is_visible(), "tarif malzemesi seçici açıldı (constructor/__proto__ kategorisi)")
    pg.evaluate("closeModal('pickerModal'); closeModal('recipeModal')")
    key = pg.evaluate("(() => { const d = new Date(Date.now() - 2 * 864e5); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })()")
    pg.evaluate(f"state.dailyLogs['{key}'] = state.dailyLogs['{key}'] || {{ eaten: {{ cal: 1000, pro: 50, carb: 100, fat: 30 }} }}; openPastDay('{key}')"); pg.wait_for_timeout(100)
    pg.evaluate("pdPickFood()"); pg.wait_for_timeout(150)
    check(len(errs) == n and pg.locator("#pickerModal").is_visible(), "geçmiş güne ekleme: besin seçici açıldı")
    pg.evaluate("closeModal('pickerModal')")

    # ===== 3) "constructor" adlı hareketin bitmiş antrenmanını düzelt =====
    pg.evaluate("""() => { const t2 = Date.now() - 3 * 864e5;
      state.exerciseHistory['constructor'] = [{ ts: t2, logId: 'wK', kind: 'weight', name: 'constructor', sets: [{ kg: 40, reps: 8 }] }];
      state.workoutLogs.push({ id: 'wK', ts: t2, date: 'x', dayName: 'K', sets: 1, volume: 320, prs: 0 });
      state.gymView = 'history'; switchTab('gym'); renderAll(); }""")
    li = pg.evaluate("state.workoutLogs.findIndex(l => l.id === 'wK')")
    pg.evaluate(f"openEditLog({li})"); pg.wait_for_timeout(80)
    pg.fill("[data-el-in='0-0-kg']", "45"); pg.click("#elSave"); pg.wait_for_timeout(100)
    check(len(errs) == n and pg.evaluate("state.exerciseHistory['constructor'][0].sets[0].kg") == 45, "'constructor' adlı hareketin kaydı düzeltildi")

    # ===== 4) ekipman "constructor" =====
    r = pg.evaluate("equipOf({ kind: 'weight', name: 'Bench Press', equip: 'constructor' })")
    check(r == pg.evaluate("autoEquip('Bench Press')"), f"geçersiz ekipman → otomatik ({r})")
    check(pg.evaluate("isEquip('toString')") is False and pg.evaluate("isEquip('dumbbell')") is True, "isEquip yalnız gerçek ekipmanlar")

    # ===== 5) çok büyük yedek dosyası =====
    before = pg.evaluate("JSON.stringify(state).length")
    pg.evaluate("""() => { const f = { size: 60 * 1048576, name: 'buyuk.json' };
      window.__read = 0; const O = FileReader.prototype.readAsText; FileReader.prototype.readAsText = function () { window.__read++; };
      importBackupFile({ target: { files: [f], value: 'x' } }); FileReader.prototype.readAsText = O; }""")
    pg.wait_for_timeout(150)
    msg = pg.evaluate("document.getElementById('uiDlgMsg').textContent")
    check(pg.evaluate("window.__read") == 0 and "60 MB" in msg, f"60 MB dosya okunmadı, uyarı: {msg!r}")
    check(pg.evaluate("JSON.stringify(state).length") == before, "veri değişmedi")
    c.close(); b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok" + (": " + "; ".join(errs[:3]) if errs else ""))
print("\nSONUÇ:", "HEPSİ GEÇTİ" if not fails else f"{len(fails)} HATA")
sys.exit(1 if fails else 0)
