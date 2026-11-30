# AYK+ — saat dilimi ve saat değişimi simülasyonu (30 Kasım 2026).
# Senaryolar (her biri sahibin eski varsayılan kaydıyla, gerçek IndexedDB + ayna; saat Playwright clock ile):
#   A) ABD yaz saati: New York'ta ilkbahar ileri (2027-03-14) ve sonbahar geri (2026-11-01) geceleri; uygulama AÇIKKEN
#      (30 sn'lik checkNewDay) ve KAPALIYKEN gece yarısı geçer. Ayrıca "Gün geçişi 03:00" ile o gecelerde mantıksal gün doğru mu.
#   B) Yolculuk: İstanbul → New York → Tokyo, aynı kayıt (IndexedDB + localStorage taşınarak) yeni saat diliminde açılır.
#   C) Telefon saati elle 3 gün ileri, sonra geri alınır (o arada öğün + antrenman).
#   D) Gün geçişi 03:00 iken 00:00–03:00 arası kullanım (açıkken ve kapatıp açarak).
# Denetimler: yenen kcal hiçbir günde kaybolmuyor / ezilmiyor, dailyLogs'ta kullanılan gün atlanmıyor ve gelecekte gün yok,
# antrenman kaydı kaybolmuyor, sayfa hatası yok, aynı saat diliminde kapatıp açınca veri birebir aynı.
# Kural kaynağı: CLAUDE.md "Gün dönümü (v36)" + checkNewDay (02-arayuz.js): yalnız ileri gidince arşiv; ≥ 2 gün ileride kayıtlı
# gün bugüne çekilir (arşivsiz, o günün özeti manual); manual özet ezilmez, sayaçlarda büyük olan tutulur.
# Kullanım:  python tests/sim/zaman.py [--webkit]      Rapor: build/sim/ZAMAN.md (WebKit: ZAMAN_webkit.md)
import os, sys, json, time, argparse, subprocess, datetime as dt, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak_tohum import TEST_INIT
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--webkit", action="store_true")
ap.add_argument("--port", type=int, default=8892)
A = ap.parse_args()
ENG = "webkit" if A.webkit else "chromium"
URL = f"http://localhost:{A.port}/index.html"
UTC = dt.timezone.utc
JS_STABLE = """() => { const s = JSON.parse(JSON.stringify(state)); delete s.activeTab; delete s.nutriView; delete s.gymView; delete s.activeWorkoutDayIdx; return JSON.stringify(s); }"""
try:
    from zoneinfo import ZoneInfo
    ZoneInfo("America/New_York")
except Exception:
    ZoneInfo = None

FINDINGS = []      # (öncelik, senaryo, metin)
DESIGN = []        # tasarım gereği davranışlar (hata değil)
RAN = []

def utc(y, mo, d, h, mi=0, tz=None):
    """Yerel duvar saatini (tz) UTC epoch ms'ye çevir. tz: IANA adı. zoneinfo yoksa sabit kayma tablosu."""
    if ZoneInfo:
        day = dt.date(y, mo, 1) + dt.timedelta(days=d - 1)   # gün taşması (31 + 1) ay sonuna sarılır
        return dt.datetime(day.year, day.month, day.day, h, mi, tzinfo=ZoneInfo(tz)).timestamp() * 1000
    raise SystemExit("zoneinfo/tzdata gerekli: pip install tzdata")

