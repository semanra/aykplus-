# AYK+ — sanal kullanıcı simülasyonu (Aşama 5 sonrası, 30 Kasım 2026).
# Her kullanıcı kendi tarayıcı oturumunda (ayrı kayıt), saat ileri sarılarak günlerce uygulamayı kullanır:
# kurulum, öğün/su/takviye/tartı, antrenman (set + kayıt), mobilite tikleri, dil/birim/tema değişimi, uygulamayı kapatıp açma,
# yedek alıp geri yükleme, günler boyu ara verme. Her adımda DEĞİŞMEZLER denetlenir:
#   1) sayfa hatası yok   2) kapatıp açınca veri birebir aynı   3) gün arşivi: dünün yenen kalorisi doğru yazıldı
#   4) antrenman kaydı / tartı sayısı tutuyor   5) yedek → geri yükleme birebir   6) kayıt boyutu ve çizim süresi
# Kullanım:  python tests/sim/simulasyon.py [--users 100] [--days 60] [--seed 1] [--workers 4] [--webkit]
# Rapor: build/sim/RAPOR.md  (her kullanıcının profili, bulunan sorunlar, ölçümler)
import os, sys, json, time, random, argparse, subprocess, threading, datetime as dt, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak_tohum import TEST_INIT, SPLASH_OFF
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--users", type=int, default=100)
ap.add_argument("--days", type=int, default=60)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--webkit", action="store_true")
ap.add_argument("--port", type=int, default=8890)
A = ap.parse_args()
URL = f"http://localhost:{A.port}/index.html"
START = dt.datetime(2026, 3, 2, 8, 0, 0)   # sabit başlangıç (sonuç tekrarlanabilir olsun)

# --- sayfa içi yardımcılar (uygulamanın kendi düğme fonksiyonlarını çağırır) ---
JS_STABLE = """() => { const s = JSON.parse(JSON.stringify(state)); delete s.activeTab; delete s.nutriView; delete s.gymView; delete s.activeWorkoutDayIdx; return JSON.stringify(s); }"""   # açılışta sıradaki gün seçilir (tasarım gereği)
JS_EAT = """(o) => {   // menüden rastgele öğünleri "yedim" yap; arada besin ekle
  const meals = dayMeals(); let cal = 0;
  meals.forEach((m, i) => { if (Math.random() < o.p && !m.done) toggleMealDone(i); });
  if (o.add && curMeals().length) { const ids = Object.keys(getFoodDB()).filter(k => !k.startsWith('custom')); const id = ids[(o.r * ids.length) | 0]; quickAdd(0, id, 50 + ((o.r * 200) | 0)); }
  for (let k = 0; k < o.water; k++) addWater(0.25);
  return true; }"""
JS_EATEN = """() => Math.round(eatenTotals().cal)"""
JS_WORKOUT = """(o) => {
  const day = activeDay(); if (!day || !day.exercises.length) return 0;
  startWorkout(); let n = 0;
  day.exercises.forEach((ex, ei) => ex.sets.forEach((s, si) => { if (Math.random() < o.p && !s.done) { if (ex.kind === 'weight') { s.kg = s.kg || 20; s.reps = s.reps || 8; } toggleSetDone(ei, si); n++; } }));
  stopTimer(); return n; }"""
JS_FINISH = """async () => { const p = finishAndLogWorkout(); await new Promise(r => setTimeout(r, 30)); const ok = document.getElementById('uiDlgOk'); if (ok && ok.offsetParent) ok.click(); await p; return state.workoutLogs.length; }"""


def first_diff(a, b, path=""):
    if type(a) != type(b): return f"{path}: {json.dumps(a, ensure_ascii=False)[:80]} → {json.dumps(b, ensure_ascii=False)[:80]}"
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: return f"{path}.{k}: {'yok' if k not in a else json.dumps(a[k], ensure_ascii=False)[:60]} → {'yok' if k not in b else json.dumps(b[k], ensure_ascii=False)[:60]}"
            r = first_diff(a[k], b[k], f"{path}.{k}")
            if r: return r
        return None
    if isinstance(a, list):
        if len(a) != len(b): return f"{path}: {len(a)} öğe → {len(b)} öğe"
        for i, (x, y) in enumerate(zip(a, b)):
            r = first_diff(x, y, f"{path}[{i}]")
            if r: return r
        return None
    return None if a == b else f"{path}: {json.dumps(a, ensure_ascii=False)[:80]} → {json.dumps(b, ensure_ascii=False)[:80]}"

