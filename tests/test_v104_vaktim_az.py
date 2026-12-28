# v104: "Bugün vaktim az": antrenman kısalır, program hiçbir yolda bozulmaz
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOT = os.environ.get("AYK_SHOT")
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8885'], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + str(label))
    if not cond: fails.append(label)
KUR = """() => { const W = (n, c, r, kg, rest, o) => ({ name: n, kind: 'weight', targetInfo: c + 'x' + r, note: '', rest, sets: Array.from({ length: c }, () => ({ kg, reps: 10, target: r, done: false })), ...(o || {}) });
  const d = (id, name, exercises) => ({ id, name, exercises });
  state.workoutDays = [d('g1', '1. GÜN: Üst', [W('Barbell Bench Press', 3, '6–8', 75, 150), W('Lat Pulldown', 4, '8–12', 60, 120), W('Incline Dumbbell Press', 3, '8–12', 28, 120), W('Seated Cable Row', 3, '8–12', 55, 120),
    W('Cable Lateral Raise', 4, '12–15', 7.5, 75, { ss: 'aa' }), W('Face Pull', 3, '12–15', 20, 75, { ss: 'aa' }), W('Overhead Cable Triceps Extension', 3, '10–15', 20, 75), W('Preacher Curl', 3, '10–12', 25, 75), W('Triceps Rope Pushdown', 2, '10–15', 25, 75)]),
    d('g2', '2. GÜN: Kısa', [W('Squat', 3, '5', 100, 120)]) ];
  state.workoutLogs = []; state.exerciseHistory = {}; state.activeWorkoutDayIdx = 0; state.gymView = 'today'; state.gymActive = false; state.workoutStartedAt = 0; switchTab('gym'); renderAll();
  // kimlik ve kayıt sırasında eklenen alanlar dışında programın hâli
  window.hal = i => JSON.stringify(state.workoutDays[i || 0].exercises.map(e => [e.name, e.kind, e.targetInfo, e.rest, !!e.ss, e.sets.map(s => [s.kg, s.reps, s.target, !!s.done, s.id])]));
  window.temiz = i => { const x = state.workoutDays[i || 0]; return !x.trim && !x.swaps && x.exercises.every(e => e.tr === undefined && e.sw === undefined); }; }"""
