import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from ortak_tohum import TEST_INIT
# v11: Programım'da sürükle-bırak, antrenman pencerelerinde yeni tema, temalı onay pencereleri,
# vücut haritasında "Programım" kas yükü, üst kronometrenin kaldırılması ve Profil sayfası.
import os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(os.path.dirname(__file__), "shots")
os.makedirs(SHOTS, exist_ok=True)
import subprocess, time, json
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
DAY = 86400000; now = int(time.time() * 1000)
errs = []; native = []
fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
def st(pg): return pg.evaluate("aykStoredState()")
def names(pg): return pg.evaluate("activeDay().exercises.map(e => e.name)")
def ov(pg):
    w = pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"); return w[0] <= w[1]

def drag(pg, handle_sel, target_sel):
    h = pg.locator(handle_sel).bounding_box(); t = pg.locator(target_sel).bounding_box()
    x, y = h["x"] + h["width"] / 2, h["y"] + h["height"] / 2
    ty = t["y"] + t["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down()
    for i in range(1, 9): pg.mouse.move(x, y + (ty - y) * i / 8); pg.wait_for_timeout(16)
    pg.mouse.up(); pg.wait_for_timeout(150)

try:
  with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width": 375, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_INIT)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: (native.append(d.type + ": " + d.message), d.accept()))
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(300)

    # ---------- 5) üst kronometre kaldırıldı, alttaki sayaç çalışıyor
    check(pg.locator("#timerBtn").count() == 0 and pg.locator("#timerPanel").count() == 0, "üst kronometre ve paneli yok")
    check(pg.locator("#profileBtn").count() == 1 and "⚙" not in pg.inner_text(".sticky-bar"), "üstte profil düğmesi var, ⚙️ yok")
    pg.click("#navBtnGym"); pg.wait_for_timeout(150)
    pg.evaluate("startWorkout()"); pg.wait_for_timeout(150)
    pg.locator('[onclick="toggleSetDone(0, 0)"]').tap(); pg.wait_for_timeout(250)
    check(pg.is_visible("#restPill"), "set tamamlanınca alttaki dinlenme sayacı çıkıyor")
    pg.locator("#restPill button", has_text="Atla").click(); pg.wait_for_timeout(100)
    check(not pg.is_visible("#restPill"), "Atla ile sayaç kapanıyor")
    pg.evaluate("startTimer(30, 'Esneme')"); pg.wait_for_timeout(150)
    check(pg.is_visible("#restPill") and "ESNEME" in pg.inner_text("#restPillLabel").upper(), "mobilite tarzı startTimer alttaki sayacı kullanıyor")
    pg.evaluate("stopTimer()")
    pg.evaluate("uncheckAllSets(); exitActiveWorkout()")

    # ---------- 1) Programım: sürükle-bırak ile sıralama
    pg.evaluate("setGymView('program')"); pg.wait_for_timeout(150)
    before = names(pg)
    check(pg.locator("#progExList .drag-handle").count() == len(before), "her harekette sürükleme tutamacı var")
    hb = pg.locator('#progExList .drag-handle[data-exidx="0"]').bounding_box()
    check(hb["width"] >= 44 and hb["height"] >= 44, "tutamaç en az 44×44 px")
    drag(pg, '#progExList .drag-handle[data-exidx="0"]', '#progExList [data-ex-row="2"]')
    after = names(pg)
    check(after == [before[1], before[2], before[0]] + before[3:], "1. hareket 3. sıraya taşındı")
    pg.screenshot(path=SHOTS + "/v11_program_drag.png", full_page=True)
    drag(pg, '#progExList .drag-handle[data-exidx="3"]', '#progExList [data-ex-row="0"]')
    after2 = names(pg)
    check(after2 == [after[3], after[0], after[1], after[2]] + after[4:], "4. hareket en üste taşındı")
    pg.reload(); pg.wait_for_timeout(300)
    check(names(pg) == after2, "yeni sıra yeniden açılışta korunuyor")
    # Sürükleme sırasında setler ve geçmiş hareketle birlikte gidiyor
    pg.evaluate("activeDay().exercises[0].note = 'not-test'; renderAll()")
    drag(pg, '#progExList .drag-handle[data-exidx="0"]', '#progExList [data-ex-row="1"]')
    check(pg.evaluate("activeDay().exercises[1].note") == "not-test", "hareketin notu ve setleri onunla birlikte taşınıyor")
    # Menüdeki Yukarı/Aşağı taşı hâlâ çalışıyor
    n0 = names(pg); pg.evaluate("moveExercise(1, -1)"); check(names(pg)[0] == n0[1], "Yukarı taşı düğmesi hâlâ çalışıyor")
    # Tutamaçtan değil karttan sürükleme sırayı değiştirmez (yanlışlıkla taşıma yok)
    n1 = names(pg)
    box = pg.locator('#progExList [data-ex-row="0"]').bounding_box()
    pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + 20); pg.mouse.down(); pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + 200); pg.mouse.up(); pg.wait_for_timeout(100)
    check(names(pg) == n1, "kartın ortasından kaydırınca sıra değişmiyor")

    # ---------- 2) Eski temada açılan pencereler artık yeni temada
    pg.click("text=+ Kütüphaneden ekle"); pg.wait_for_timeout(150)
    check("tm" in pg.get_attribute("#pickerModal", "class"), "Kütüphaneden ekle → yeni tema")
    check(pg.inner_text("#pickerTitle") == "Hareket Kütüphanesi" and "🔍" not in pg.get_attribute("#pickerSearch", "placeholder"), "seçici başlığında/aramada emoji yok")
    check(pg.evaluate("getComputedStyle(document.querySelector('#pickerModal .sheet')).backgroundColor") == "rgb(20, 20, 22)", "seçici zemini #141416")
    pg.screenshot(path=SHOTS + "/v11_picker.png")
    pg.locator("#pickerList button").first.click(); pg.click("#pickerExtraBtn"); pg.wait_for_timeout(150)
    check(pg.is_hidden("#pickerModal") and pg.is_hidden("#exerciseModal"), "v103: kütüphaneden seçilen hareket doğrudan eklenir")
    pg.evaluate("doUndo(); openExerciseModal({ name: 'Barbell Bench Press', kind: 'weight' })"); pg.wait_for_timeout(150)
    check(pg.is_visible("#exerciseModal") and pg.evaluate("$('exKind_weight').classList.contains('on')"), "hareket formu yeni temada açılıyor")
    check(pg.evaluate("getComputedStyle(document.querySelector('#exerciseModal .sheet')).backgroundColor") == "rgb(20, 20, 22)", "hareket formu zemini #141416")
    pg.screenshot(path=SHOTS + "/v11_exmodal.png")
    pg.click("#exerciseModal >> text=İptal")
    pg.click("text=Özel hareket"); pg.wait_for_timeout(150)
    check(pg.is_visible("#exerciseModal") and pg.input_value("#exName") == "", "Özel hareket → boş yeni temalı form")
    pg.click("#exKind_cardio"); check(pg.evaluate("$('exKind_cardio').classList.contains('on') && !$('exKind_weight').classList.contains('on')"), "tip düğmeleri yeni temada seçiliyor")
    pg.click("#exKind_weight"); pg.select_option("#exEquip", "stack"); pg.wait_for_timeout(50)
    check(pg.is_visible("#exLevelsWrap") and pg.evaluate("$('exLvModeStep').classList.contains('on')"), "kademe bölümü yeni temada")
    pg.click("#exerciseModal >> text=Kaydet"); pg.wait_for_timeout(150)
    check(pg.is_visible("#uiDialog") and "adı" in pg.inner_text("#uiDlgTitle"), "ad boşken temalı uyarı çıkıyor (sistem kutusu değil)")
    pg.click("#uiDlgOk")
    pg.fill("#exName", "V11 Test Press"); pg.fill("#exSetCount", "4"); pg.fill("#exLvStart", "5"); pg.fill("#exLvStep", "5")
    pg.click("#exerciseModal >> text=Kaydet"); pg.wait_for_timeout(150)
    ex = pg.evaluate("activeDay().exercises[activeDay().exercises.length-1]")
    check(ex["name"] == "V11 Test Press" and len(ex["sets"]) == 4 and ex.get("equip") == "stack" and ex.get("levels", {}).get("step") == 5, "yeni formdan hareket doğru kaydediliyor")
    li = pg.evaluate("activeDay().exercises.length-1")
    pg.evaluate(f"openEditExercise({li})"); pg.wait_for_timeout(100)
    check(pg.inner_text("#exModalTitle") == "Hareketi Düzenle" and pg.input_value("#exSetCount") == "4", "Hareketi düzenle yeni temalı formda açılıyor")
    pg.click("#exerciseModal >> text=İptal")
    pg.evaluate("openPlateTool(0)"); pg.wait_for_timeout(100)
    check("tm" in pg.get_attribute("#chartModal", "class") and "🧮" not in pg.inner_text("#chartTitle"), "Plaka ve ısınma → yeni tema")
    pg.screenshot(path=SHOTS + "/v11_plate.png"); pg.evaluate("closeModal('chartModal')")
    pg.evaluate("openExerciseChart(0)"); pg.wait_for_timeout(100)
    check("tm" in pg.get_attribute("#chartModal", "class") and "📈" not in pg.inner_text("#chartTitle"), "İlerleme grafiği → yeni tema")
    pg.evaluate("closeModal('chartModal')")
    # Beslenmeden açılan ortak pencere eski temada kalmalı
    pg.click("#navBtnNutrition"); pg.wait_for_timeout(100)
    pg.evaluate("openSwap(1, 0, 'day')"); pg.wait_for_timeout(100)   # v33: ikame seçicisi (eski besin seçici kaldırıldı)
    check("tm" not in pg.get_attribute("#pickerModal", "class"), "beslenmeden açılan seçici beslenme temasında")
    pg.evaluate("closeModal('pickerModal')")
    pg.click("#navBtnGym"); pg.wait_for_timeout(100); pg.evaluate("setGymView('program')"); pg.wait_for_timeout(100)

    # Temalı gün işlemleri (sistem kutusu yok)
    nd = len(st(pg)["workoutDays"])
    pg.click("text=+ Yeni gün"); pg.wait_for_timeout(100)
    check(pg.is_visible("#uiDialog") and pg.is_visible("#uiDlgInput"), "Yeni gün → temalı metin penceresi")
    pg.screenshot(path=SHOTS + "/v11_newday.png")
    pg.fill("#uiDlgInput", "5. GÜN: Kol"); pg.click("#uiDlgOk"); pg.wait_for_timeout(150)
    s = st(pg); check(len(s["workoutDays"]) == nd + 1 and s["workoutDays"][-1]["name"] == "5. GÜN: Kol", "yeni gün eklendi")
    pg.click("text=Adlandır"); pg.fill("#uiDlgInput", "5. GÜN: Kol & Omuz"); pg.press("#uiDlgInput", "Enter"); pg.wait_for_timeout(100)
    check(st(pg)["workoutDays"][-1]["name"] == "5. GÜN: Kol & Omuz", "Adlandır (Enter ile) çalışıyor")
    pg.click("text=Adlandır"); pg.fill("#uiDlgInput", "İPTAL EDİLECEK"); pg.click("#uiDlgCancel"); pg.wait_for_timeout(100)
    check(st(pg)["workoutDays"][-1]["name"] == "5. GÜN: Kol & Omuz", "Vazgeç adı değiştirmiyor")
    pg.click("text=Günü sil"); pg.wait_for_timeout(100); pg.click("#uiDlgCancel"); pg.wait_for_timeout(100)
    check(len(st(pg)["workoutDays"]) == nd + 1, "Günü sil → Vazgeç silmiyor")
    pg.click("text=Günü sil"); pg.wait_for_timeout(100)
    check(pg.evaluate("getComputedStyle(document.getElementById('uiDlgOk')).backgroundColor") == "rgb(255, 90, 95)", "silme onayı kırmızı düğmeli")
    pg.click("#uiDlgOk"); pg.wait_for_timeout(150)
    check(len(st(pg)["workoutDays"]) == nd and pg.locator("#toastWrap button", has_text="Geri al").count() >= 1, "gün silindi, Geri al sunuldu")
    # Antrenmanı bitir: temalı onay
    pg.evaluate("selectWorkoutDay(0); startWorkout()"); pg.wait_for_timeout(150)
    pg.locator("button", has_text="Antrenmanı Bitir ve Kaydet").first.click(); pg.wait_for_timeout(100)
    check(pg.is_visible("#uiDialog") and "set yok" in pg.inner_text("#uiDlgTitle"), "hiç set yokken temalı uyarı")
    pg.click("#uiDlgOk")
    nl = len(st(pg)["workoutLogs"])
    pg.locator('[onclick="toggleSetDone(0, 0)"]').tap(); pg.wait_for_timeout(100); pg.evaluate("stopTimer()")
    pg.locator("button", has_text="Antrenmanı Bitir ve Kaydet").first.click(); pg.wait_for_timeout(100)
    pg.click("#uiDlgCancel"); pg.wait_for_timeout(100)
    check(len(st(pg)["workoutLogs"]) == nl and pg.evaluate("state.gymActive"), "Vazgeç antrenmanı kaydetmiyor")
    pg.locator("button", has_text="Antrenmanı Bitir ve Kaydet").first.click(); pg.wait_for_timeout(100)
    pg.click("#uiDlgOk"); pg.wait_for_timeout(200); pg.evaluate("closeModal('finishModal')")   # v57: bitişte özet penceresi açılır; sonraki dokunuşlar için kapatılır
    check(len(st(pg)["workoutLogs"]) == nl + 1, "Kaydet antrenmanı kaydediyor")
    check(native == [], "antrenman bölümünde hiç sistem kutusu açılmadı " + str(native))

    # ---------- 4) Hareketler: Programım kas yükü
    pg.evaluate("setGymView('library')"); pg.wait_for_timeout(100)
    check(pg.locator("button", has_text="Programım").count() >= 1, "harita üstünde Programım düğmesi var")
    pg.locator("#gymRoot button[onclick=\"setLibRange('program')\"]").click(); pg.wait_for_timeout(150)
    exp = pg.evaluate("""(() => { const c = {}; MUSCLES.forEach(m => c[m] = 0);
      state.workoutDays.forEach(d => d.exercises.forEach(ex => { if (ex.kind === 'cardio') return; const g = muscleOf(ex); if (!g || !ex.sets.length) return; c[g] += ex.sets.length;
        secondaryMuscles(ex.name, g).forEach(m => { c[m] += ex.sets.length * 0.5; }); })); return c; })()""")   # v72: yardımcı kaslar yarım
    got = pg.evaluate("programMuscleSets()")
    check(got == exp and sum(got.values()) > 0, "Programım sayımı tüm günlerdeki planlı setlere eşit")
    txt = pg.inner_text("#gymRoot")
    check("programın haftalık etkisi" in txt.lower() and "Göğüs" in txt, "programın haftalık etkisi tablosu görünüyor")  # v32: etiketler cümle düzeninde
    check(st(pg)["libRange"] == "program", "seçim kaydediliyor")
    pg.evaluate("selectMuscle('Göğüs')"); pg.wait_for_timeout(100)
    check(f"{got['Göğüs']} set" in pg.inner_text("#gymRoot"), "kasa dokununca programdaki set sayısı yazıyor")
    # Kardiyo programa sayılmaz
    pg.evaluate("activeDay().exercises.push(normalizeExercise({name:'Koşu Bandı', kind:'cardio', sets:[{min:20}]})); renderAll()")
    check(pg.evaluate("programMuscleSets()") == got, "kardiyo kas sayımına girmiyor")
    pg.evaluate("activeDay().exercises.pop(); renderAll()")
    pg.screenshot(path=SHOTS + "/v11_library_program.png", full_page=True)
    check(ov(pg), "Hareketler (Programım) yatay taşma yok")
    pg.locator("#gymRoot button[onclick=\"setLibRange('week')\"]").click(); pg.wait_for_timeout(100)
    check("Bu haftaki set" in pg.inner_text("#gymRoot"), "Bu hafta görünümüne geri dönülüyor")

    # ---------- 6) Profil
    pg.click("#profileBtn"); pg.wait_for_timeout(200)
    check(pg.is_visible("#profilePage") and not pg.is_visible("#settingsModal") if pg.locator("#settingsModal").count() else pg.is_visible("#profilePage"), "Profil sayfası açılıyor (eski Ayarlar penceresi yok)")
    check(pg.evaluate("getComputedStyle($('profilePage')).backgroundColor") == "rgb(0, 0, 0)", "Profil siyah temada")
    t = pg.inner_text("#profilePage")
    for sec in ["kişisel bilgiler", "kilom", "hedeflerim", "vücut ölçülerim", "ayarlar", "yedekleme", "ayk+ v"]:  # v32: cümle düzeni
        check(sec in t.lower(), "Profilde bölüm: " + sec)
    pg.screenshot(path=SHOTS + "/v11_profile.png")
    check(ov(pg), "Profil yatay taşma yok")
    small = pg.evaluate("""[...document.querySelectorAll('#profilePage button, #profilePage label.cursor-pointer')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).map(e => e.textContent.trim())""")
    check(small == [], "Profildeki tüm düğmeler en az 44 px " + str(small))
    # Kaydet
    pg.fill("#setAge", "31"); pg.fill("#setHeight", "182"); pg.fill("#pfWeight", "101,4"); pg.fill("#setTarget", "88"); pg.fill("#setRest", "120")
    pg.locator("#setSound").uncheck()
    pg.evaluate("saveSettings(); void closeProfile()"); pg.wait_for_timeout(200)
    s = st(pg)
    check(s["settings"]["age"] == 31 and s["settings"]["height"] == 182 and s["weight"] == 101.4 and s["settings"]["targetWeight"] == 88 and s["settings"]["restSec"] == 120 and s["settings"]["sound"] is False, "Profil kaydı tüm alanları yazıyor")
    check(not pg.is_visible("#profilePage"), "Geri ile Profil kapanıyor")
    # v42: otomatik kayıt — "kaydedilmedi" uyarısı yok; Geri, yazılmakta olan alanı da kaydedip kapatır
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    check(pg.input_value("#setAge") == "31" and pg.input_value("#pfWeight") == "101,4", "Profil kayıtlı değerlerle açılıyor")
    pg.click("#profilePage button[aria-label=Geri]"); pg.wait_for_timeout(150)
    check(not pg.is_visible("#profilePage") and not pg.is_visible("#uiDialog"), "değişiklik yoksa Geri doğrudan kapatıyor")
    pg.click("#profileBtn"); pg.wait_for_timeout(150); pg.fill("#setAge", "33")
    pg.click("#profilePage button[aria-label=Geri]"); pg.wait_for_timeout(150)
    check(not pg.is_visible("#profilePage") and not pg.is_visible("#uiDialog") and st(pg)["settings"]["age"] == 33, "değişiklik varken Geri soru sormadan kaydedip kapatıyor")
    # Tartı kaydı
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    nw = len(st(pg)["weightLogs"])
    pg.evaluate("$('pfWeight').scrollIntoView({ block: 'center' })")   # v59: düz düzende düğme ekranın altında, bildirimin altında kalmasın
    pg.fill("#pfWeight", "100,2"); pg.click("#profilePage >> text=Tartıyı kaydet"); pg.wait_for_timeout(150)
    s = st(pg); check(len(s["weightLogs"]) == nw + 1 and s["weightLogs"][-1]["weight"] == 100.2 and s["weight"] == 100.2, "Profilden tartı kaydı ekleniyor")
    check("100,2 kg" in pg.inner_text("#pfWeightBox"), "son tartı Profilde hemen görünüyor")
    pg.fill("#pfWeight", "abc"); pg.click("#profilePage >> text=Tartıyı kaydet"); pg.wait_for_timeout(100)
    check(pg.is_visible("#uiDialog") and len(st(pg)["weightLogs"]) == nw + 1, "geçersiz kilo kaydedilmiyor, temalı uyarı")
    pg.click("#uiDlgOk"); pg.fill("#pfWeight", "100,2")
    # Yağ oranı doğrulaması
    pg.fill("#setBf", "80"); pg.press("#setBf", "Tab"); pg.wait_for_timeout(100)
    check("%3" in pg.inner_text("#toastWrap") and pg.input_value("#setBf") == "" and pg.is_visible("#profilePage"), "geçersiz yağ oranı: uyarı, eski değer geri geldi, Profil açık")
    pg.fill("#setBf", "24"); pg.fill("#setTargetBf", "15"); pg.wait_for_timeout(50)
    check(pg.is_visible("#setBfHint") and "Bunu hedef kilom yap" in pg.inner_text("#setBfHint"), "yağ oranı ipucu Profilde")
    pg.evaluate("saveSettings(); void closeProfile()"); pg.wait_for_timeout(150)
    check(st(pg)["settings"]["bodyFat"] == 24, "yağ oranı kaydedildi")
    # Ölçü ekleme Profilden (yeni tema)
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    pg.click("#profilePage >> text=+ Ölçü ekle"); pg.wait_for_timeout(150)
    check(pg.is_visible("#chartModal") and "tm" in pg.get_attribute("#chartModal", "class"), "Profilden ölçü penceresi yeni temada, Profilin üstünde")
    check(pg.evaluate("+getComputedStyle($('chartModal')).zIndex > +getComputedStyle($('profilePage')).zIndex"), "ölçü penceresi Profilin önünde")
    pg.click("#chartModal >> text=Kaydet"); pg.wait_for_timeout(100)
    check(pg.is_visible("#uiDialog") and native == [], "boş ölçüde temalı uyarı")
    pg.click("#uiDlgOk")
    pg.fill("#ms_bel", "96,5"); pg.fill("#ms_kol", "39"); pg.click("#chartModal >> text=Kaydet"); pg.wait_for_timeout(150)
    s = st(pg); check(s["measurements"][-1].get("bel") == 96.5 and s["measurements"][-1].get("kol") == 39, "ölçü kaydedildi")
    check("96,5" in pg.inner_text("#pfMeasureBox"), "ölçü Profilde hemen görünüyor")
    pg.screenshot(path=SHOTS + "/v11_profile_measure.png")
    # Ayarlar Profilin içinde: açılış animasyonu
    pg.locator("#setSplash").uncheck(); pg.evaluate("saveSettings(); void closeProfile()"); pg.wait_for_timeout(150)
    check(st(pg)["settings"]["splash"] is False, "Profil içindeki ayar (açılış animasyonu) kaydediliyor")
    # Eski yerler duruyor: Beslenme'de kilo, İlerleme'de ölçüler
    pg.click("#navBtnNutrition"); pg.wait_for_timeout(150)
    check(pg.locator('#tabNutrition [onclick="logCurrentWeight()"]').count() == 1, "Beslenme'deki kilo bölümü yerinde")
    pg.click("#navBtnProgress"); pg.wait_for_timeout(250); pg.evaluate("setProgressView('kilo')"); pg.wait_for_timeout(150)  # v29: ölçüler Kilo alt sekmesinde
    check("96,5" in pg.inner_text("#progressContent"), "İlerleme'deki ölçü bölümü aynı veriyi gösteriyor")
    # Profil, beslenmeden açılsa da yeni temada; içinden açılan onay da temalı
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    pg.click("text=Fabrika ayarlarına sıfırla"); pg.wait_for_timeout(100)
    check(pg.is_visible("#uiDialog") and native == [], "Fabrika sıfırlama temalı onay")
    pg.click("#uiDlgCancel"); pg.wait_for_timeout(100)
    check(len(st(pg)["measurements"]) >= 1, "Vazgeç ile hiçbir şey silinmedi")
    pg.evaluate("saveSettings(); void closeProfile()"); pg.wait_for_timeout(100)

    # ---------- Eski (v10) kayıtla açılış: veri kaybı yok
    legacy = {"weight": 97.3, "settings": {"sex": "female", "age": 29, "height": 168, "targetWeight": 70, "bodyFat": 28, "targetBodyFat": 22, "waterTarget": 2.5, "restSec": 75, "sound": True, "keepAwake": False, "splash": False},
              "weightLogs": [{"date": "01 Kas", "weight": 98.1, "ts": now - 5 * DAY}, {"date": "05 Kas", "weight": 97.3, "ts": now - DAY}],
              "measurements": [{"ts": now - 10 * DAY, "bel": 90, "kalca": 104}, {"ts": now - 2 * DAY, "bel": 88.5}],
              "libRange": "today", "activeTab": "gym", "gymView": "program",
              "workoutDays": [{"id": "d1", "name": "A", "exercises": [{"name": "Squat", "sets": [{"kg": 60, "reps": 8}, {"kg": 60, "reps": 8}]}, {"name": "Leg Curl", "sets": [{"kg": 30, "reps": 12}]}, {"name": "Calf Raise", "sets": [{"kg": 40, "reps": 15}]}]}]}
    pg.evaluate("s=>localStorage.setItem('ayk_plus_v5_state', s)", json.dumps(legacy)); pg.reload(); pg.wait_for_timeout(300)
    s = st(pg)
    check(s["libRange"] == "today" and s["settings"]["restSec"] == 75 and len(s["weightLogs"]) == 2 and len(s["measurements"]) == 2, "eski kayıt aynen yüklendi")
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    check(pg.input_value("#setSex") == "female" and pg.input_value("#setAge") == "29" and pg.input_value("#pfWeight") == "97,3" and pg.input_value("#setBf") == "28" and pg.input_value("#setRest") == "75", "eski kaydın bilgileri Profilde doğru")
    check("88,5" in pg.inner_text("#pfMeasureBox") and "-1,5 cm" in pg.inner_text("#pfMeasureBox"), "eski ölçüler ve değişim Profilde")
    pg.click("#profilePage button[aria-label=Geri]"); pg.wait_for_timeout(100)
    check(not pg.is_visible("#profilePage"), "eski kayıtta değişiklik yapmadan çıkış uyarısız")
    drag(pg, '#progExList .drag-handle[data-exidx="2"]', '#progExList [data-ex-row="0"]')
    check(names(pg) == ["Calf Raise", "Squat", "Leg Curl"], "eski kayıtta da sürükle-bırak çalışıyor")
    s2 = st(pg)
    check(s2["weightLogs"] == s["weightLogs"] and s2["measurements"] == s["measurements"] and s2["settings"]["bodyFat"] == 28, "işlemlerden sonra eski veriler bozulmadı")

    # 320 px dar ekranda Profil ve Programım
    pg.set_viewport_size({"width": 320, "height": 700}); pg.wait_for_timeout(100)
    check(ov(pg), "320 px Programım taşma yok")
    pg.click("#profileBtn"); pg.wait_for_timeout(150)
    check(ov(pg), "320 px Profil taşma yok")
    pg.screenshot(path=SHOTS + "/v11_profile_320.png")
    b.close()
finally:
    srv.terminate()
print("native dialogs:", native)
print("ERRORS:", errs or "none")
print(f"{'HATA: ' + str(len(fails)) + ' kontrol başarısız' if fails else 'TÜM KONTROLLER GEÇTİ'}")
sys.exit(1 if errs or fails else 0)