class Sim:
    def __init__(self, uid, rnd):
        self.uid, self.r = uid, rnd
        self.fresh = rnd.random() < 0.5            # yarısı yeni kurulum, yarısı eski (sahip benzeri) kayıt
        self.lang = "en" if rnd.random() < 0.3 else "tr"
        self.units = "imperial" if rnd.random() < 0.2 else "metric"
        self.goal = rnd.choice(["lose", "keep", "gain"])
        self.diligence = rnd.choice([0.95, 0.8, 0.6, 0.35])   # günlük açma olasılığı
        self.gym_days = rnd.choice([2, 3, 4, 5])
        self.issues = []; self.stats = {"opened": 0, "workouts": 0, "reloads": 0, "restores": 0, "weights": 0}
        self.expect_workouts = None

    def note(self, kind, msg):
        self.issues.append({"kind": kind, "msg": str(msg)[:400]})

def run_user(browser, sim, days):
    ctx = browser.new_context(color_scheme=sim.r.choice(["dark", "light"]), viewport={"width": 390, "height": 844},
                              locale="en-US" if sim.lang == "en" else "tr-TR")
    ctx.add_init_script(SPLASH_OFF if sim.fresh else TEST_INIT)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    t0 = START + dt.timedelta(minutes=sim.uid * 7)
    pg.clock.install(time=t0)
    pg.goto(URL); pg.wait_for_function("window.aykBooted === true", timeout=15000)
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    def settle(ms=2500): pg.clock.run_for(ms)
    def flush_reload():
        before = ev(JS_STABLE)
        settle(3000)
        pg.reload(); pg.wait_for_function("window.aykBooted === true", timeout=15000); settle(500)
        after = ev(JS_STABLE)
        sim.stats["reloads"] += 1
        if json.loads(before) != json.loads(after):   # alan sırası önemsiz, içerik birebir aynı olmalı
            sim.note("VERİ", "kapatıp açınca farklı: " + str(first_diff(json.loads(before), json.loads(after))))
    try:
        # --- kurulum ---
        if sim.fresh:
            ok = ev("""(o) => { if (!obIsOpen()) return 'kurulum açılmadı';
              obPickLang(o.lang); if (o.units === 'imperial') obPickUnits('imperial');
              Object.assign(obDraft, { sex: o.sex, age: '34', height: o.units === 'imperial' ? '' : '178', heightFt: '5', heightIn: '10',
                weight: o.units === 'imperial' ? '200' : '90', goal: o.goal, target: o.units === 'imperial' ? (o.goal === 'gain' ? '210' : '180') : (o.goal === 'gain' ? '95' : '82'),
                act: 'mid', exp: o.exp, menu: true, prog: true, mob: true });
              finishOnboarding(); return state.settings.onboarded ? 'ok' : 'bitmedi: ' + (document.querySelector('#onboard [role=alert], #obErr') || {}).textContent; }""",
              {"lang": sim.lang, "units": sim.units, "sex": sim.r.choice(["male", "female"]), "goal": sim.goal, "exp": sim.r.choice(["new", "pro"])})
            if ok != "ok": sim.note("KURULUM", ok); return
        else:
            if sim.lang == "en": ev("setLang('en')")
            if sim.units == "imperial": ev("setUnits('imperial')")
        expect_w = ev("state.workoutLogs.length")
        expect_wt = ev("state.weightLogs.length")
        gap = 0
        for d in range(days):
            day_ts = t0 + dt.timedelta(days=d, hours=sim.r.choice([0, 1, 2, 4, 10, 13]))
            if gap > 0: gap -= 1; continue
            if sim.r.random() > sim.diligence:
                if sim.r.random() < 0.08: gap = sim.r.randint(3, 15)   # tatil / ara
                continue
            # yeni gün: uygulama açılır (bazen kapatılıp açılarak, bazen arka plandan dönerek)
            pg.clock.set_system_time(day_ts)
            prev_day = ev("state.today"); prev_eaten = ev(JS_EATEN)
            if sim.r.random() < 0.4:
                pg.reload(); pg.wait_for_function("window.aykBooted === true", timeout=15000)
            else:
                ev("checkNewDay() && renderAll()")
            settle(1000)
            today = ev("state.today")
            sim.stats["opened"] += 1
            if prev_day and prev_day != today:
                arch = ev("d => { const x = state.dailyLogs[d]; return x ? Math.round(num(x.eatenKcal, -1)) : null; }", prev_day)
                if arch is None: sim.note("ARŞİV", f"{prev_day} günü arşivlenmedi")
                elif prev_eaten > 0 and arch >= 0 and abs(arch - prev_eaten) > 2:
                    sim.note("ARŞİV", f"{prev_day}: yenen {prev_eaten} kcal, arşivde {arch}")
            # beslenme
            ev(JS_EAT, {"p": sim.r.choice([0.5, 0.8, 1.0]), "add": sim.r.random() < 0.3, "r": sim.r.random(), "water": sim.r.randint(0, 8)})
            if sim.r.random() < 0.3:
                keys = ev("Object.keys(state.supplements || {})")
                if keys: ev("k => toggleSupp(k)", sim.r.choice(keys))
            # tartı (haftada ~2)
            if sim.r.random() < 0.3:
                ev("w => { state.weight = w; logCurrentWeight(); }", round(80 + sim.r.uniform(-8, 8), 1))
                sim.stats["weights"] += 1
            # antrenman
            if sim.r.random() < sim.gym_days / 7:
                ev("switchTab('gym')")
                n = ev(JS_WORKOUT, {"p": sim.r.choice([0.6, 0.9, 1.0])})
                if n:
                    before = ev("state.workoutLogs.length")
                    after = ev(JS_FINISH)
                    if after != before + 1: sim.note("ANTRENMAN", f"kayıt sayısı {before} → {after} (beklenen +1)")
                    else: sim.stats["workouts"] += 1
                else:
                    ev("exitActiveWorkout()")
                ev("switchTab('nutrition')")
            # mobilite
            if sim.r.random() < 0.3:
                ids = ev("mobItems().map(i => i.id)")
                for i in ids[: sim.r.randint(1, 5)]: ev("id => mobToggle(id)", i)
            # ara sıra: tema / dil / birim değişimi
            x = sim.r.random()
            if x < 0.03: ev("setTheme(state.settings.theme === 'light' ? 'dark' : 'light')")
            elif x < 0.05: ev("setLang(curLang() === 'en' ? 'tr' : 'en')")
            elif x < 0.06: ev("setUnits(isImperial() ? 'metric' : 'imperial')")
            settle(800)
            # kapatıp açma: veri aynı mı
            if sim.r.random() < 0.25: flush_reload()
            # yedek → geri yükleme (birebir)
            if sim.r.random() < 0.03:
                res = ev("""async () => { const before = JSON.stringify(state); const txt = JSON.stringify(state);
                  const ok = await restoreFromText(txt, { onboarding: true });
                  return { ok, before, after: JSON.stringify(state) }; }""")
                sim.stats["restores"] += 1
                if not res["ok"]: sim.note("YEDEK", "yedek geri yüklenemedi")
                elif json.loads(res["before"]) | {"lastBackupAt": 0} != json.loads(res["after"]) | {"lastBackupAt": 0}:   # geri yükleme yedek zamanını yazar (tasarım)
                    sim.note("YEDEK", "geri yüklenen farklı: " + str(first_diff(json.loads(res["before"]), json.loads(res["after"]))))
            if errs:
                for e in errs: sim.note("HATA", e)
                errs.clear()
        # --- son kontroller ---
        flush_reload()
        wl = ev("state.workoutLogs.length")
        if wl != expect_w + sim.stats["workouts"]: sim.note("ANTRENMAN", f"antrenman kaydı {wl}, beklenen {expect_w + sim.stats['workouts']}")
        sim.stats["size_kb"] = round(ev("JSON.stringify(state).length") / 1024)
        sim.stats["render_ms"] = round(ev("(() => { const t = performance.now(); for (let i = 0; i < 5; i++) renderAll(); return (performance.now() - t) / 5; })()"), 1)
        sim.stats["days_logged"] = ev("Object.keys(state.dailyLogs).length")
        if errs:
            for e in errs: sim.note("HATA", e)
    except Exception as e:
        sim.note("SİMÜLASYON", "".join(traceback.format_exception_only(type(e), e)).strip())
    finally:
        ctx.close()

