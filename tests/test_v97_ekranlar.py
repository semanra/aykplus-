# v97 ekranları: Profil → Hatırlatmalar, programı gönder / ekle, yapılış adımları. Gerçek dokunuşlarla; sahte iPhone eklentileriyle.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8874
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(80); pg.evaluate("window.AYK_PF_FLAT = false")
FAKE = """(() => {
  window.__n = { perm: 'prompt', answer: 'granted', asked: 0, pending: {}, settings: 0, take: { type: '', program: '' }, entry: null };
  const N = window.__n;
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    AykEntry: { setItems: async () => {}, openSettings: async () => { N.settings++; }, take: async () => { const x = N.take; N.take = { type: '', program: '' }; return x; },
      addListener: (n, cb) => { N.entry = cb; return Promise.resolve({ remove() {} }); } },
    LocalNotifications: {
      checkPermissions: async () => ({ display: N.perm }),
      requestPermissions: async () => { N.asked++; N.perm = N.answer; return { display: N.perm }; },
      schedule: async o => { o.notifications.forEach(x => { N.pending[x.id] = { ...x, at: x.schedule.at.getTime() }; }); return {}; },
      cancel: async o => { if (!o.notifications.length) throw new Error('boş liste'); o.notifications.forEach(x => { delete N.pending[x.id]; }); },
      removeDeliveredNotifications: async () => {}, addListener: () => Promise.resolve({ remove() {} }) } } };
})();"""
def page(b, native=True, locale="tr-TR", at="2026-12-23T07:00:00Z", w=390):
    c = b.new_context(color_scheme="dark", viewport={"width": w, "height": 844}, locale=locale, timezone_id="Europe/Istanbul")
    if native: c.add_init_script(FAKE)
    c.add_init_script(TEST_INIT)
    pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    if at: pg.clock.set_fixed_time(at)
    pg.goto(URL); boot(pg)
    return c, pg
