# v88 (Aşama B3): etiket fotoğrafından besin değeri okuma.
# 1) Ayrıştırıcı (parseLabelLines) gerçekçi Türkçe / İngilizce / ABD etiket düzenleriyle: doğru sütun, kJ/kcal,
#    porsiyon, ml; okunamayan değer BOŞ (uydurma yok). 2) Form: sahte AykOcr ile doldurma, işaretler, hata/iptal; web'de düğme yok.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8844
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80)

# Vision benzeri gözlemler: her satır [(metin, x0, x1), ...]; satırlar yukarıdan aşağı, biraz eğri (y kayması)
def obs(rows, h=0.03, tilt=0.004):
    out = []
    for i, row in enumerate(rows):
        for j, (txt, x0, x1) in enumerate(row):
            out.append({"text": txt, "x": x0, "y": 0.1 + i * 0.05 + j * tilt, "w": x1 - x0, "h": h})
    return out

TR_A = obs([
    [("Besin Değerleri", 0.05, 0.40), ("100 g", 0.50, 0.62), ("Porsiyon (30 g)", 0.70, 0.95)],
    [("Enerji (kJ/kcal)", 0.05, 0.40), ("1966/470", 0.48, 0.64), ("590/141", 0.72, 0.88)],
    [("Yağ (g)", 0.05, 0.20), ("21", 0.52, 0.58), ("6,3", 0.76, 0.84)],
    [("Doymuş Yağ (g)", 0.05, 0.35), ("11", 0.52, 0.58), ("3,3", 0.76, 0.84)],
    [("Karbonhidrat (g)", 0.05, 0.38), ("63", 0.52, 0.58), ("19", 0.76, 0.82)],
    [("Şekerler (g)", 0.05, 0.30), ("36", 0.52, 0.58), ("11", 0.76, 0.82)],
    [("Lif (g)", 0.05, 0.18), ("2,1", 0.52, 0.60), ("0,6", 0.76, 0.84)],
    [("Protein (g)", 0.05, 0.28), ("6,2", 0.52, 0.60), ("1,9", 0.76, 0.84)],
    [("Tuz (g)", 0.05, 0.18), ("0,48", 0.50, 0.62), ("0,14", 0.74, 0.86)],
])
# Enerji iki satır (kJ / kcal birimli hücreler), porsiyon sütunu yok
TR_B = obs([
    [("Besin öğesi", 0.05, 0.35), ("100 g'da", 0.60, 0.80)],
    [("Enerji", 0.05, 0.20), ("1550 kJ", 0.60, 0.80)],
    [("370 kcal", 0.60, 0.80)],
    [("Yağ", 0.05, 0.15), ("1O,5 g", 0.60, 0.78)],
    [("Doymuş yağ", 0.05, 0.30), ("4,2 g", 0.60, 0.75)],
    [("Karbonhidrat", 0.05, 0.32), ("58 g", 0.60, 0.72)],
    [("Protein", 0.05, 0.22), ("8 g", 0.60, 0.70)],
])
EN_EU = obs([
    [("Typical values", 0.05, 0.35), ("per 100g", 0.45, 0.62), ("per 30g serving", 0.68, 0.95)],
    [("Energy", 0.05, 0.20), ("1600kJ/382kcal", 0.42, 0.65), ("480kJ/115kcal", 0.68, 0.90)],
    [("Fat", 0.05, 0.12), ("12g", 0.50, 0.56), ("3.6g", 0.75, 0.82)],
    [("of which saturates", 0.05, 0.40), ("5g", 0.50, 0.55), ("1.5g", 0.75, 0.82)],
    [("Carbohydrate", 0.05, 0.32), ("55g", 0.50, 0.56), ("16.5g", 0.74, 0.84)],
    [("of which sugars", 0.05, 0.35), ("20g", 0.50, 0.56), ("6g", 0.76, 0.80)],
    [("Protein", 0.05, 0.20), ("10g", 0.50, 0.56), ("3g", 0.76, 0.80)],
])
US = obs([
    [("Nutrition Facts", 0.05, 0.60)],
    [("Serving size 2/3 cup (55g)", 0.05, 0.80)],
    [("Calories 230", 0.05, 0.60)],
    [("Total Fat 8g 10%", 0.05, 0.90)],
    [("Saturated Fat 1g 5%", 0.05, 0.90)],
    [("Total Carbohydrate 37g 13%", 0.05, 0.95)],
    [("Protein 3g", 0.05, 0.40)],
])
DRINK = obs([
    [("Besin Değerleri", 0.05, 0.40), ("100 ml", 0.55, 0.75)],
    [("Enerji", 0.05, 0.20), ("180 kJ / 42 kcal", 0.50, 0.90)],
    [("Yağ", 0.05, 0.15), ("0 g", 0.60, 0.70)],
    [("Karbonhidrat", 0.05, 0.32), ("10,6 g", 0.58, 0.74)],
    [("Protein", 0.05, 0.22), ("0 g", 0.60, 0.70)],
])
ONLY_KJ = obs([
    [("100 g", 0.55, 0.70)],
    [("Enerji", 0.05, 0.20), ("1550 kJ", 0.55, 0.75)],
    [("Protein", 0.05, 0.22), ("12 g", 0.58, 0.70)],
])
NO_HEADER = obs([
    [("Enerji 250 kcal", 0.05, 0.60)],
    [("Protein 20 g", 0.05, 0.60)],
])
JUNK = obs([[("İçindekiler: un, şeker, kakao", 0.05, 0.95)], [("TETT: 12.2027", 0.05, 0.50)]])

