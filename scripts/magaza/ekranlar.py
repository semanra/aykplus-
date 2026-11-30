# Aşama 6: App Store ekran görüntüleri (TR + EN).
# 1) Örnek içerikle (kurulumdaki örnek menü / ileri program / günlük esneme + 10 haftalık sahte geçmiş) uygulama ekranları çekilir.
# 2) Her ekran koyu zemin + üst başlıkla mağaza boyutlarına yerleştirilir: iPhone 6,9" 1320×2868, 6,5" 1284×2778, iPad 13" 2064×2752.
# Çıktı: build/magaza/<dil>/<boyut>/NN-ad.png  (+ build/magaza/ham/ çekilmiş ham ekranlar). Kullanım: python scripts/magaza/ekranlar.py
import os, sys, base64, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "kontrol")); sys.path.insert(0, os.path.join(REPO, "tests"))
from ortak import server, NO_ANIM
from playwright.sync_api import sync_playwright

OUT = os.path.join(REPO, "build", "magaza")
FONT = os.path.join(REPO, "src", "markup.html")

SETUP = r"""async (lang) => {
  setLang(lang); if (lang === 'en') await loadFoodsEn();
  const D = 864e5, now = Date.now(), key = x => todayStr(new Date(x)), st = state.settings;
  st.sex = 'male'; st.age = 31; st.height = 181; st.goal = 'lose'; st.activity = 'mid'; st.targetWeight = 78; st.proteinHigh = false;
  st.bodyFat = 0; st.targetBodyFat = 0; state.deficit = 500; state.weight = 84.2; state.customIconDataUrl = '';
  state.supplementList = lang === 'en' ? [{ id: 's1', name: 'Creatine (5 g)' }, { id: 's2', name: 'Omega-3' }, { id: 's3', name: 'Vitamin D' }]
                                       : [{ id: 's1', name: 'Kreatin (5 g)' }, { id: 's2', name: 'Omega-3' }, { id: 's3', name: 'D vitamini' }];
  state.supplements = { s1: true, s2: false, s3: false };
  state.dayType = 'train';
  const cal = getTargets().calTarget;
  state.meals = buildSampleMenu(cal); state.restMeals = buildSampleMenu(cal); state.dayPlan = null;
  state.workoutDays = samplePrograms('pro'); state.activeWorkoutDayIdx = 0;
  state.mobilityRoutine.routines = [sampleMobility()];
  // 10 haftalık geçmiş: programın 4 günü, haftada 3–4 antrenman, kilolar yavaşça artar
  const base = { "Barbell Bench Press": 70, "Barbell Bent-Over Row (Overhand / Underhand)": 60, "Overhead Dumbbell Shoulder Press (Seated / Standing)": 20,
    "Lat Pulldown (Wide Grip / Geniş Tutuş)": 55, "Dumbbell Lateral Raise": 8, "Triceps Rope/Bar Pushdown": 25, "Standing Barbell / EZ-Bar Curl": 25,
    "Barbell Back Squat (High-Bar / Low-Bar)": 90, "Romanian Deadlift (RDL - Barbell)": 80, "Leg Press (45 Derece)": 160, "Seated Leg Curl": 40,
    "Standing Calf Raise (Makine veya Smith)": 60, "Incline Dumbbell Press": 24, "Seated Cable Row (V-Bar / Close Grip)": 55, "Cable Fly (Mid-Pulley)": 12.5,
    "Face Pull (Rope)": 20, "Hammer Curl (Dumbbell)": 14, "Skullcrusher (EZ-Bar / Dumbbell Alna Triceps)": 25, "Conventional Deadlift": 120, "Hack Squat": 80,
    "Barbell Hip Thrust": 90, "Leg Extension (Çift Bacak)": 45, "Lying Leg Curl": 35, "Seated Calf Raise": 40 };
  const mOf = n => autoMuscle(n) || "";
  state.workoutLogs = []; state.exerciseHistory = {};
  for (let w = 9; w >= 0; w--) [0, 1, 3, 4].forEach((dd, di) => {
    const ts = now - (w * 7 + (6 - dd)) * D - 5 * 3600e3; if (w === 0 && di > 1) return;
    const day = state.workoutDays[di], logId = 'h' + w + di; let vol = 0, sets = 0;
    day.exercises.forEach(ex => {
      if (ex.kind !== 'weight' || !(ex.name in base)) return;
      const step = base[ex.name] >= 40 ? 2.5 : 1, kg = base[ex.name] + Math.floor((9 - w) / 2) * step;
      const ss = [0, 1, 2].map(i => ({ kg, reps: [9, 8, 7][i], e: i === 2 ? 3 : 2 }));
      vol += ss.reduce((a, s) => a + s.kg * s.reps, 0); sets += ss.length;
      (state.exerciseHistory[exKey(ex.name)] = state.exerciseHistory[exKey(ex.name)] || []).push({ ts, logId, kind: 'weight', name: ex.name, muscle: mOf(ex.name), sets: ss });
      ex.sets.forEach(s => { s.kg = kg + step; });
    });
    state.workoutLogs.push({ id: logId, ts, day: day.name, volume: vol, sets, durationMin: 58 + (w % 3) * 6, cardioMin: 0, cardioKm: 0, prs: w === 0 ? 2 : 0 });
  });
  state.workoutLogs.sort((a, b) => a.ts - b.ts);
  state.weightLogs = [];
  for (let i = 63; i >= 0; i--) if (i % 2 === 0) state.weightLogs.push({ date: fmtDateStore(now - i * D), weight: +(89.4 - (63 - i) * 0.082 + ((i * 7) % 5) * 0.1).toFixed(1), ts: now - i * D });
  state.weight = state.weightLogs[state.weightLogs.length - 1].weight;
  state.measurements = [{ ts: now - 42 * D, bel: 96, gogus: 108, kol: 38 }, { ts: now - 2 * D, bel: 92.5, gogus: 107, kol: 38.5 }];
  state.dailyLogs = {};
  for (let i = 1; i <= 40; i++) { const k = key(now - i * D); state.dailyLogs[k] = { kcal: cal, p: getTargets().proTarget, eatenKcal: Math.round(cal * [0.98, 1.03, 0.95, 1.0, 1.08, 0.97, 0.99][i % 7]), eatenP: Math.round(getTargets().proTarget * [0.95, 1.0, 0.9, 1.02][i % 4]), mealsDone: 4, mealsTotal: 4, water: [3.1, 3.4, 2.8, 3.2, 3.0][i % 5], calTarget: cal, proTarget: getTargets().proTarget }; }
  state.mobilityLog = {}; [1, 2, 4, 6, 8, 9, 11].forEach(i => { state.mobilityLog[key(now - i * D)] = ["Couch Stretch", "Quadruped Cat-Cow"]; });
  const m = dayMeals(); if (m[0]) m[0].done = true; if (m[1]) m[1].done = true;
  state.waterLiters = 1.75; state.lastBackupAt = now; state.backupSnoozeUntil = now + 9e9;
  state.activeTab = 'nutrition'; state.nutriView = 'today';
  renderAll(); window.scrollTo(0, 0);
}"""

