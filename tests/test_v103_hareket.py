# v103: hareket ve dokunma düzeltmeleri, ANİMASYONLAR AÇIK. Hızlı dokunuşlar doğru yere gider (miktar, silme, kapanan pencere),
# pencere / bildirim / bölümlü seçim artık bırakmaz, sürüklerken yer açılır, gün düğmesi görünür kalır, süre bitince +15 çalışır.
import http.server, threading, functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from ortak_tohum import TEST_INIT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8882), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
INIT = re.sub(r"AYK_NO_ANIM\s*=\s*true", "AYK_NO_ANIM = false", TEST_INIT)
assert INIT != TEST_INIT

def center(pg, sel):
    r = pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
    return r
LEFT = "[document.querySelectorAll('.ayk-out').length, document.querySelectorAll('body > [aria-hidden=true][inert]').length, document.querySelectorAll('.ayk-segbg, .ayk-line, .ayk-host').length, animOuts.size]"

with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", service_workers="block", has_touch=True)
    c.add_init_script(INIT)
    pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8882/index.html"); pg.wait_for_function("window.aykBooted === true"); pg.wait_for_selector("#splash", state="detached")
    check(pg.evaluate("animOK()"), "animasyonlar açık")

    # 1) aynı noktaya üç hızlı "+" : üçü de aynı düğmeye gider
    pg.evaluate("switchTab('nutrition'); setNutriView('today'); state.dayPlan = null; renderAll()")
    i = pg.evaluate("(() => { const i = dayMeals().findIndex(m => !m.done && m.items.length > 1); openEditMeals.add(dayMeals()[i].id); renderAll(); const el = document.querySelector(`[data-today-meal=\"${i}\"]`); window.scrollTo(0, el.getBoundingClientRect().top + scrollY - 200); return i; })()")
    pg.wait_for_timeout(300)
    btn = f'#todayMeals button[onclick="dayChangeAmount({i}, 0, 1)"]'
    if not pg.locator(btn).count(): btn = f'#todayMeals button[onclick^="dayChangeAmount({i},"][onclick$=" 1)"]'
    x, y = center(pg, btn)
    a0 = pg.evaluate(f"[effAmount(dayMeals()[{i}].items[0]), num(getFoodDB()[dayMeals()[{i}].items[0].foodId].step, 1)]")
    for _ in range(3): pg.mouse.click(x, y); pg.wait_for_timeout(90)
    a1 = pg.evaluate(f"effAmount(dayMeals()[{i}].items[0])")
    check(abs(a1 - a0[0] - 3 * a0[1]) < 0.11, f"1) üç hızlı + üç adım artırdı ({a0[0]} → {a1})")
    check(pg.locator("#dayDiffBanner").count() == 1 and abs(center(pg, btn)[1] - y) < 2, "1) üstte kart açıldı ama düğme yerinde kaldı")

    # 2) 60 ms arayla iki silme: doğru iki satır gider, kopya kalmaz
    ids = pg.evaluate(f"dayMeals()[{i}].items.map(x => x.foodId)")
    pg.evaluate(f"""() => new Promise(r => {{ const go = n => document.querySelectorAll('#todayMeals [data-today-meal="{i}"] button[onclick^="dayRemoveItem"]')[n].click(); go(0); setTimeout(() => {{ go(0); r(); }}, 60); }})""")
    check(pg.evaluate(f"dayMeals()[{i}].items.map(x => x.foodId)") == ids[2:], "2) hızlı iki silme doğru iki satırı sildi")
    pg.wait_for_timeout(350)
    check(pg.evaluate(LEFT) == [0, 0, 0, 0], "2) artık kalmadı")

    # 3) pencere: altı hızlı aç / kapa, art arda iki pencere, çekerken karartma
    pg.evaluate("switchTab('gym'); startWorkout()")
    for _ in range(6): pg.evaluate("openExSheet(0)"); pg.wait_for_timeout(40); pg.evaluate("closeModal('exSheet')"); pg.wait_for_timeout(30)
    pg.evaluate("openExSheet(0)"); pg.wait_for_timeout(450)
    st = pg.evaluate("(() => { const m = $('exSheet'), s = m.firstElementChild; return [m.classList.contains('hidden'), m.classList.contains('ayk-out'), m.inert, Math.round(s.getBoundingClientRect().bottom), getComputedStyle(m, '::before').opacity]; })()")
    check(st == [False, False, False, 844, "1"], f"3) hızlı aç / kapa sonunda pencere tam açık ({st})")
    sc = pg.evaluate("[getComputedStyle($('exSheet')).backgroundColor, getComputedStyle($('exSheet'), '::before').backgroundColor]")
    check(sc[0] == "rgba(0, 0, 0, 0)" and sc[1].startswith("rgba(") and not sc[1].endswith(", 0)"), f"3) karartma ayrı katmanda ({sc})")
    pg.evaluate("closeModal('exSheet'); openModal('calModal')"); pg.wait_for_timeout(420)
    check(pg.evaluate(LEFT)[0] == 0 and pg.is_visible("#calModal"), "3) art arda iki pencerede artık yok")
    # kapanan pencerenin üstüne ikinci hızlı dokunuş alttakine geçmez; sonra geçer
    pg.evaluate("window.__n = 0; document.addEventListener('click', e => { if (!e.target.closest('#calModal')) window.__n++; })")
    x, y = center(pg, "#calModal [onclick*=closeModal]")
    pg.mouse.click(x, y); pg.wait_for_timeout(60); pg.mouse.click(x, y)
    n = pg.evaluate("window.__n"); pg.wait_for_timeout(350); pg.mouse.click(195, 30)
    check(n == 0 and pg.evaluate("window.__n") == 1, "3) çift dokunuş alttaki düğmeye geçmedi, sonraki dokunuş çalıştı")

    # 4) bildirimler: pencere açılınca yer değiştirir, biri gidince diğeri kayar, hepsi temizlenir
    pg.evaluate("toast('bir', 'ok', { label: 'Geri al', fn: () => {} }); toast('iki')"); pg.wait_for_timeout(250)
    y0 = pg.evaluate("[...$('toastWrap').children].map(e => Math.round(e.getBoundingClientRect().top))")
    pg.evaluate("$('toastWrap').querySelector('button').click()"); pg.wait_for_timeout(170)
    check(pg.locator("#toastWrap .toast").count() == 1, "4) Geri al'a basılan bildirim gitti")
    pg.evaluate("openExSheet(0)")
    check(pg.evaluate("$('toastWrap').classList.contains('toast-top')"), "4) pencere açılınca bildirim üste geçti")
    pg.evaluate("closeModal('exSheet')"); pg.wait_for_timeout(400)

    # 5) süre bitince: yazı okunur (zemin aynı), −15 kapalı, +15 yeni süre başlatır
    pg.evaluate("startTimer(60, 'Dinlenme')"); bg0 = pg.evaluate("getComputedStyle($('restPillInner')).backgroundColor")
    pg.evaluate("timer.endAt = Date.now() - 10; finishTimer()"); pg.wait_for_timeout(300)
    check(pg.evaluate("getComputedStyle($('restPillInner')).backgroundColor") == bg0 and pg.evaluate("$('restMinus').disabled"), "5) bitince zemin boyanmıyor, −15 kapalı")
    pg.click('#restPill button[onclick="adjustTimer(15)"]')
    check(pg.evaluate("timer.running && Math.round((timer.endAt - Date.now()) / 1000)") == 15 and not pg.evaluate("$('restMinus').disabled"), "5) +15 yeni süre başlattı")
    pg.wait_for_timeout(4700 - 300)
    check(pg.evaluate("timer.running") and pg.is_visible("#restPill"), "5) eski bitişin zamanlayıcısı yeni süreyi kapatmadı")
    pg.evaluate("stopTimer()"); pg.wait_for_timeout(250)
    check(pg.locator("#restPill").count() == 1 and pg.evaluate(LEFT) == [0, 0, 0, 0], "5) çubuğun kopyası kalmadı")

    # 6) ilk kilo yazılınca set satırları kaymaz
    k = pg.evaluate("(() => { const ex = activeDay().exercises[0]; ex.sets.forEach(s => { s.kg = 0; s.done = false; }); renderAll(); return Math.round(document.querySelector('[data-set-row=\"0-0\"]').getBoundingClientRect().top); })()")
    pg.evaluate("updateSetData(0, 0, 'kg', '60')")
    check(abs(pg.evaluate("Math.round(document.querySelector('[data-set-row=\"0-0\"]').getBoundingClientRect().top)") - k) <= 1, "6) ilk kiloda satırlar yerinde")

    # 7) gün düğmeleri: seçilen gün ekranda kalır, yeniden çizimde kaymaz
    pg.evaluate("""() => { state.gymActive = false; const d = clone(state.workoutDays[0]); d.exercises = d.exercises.slice(0, 5); d.exercises.forEach(e => { delete e.ss; });
      state.workoutDays = [1, 2, 3, 4, 5].map(n => { const x = clone(d); x.id = 'g' + n; x.name = n + '. GÜN: Deneme'; return x; }); state.activeWorkoutDayIdx = 0; state.workoutStartedAt = 0; setGymView('program'); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("selectWorkoutDay(3)"); pg.wait_for_timeout(700)
    r = pg.evaluate("(() => { const r = document.querySelector('[data-day-chip=\"3\"]').getBoundingClientRect(); return [r.left, r.right]; })()")
    check(r[0] >= 0 and r[1] <= 390, f"7) seçilen gün ekranda ({r})")
    pg.evaluate("renderAll()")
    check(abs(pg.evaluate("document.querySelector('[data-day-chip=\"3\"]').getBoundingClientRect().left") - r[0]) < 1, "7) yeniden çizimde satır başa sarmadı")

    # 8) sürükleme: diğerleri yer açar, bırakınca doğru sıra, stil kalmaz
    pg.evaluate("document.querySelector('#progExList').scrollIntoView(); window.scrollBy(0, -160)"); pg.wait_for_timeout(100)
    names = pg.evaluate("activeDay().exercises.map(e => e.name)")
    x, y = center(pg, '#progExList [data-ex-row="0"] .drag-handle'); x2, y2 = center(pg, '#progExList [data-ex-row="2"] .drag-handle')
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, (y + y2) / 2, steps=4); pg.mouse.move(x, y2, steps=4); pg.wait_for_timeout(280)
    tr = pg.evaluate("[1, 2, 3].map(i => Math.round(new DOMMatrix(getComputedStyle(document.querySelector(`#progExList [data-ex-row=\"${i}\"]`)).transform).m42))")
    check(tr[0] < -40 and tr[1] < -40 and tr[2] == 0, f"8) arada kalan satırlar yer açtı ({tr})")
    pg.mouse.up(); pg.wait_for_timeout(350)
    check(pg.evaluate("activeDay().exercises.map(e => e.name)") == names[1:3] + names[:1] + names[3:], "8) yeni sıra doğru")
    check(pg.evaluate("[...document.querySelectorAll('#progExList [data-ex-row]')].every(r => !r.style.transform && !r.style.position && !r.style.transition)"), "8) satırlarda stil kalmadı")

    # 9) esneme: her tutuş "Nefes al" ile başlar
    pg.evaluate("""() => { state.mobilityRoutine.routines.push({ id: 'mr_h', name: 'H', items: [{ id: 'h1', name: 'Pigeon Pose', type: 'static', region: 'hip', sets: 1, mode: 'time', reps: 10, sec: 30, sides: 2, done: false }] });
      switchTab('mobility'); mobSesStart('mr_h'); mobT.t0 = Date.now() - 6500; mobT.endAt = Date.now() - 5; mobTimerTick(); }""")
    s1 = pg.evaluate("[mobT.phase, $('mobTBreath').textContent, Date.now() - mobT.t0 < 400]")
    check(s1 == ["work", "Nefes al", True], f"9) tutuş nefes alarak başladı ({s1})")
    pg.evaluate("mobTimerClose(); mobBack && 0"); pg.wait_for_timeout(300)
    check(pg.evaluate("$('mobTimer').innerHTML") == "" and pg.evaluate(LEFT) == [0, 0, 0, 0], "9) seans kapanınca temiz")

    # 10) bölümlü seçim: zemin kayar, artık kalmaz
    pg.evaluate("switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)"); pg.wait_for_timeout(250)
    pg.locator("#nvToday .n-seg button:not(.on), #tabNutrition .n-seg button:not(.on)").first.click()
    g = pg.locator(".ayk-segbg").count(); pg.wait_for_timeout(320)
    check(g == 1 and pg.evaluate(LEFT)[2] == 0, "10) seçili zemin kaydı, artık yok")

    # 10b) kutuda görünen tekrar kaydedilir (geçen sefer 110×8, programda 6)
    KUR = """() => { state.gymActive = false; switchTab('gym'); const ex = state.workoutDays[0].exercises[0]; state.activeWorkoutDayIdx = 0; ex.kind = 'weight'; delete ex.ss; delete ex.levels;
      ex.sets = [0, 1, 2].map(i => ({ id: 'rs' + i, kg: 0, reps: 6, done: false, target: '6-8' }));
      state.exerciseHistory[exKey(ex.name)] = [{ ts: Date.now() - 5 * 864e5, name: ex.name, kind: 'weight', sets: [{ kg: 110, reps: 8 }, { kg: 110, reps: 8 }, { kg: 110, reps: 7 }] }]; startWorkout(); }"""
    GOR = "[0, 1, 2].map(i => { const e = document.querySelector(`#gymRoot [data-fk=\"w-0-${i}-reps\"]`); return +(e.value || e.placeholder); })"
    KAY = "activeDay().exercises[0].sets.map(s => s.reps)"
    def yaz(f, v): pg.fill(f'#gymRoot [data-fk="w-0-0-{f}"]', v); pg.evaluate("document.activeElement.blur()")
    pg.evaluate(KUR); check(pg.evaluate(GOR) == [8, 8, 7], "10b) silik tekrarlar geçen seferden")
    yaz("kg", "112,5"); g = pg.evaluate(GOR); pg.evaluate("toggleSetDone(0, 0); toggleSetDone(0, 1); toggleSetDone(0, 2)")
    check(g == [8, 8, 7] and pg.evaluate(KAY) == g, f"10b) kilo yazılınca görünen tekrar kaydedildi ({g} → {pg.evaluate(KAY)})")
    pg.evaluate(KUR); yaz("reps", "6"); g = pg.evaluate(GOR); pg.evaluate("toggleSetDone(0, 0)")
    check(g[0] == 6 and pg.evaluate(KAY)[0] == 6 and pg.evaluate("activeDay().exercises[0].sets[0].kg") == 110, "10b) elle yazılan 6, programdakiyle aynı olsa da kalır")
    pg.evaluate(KUR); yaz("kg", "0"); g = pg.evaluate(GOR); pg.evaluate("toggleSetDone(0, 0)")
    check(pg.evaluate(KAY)[0] == g[0], f"10b) elle 0 kg yazılınca da görünen kaydedildi ({g[0]})")
    pg.evaluate("stopTimer(); effAskClose(); exitActiveWorkout()"); pg.wait_for_timeout(300)

    # 10b2) ayar anahtarı: hemen ikinci dokunuş geri açar (koruma yalnız yer değiştiren düğmeler için), yazısına dokununca da
    pg.evaluate("openProfile()"); pg.wait_for_timeout(400)
    for sel, ad in (("#setAnim", "anahtar"), ("label:has(#setSplash) span span", "anahtarın yazısı")):
        pg.locator(sel).first.scroll_into_view_if_needed(); pg.wait_for_timeout(100); x, y = center(pg, sel)
        key = "anim" if sel == "#setAnim" else "splash"
        pg.mouse.click(x, y); pg.wait_for_timeout(90); off = pg.evaluate(f"state.settings.{key}")
        pg.mouse.click(x, y); pg.wait_for_timeout(90); on = pg.evaluate(f"state.settings.{key}")
        check(off is False and on is True, f"10b2) {ad}: hızlı kapat / aç ({off}, {on})")
    pg.evaluate("closeProfile()"); pg.wait_for_timeout(400)
    # 10b3) sayı sayarken ilk karenin saati geride olsa da eksiye düşmez (ana ekran ve ay özeti aynı hesap)
    neg = pg.evaluate("""() => { const d = document.createElement('div'); d.id = '__say'; d.textContent = '1412'; document.body.append(d); const o = window.requestAnimationFrame, q = []; window.requestAnimationFrame = f => q.push(f);
      countTo(d, 0, 1412, v => String(Math.round(v))); const n = performance.now(); q.shift()(n - 25); const a = d.textContent; window.requestAnimationFrame = o; cancelAnimationFrame(animNums.__say.raf); delete animNums.__say; d.remove(); return a; }""")
    check(neg == "0", f"10b3) sayı eksiden başlamaz ({neg})")

    # 10c) silme düğmesine çift dokunuş yalnız bir kayıt siler
    pg.evaluate("switchTab('nutrition'); state.dayPlan = null; setNutriView('today')")
    i = pg.evaluate("(() => { const i = dayMeals().findIndex(m => m.items.length > 2); openEditMeals.add(dayMeals()[i].id); renderAll(); const b = document.querySelector(`[data-today-meal=\"${i}\"] button[onclick^=dayRemoveItem]`); scrollBy(0, b.getBoundingClientRect().top - 400); return i; })()"); pg.wait_for_timeout(500)
    n = pg.evaluate(f"dayMeals()[{i}].items.length"); x, y = center(pg, f'[data-today-meal="{i}"] button[onclick^=dayRemoveItem]')
    pg.mouse.click(x, y); pg.wait_for_timeout(110); pg.mouse.click(x, y); pg.wait_for_timeout(60)
    check(pg.evaluate(f"dayMeals()[{i}].items.length") == n - 1, "10c) çift dokunuş tek besin sildi")
    pg.evaluate("doUndo()"); check(pg.evaluate(f"dayMeals()[{i}].items.length") == n, "10c) Geri al hepsini getirdi"); pg.wait_for_timeout(400)

    # 11) "Menü / Yenen" değişince hedef parlaması oynamaz; yenen hedefe ulaşınca oynar
    r = pg.evaluate("""() => { const dur = () => document.getElementById('proBar').getAnimations().map(a => a.effect.getTiming().duration);
      state.settings.macroView = 'eaten'; animMacroBar('pro', 10, 150); state.settings.macroView = 'plan'; animMacroBar('pro', 160, 150); const a = dur().includes(900);
      state.settings.macroView = 'eaten'; animMacroBar('pro', 140, 150); animMacroBar('pro', 155, 150); return [a, dur().includes(900)]; }""")
    check(r == [False, True], f"11) parlama yalnız yenince ({r})")

    # 12) ayar kapalıyken hiçbir hareket yok
    pg.wait_for_timeout(1100)
    pg.evaluate("state.settings.anim = false; renderAll(); syncAnimClass(); toast('sessiz'); openExSheet(0)")
    an = pg.evaluate("document.getAnimations().map(a => (a.animationName || a.transitionProperty || 'js') + ' ' + (a.effect.target.id || a.effect.target.className))")
    check(an == [], f"12) animasyon kapalı: bildirim ve pencere hareketsiz ({an})")
    pg.evaluate("closeModal('exSheet')")
    check(pg.evaluate(LEFT) == [0, 0, 0, 0], "12) kapalıyken anında kapandı")
    check(not errs, f"sayfa hatası yok {errs}")
    c.close(); b.close()
srv.shutdown()
print("SONUC:", "hepsi geçti" if not fails else f"{len(fails)} HATA"); sys.exit(1 if fails else 0)