def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(A.port)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    master = random.Random(A.seed)
    sims = [Sim(i, random.Random(master.random())) for i in range(A.users)]
    queue = list(sims); lock = threading.Lock(); done = [0]
    t_start = time.time()
    def worker():
        with sync_playwright() as p:
            eng = p.webkit if A.webkit else p.chromium
            b = eng.launch()
            while True:
                with lock:
                    if not queue: break
                    s = queue.pop(0)
                run_user(b, s, A.days)
                with lock:
                    done[0] += 1
                    flag = "SORUN" if s.issues else "ok"
                    print(f"[{done[0]}/{A.users}] kullanıcı {s.uid:3d} ({'yeni' if s.fresh else 'eski'} {s.lang}/{s.units}/{s.goal}) {flag} {len(s.issues) or ''}", flush=True)
            b.close()
    try:
        th = [threading.Thread(target=worker) for _ in range(max(1, A.workers))]
        for x in th: x.start()
        for x in th: x.join()
    finally:
        srv.terminate()
    write_report(sims, time.time() - t_start)
    bad = [s for s in sims if s.issues]
    print(f"\n{len(sims) - len(bad)}/{len(sims)} kullanıcı sorunsuz · rapor build/sim/RAPOR.md")
    sys.exit(1 if bad else 0)