WAIT_SHARE = "return new Promise(r => { const w = () => document.querySelector('#shareTrack [data-share-tpl] img[src]') ? setTimeout(r, 400) : setTimeout(w, 50); w(); })"
# (ad, js, kök seçici veya None) — sırayla
SHOTS = [
  ("01-beslenme", "switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)", None),
  ("02-antrenman", "switchTab('gym'); setGymView('today'); startWorkout(); [[0,0],[0,1],[0,2],[1,0]].forEach(([e,s]) => toggleSetDone(e,s)); state.workoutStartedAt = Date.now() - 52 * 60e3; startTimer(90); window.scrollTo(0, 0)", None),
  ("03-kas-haritasi", "stopTimer(); void finishAndLogWorkout(); return new Promise(r => setTimeout(() => { document.getElementById('uiDlgOk').click(); setTimeout(r, 900); }, 300))", "#finishModal"),
  ("04-ilerleme", "closeModal('finishModal'); switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0)", None),
  ("05-mobilite", "switchTab('mobility'); mobSesStart(mobRoutines()[0].id)", "#mobTimer"),
  ("06-besinler", "mobTimerClose(); switchTab('nutrition'); setNutriView('foods'); window.scrollTo(0, 0)", None),
  ("07-paylasim", "switchTab('gym'); void openShareCard(state.workoutLogs.length - 1); " + WAIT_SHARE, "#shareModal"),
]
CAPTIONS = {
  "tr": {"01-beslenme": ("Hedefine göre", "kalori ve makro"), "02-antrenman": ("Her seti kaydet", "sayaç hazır"),
         "03-kas-haritasi": ("Hangi kas", "ne kadar çalıştı"), "04-ilerleme": ("Gücün artıyor", "grafikte gör"),
         "05-mobilite": ("Esnemeyi", "unutma"), "06-besinler": ("Binlerce besin", "barkod ve etiket"),
         "07-paylasim": ("Antrenmanını", "paylaş")},
  "en": {"01-beslenme": ("Calories & macros", "for your goal"), "02-antrenman": ("Log every set", "rest timer built in"),
         "03-kas-haritasi": ("See the muscles", "you worked"), "04-ilerleme": ("Watch your", "strength grow"),
         "05-mobilite": ("Never skip", "mobility"), "06-besinler": ("Thousands of foods", "barcode & label scan"),
         "07-paylasim": ("Share your", "workout")},
}
# boyut adı: (CSS genişlik, CSS yükseklik, ölçek, ham ekran görünümü)
SIZES = {"iphone-6.9": (440, 956, 3, "phone"), "iphone-6.5": (428, 926, 3, "phone"), "ipad-13": (1032, 1376, 2, "ipad")}
RAW_VIEW = {"phone": (390, 844, 3), "ipad": (820, 1180, 2)}