def R(k): return f'#remBox [data-rem="{k}"]'
def pend(pg): return pg.evaluate("remSync().then(() => Object.values(window.__n.pending).filter(x => x.id >= 7100).sort((a, b) => a.at - b.at))")
def vis(pg, sel): return pg.evaluate("s => { const e = document.querySelector(s); return !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'; }", sel)
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1) Web: hatırlatma ekranı yok =====
    c, pg = page(b, native=False)
    pg.evaluate("openProfile()")
    check(not vis(pg, '[data-pf-open="rem"]') and vis(pg, '[data-pf-open="data"]'), "web: Hatırlatmalar satırı görünmez")
    pg.evaluate("pfOpen('rem')"); check(pg.evaluate("pfSec") == "" and not vis(pg, "#remBox"), "web: bölüm açılamaz")
    pg.fill("#pfSearch", "hatırlatma"); pg.wait_for_timeout(60)
    check("Hatırlatmalar" not in pg.inner_text("#pfSearchRes"), "web: aramada çıkmaz")
    c.close()

    # ===== 2) Hatırlatmalar ekranı =====
    c, pg = page(b)
    pg.evaluate("openProfile()"); pg.click('[data-pf-open="rem"]')
    check(pg.text_content("#pfTitle") == "Hatırlatmalar" and pg.locator("#remBox .rem-row").count() == 6, "bölüm açılır, altı satır")
    pg.wait_for_function("window.__n.asked === 1", timeout=4000)   # v98: izin uygulama ilk açılınca bir kez sorulur
    check(not vis(pg, R("workout") + " .rem-day"), "kapalı satırın ayarları görünmez")
    pg.click(R("workout") + " .t-sw"); pg.wait_for_function("window.__n.asked === 1")
    check(pg.evaluate("state.settings.reminders.workout.on") and vis(pg, R("workout") + " .rem-day"), "anahtar açılınca izin yeniden sorulmaz, ayarlar açılır")
    pg.click(R("workout") + ' [data-rem-day="2"]'); pg.click(R("workout") + ' [data-rem-day="1"]')
    check(pg.evaluate("state.settings.reminders.workout.days") == [2, 3, 5], "günler dokununca değişir")
    pg.evaluate("window.__el = document.querySelector('#remBox [data-rem-time=at]')")
    pg.fill(R("workout") + ' [data-rem-time="at"]', "19:15"); pg.wait_for_timeout(50)
    check(pg.evaluate("state.settings.reminders.workout.at") == "19:15" and pg.evaluate("window.__el === document.querySelector('#remBox [data-rem-time=at]')"), "saat değişir, saat kutusu yeniden çizilmez")
    check(pg.inner_text(R("workout") + " [data-rem-sum]") == "Sa, Ça, Cu · 19:15", "özet güncel")
    q = pend(pg)[0]
    check(q["title"] == pg.inner_text(R("workout") + " [data-rem-pt]") and q["body"] == pg.inner_text(R("workout") + " [data-rem-pb]"), "örnek yazı gerçekten kurulan bildirimle aynı: " + q["body"])
    pg.click(R("workout") + ' [data-rem-day="2"]'); pg.click(R("workout") + ' [data-rem-day="3"]'); pg.click(R("workout") + ' [data-rem-day="5"]'); pg.wait_for_timeout(50)
    check(pg.evaluate("state.settings.reminders.workout.days") == [5] and "En az bir gün" in pg.inner_text("#toastWrap"), "son gün kaldırılamaz")
    # başka satır açılınca önceki kapanır
    pg.click(R("water") + " .t-sw"); pg.wait_for_timeout(50)
    check(vis(pg, R("water") + " .rem-day") and not vis(pg, R("workout") + " .rem-day") and pg.evaluate("window.__n.asked") == 1, "aynı anda tek satır açık; izin ikinci kez sorulmaz")
    pg.click(R("water") + ' [data-rem-every="2"]')
    check(pg.inner_text(R("water") + " [data-rem-sum]") == "Her gün · günde 6 kez", "su sıklığı: 10:00–20:00, 2 saatte bir → 6 kez")
    W = "[state.settings.reminders.water.from, state.settings.reminders.water.to]"
    def saat(f, v): pg.fill(R("water") + f' [data-rem-time="{f}"]', v); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(40); return pg.evaluate(W) + [pg.input_value(R("water") + f' [data-rem-time="{x}"]') for x in ("from", "to")]
    check(saat("from", "21:30") == ["21:30", "23:30"] * 2 and saat("to", "22:15") == ["21:30", "22:15"] * 2, "başlangıç bitişten sonraya alınınca girilen saat kalır, bitiş kayar")
    check(saat("to", "01:00") == ["00:00", "01:00"] * 2 and saat("from", "23:00") == ["23:00", "23:59"] * 2 and saat("from", "10:00") == ["10:00", "23:59"] * 2, "uç saatlerde gün sınırı aşılmaz")
    # takviye taşıma
    pg.click(R("pm") + " .t-sw"); pg.wait_for_timeout(50)
    check(pg.inner_text(R("pm") + " [data-rem-sum]") == "Takviye seçilmedi" and not vis(pg, R("pm") + " [data-rem-prev]"), "boş vakit: uyarı, örnek yazı yok")
    pg.click(R("pm") + ' [data-rem-pick="1"]'); pg.wait_for_timeout(50)
    check(pg.inner_text(R("pm") + " [data-rem-sum]") == "Her gün · 22:00" and "Greens" in pg.inner_text(R("pm") + " [data-rem-pb]") and "Greens" not in pg.inner_text(R("am") + " [data-rem-sum]"), "akşama alınan takviye sabahtan çıkar")
    pg.click(R("pm") + ' [data-rem-pick="1"]'); pg.wait_for_timeout(50)
    pg.click(R("am") + " .t-sw"); pg.wait_for_timeout(50)
    check(pg.get_attribute(R("am") + ' [data-rem-pick="1"]', "aria-pressed") == "true" and not vis(pg, "#remOff"), "yanlış dokunup geri alınca takviye sabaha döner")
    pg.click(R("am") + ' [data-rem-pick="1"]'); pg.wait_for_timeout(50)
    check(vis(pg, "#remOff") and "Greens" in pg.inner_text("#remOff"), "hiçbir vakitte olmayan takviye ekranda yazar: " + pg.inner_text("#remOff"))
    # satır açılınca dokunulan satır yerinden oynamaz ve açılan ayarlar görünür
    pg.set_viewport_size({"width": 375, "height": 667}); TOP = "k => document.querySelector(`#remBox [data-rem=${k}]`).getBoundingClientRect().top"
    pg.evaluate("remTap('am'); remTap('am')") if not pg.evaluate("remFold === 'am'") else None
    pg.evaluate("document.querySelector('#remBox [data-rem=mid]').scrollIntoView({ block: 'center' })"); y0 = pg.evaluate(TOP, "mid"); pg.click(R("mid") + " .t-sw"); pg.wait_for_timeout(60); y1 = pg.evaluate(TOP, "mid")
    r = pg.evaluate("k => { const a = document.querySelector(`#remBox [data-rem=${k}]`).getBoundingClientRect(), b = document.getElementById('pfScroll').getBoundingClientRect(); return [a.top - b.top, b.bottom - a.bottom]; }", "mid")
    check(r[0] >= 0 and (r[1] >= 0 or r[0] <= 14) and y1 <= y0 + 1, f"küçük ekranda açılan satır görünür kalır ({y0:.0f} → {y1:.0f}, üst {r[0]:.0f}, alt {r[1]:.0f})")
    pg.set_viewport_size({"width": 390, "height": 844})
    # yeniden açılışta ayar durur
    pg.evaluate("(async () => { saveState(); await flushSave?.(); })()") if pg.evaluate("typeof flushSave") == "function" else pg.evaluate("saveState()")
    pg.wait_for_timeout(300); a = pg.evaluate("JSON.stringify(state.settings.reminders)")
    check(a == pg.evaluate("JSON.stringify(normReminders(JSON.parse(JSON.stringify(state.settings.reminders))))"), "kayıt kendi doğrulamasından değişmeden geçer")
    # arama
    pg.evaluate("pfHome()"); pg.fill("#pfSearch", "su iç"); pg.wait_for_timeout(60); pg.click("#pfSearchRes [data-pf-hit]"); pg.wait_for_timeout(60)
    check(pg.evaluate("pfSec") == "rem" and vis(pg, R("water")), "aramadan Hatırlatmalar'a gidilir")
    # takviye listesi boş
    pg.evaluate("state.supplementList = []; renderAll(); renderProfile()"); pg.wait_for_timeout(40)
    check(pg.locator("#remBox .rem-row").count() == 3 and "Takviye listen boş" in pg.inner_text("#remBox"), "liste boşsa yol gösterir")
    pg.click("#remBox >> text=Takviye ekle"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.activeTab === 'nutrition' && suppEdit && !profileIsOpen()"), "Takviye ekle → Beslenme'deki takviye kartı")
    c.close()

    # ===== 3) İzin kapalı =====
    c, pg = page(b)
    pg.evaluate("window.__n.perm = 'denied'; openProfile('rem')"); pg.click(R("weigh") + " .t-sw"); pg.wait_for_function("!!uiDlg")
    check(pg.evaluate("remWarned") and "Bildirimler kapalı" in pg.inner_text("#uiDialog") if pg.locator("#uiDialog").count() else pg.evaluate("!!uiDlg"), "izin verilmezse nedeni söylenir")
    pg.evaluate("uiDialogDone(false)"); pg.wait_for_timeout(60)
    check(vis(pg, "#remDenied button") and pg.evaluate("state.settings.reminders.weigh.on"), "üstte uyarı kartı; seçim durur")
    pg.click(R("workout") + " .t-sw"); pg.wait_for_function("document.querySelector('#toastWrap').innerText.includes('Bildirimler kapalı')"); check(pg.evaluate("!uiDlg"), "aynı pencere her anahtarda yeniden çıkmaz")
    pg.click("#remDenied button"); check(pg.evaluate("window.__n.settings") == 1, "Ayarları aç → iPhone Ayarlar")
    pg.evaluate("window.__n.perm = 'granted'; document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_function("!document.querySelector('#remDenied').firstElementChild")
    check(len(pend(pg)) > 0, "izin verip dönünce kart gider, hatırlatmalar kurulur")
    c.close()
    # yedekten gelen açık ayar, izin hiç sorulmamış
    c, pg = page(b)
    pg.evaluate("state.settings.reminders = normReminders({ weigh: { on: true } }); openProfile()"); pg.wait_for_timeout(60)
    pg.wait_for_function("window.__n.asked === 1", timeout=4000)
    pg.click('[data-pf-open="rem"]'); pg.wait_for_timeout(250); check(pg.evaluate("window.__n.asked") == 1 and len(pend(pg)) > 0, "yedekten açık gelen hatırlatma ilk açılıştaki izinle kurulur, yeniden sorulmaz")
    c.close()

    # ===== 4) Program gönder =====
    c, pg = page(b)
    pg.evaluate("""() => { window.__s = []; window.__r = 'aborted'; window.saveTextFile = async (x, n, ti) => { window.__s.push([x, n, ti]); return window.__r; };
      state.workoutDays.push({ id: 'bos', name: 'Boş gün', exercises: [] }); state.workoutDays[1].name = '<img src=x onerror=window.__xss=1>'; switchTab('gym'); setGymView('program'); }""")
    pg.click("[data-prog-end] button >> nth=0")
    check(pg.locator("#progBody [data-prog-day]").count() == 4 and pg.inner_text("#progGoN") == "4 günü gönder", "boş gün listede yok, hepsi seçili")
    for i in range(4): pg.click(f'[data-prog-day="{i}"]')
    check(pg.is_disabled("#progGo") and pg.inner_text("#progGoN") == "Gün seç", "hiç gün seçilmezse gönderilemez")
    pg.click('[data-prog-day="0"]'); pg.click('[data-prog-day="1"]'); pg.click("#progGo"); pg.wait_for_timeout(60)
    s = pg.evaluate("window.__s"); j = json.loads(s[0][0])
    check(len(s) == 1 and len(j["days"]) == 2 and s[0][1] == "AYK-program-2026-12-23.aykprogram", "yalnız seçilen günler, doğru dosya adı: " + s[0][1])
    check(vis(pg, "#progBody"), "paylaşmaktan vazgeçince pencere ve seçim durur")
    pg.evaluate("window.__r = 'shared'"); pg.click("#progGo"); pg.wait_for_function("!document.querySelector('#programModal').classList.contains('flex')")
    check("Program hazır" in pg.inner_text("#toastWrap"), "gönderince pencere kapanır, bilgi çıkar")
    txt = s[0][0]

    # ===== 5) Program ekle =====
    n = pg.evaluate("state.workoutDays.length"); before = pg.evaluate("JSON.stringify(state.workoutDays)")
    pg.set_input_files("#progFile", {"name": "a.aykprogram", "mimeType": "application/octet-stream", "buffer": b"merhaba"}); pg.wait_for_function("!!uiDlg")
    check("AYK+ programı değil" in pg.evaluate("document.body.innerText") and pg.evaluate("state.workoutDays.length") == n, "başka dosya: nazik uyarı, hiçbir şey değişmez")
    pg.evaluate("uiDialogDone(true)")
    pg.set_input_files("#progFile", {"name": "a.aykprogram", "mimeType": "application/octet-stream", "buffer": txt.encode()}); pg.wait_for_selector("#programModal.flex")
    check("sona eklenir" in pg.inner_text("#progFoot") and "Barbell Bench Press" in pg.inner_text("#progBody"), "eklemeden önce içerik görünür")
    pg.evaluate("progAddGo(); progAddGo()"); pg.wait_for_timeout(60)
    check(pg.evaluate("state.workoutDays.length") == n + 2 and pg.evaluate("window.__xss") is None, "çift dokunma bir kez ekler; ad HTML olarak çalışmaz")
    check("2 gün eklendi" in pg.inner_text("#toastWrap") and pg.evaluate("state.gymView") == "program", "Programım'da kalınır, Geri al çıkar")
    pg.click("#toastWrap [data-undo] button"); pg.wait_for_timeout(80)
    check(pg.evaluate("JSON.stringify(state.workoutDays)") == before, "Geri al programı aynen geri getirir")

    # ===== 6) iPhone'da dosyaya dokununca =====
    give = "x => { window.__n.take = { type: '', program: x }; window.__n.entry({}); }"
    pg.evaluate("switchTab('nutrition'); openProfile()"); pg.evaluate(give, txt); pg.wait_for_selector("#programModal.flex")
    check(pg.evaluate("state.activeTab === 'gym' && state.gymView === 'program' && !profileIsOpen()"), "dosyaya dokununca ekleme penceresi açılır")
    pg.evaluate("closeModal('programModal')")
    pg.evaluate(give, "!"); pg.wait_for_function("!!uiDlg"); pg.evaluate("uiDialogDone(true)"); check(True, "okunamayan dosyada uyarı")
    pg.evaluate("void uiAsk({ title: 'x', dismissable: false })"); pg.evaluate(give, txt); pg.wait_for_timeout(120)
    check(pg.evaluate("!!uiDlg && !document.querySelector('#programModal').classList.contains('flex') && !!progPending"), "zorunlu soru açıkken dosya bekler")
    pg.evaluate("uiDialogDone(true); renderAll()"); pg.wait_for_selector("#programModal.flex", timeout=3000); check(True, "soru bitince dosya kendiliğinden açılır")
    pg.evaluate("closeModal('programModal')")
    # bekleyen dosya kullanıcının işini bölmez: Profil açıkken ya da yazarken açılmaz
    pg.evaluate("void uiAsk({ title: 'x', dismissable: false })"); pg.evaluate(give, txt); pg.wait_for_timeout(60); pg.evaluate("uiDialogDone(true); switchTab('progress'); openProfile('me')"); pg.wait_for_timeout(500)
    check(pg.evaluate("!!progPending && profileIsOpen() && state.activeTab === 'progress'"), "Profil açıkken bekler")
    pg.evaluate("closeProfile(); renderAll()"); pg.wait_for_selector("#programModal.flex", timeout=3000); pg.evaluate("closeModal('programModal')")
    pg.evaluate("openExSheet(0)"); pg.evaluate("void uiAsk({ title: 'x', dismissable: false })"); pg.evaluate(give, txt); pg.wait_for_timeout(60); pg.evaluate("uiDialogDone(true)"); pg.wait_for_timeout(450)
    check(pg.evaluate("!!progPending"), "açık pencere kapatılmaz"); pg.evaluate("closeModal('exSheet')"); pg.wait_for_selector("#programModal.flex", timeout=3000); check(True, "o pencere kapanınca hemen açılır"); pg.evaluate("closeModal('programModal')")
    # süren antrenman: gün değişmez, işaretler durur
    pg.evaluate("setGymView('today'); state.activeWorkoutDayIdx = 0; startWorkout(); toggleSetDone(0, 0)"); i0 = pg.evaluate("state.activeWorkoutDayIdx")
    pg.evaluate(give, txt); pg.wait_for_selector("#programModal.flex"); pg.click("#progGo"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.activeWorkoutDayIdx") == i0 and pg.evaluate("activeDay().exercises[0].sets[0].done") is True and pg.evaluate("!!state.gymActive"), "süren antrenman bozulmaz")
    c.close()

    # ===== 7) Yapılış adımları =====
    c, pg = page(b, native=False)
    pg.evaluate("switchTab('gym'); setGymView('program'); openExSheet(0)")
    btn = "#exSheet [data-ex-guide] button"
    check("Nasıl yapılır" in pg.inner_text(btn) and not vis(pg, "#exSheet [data-ex-guide] li"), "hareket penceresinde kapalı satır")
    pg.click(btn); pg.wait_for_timeout(80)
    check(vis(pg, "#exSheet [data-ex-guide] li") and "Dikkat:" in pg.inner_text("#exSheet [data-ex-guide]") and pg.get_attribute(btn, "aria-expanded") == "true", "dokununca adımlar yerinde açılır")
    pg.click(btn); pg.wait_for_timeout(60); check(not vis(pg, "#exSheet [data-ex-guide] li"), "yeniden dokununca kapanır")
    pg.evaluate("closeModal('exSheet'); activeDay().exercises[0].name = 'Benim <b>özel</b> hareketim'; renderAll(); openExSheet(0)")
    check(pg.locator("#exSheet [data-ex-guide]").count() == 0, "özel harekette adım satırı yok")
    pg.evaluate("closeModal('exSheet'); setGymView('library'); selectMuscle('Göğüs')"); pg.wait_for_timeout(60)
    name = pg.inner_text("[data-lib-row] >> nth=0 >> .text-\\[15px\\]"); pg.click("[data-lib-row] >> nth=0 >> [data-lib-open]"); pg.wait_for_selector("#exInfoModal.flex")
    check(pg.inner_text("#exInfoTitle") == name and "Ana kas" in pg.inner_text("#exInfoBody") and vis(pg, "#exInfoBody li"), "listede dokununca bilgi penceresi: " + name)
    f0 = pg.evaluate("isFavExercise(exInfoName)"); pg.click("#exInfoFav"); check(pg.evaluate("isFavExercise(exInfoName)") != f0 and pg.get_attribute("#exInfoFav", "aria-pressed") == str(not f0).lower(), "yıldız pencerede de çalışır")
    pg.click("#exInfoFoot button >> nth=1"); pg.wait_for_selector("#exerciseModal.flex")
    check(not pg.evaluate("document.querySelector('#exInfoModal').classList.contains('flex')") and pg.evaluate("document.querySelector('#exName').value") != "", "Programa ekle → hareket ekleme penceresi")
    # v98: ekleneceği gün pencerede seçilir
    D = "() => state.workoutDays.map(d => d.exercises.length)"; n0 = pg.evaluate(D); act = pg.evaluate("state.activeWorkoutDayIdx"); oth = (act + 1) % len(n0)
    check(pg.locator("#exDays button").count() == len(n0) and pg.get_attribute(f"#exDays button >> nth={act}", "aria-pressed") == "true" and pg.evaluate("[...document.querySelectorAll('#exDays button')].every(b => b.offsetHeight >= 44)"), "Hangi güne?: bütün günler, açık gün seçili, 44 px")
    pg.click(f"#exDays button >> nth={oth}"); pg.click("#exerciseModal >> text=Kaydet"); pg.wait_for_timeout(120)
    n1 = pg.evaluate(D); check([b - a for a, b in zip(n0, n1)] == [int(i == oth) for i in range(len(n0))] and pg.evaluate("state.activeWorkoutDayIdx") == act, "hareket yalnız seçilen güne eklendi, açık gün değişmedi")
    check(pg.evaluate("state.workoutDays[%d].name" % oth) in pg.inner_text("#toastWrap"), "bildirim hangi güne eklendiğini söyler")
    pg.evaluate("openExerciseModal({ name: 'Deneme', kind: 'weight' })"); check(pg.get_attribute(f"#exDays button >> nth={act}", "aria-pressed") == "true", "sonraki eklemede yine açık gün seçili")
    pg.click("#exerciseModal >> text=Kaydet"); pg.wait_for_timeout(80); check(pg.evaluate(D)[act] == n1[act] + 1, "seçim değişmezse açık güne eklenir")
    pg.evaluate("openEditExercise(0)"); check(not vis(pg, "#exDayBox"), "düzenlerken gün sorulmaz")
    pg.evaluate("closeModal('exerciseModal'); window.__wd = state.workoutDays; state.workoutDays = [state.workoutDays[state.activeWorkoutDayIdx]]; state.activeWorkoutDayIdx = 0; openExerciseModal({ name: 'x', kind: 'weight' })")
    check(not vis(pg, "#exDayBox"), "tek gün varsa sorulmaz"); pg.evaluate("i => { closeModal('exerciseModal'); state.workoutDays = window.__wd; state.activeWorkoutDayIdx = i; }", act); pg.evaluate("openExerciseModal({ name: 'x', kind: 'weight' })")
    pg.evaluate("closeModal('exerciseModal'); openExInfo('Koşu Bandı <i>x</i>')")
    check(pg.locator("#exInfoBody li").count() == 0 and pg.locator("#exInfoBody i").count() == 0 and "other" not in pg.inner_text("#exInfoBody"), "rehbersiz harekette adım bölümü yok, ad HTML olmaz")
    pg.evaluate("openExInfo('Kendiadımverdiğimboşluksuzçokuzunbirhareketadıdırbu')")
    check("other" not in pg.inner_text("#exInfoBody") and pg.evaluate("(() => { const a = document.querySelector('#exInfoTitle').getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(document.querySelector('#exInfoTitle')); return r.getBoundingClientRect().right <= a.right + 1; })()"), "tanınmayan kasta 'other' yazmaz, uzun ad yıldıza binmez")
    check(pg.evaluate("Object.keys(EX_GUIDE).filter(n => { openExInfo(n); return !document.querySelector('#exInfoBody li') || !document.querySelector('#exInfoBody dd').textContent.trim(); }).length") == 0, "187 hareketin hepsinde pencere dolu açılır")
    # İngilizce: yeni ekranlarda Türkçe kalmaz
    pg.evaluate("closeModal('exInfoModal'); setLang('en'); openExInfo('Barbell Bench Press')")
    check("Main muscle" in pg.inner_text("#exInfoBody") and "Add to program" in pg.inner_text("#exInfoFoot"), "bilgi penceresi İngilizce")
    pg.evaluate("closeModal('exInfoModal'); setGymView('program'); openProgSend()")
    check(pg.inner_text("#progGoN").startswith("Send ") and "Choose the days" in pg.inner_text("#progBody"), "gönderme penceresi İngilizce")
    c.close()
    c, pg = page(b, locale="en-GB"); pg.evaluate("setLang('en'); state.settings.reminders = normReminders({ water: { on: true }, am: { on: true } }); openProfile('rem')"); pg.wait_for_timeout(80)
    x = pg.inner_text("#remBox"); check("Morning supplements" in x and not any(ch in x for ch in "ğışİŞĞ"), "hatırlatma ekranı İngilizce")
    c.close()

    # ===== 8) Eski yazı yolları kalmadı =====
    src = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
    check("iPhone Ayarlar → AYK+" not in src and "iPhone Settings → AYK+" not in src, "eski ayar yolu yazısı kalmadı")
    b.close()
finally:
    srv.kill()
check(not errs, "sayfa hatası yok " + str(errs[:2]))
print("SONUÇ:", "BAŞARILI" if not fails else f"{len(fails)} HATA: {fails}")
sys.exit(1 if fails else 0)