def write_report(sims, secs):
    os.makedirs(os.path.join(REPO, "build", "sim"), exist_ok=True)
    kinds = {}
    for s in sims:
        for i in s.issues: kinds.setdefault(i["kind"] + ": " + i["msg"][:160], []).append(s.uid)
    st = lambda k: [s.stats.get(k, 0) for s in sims if k in s.stats]
    L = [f"# Simülasyon raporu", "", f"- {len(sims)} kullanıcı × {A.days} gün, tohum {A.seed}, {'WebKit' if A.webkit else 'Chromium'}, süre {secs/60:.1f} dk",
         f"- Açılan gün: {sum(st('opened'))} · antrenman: {sum(st('workouts'))} · tartı: {sum(st('weights'))} · kapatıp açma: {sum(st('reloads'))} · yedekten dönme: {sum(st('restores'))}",
         f"- Kayıt boyutu (KB): en çok {max(st('size_kb') or [0])}, ortalama {round(sum(st('size_kb'))/max(1,len(st('size_kb'))))}",
         f"- Çizim (renderAll, ms): en çok {max(st('render_ms') or [0])}, ortalama {round(sum(st('render_ms'))/max(1,len(st('render_ms'))),1)}", "",
         "## Sorunlar (aynı türdekiler gruplu)", ""]
    if not kinds: L.append("Sorun bulunmadı.")
    for k, uids in sorted(kinds.items(), key=lambda x: -len(x[1])):
        L.append(f"- **{len(uids)} kullanıcı** — {k} (kullanıcılar: {', '.join(map(str, sorted(set(uids))[:15]))})")
    L += ["", "## Kullanıcılar", "", "| # | kayıt | dil | birim | hedef | açtığı gün | antrenman | KB | ms | sorun |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in sims:
        L.append(f"| {s.uid} | {'yeni' if s.fresh else 'eski'} | {s.lang} | {s.units} | {s.goal} | {s.stats['opened']} | {s.stats['workouts']} | {s.stats.get('size_kb','-')} | {s.stats.get('render_ms','-')} | {len(s.issues)} |")
    open(os.path.join(REPO, "build", "sim", "RAPOR.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

if __name__ == "__main__":
    main()