try:
  with sync_playwright() as p:
    b = getattr(p, "webkit" if "--webkit" in sys.argv else "chromium").launch()
    def ac(lang="tr", w=390, tema="dark"):
        cx = b.new_context(viewport={"width": w, "height": 844}, locale="tr-TR", has_touch=True, color_scheme=tema); cx.add_init_script(TEST_INIT)
        pg = cx.new_page(); pg.set_default_timeout(6000); pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("http://127.0.0.1:8885/index.html"); pg.wait_for_function("window.aykBooted === true")
        if lang != "tr": pg.evaluate("l => setLang(l)", lang)
        pg.evaluate(KUR); return pg
    pg = ac(); ev = pg.evaluate
    hal0 = ev("hal()"); m0 = ev("estimateMinutes(activeDay())")
    check(m0 > 50 and pg.locator("[data-trim-open]").count() == 1, "uzun günde düğme var (~%s dk)" % m0)
    ev("selectWorkoutDay(1)"); check(ev("estimateMinutes(activeDay())") <= 30 and pg.locator("[data-trim-open]").count() == 0, "zaten kısa günde düğme yok"); ev("selectWorkoutDay(0)")
    # plan
    for T in (45, 30):
        r = ev("T => { const l = trimPlan(activeDay(), T); return { s: trimSum(l), l: l.map(x => [x.ex.name, x.n, x.to]) } }", T)
        print(T, json.dumps(r, ensure_ascii=False)); check(r["s"]["min"] <= T and r["l"][0][2] >= 2, "%s dakikaya sığıyor, ilk hareket kalıyor" % T)
        s = {n: (a, c) for n, a, c in r["l"]}; check((s["Cable Lateral Raise"][1] == 0) == (s["Face Pull"][1] == 0), "süperset birlikte kalır / atlanır")
        check(all(s[n][1] == s[n][0] for n in ("Barbell Bench Press", "Lat Pulldown")) if T == 45 else s["Triceps Rope Pushdown"][1] == 0, "önce küçük hareketler azalır")
    # v104 spor denetimi: baştaki koşu, süperset süresi, büyük kasın son hareketi, Türkçe ad
    PL = "([l, T]) => { const X = l.map(([n, c, rest, ss, m]) => ({ name: n, kind: m === 'k' ? 'cardio' : 'weight', rest, muscle: m === 'k' ? undefined : m, ...(ss ? { ss } : {}), sets: m === 'k' ? [{ min: c }] : Array.from({ length: c }, () => ({ kg: 20, reps: 8 })) })); return { m: estimateMinutes({ exercises: X }), p: Object.fromEntries(trimPlan({ exercises: X }, T).map(r => [r.ex.name, r.to])) }; }"
    G, S, O, A = "Göğüs", "Sırt", "Ön Bacak", "Arka Bacak & Kalça"
    r = ev(PL, [[["Koşu", 30, 0, "", "k"], ["Squat", 3, 150, "", O], ["Bench Press", 3, 120, "", G], ["Lat Pulldown", 3, 90, "", S]], 30])["p"]; check(r["Koşu"] == 0 and r["Squat"] > 1 and r["Bench Press"] > 1, "baştaki uzun koşu gider, ağırlıklar kalır %s" % r)
    r = ev(PL, [[["Isınma koşusu", 5, 0, "", "k"], ["Hanging Leg Raise", 3, 90, "", "Karın"], ["Barbell Row", 4, 150, "", S], ["Bench Press", 4, 150, "", G], ["Curl", 4, 90, "", "Biceps"]], 30])["p"]; check(r["Isınma koşusu"] == 1 and r["Barbell Row"] > 1 and r["Bench Press"] > 1 and r["Hanging Leg Raise"] == 0, "kısa ısınma kalır, ilk çok eklemli korunur %s" % r)
    r = ev(PL, [[["Bench Press", 4, 120, "a", G], ["Barbell Row", 4, 120, "a", S], ["Curl", 3, 60, "b", "Biceps"], ["Skullcrusher", 3, 60, "b", "Triceps"]], 45]); check(r["m"] == 20 or r["m"] == 25, "süperset turunda tek dinlenme sayılır (~%s dk)" % r["m"])
    r = ev(PL, [[["Squat", 4, 150, "", O], ["Leg Press", 4, 120, "", O], ["Lunge", 3, 90, "", O], ["Lying Leg Curl", 3, 90, "", A], ["Seated Leg Curl", 3, 90, "", A], ["Calf Raise", 3, 60, "", "Kalf"]], 30])["p"]; check(r["Squat"] > 1 and (r["Lying Leg Curl"] > 1 or r["Seated Leg Curl"] > 1), "arka bacak tamamen düşmez %s" % r)
    check(ev("['Göğüs İtiş', 'Çekiş', 'French Press', 'Sissy Squat', 'Triceps İtiş'].map(n => trimBig({ name: n, kind: 'weight' }))") == [True, True, False, False, False], "Türkçe adlar ve tek eklemli istisnalar")
    check(ev("hal()") == hal0, "önizleme hiçbir şeyi değiştirmez")
    # uygula
    pg.locator("[data-trim-open]").tap(); check(pg.locator("#exSheet").is_visible() and "45" in pg.inner_text("[data-trim-go]"), "pencere açıldı")
    if SHOT: pg.screenshot(path=SHOT + "/az-pencere.png")
    pg.locator("[data-trim-min='30']").tap(); check("30" in pg.inner_text("[data-trim-go]"), "30 seçildi"); pg.locator("[data-trim-min='45']").tap(); pg.locator("[data-trim-go]").tap()
    check(ev("estimateMinutes(activeDay())") <= 45 and pg.locator("[data-trim]").count() == 1 and pg.locator("[data-trim-open]").count() == 0, "kısaldı: " + pg.inner_text("[data-trim]").replace("\n", " · "))
    if SHOT: pg.screenshot(path=SHOT + "/az-bugun.png")
    kisa = ev("hal()"); check(kisa != hal0, "bugünkü liste kısa")
    check(json.loads(ev("JSON.stringify(progPack([state.workoutDays[0]]).days[0].ex.map(e => [e.n, e.s]))")) == [[e[0], len(e[5])] for e in json.loads(hal0)], "gönderilen program tam")
    check(ev("yzDayText(state.workoutDays[0]).split('\\n').length") == 10 and ev("hal()") == kisa, "yapay zekâya giden program tam; bugünkü değişmedi")
    ev("(() => { const s = normalizeState(JSON.parse(JSON.stringify(state))); state.workoutDays = s.workoutDays; renderAll(); })()"); check(ev("hal()") == kisa and ev("!!activeDay().trim"), "kayıttan okununca aynı")
    pg.locator("[data-trim-back]").tap(); check(ev("hal()") == hal0 and ev("temiz()"), "Tam hâline dön: program harfi harfine aynı")
    pg.get_by_text("Geri al", exact=True).first.tap(); check(ev("hal()") == kisa and ev("!!activeDay().trim"), "Geri al: yine kısa")
    # antrenman: kilo değişir, set eklenir, hareket değiştirilir; bitince program tam döner
    ev("startWorkout()"); check(pg.locator("[data-trim]").count() == 1 and pg.locator("[data-trim-chip]").count() >= 1, "antrenmanda şerit ve etiket: " + pg.locator("[data-trim-chip]").first.inner_text())
    if SHOT: pg.screenshot(path=SHOT + "/az-antrenman.png")
    r = ev("""() => { const d = activeDay(), c = d.trim.cut[0], i = d.exercises.findIndex(e => e.tr === c.p), ex = d.exercises[i], n = ex.sets.length, was = c.s[0].id;
      const kg0 = ex.sets[0].kg; ex.sets[0].kg = kg0 + 5; woCarry(ex, 0, kg0, []); addSetToExercise(i); const add = ex.sets.length === n + 1 && ex.sets[n].id === was && ex.sets[n].kg === kg0 + 5; ex.sets.pop(); c.s.unshift({ kg: kg0, reps: 10, target: ex.sets[0].target, done: false, id: was }); syncTargetCount(ex);
      return { add, ad: ex.name, n: n + c.s.length, kg: kg0 + 5 }; }""")
    check(r["add"], "+ Set ekle çıkarılan seti geri getirir, kilosu günceldir")
    ev("""() => { swapExercise(1, 'Chin-Up'); activeDay().exercises.forEach((e, k) => e.sets.forEach((s, i) => woSetDone(activeDay(), e, i, true))); renderAll(); finishAndLogWorkout(); }""")
    pg.locator("#uiDlgOk").tap(); pg.wait_for_timeout(150)
    if pg.locator("#uiDlgOk").is_visible(): pg.locator("#uiDlgCancel").tap()
    pg.wait_for_function("state.workoutLogs.length === 1")
    son = json.loads(ev("hal()")); ilk = json.loads(hal0)
    check(ev("temiz()") and [e[0] for e in son] == [e[0] for e in ilk] and [len(e[5]) for e in son] == [len(e[5]) for e in ilk] and [e[2] for e in son] == [e[2] for e in ilk] and [e[4] for e in son] == [e[4] for e in ilk], "bitince program tam: sıra, set sayısı, hedef, süperset")
    check(not any(s[3] for e in son for s in e[5]), "işaret kalmadı"); e = [x for x in son if x[0] == r["ad"]][0]; check(all(s[0] == r["kg"] for s in e[5]), "yeni kilo çıkarılan sete de geçti: %s" % [s[0] for s in e[5]])
    check(ev("state.workoutLogs[0].sets") == ev("Object.values(state.exerciseHistory).flat().reduce((a, x) => a + x.sets.length, 0)") and ev("Object.keys(state.exerciseHistory).length") == len(json.loads(kisa)), "geçmişe yalnız yapılanlar yazıldı")
    ev("closeAllModals && 0") if False else None
    # programda kalsın denirse set sayısı da döner
    pg.close(); pg = ac(); ev = pg.evaluate
    ev("trimApply(activeDay(), 45)"); i = ev("activeDay().exercises.findIndex(e => trimCutOf(activeDay(), e))"); tam = ev("i => { const e = activeDay().exercises[i]; return e.sets.length + trimCutOf(activeDay(), e).s.length }", i)
    ev("i => { state.gymActive = true; swapExercise(i, 'Reverse Pec Deck'); const d = activeDay(); d.exercises[0].sets[0].done = true; swapSettle(d, d.swaps.map(x => x.id)); }", i)
    check(ev("activeDay().exercises.length") == 9 and ev("activeDay().exercises.find(e => e.name === 'Reverse Pec Deck').sets.length") == tam and ev("temiz()"), "değiştirilen hareket programda kalırsa set sayısı tam (%s)" % tam)
    # denetim (28 Aralık)
    ev(KUR); ev("trimApply(activeDay(), 30); renderAll()"); ev("openExMenu ? openExMenu(1) : 0") if ev("typeof openExMenu === 'function'") else ev("openModal('exSheet')")
    ev("activeDay().trim.d = '2020-01-01'; trimExpire()"); check(ev("document.getElementById('exSheet').classList.contains('hidden')") and ev("temiz()"), "gün dönünce açık hareket menüsü kapanır (sıra kayar)")
    ev(KUR); ev("trimApply(activeDay(), 45)"); r2 = ev("""() => { const d = activeDay(), i = d.exercises.findIndex(e => trimCutOf(d, e)), e = d.exercises[i], c = trimCutOf(d, e); c.s[0].kg = 12.5; c.g = undefined; delete c.g; openEditExercise(i); document.getElementById('exName').value = 'Yeni Ad'; saveExerciseModal(); const n = c.s.length; trimRestore(d); return [e.name, e.sets.slice(-n)[0].kg]; }""")
    check(r2 == ["Yeni Ad", 12.5], "kısaltılmışken adı değişen harekette çıkarılan set kendi kilosuyla döner %s" % r2)
    ev(KUR); r2 = ev("""() => { const d = activeDay(); d.exercises.forEach((e, k) => { e.tr = k; }); d.trim = { d: logicalToday(), min: 30, cut: [], out: [{ p: 1, ex: d.exercises.splice(1, 1)[0] }] }; const i = 1; d.exercises[i - 1].ss = d.exercises[i].ss = 'zz'; trimRestore(d); return d.exercises.filter(e => e.ss === 'zz').length; }""")
    check(r2 == 2, "kısaltılmışken kurulan süperset tam hâline dönünce çözülmez %s" % r2)
    # ertesi gün, sıfırlama, bozuk kayıt, saat
    ev(KUR); hal0 = ev("hal()"); ev("trimApply(activeDay(), 30); activeDay().trim.d = '2020-01-01'; renderAll()"); check(ev("hal()") == hal0 and ev("temiz()"), "ertesi gün kendiliğinden tam")
    ev("trimApply(activeDay(), 30); activeDay().exercises[0].sets[0].done = true; activeDay().trim.d = '2020-01-01'; renderAll()"); check(ev("!!activeDay().trim"), "yarım antrenman gece yarısı değişmez"); ev("uncheckAllSets(); renderAll()"); check(ev("temiz()") and len(json.loads(ev("hal()"))) == 9, "işaretler sıfırlanınca döner")
    ev(KUR); ids = ev("woIds() || trimApply(activeDay(), 30) && [activeDay().trim.out[0].ex.sets[0].id, activeDay().trim.cut.concat([{ s: [{ id: '' }] }])[0].s[0].id]"); check(ev("id => { const p = watchById(id); return !!p && temiz() && activeDay().exercises.length === 9 }", ids[0]), "saatten atlanmış hareketin seti gelirse gün tam hâline döner")
    n = ev("""() => { const B = [5, 'x', [], {}, { out: 'a', cut: 7 }, { d: 1, out: [null, { ex: {} }, { p: 'z', ex: { name: 'Plank', kind: 'time', sets: 'k' } }], cut: [{ n: 'a', k: 'weight', s: [3] }, { n: 5 }] }, { d: '2026-12-28', min: 9, out: [{ p: 1e9, ex: { name: '<img src=x onerror=1>', kind: 'weight', sets: [{}] } }], cut: [{ p: -4, n: 'Lat Pulldown', k: 'weight', s: [{ kg: 'a' }] }] }];
      return B.map(t => { state.workoutDays[0].trim = t; const s = normalizeState(JSON.parse(JSON.stringify(state))); const d = s.workoutDays[0]; if (d.trim) trimRestore(d); return d.exercises.length; }); }""")
    check(n == [9, 9, 9, 9, 9, 10, 10], "bozuk kayıt hareket kaybettirmez: %s" % n)
    # görünüm: taşma ve dokunma alanı, iki dil, dar ekran
    for lang, w, tema in (("tr", 320, "dark"), ("en", 320, "light"), ("en", 390, "dark"), ("tr", 390, "light")):
        q = ac(lang, w, tema); OLC = "() => { const W = innerWidth, bad = []; document.querySelectorAll('#gymRoot .tm-row, #gymRoot .tm-strip, #gymRoot [data-trim-chip], #exSheetBody *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + .5 || r.left < -.5)) bad.push(e.className); }); document.querySelectorAll('[data-trim-open], [data-trim] button, #exSheetBody button').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.height < 43.5) bad.push('44:' + e.textContent); }); return bad; }"
        a = q.evaluate(OLC); q.evaluate("openTrim()"); a += q.evaluate(OLC)
        if SHOT: q.screenshot(path=SHOT + f"/az-{lang}-{w}-{tema}.png")
        q.evaluate("trimGo()"); a += q.evaluate(OLC); q.evaluate("startWorkout()"); a += q.evaluate(OLC); check(not a, "taşma yok, 44 px: %s %s %s" % (lang, w, a))
        if SHOT: q.screenshot(path=SHOT + f"/az2-{lang}-{w}-{tema}.png")
        q.close()
  check(not errs, "sayfa hatası yok %s" % errs[:3])
finally:
  srv.terminate()
print("SONUÇ:", "TEMİZ" if not fails else "HATA %s" % fails); sys.exit(1 if fails else 0)