class Run:
    """Bir senaryo: tek kayıt, istenen saat diliminde sayfa. reopen(tz) aynı kaydı yeni saat diliminde açar."""
    def __init__(self, browser, name, tz, t_ms, lang="tr"):
        self.b, self.name, self.lang = browser, name, lang
        self.errs = []; self.storage = None; self.ctx = None; self.pg = None
        self.expect = {}   # gün → o gün (kayıtlı gün anahtarı) yediğimiz en az kcal
        self.workouts = 0
        self.open(tz, t_ms)

    def open(self, tz, t_ms):
        if self.ctx: self.close()
        kw = dict(viewport={"width": 390, "height": 844}, locale="en-US" if self.lang == "en" else "tr-TR", timezone_id=tz, color_scheme="dark")
        if self.storage: kw["storage_state"] = self.storage
        self.ctx = self.b.new_context(**kw)
        self.ctx.add_init_script(TEST_INIT)
        self.pg = self.ctx.new_page()
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)))
        self.pg.clock.install(time=t_ms / 1000)
        self.tz = tz
        self.pg.goto(URL); self.boot()

    def boot(self):
        self.pg.wait_for_function("window.aykBooted === true", timeout=20000)
        self.pg.clock.run_for(600)

    def ev(self, js, arg=None): return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)

    def flush(self):
        self.pg.clock.run_for(3000)          # ayna (2 sn sessizlik) + kayıt
        self.pg.wait_for_timeout(400 if ENG == "chromium" else 1200)   # gerçek IndexedDB işlemleri

    def close(self):
        self.flush()
        self.storage = self.ctx.storage_state(indexed_db=True)
        self.check_errs("kapanış")
        self.ctx.close(); self.ctx = None

    def reopen(self, tz, t_ms): self.close(); self.open(tz, t_ms)

    def reload_same(self, t_ms=None, label=""):
        """Aynı saat diliminde kapatıp aç: veri birebir aynı olmalı (gün değişmiyorsa)."""
        self.flush()
        before = self.ev(JS_STABLE); day0 = self.ev("state.today")
        if t_ms: self.pg.clock.set_system_time(t_ms / 1000)
        self.pg.reload(); self.boot()
        after = self.ev(JS_STABLE)
        if day0 == self.ev("state.today") and json.loads(before) != json.loads(after):
            self.find(1, f"{label}: kapatıp açınca veri farklı")

    def set_time(self, t_ms): self.pg.clock.set_system_time(t_ms / 1000)
    def run(self, ms): self.pg.clock.run_for(ms)

    def eat(self, k=1):
        """Yenmemiş k öğünü 'yedim' yap; yenen kcal'yi bugünün kayıtlı gün anahtarına yaz."""
        r = self.ev("""(k) => { const m = dayMeals(); let n = 0; for (let i = 0; i < m.length && n < k; i++) if (!m[i].done && m[i].items.length) { toggleMealDone(i); n++; }
            return [state.today, Math.round(eatenTotals().cal), n]; }""", k)
        self.expect[r[0]] = max(self.expect.get(r[0], 0), r[1])
        return r

    def workout(self):
        n = self.ev("""async () => { switchTab('gym'); const d = activeDay(); if (!d || !d.exercises.length) return 0; startWorkout();
            const ex = d.exercises[0]; ex.sets.forEach((s, i) => { if (ex.kind === 'weight') { s.kg = 50; s.reps = 8; } if (!s.done) toggleSetDone(0, i); });
            stopTimer(); const before = state.workoutLogs.length; const p = finishAndLogWorkout(); await new Promise(r => setTimeout(r, 0));
            const ok = document.getElementById('uiDlgOk'); if (ok) ok.click(); await p; switchTab('nutrition'); return state.workoutLogs.length - before; }""")
        if n == 1: self.workouts += 1
        else: self.find(1, f"antrenman kaydı eklenmedi ({n})")
        return n

    def find(self, prio, msg):
        FINDINGS.append((prio, self.name, msg))

    def check_errs(self, label):
        if self.errs:
            for e in self.errs: self.find(1, f"{label}: sayfa hatası: {e[:200]}")
            self.errs.clear()

    def check_logs(self, label):
        """Kayıtlı her günün yenen kcal'si en az bizim o gün yediğimiz kadar mı; gelecekte gün var mı."""
        self.check_errs(label)
        logs = self.ev("() => Object.fromEntries(Object.entries(state.dailyLogs).map(([k, v]) => [k, Math.round(num(v.eatenKcal, -1))]))")
        today = self.ev("state.today"); lt = self.ev("logicalToday()")
        for d, kc in self.expect.items():
            if d == today: continue          # bugün henüz arşivlenmedi
            if d not in logs: self.find(1, f"{label}: {d} günü kullanıldı ({kc} kcal) ama arşivde yok")
            elif logs[d] + 2 < kc: self.find(1, f"{label}: {d} günü {kc} kcal yendi, arşivde {logs[d]} (kayıp)")
        fut = [k for k in logs if k > max(today, lt)]
        if fut: self.find(2, f"{label}: gelecekte tarihli arşiv günü: {fut} (bugün {today})")
        return logs