def shoot_raw(p, url, lang, view):
    w, h, s = RAW_VIEW[view]
    b = p.chromium.launch()
    ctx = b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": w, "height": h}, device_scale_factor=s)
    ctx.add_init_script(NO_ANIM + ";window.AYK_PF_FLAT = false;")
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_function("window.aykBooted === true"); pg.evaluate(SETUP, lang); pg.wait_for_timeout(500)
    d = os.path.join(OUT, "ham", lang, view); os.makedirs(d, exist_ok=True)
    for name, js, root in SHOTS:
        pg.evaluate("async () => { " + js + " }"); pg.wait_for_timeout(700)
        pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        pg.screenshot(path=os.path.join(d, name + ".png"))
    b.close()
    if errs: print("SAYFA HATASI", lang, view, errs[:3])
    return d

FRAME = """<!doctype html><html lang="%(lang)s"><head><meta charset="utf-8"><style>
@font-face { font-family: AYKD; src: url(data:font/woff2;base64,%(font)s) format('woff2'); }
html,body{margin:0;height:100%%;background:#000;overflow:hidden}
body{background:radial-gradient(120%% 60%% at 50%% 0%%, rgba(31,209,193,.28), rgba(0,0,0,0) 60%%), #050607;display:flex;flex-direction:column;align-items:center}
h1{font-family:AYKD,'Arial Narrow',sans-serif;font-style:italic;font-weight:800;color:#fff;text-align:center;text-transform:uppercase;letter-spacing:.5px;
   font-size:%(fs)spx;line-height:1.02;margin:%(top)spx 16px 0}
h1 span{color:#1FD1C1;display:block}
h1,h1 span{white-space:nowrap}
.ph{margin-top:%(gap)spx;width:%(pw)spx;border-radius:%(rad)spx;overflow:hidden;box-shadow:0 0 0 2px #2A2A2E,0 30px 80px rgba(31,209,193,.18)}
.ph img{display:block;width:100%%}
</style></head><body><h1>%(l1)s<span>%(l2)s</span></h1><div class="ph"><img src="data:image/png;base64,%(img)s"></div></body></html>"""

def font_b64():
    import re
    src = open(FONT, encoding="utf-8").read()
    m = re.search(r"font-family:\s*['\"]?AYKDisplay['\"]?;[^}]*?url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)", src)
    return m.group(1) if m else ""

def compose(p, raw_dirs):
    fb = font_b64(); b = p.chromium.launch()
    for lang in ("tr", "en"):
        for size, (w, h, s, view) in SIZES.items():
            d = os.path.join(OUT, lang, size); os.makedirs(d, exist_ok=True)
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=s); pg = ctx.new_page()
            for name, _, _ in SHOTS:
                img = base64.b64encode(open(os.path.join(raw_dirs[(lang, view)], name + ".png"), "rb").read()).decode()
                l1, l2 = CAPTIONS[lang][name]
                phone = view == "phone"
                html = FRAME % {"lang": lang, "font": fb, "fs": 40 if phone else 64, "top": 52 if phone else 70, "gap": 30 if phone else 44,
                                "pw": int(w * (0.80 if phone else 0.72)), "rad": 36 if phone else 28, "l1": l1, "l2": l2, "img": img}
                pg.set_content(html); pg.wait_for_timeout(150)
                pg.evaluate("() => { const h = document.querySelector('h1'); let f = parseFloat(getComputedStyle(h).fontSize); while (h.scrollWidth > document.body.clientWidth - 24 && f > 20) { f -= 1; h.style.fontSize = f + 'px'; } }")
                pg.screenshot(path=os.path.join(d, name + ".png"))
            ctx.close()
    b.close()

if __name__ == "__main__":
    with server(REPO) as url, sync_playwright() as p:
        raw = {}
        for lang in ("tr", "en"):
            for view in ("phone", "ipad"):
                raw[(lang, view)] = shoot_raw(p, url, lang, view)
        compose(p, raw)
    print("Bitti:", OUT)
