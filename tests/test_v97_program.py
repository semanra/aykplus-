# v97: programı arkadaşına gönderme — dosya içeriği (kişisel veri gitmez), gidiş-dönüş, bozuk ve kötü niyetli dosya, ekleme ve Geri al.
import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8872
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
    # ===== 1) Gönderilen içerik =====
    pg.evaluate("""() => {
      const d = state.workoutDays[0], a = d.exercises[0], e2 = d.exercises[1];
      a.note = 'GIZLI-NOT'; a.sets.forEach(s => { s.kg = 123.5; s.reps = 7; s.done = true; }); a.inc = 2.5; a.levels = { mode: 'list', list: [77.25] };
      a.sets.unshift({ kg: 40, reps: 10, target: a.sets[0].target, done: true, tp: 'w' }); a.sets[a.sets.length - 1].tp = 'f'; a.rest = 150;
      const wt = a.sets[1].target; a.sets.forEach(s => { s.target = wt + ' (88,5 kg)'; }); a.targetInfo = workSets(a).length + 'x' + wt;
      a.ss = e2.ss = 'kimlik1'; state.settings.name = 'GIZLI-AD';
    }""")
    n0 = pg.evaluate("workSets(state.workoutDays[0].exercises[0]).length")
    txt = pg.evaluate("JSON.stringify(progPack(state.workoutDays))")
    check(not any(x in txt for x in ("GIZLI", "123.5", "77.25", "88,5", '"kg"', "note", "done", "levels", "kimlik1")), "kilo, not, kademe, ad ve kimlik gitmez")
    j = json.loads(txt)
    keys = {k for d in j["days"] for e in d["ex"] for k in e}
    check(keys <= {"n", "k", "s", "t", "tp", "eq", "sec", "min", "km", "rest", "m", "g"} and set(j) == {"app", "type", "v", "days"}, "yalnız izinli alanlar: " + str(sorted(keys)))
    e0 = j["days"][0]["ex"][0]
    check(e0["s"] == n0 and e0["tp"].endswith("f") and e0["rest"] == 150 and e0["g"] == 1, "ısınma seti sayılmaz; tür, dinlenme, süperset gider")
    # programdaki hedef gider, son antrenmanda yapılan değer gitmez
    q = pg.evaluate("""() => progPack([{ name: 'x', exercises: [
      { name: 'Plank', kind: 'time', targetInfo: '3x45 sn', sets: [{ sec: 63, target: '45 sn' }, { sec: 45, target: '45 sn' }] },
      { name: 'Koşu', kind: 'cardio', targetInfo: '22,5 dk • 3,5 km', sets: [{ min: 31, km: 3.87, lvl: 'eğim 9' }] },
      { name: 'Yürüyüş', kind: 'cardio', targetInfo: '', sets: [{ min: 77, km: 8.8 }] }] }]).days[0].ex""")
    check(q[0]["sec"] == 45 and q[1] == {"n": "Koşu", "k": "cardio", "min": 22.5, "km": 3.5} and q[2] == {"n": "Yürüyüş", "k": "cardio", "min": 30}, "yapılan süre, km ve seviye değil programın hedefi gider " + str(q))
    check(pg.evaluate("e => progRead(JSON.stringify({ app: 'AYK+', type: 'program', v: 1, days: [{ name: 'x', ex: e }] })).days[0].exercises.map(x => x.targetInfo)", q) == ["2x45 sn", "22,5 dk • 3,5 km", "30 dk"], "buçuklu dakika yuvarlanmaz")
    T = {"8–12": "8–12", "8-12": "8–12", "5": "5", "10+": "10+", "12/10/8": "12/10/8", "8–12 tekrar": "8–12", "8–10 (36kg)": "8–10", "8–12 (88,5 kg)": "8–12", "AMRAP": "AMRAP",
         "60-80 kg": "", "60/70/80 kg": "", "100 kilo": "", "225 pound": "", "5x100kgx3": "", "8–12 @ 100": "", "2026": "", "99999999999999999999": "", "150": "", "0": "", "": ""}
    got = pg.evaluate("l => l.map(progTarget)", list(T))
    check(got == list(T.values()), "hedef tekrar: yalnız tekrar kalıbı gider " + str([(k, g) for (k, v), g in zip(T.items(), got) if g != v]))
    # ===== 2) Gidiş-dönüş =====
    r = pg.evaluate("t => progRead(t)", txt)
    o = pg.evaluate("state.workoutDays.map(d => ({ name: d.name, ex: d.exercises.map(e => [e.name, e.kind, workSets(e).length, e.targetInfo.replace(/ \\(.*kg\\)$/, ''), e.muscle || '', !!e.ss]) }))")
    g = [{"name": d["name"], "ex": [[e["name"], e["kind"], len(e["sets"]), e["targetInfo"], e.get("muscle", ""), bool(e.get("ss"))] for e in d["exercises"]]} for d in r["days"]]
    check(g == o, "gidiş-dönüş: gün, hareket, set, hedef, kas ve süperset aynı")
    x = r["days"][0]["exercises"]
    check(all(s["done"] is False for s in x[0]["sets"]) and x[0]["note"] == "" and x[0]["ss"] == x[1]["ss"] != "kimlik1", "setler işaretsiz, not boş, süperset yeni kimlikle")
    # ===== 3) Ekleme ve Geri al =====
    before = pg.evaluate("JSON.stringify(state.workoutDays)"); n = pg.evaluate("state.workoutDays.length")
    pg.evaluate("t => { uncheckAllSets(); progAdd(progRead(t).days); renderAll(); offerUndo('x'); }", txt)
    names = pg.evaluate("state.workoutDays.map(d => d.name)")
    check(len(names) == 2 * n and names[n] == names[0] + " (2)" and len(set(names)) == 2 * n, "günler sona eklendi, aynı ad (2) aldı")
    check(pg.evaluate("state.activeWorkoutDayIdx") == 0 and pg.evaluate("new Set(state.workoutDays.map(d => d.id)).size") == 2 * n, "kendi günün seçili kaldı, kimlikler benzersiz")
    check(pg.evaluate("state.workoutDays.map(d => dayChipName(d.name))")[n] == "1. GÜN (2)", "Bugün'deki gün düğmesi de (2) gösterir")
    same = pg.evaluate("JSON.stringify(normalizeState(JSON.parse(JSON.stringify(state))).workoutDays) === JSON.stringify(state.workoutDays)")
    check(same, "eklenen günler kayıt denetiminden değişmeden geçer")
    pg.click("#toastWrap [data-undo] button"); pg.wait_for_timeout(80)
    check(pg.evaluate("state.workoutDays.length") == n, "Geri al eklenen günleri kaldırır")
    # süren antrenman bozulmaz
    pg.evaluate("t => { state.activeWorkoutDayIdx = 0; activeDay().exercises[0].sets[1].done = true; progAdd(progRead(t).days); }", txt)
    check(pg.evaluate("state.activeWorkoutDayIdx === 0 && workoutInProgress()"), "süren antrenmanda açık gün değişmez")
    pg.evaluate("n => { state.workoutDays.length = n; uncheckAllSets(); }", n)
    pg.evaluate("t => { state.activeWorkoutDayIdx = 1; startWorkout(); progAdd(progRead(t).days); }", txt)
    check(pg.evaluate("state.gymActive && !workoutInProgress() && state.activeWorkoutDayIdx === 1"), "başlatılmış ama set işaretlenmemiş antrenmanda da açık gün değişmez")
    pg.evaluate("n => { state.workoutDays.length = n; state.gymActive = false; state.workoutStartedAt = 0; state.activeWorkoutDayIdx = 0; }", n)
    # ===== 4) Bozuk ve kötü niyetli dosyalar =====
    R = lambda v: pg.evaluate("t => progRead(t)", v if isinstance(v, str) else json.dumps(v))
    H = lambda days, **k: {"app": "AYK+", "type": "program", "v": 1, "days": days, **k}
    for label, v in [("boş metin", ""), ("metin", "merhaba"), ("yarım", txt[:200]), ("yedek dosyası", {"meals": [], "workoutDays": []}), ("dizi", []), ("günsüz", H([])), ("days nesne", H({"a": 1})), ("boş günler", H([{"name": "x", "ex": []}, None, 5])), ("hatalı okuma işareti", "!")]:
        check(R(v).get("err") == "bad", "reddedilir: " + label)
    check(R(H([{"name": "a", "ex": [{"n": "Squat"}]}], v=2)).get("err") == "newer", "daha yeni sürüm dosyası ayrıca söylenir")
    check(R("x" * 400001).get("err") == "size", "çok büyük dosya")
    evil = R(H([{"name": "<img src=x onerror=window.__x=1>\u202e\n", "ex": [
        {"n": "__proto__", "k": "weight", "s": 9999, "t": "<b>8</b>" * 20, "rest": 1e9, "m": "<i>", "eq": "constructor", "g": -3, "kg": 500, "note": "x", "tp": "zzzw", "done": True, "sets": [{"kg": 9}]},
        {"n": "constructor", "k": "constructor", "s": "5", "t": {"a": 1}, "g": 2}, {"n": "  "}, {"n": {"a": 1}}, None, [1],
        {"n": "Koşu", "k": "cardio", "min": "x", "km": -5, "lvl": "\u0000<s>"}, {"n": "Plank", "k": "time", "s": 0, "sec": 1e12}] }] * 40, __proto__={"z": 1}))
    d = evil["days"][0]; ex = d["exercises"]
    check(len(evil["days"]) == 31 and len(ex) == 4 and "\u202e" not in d["name"] and "\n" not in d["name"], "gün sayısı sınırlı, bozuk hareketler atılır, gizli karakter temizlenir")
    check(len(ex[0]["sets"]) == 20 and len(ex[0]["sets"][0]["target"]) <= 20 and ex[0]["rest"] == 900 and set(ex[0]) <= {"name", "kind", "targetInfo", "note", "sets", "rest"} and set(ex[0]["sets"][0]) == {"kg", "reps", "target", "done"}, "sınırlar uygulanır, tanınmayan alan girmez")
    big = R(H([{"name": "a", "ex": [{"n": "Squat", "s": 3, "t": x} for x in ("99999999999999999999", "2026", 1e20, "500–900", 8)]}]))["days"][0]["exercises"]
    check([(e["sets"][0]["target"], e["sets"][0]["reps"]) for e in big] == [("8–12", 8)] * 4 + [("8", 8)], "saçma tekrar sayısı alınmaz")
    check(ex[0]["note"] == "" and ex[0]["sets"][0]["kg"] == 0 and ex[3]["sets"][0]["sec"] == 3600 and ex[2]["sets"][0]["min"] == 30, "dosyadaki kilo ve not yok sayılır")
    check(pg.evaluate("t => { const k = clone(state.workoutDays), i = state.activeWorkoutDayIdx; state.workoutDays = [{ id: 'bos', name: 'Boş', exercises: [] }]; state.activeWorkoutDayIdx = 0; progAdd(progRead(t).days); const r = state.activeWorkoutDayIdx; state.workoutDays = k; state.activeWorkoutDayIdx = i; return r; }", txt) == 1, "programı boş olan kullanıcıda gelen ilk gün seçilir")
    pg.evaluate("ds => { progAdd(ds); state.activeWorkoutDayIdx = state.workoutDays.length - 1; switchTab('gym'); setGymView('program'); setGymView('today'); setGymView('program'); }", evil["days"]); pg.wait_for_timeout(120)
    check(pg.evaluate("window.__x") is None and pg.evaluate("document.querySelectorAll('#tabGym img[src=x]').length") == 0, "kötü niyetli ad ekranda çalışmaz")
    pg.evaluate("startWorkout()"); pg.wait_for_timeout(100)
    check(pg.evaluate("({}).z === undefined && Object.prototype.s === undefined"), "nesne kökü kirlenmez")
    c.close()
    b.close()
finally:
    srv.kill()
check(not errs, "sayfa hatası yok " + str(errs[:2]))
print("SONUÇ:", "BAŞARILI" if not fails else f"{len(fails)} HATA: {fails}")
sys.exit(1 if fails else 0)