def wall(run):
    return run.ev("(() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0') + ' ' + String(d.getHours()).padStart(2,'0') + ':' + String(d.getMinutes()).padStart(2,'0'); })()")

def expected_logical(wall_s, start_h):
    """Gün geçişi saati start_h iken duvar saatine göre beklenen beslenme günü (kullanıcının bakışı)."""
    d = dt.datetime.strptime(wall_s, "%Y-%m-%d %H:%M")
    return (d.date() - dt.timedelta(days=1) if d.hour < start_h else d.date()).isoformat()

# ---------------------------------------------------------------- A) ABD yaz saati
def scen_dst(b, label, day_before, open_app):
    """day_before = (y, m, d): geçiş gecesinden önceki gün. open_app: gece yarısını uygulama açıkken mi geçiyor."""
    NY = "America/New_York"
    y, m, d = day_before
    name = f"A {label} ({'açık' if open_app else 'kapalı'})"; RAN.append(name)
    r = Run(b, name, NY, utc(y, m, d, 21, 0, NY), lang="en")
    try:
        r.eat(2)
        if open_app:
            r.set_time(utc(y, m, d, 23, 59, NY)); r.run(31000 * 4)   # 30 sn'lik denetim gece yarısını yakalamalı
            nd = (dt.date(y, m, d) + dt.timedelta(days=1)).isoformat()
            if r.ev("state.today") != nd: r.find(1, f"açıkken gece yarısı geçti, gün değişmedi: {r.ev('state.today')} ({wall(r)})")
        else:
            r.reload_same(utc(y, m, d + 1, 9, 0, NY), "gece yarısı (kapalı)")
        r.eat(1)
        r.check_logs("ertesi sabah")
        # geçiş saatinin hemen öncesi/sonrası (01:30 → 03:30) — kayıt aynı kalmalı, gün değişmemeli
        r.set_time(utc(y, m, d + 1, 1, 30, NY)); r.run(31000)
        t0 = r.ev("state.today")
        r.set_time(utc(y, m, d + 1, 3, 30, NY)); r.run(31000)
        if r.ev("state.today") != t0: r.find(1, f"saat geçişinde (01:30→03:30) gün değişti: {t0} → {r.ev('state.today')}")
        r.reload_same(None, "geçiş sonrası")
        # Gün geçişi 03:00 ile o gece: mantıksal gün duvar saatiyle uyumlu mu (00:30, 01:30, 02:30, 03:30, 04:30)
        r.ev("state.settings.dayStartHour = 3; renderAll()")
        for hh in (0, 1, 2, 3, 4):
            for mm in (0, 30):
                try: t = utc(y, m, d + 1, hh, mm, NY)
                except Exception: continue
                r.set_time(t)
                w = wall(r); got = r.ev("logicalToday()"); exp = expected_logical(w, 3)
                if got != exp:
                    r.find(3, f"Gün geçişi 03:00, duvar saati {w}: beslenme günü {got}, beklenen {exp} (DST gecesi 1 saat kayma)")
        r.ev("state.settings.dayStartHour = 0; renderAll()")
        r.set_time(utc(y, m, d + 2, 10, 0, NY)); r.reload_same(None, "iki gün sonra")
        r.check_logs("son")
    except Exception as e:
        r.find(1, "SİMÜLASYON: " + "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
    finally:
        try: r.close()
        except Exception: pass

# ---------------------------------------------------------------- B) yolculuk
def scen_travel(b):
    name = "B yolculuk İstanbul → New York → Tokyo"; RAN.append(name)
    IST, NY, TYO = "Europe/Istanbul", "America/New_York", "Asia/Tokyo"
    r = Run(b, name, IST, utc(2026, 3, 10, 8, 0, IST))
    try:
        r.eat(2); w0 = len(r.ev("state.workoutLogs"))
        r.workout()
        day_ist = r.ev("state.today")
        # İstanbul 10 Mart 15:00'te uçar, New York'a aynı gün 18:00 (yerel) iner (≈ 13 sa uçuş)
        r.reopen(NY, utc(2026, 3, 10, 18, 0, NY))
        if r.ev("state.today") != day_ist: r.find(1, f"New York'ta açınca gün {day_ist} → {r.ev('state.today')}")
        r.eat(1)
        # New York gece 23:30 (İstanbul'da 11 Mart 06:30): gün hâlâ 10 Mart olmalı
        r.set_time(utc(2026, 3, 10, 23, 30, NY)); r.run(31000)
        if r.ev("state.today") != "2026-03-10": r.find(2, f"NY 23:30'da gün {r.ev('state.today')}")
        r.set_time(utc(2026, 3, 11, 9, 0, NY)); r.run(31000)
        r.eat(2); r.workout()
        r.check_logs("New York")
        # Batıdan doğuya: 12 Mart NY 13:00 uçuş → Tokyo 13 Mart 17:00 (yerel) — bir gün atlanır (12 Mart hiç açılmadı)
        r.reopen(TYO, utc(2026, 3, 13, 17, 0, TYO))
        if r.ev("state.today") != "2026-03-13": r.find(1, f"Tokyo'da gün {r.ev('state.today')}")
        r.eat(1)
        logs = r.check_logs("Tokyo")
        if "2026-03-12" in logs: DESIGN.append(f"{name}: hiç açılmayan 12 Mart için arşiv yazıldı ({logs['2026-03-12']} kcal)")
        # Doğudan batıya geri adım: Tokyo 14 Mart 08:00 = İstanbul 14 Mart 02:00 → İstanbul'da gün 1 geri gitmez (aynı gün)
        # Tokyo 14 Mart 03:00 = NY 13 Mart 14:00 → NY'de açınca kayıtlı gün (14) bugünden (13) 1 gün ileride: dokunulmaz (tasarım)
        r.set_time(utc(2026, 3, 14, 3, 0, TYO)); r.run(31000)
        r.eat(1)
        r.reopen(NY, utc(2026, 3, 13, 14, 0, NY))
        st = r.ev("state.today")
        if st == "2026-03-14": DESIGN.append(f"{name}: Tokyo → New York dönüşünde kayıtlı gün (14 Mart) yerel günden (13 Mart) 1 gün ileride kaldı; 14 Mart NY'de gelince arşivlenir (checkNewDay: 1 gün geri dokunulmaz)")
        r.eat(1)
        r.set_time(utc(2026, 3, 15, 9, 0, NY)); r.run(31000)
        r.check_logs("dönüş")
        if len(r.ev("state.workoutLogs")) != w0 + r.workouts: r.find(1, f"antrenman kaydı {len(r.ev('state.workoutLogs'))}, beklenen {w0 + r.workouts}")
        dates = r.ev("state.workoutLogs.slice(-2).map(w => w.date)")
        DESIGN.append(f"{name}: antrenman kaydının tarih metni yerel saate göre yazılır ({dates}); saat dilimi değişince eski kayıtlar o anki yerel saatle gösterilir")
        r.reload_same(None, "dönüş sonrası")
        r.check_logs("son")
    except Exception as e:
        r.find(1, "SİMÜLASYON: " + "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
    finally:
        try: r.close()
        except Exception: pass

# ---------------------------------------------------------------- C) saat elle ileri/geri
def scen_clock(b, open_app):
    name = f"C saat 3 gün ileri → geri ({'açık' if open_app else 'kapatıp açarak'})"; RAN.append(name)
    IST = "Europe/Istanbul"
    r = Run(b, name, IST, utc(2026, 4, 10, 12, 0, IST))
    try:
        e1 = r.eat(2)[1]; w0 = len(r.ev("state.workoutLogs"))
        jump = (lambda t: (r.set_time(t), r.run(31000))) if open_app else (lambda t: r.reload_same(t, "saat değişimi"))
        jump(utc(2026, 4, 13, 12, 5, IST))
        if r.ev("state.today") != "2026-04-13": r.find(1, f"3 gün ileri: gün {r.ev('state.today')}")
        arch = r.ev("Math.round(num((state.dailyLogs['2026-04-10']||{}).eatenKcal, -1))")
        if arch < e1 - 2: r.find(1, f"ileri alınınca 10 Nisan arşivi {arch}, yenen {e1}")
        e2 = r.eat(1)[1]
        r.workout()
        # geri al: kayıtlı gün (13) bugünden (10) 3 gün ileride → bugüne çekilir, arşiv yazılmaz, 10 Nisan özeti "manual"
        jump(utc(2026, 4, 10, 18, 0, IST))
        if r.ev("state.today") != "2026-04-10": r.find(1, f"saat geri alınınca gün {r.ev('state.today')} (beklenen 2026-04-10)")
        man = r.ev("!!(state.dailyLogs['2026-04-10'] || {}).manual")
        if not man: r.find(1, "geri alınınca 10 Nisan özeti 'manual' işaretlenmedi (ezilebilir)")
        e3 = r.eat(1)[1]
        jump(utc(2026, 4, 11, 9, 0, IST))
        fin = r.ev("Math.round(num((state.dailyLogs['2026-04-10']||{}).eatenKcal, -1))")
        if fin < max(e1, e3) - 2: r.find(1, f"10 Nisan sonuç {fin} kcal < max(önceki {e1}, sonraki {e3}) — kayıp")
        else: DESIGN.append(f"{name}: 10 Nisan özeti = büyük olan ({fin} kcal; ileri almadan önce {e1}, geri aldıktan sonra toplam {e3}); toplanmaz (v36 kuralı: çift sayım yok). Saat ilerideyken yenen {e2} kcal ayrı gün olarak yazılmadı, sonraki tiklerle aynı güne sayıldı")
        fut = r.ev("Object.keys(state.dailyLogs).filter(k => k > '2026-04-11')")
        if fut: r.find(2, f"gelecek tarihli arşiv kaldı: {fut}")
        wd = r.ev("state.workoutLogs.slice(-1).map(w => [w.date, new Date(w.ts).toISOString()])")
        DESIGN.append(f"{name}: saat ilerideyken yapılan antrenman gelecek tarihiyle kalır ({wd}) — uygulamanın gerçek tarihi bilmesinin yolu yok")
        if len(r.ev("state.workoutLogs")) != w0 + r.workouts: r.find(1, "antrenman kaydı kayboldu")
        r.reload_same(None, "son"); r.check_errs("son")
    except Exception as e:
        r.find(1, "SİMÜLASYON: " + "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
    finally:
        try: r.close()
        except Exception: pass

# ---------------------------------------------------------------- D) gün geçişi 03:00
def scen_daystart(b, open_app):
    name = f"D gün geçişi 03:00 ({'açık' if open_app else 'kapatıp açarak'})"; RAN.append(name)
    IST = "Europe/Istanbul"
    r = Run(b, name, IST, utc(2026, 5, 5, 20, 0, IST))
    try:
        r.ev("state.settings.dayStartHour = 3; renderAll()")
        move = (lambda t: (r.set_time(t), r.run(31000))) if open_app else (lambda t: r.reload_same(t, "gece"))
        r.eat(1)
        move(utc(2026, 5, 5, 23, 30, IST)); r.eat(1)
        for hh, mm in ((0, 10), (1, 30), (2, 59)):
            move(utc(2026, 5, 6, hh, mm, IST))
            if r.ev("state.today") != "2026-05-05": r.find(1, f"{hh:02d}:{mm:02d}'te gün {r.ev('state.today')} (03:00'e kadar 5 Mayıs olmalı)")
            if hh == 1: r.eat(1)
        move(utc(2026, 5, 6, 3, 1, IST))
        if r.ev("state.today") != "2026-05-06": r.find(1, f"03:01'de gün değişmedi: {r.ev('state.today')}")
        r.check_logs("03:01")
        if r.ev("dayMeals().some(m => m.done)"): r.find(2, "03:01 yeni gün: öğün tikleri sıfırlanmadı")
        # Gece 01:00 elle "Yeni gün" sonra 03:01 otomatik: manual özet ezilmemeli
        r.eat(2); move(utc(2026, 5, 7, 1, 0, IST))
        e = r.ev("Math.round(eatenTotals().cal)")
        r.ev("() => { const p = manualNewDay(); setTimeout(() => { const ok = document.getElementById('uiDlgOk'); if (ok) ok.click(); }, 0); }"); r.run(200); r.pg.wait_for_timeout(200)
        arch = r.ev("Math.round(num((state.dailyLogs['2026-05-06']||{}).eatenKcal, -1))")
        if arch < e - 2: r.find(1, f"Yeni gün (01:00): 6 Mayıs arşivi {arch}, yenen {e}")
        st = r.ev("state.today")
        DESIGN.append(f"{name}: gece 01:00'de elle 'Yeni gün' → kayıtlı gün {st} (gün geçişi 03:00 olduğu için mantıksal gün hâlâ 6 Mayıs; düğme o günü sıfırlar ama tarih aynı kalır)")
        after = r.eat(1)[1]   # 'Yeni gün'den sonra (01:00–03:00) yenen
        move(utc(2026, 5, 7, 3, 5, IST))
        fin = r.ev("Math.round(num((state.dailyLogs['2026-05-06']||{}).eatenKcal, -1))")
        if fin < e - 2: r.find(1, f"03:05 otomatik geçiş elle arşivlenen 6 Mayıs'ı ezdi: {e} → {fin}")
        elif after > 0 and fin < e + after - 2:
            r.find(2, f"'Yeni gün'e basıldıktan sonra aynı tarihte yenen {after} kcal hiçbir güne yazılmadı: 6 Mayıs = {fin} (önce {e}, sonra {after}; v36 kuralı 'büyük olan' tutuyor, toplamıyor)")
        r.check_logs("son"); r.reload_same(None, "son")
    except Exception as e:
        r.find(1, "SİMÜLASYON: " + "".join(traceback.format_exception_only(type(e), e)).strip()[:300])
    finally:
        try: r.close()
        except Exception: pass

def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(A.port)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); t0 = time.time()
    try:
        with sync_playwright() as p:
            b = (p.webkit if A.webkit else p.chromium).launch()
            for oa in (True, False):
                scen_dst(b, "ilkbahar 2027-03-14", (2027, 3, 13), oa)
                scen_dst(b, "sonbahar 2026-11-01", (2026, 10, 31), oa)
            scen_travel(b)
            for oa in (True, False): scen_clock(b, oa)
            for oa in (True, False): scen_daystart(b, oa)
            b.close()
    finally:
        srv.terminate()
    os.makedirs(os.path.join(REPO, "build", "sim"), exist_ok=True)
    L = ["# Saat dilimi / saat değişimi simülasyonu", "", f"- Motor: {ENG}, süre {(time.time()-t0)/60:.1f} dk", "- Senaryolar: " + "; ".join(RAN), "",
         "## Bulgular (1 = veri/işlev, 2 = tutarsızlık, 3 = küçük)", ""]
    seen = set()
    for pr, sc, m in sorted(FINDINGS):
        if (sc, m) in seen: continue
        seen.add((sc, m)); L.append(f"- **[{pr}]** {sc}: {m}")
    if not FINDINGS: L.append("Bulgu yok.")
    L += ["", "## Tasarım gereği davranışlar (hata sayılmadı)", ""] + [f"- {x}" for x in dict.fromkeys(DESIGN)]
    out = os.path.join(REPO, "build", "sim", f"ZAMAN{'_webkit' if A.webkit else ''}.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    sys.exit(1 if any(p == 1 for p, _, _ in FINDINGS) else 0)

if __name__ == "__main__":
    main()