def parse(pg, lines): return pg.evaluate("l => parseLabelLines(l)", lines)

try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale="tr-TR")
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)

    # ===== 1) Ayrıştırıcı =====
    r = parse(pg, TR_A)
    check(r["basis"] == "100" and r["k"] == 470 and r["f"] == 21 and r["c"] == 63 and r["p"] == 6.2 and r["serv"] == 30, "TR tablo: 100 g sütunu, kJ/kcal çifti, porsiyon 30 g " + json.dumps(r))
    check(sorted(r["found"]) == ["c", "f", "k", "p"] and not r["unsure"], "TR tablo: dördü de okundu")
    r = parse(pg, TR_B)
    check(r["basis"] == "100" and r["k"] == 370 and r["f"] == 10.5 and r["c"] == 58 and r["p"] == 8, "TR: ayrı kcal satırı, OCR '1O,5' → 10,5, doymuş yağ karışmadı " + json.dumps(r))
    r = parse(pg, EN_EU)
    check(r["basis"] == "100" and r["k"] == 382 and r["f"] == 12 and r["c"] == 55 and r["p"] == 10 and r["serv"] == 30, "EN (AB): per 100g, şeker/doymuş karışmadı " + json.dumps(r))
    r = parse(pg, US)
    check(r["basis"] == "serv" and r["serv"] == 55 and r["k"] == 230 and r["f"] == 8 and r["c"] == 37 and r["p"] == 3, "ABD: porsiyona göre, % değerleri alınmadı " + json.dumps(r))
    r = parse(pg, DRINK)
    check(r["unit"] == "ml" and r["k"] == 42 and r["c"] == 10.6 and r["f"] == 0 and r["p"] == 0, "içecek: 100 ml, '180 kJ / 42 kcal' " + json.dumps(r))
    r = parse(pg, ONLY_KJ)
    check(r["k"] is None and "k" not in r["found"] and r["p"] == 12, "yalnız kJ yazıyorsa kalori BOŞ (hesaplanıp uydurulmaz)")
    r = parse(pg, NO_HEADER)
    check(r["k"] == 250 and r["p"] == 20 and r["unsure"] is True and r["basis"] == "", "başlık yoksa değerler okunur ama 'emin değilim' işaretlenir")
    r = parse(pg, JUNK)
    check(r["found"] == [] and r["p"] is None, "tablo yoksa hiçbir değer uydurulmaz")
    check(parse(pg, None)["found"] == [] and parse(pg, [{"text": None}])["found"] == [], "bozuk girdi: hata yok, boş")

    # ===== 2) Web: düğmeler görünmez =====
    pg.evaluate("openLabelForm('8690000000001', 'Deneme')"); pg.wait_for_timeout(150)
    check(pg.evaluate("$('cfOcr').classList.contains('hidden')"), "web: etiket okuma düğmeleri görünmez")
    c.close()

    # ===== 3) Uygulama (sahte AykOcr) =====
    def native_ctx(locale="tr-TR"):
        cx = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale=locale)
        cx.add_init_script("""(() => { window.__ocr = { mode: 'ok', lines: [], calls: [] };
          window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
            AykICloud: { status: async () => ({ available: false }), write: async () => { throw Object.assign(new Error('x'), { code: 'unavailable' }); }, read: async () => { throw new Error('x'); } },
            AykOcr: { scan: async o => { window.__ocr.calls.push(o.source); const m = window.__ocr.mode;
              if (m !== 'ok') { const e = new Error(m); e.code = m; throw e; } return { lines: window.__ocr.lines }; } } } }; })();""")
        cx.add_init_script(TEST_INIT)
        return cx
    c = native_ctx()
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("switchTab('nutrition')"); pg.wait_for_timeout(80)
    pg.evaluate("openLabelForm('8690000000001', 'Gofret')"); pg.wait_for_timeout(150)
    check(pg.is_visible("[data-ocr-camera]") and pg.is_visible("[data-ocr-photos]"), "uygulama: 'Etiketin fotoğrafını çek' ve 'Galeriden seç'")
    hb = pg.evaluate("[...document.querySelectorAll('#cfOcr button')].map(b => b.getBoundingClientRect().height)")
    check(all(h >= 44 for h in hb), "düğmeler en az 44 px")
    pg.evaluate("l => { window.__ocr.lines = l; }", TR_A)
    pg.click("[data-ocr-camera]"); pg.wait_for_timeout(200)
    vals = pg.evaluate("['cfK','cfP','cfC','cfF','cfUnit'].map(id => $(id).value)")
    check(vals == ["470", "6,2", "63", "21", "100g"], "forma doldu (100 g) " + str(vals))
    check(pg.evaluate("['cfK','cfP','cfC','cfF'].every(id => $(id).classList.contains('ring-2'))"), "okunan kutular işaretli")
    msg = pg.inner_text("#cfOcrMsg")
    check("işaretli kutuları" in msg and "Okunamayan" not in msg, "bilgi: kontrol edip kaydet")
    check(pg.evaluate("$('cfName').value") == "Gofret" and pg.evaluate("window.__ocr.calls") == ["camera"], "ad korunur, kamera istendi")
    pg.fill("#cfP", "6,5")
    check(not pg.evaluate("$('cfP').classList.contains('ring-2')"), "kullanıcı yazınca işaret kalkar")
    # kaydet → barkodla özel besin, 100 g değerleri
    pg.evaluate("saveCustomFood()"); pg.wait_for_timeout(250)
    if pg.is_visible("#uiDlgOk"): pg.click("#uiDlgOk"); pg.wait_for_timeout(200)
    fd = pg.evaluate("state.customFoods['custom_bc_8690000000001']")
    check(fd and abs(fd["p"] - 0.065) < 1e-9 and abs(fd["kcal"] - 4.7) < 1e-9 and fd["barcode"] == "8690000000001", "kaydedilen: 100 g değerleri, düzeltilen protein")
    # Porsiyon etiketi
    pg.evaluate("openLabelForm('0000000000002', 'Bar')"); pg.wait_for_timeout(150)
    pg.evaluate("l => { window.__ocr.lines = l; }", US)
    pg.click("[data-ocr-photos]"); pg.wait_for_timeout(200)
    check(pg.evaluate("[$('cfUnit').value, $('cfDef').value, $('cfK').value]") == ["serv", "55", "230"], "porsiyon etiketi: 1 porsiyon = 55 g")
    check("1 porsiyon (55 g)" in pg.inner_text("#cfOcrMsg"), "bilgi: porsiyon gramı")
    # Eksik değer: boş kalır, söylenir
    pg.evaluate("openLabelForm('0000000000003', 'X')"); pg.wait_for_timeout(150)
    pg.evaluate("l => { window.__ocr.lines = l; }", ONLY_KJ)
    pg.click("[data-ocr-camera]"); pg.wait_for_timeout(200)
    check(pg.evaluate("[$('cfK').value, $('cfP').value, $('cfC').value, $('cfF').value]") == ["", "12", "", ""], "okunamayanlar boş")
    m = pg.inner_text("#cfOcrMsg")
    check("Okunamayan: kalori, karbonhidrat, yağ" in m, "okunamayanlar listelenir: " + m)
    # Tablo yok
    pg.evaluate("openLabelForm('0000000000004', 'Y')"); pg.wait_for_timeout(150)
    pg.evaluate("l => { window.__ocr.lines = l; }", JUNK)
    pg.click("[data-ocr-camera]"); pg.wait_for_timeout(200)
    check("besin tablosu bulunamadı" in pg.inner_text("#cfOcrMsg") and pg.evaluate("$('cfP').value") == "", "tablo yoksa açık mesaj, form boş")
    # İptal: hiçbir şey değişmez
    pg.fill("#cfP", "9")
    pg.evaluate("window.__ocr.mode = 'cancelled'")
    pg.click("[data-ocr-camera]"); pg.wait_for_timeout(200)
    check(pg.evaluate("$('cfP').value") == "9" and not pg.is_visible("#uiDlgOk"), "iptal: form değişmez, uyarı yok")
    # Kamera izni yok
    pg.evaluate("window.__ocr.mode = 'denied'")
    pg.click("[data-ocr-camera]"); pg.wait_for_selector("#uiDlgOk", state="visible")
    check("Kamera izni yok" in pg.inner_text("#uiDlgMsg"), "izin yok: ne yapılacağı yazıyor")
    pg.click("#uiDlgOk"); pg.wait_for_timeout(100)
    # Form yeniden açılınca eski işaret / mesaj kalmaz
    pg.evaluate("closeModal('customFoodModal'); openLabelForm('0000000000005', 'Z')"); pg.wait_for_timeout(150)
    check(pg.evaluate("$('cfOcrMsg').classList.contains('hidden') && !document.querySelector('#customFoodModal .ring-2')"), "yeniden açılışta temiz form")
    c.close()

    # ===== 4) İngilizce =====
    c = native_ctx("en-US")
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL); boot(pg)
    pg.evaluate("setLang('en'); switchTab('nutrition')"); pg.wait_for_timeout(100)
    pg.evaluate("openLabelForm('0000000000006', 'Bar')"); pg.wait_for_timeout(150)
    check("Photograph the label" in pg.inner_text("#cfOcr") and "Choose from Photos" in pg.inner_text("#cfOcr"), "İngilizce düğmeler")
    pg.evaluate("l => { window.__ocr.lines = l; }", ONLY_KJ)
    pg.click("[data-ocr-camera]"); pg.wait_for_timeout(200)
    m = pg.inner_text("#cfOcrMsg")
    check("Not read: calories, carbs, fat" in m and "Read from the label" in m, "İngilizce bilgi: " + m)
    c.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok " + (" | ".join(errs[:3]) if errs else ""))
print("\n" + ("BAŞARILI" if not fails else f"{len(fails)} HATA"))
sys.exit(1 if fails else 0)
