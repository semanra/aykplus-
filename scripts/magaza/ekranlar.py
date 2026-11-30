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
CAPTIONS = {   # ad: (bölüm etiketi, satır 1, satır 2)
  "tr": {"01-beslenme": ("Beslenme", "Hedefine göre", "kalori ve makro"), "02-antrenman": ("Antrenman", "Her seti kaydet", "sayaç hazır"),
         "03-kas-haritasi": ("Kas haritası", "Hangi kas", "ne kadar çalıştı"), "04-ilerleme": ("İlerleme", "Gücün artıyor", "grafikte gör"),
         "05-mobilite": ("Mobilite", "Esnemeyi", "unutma"), "06-besinler": ("Besinler", "Binlerce besin", "barkod ve etiket"),
         "07-paylasim": ("Paylaş", "Antrenmanını", "paylaş"), "08-gizlilik": ("Gizlilik", "Verilerin", "sende")},
  "en": {"01-beslenme": ("Nutrition", "Calories & macros", "for your goal"), "02-antrenman": ("Training", "Log every set", "rest timer built in"),
         "03-kas-haritasi": ("Muscle map", "See the muscles", "you worked"), "04-ilerleme": ("Progress", "Watch your", "strength grow"),
         "05-mobilite": ("Mobility", "Never skip", "mobility"), "06-besinler": ("Foods", "Thousands of foods", "barcode & label scan"),
         "07-paylasim": ("Share", "Share your", "workout"), "08-gizlilik": ("Privacy", "Your data", "stays yours")},
}
PRIVACY = {"tr": ["Hesap yok, üyelik yok", "Reklam ve izleme yok", "Her şey telefonunda", "iCloud'a otomatik yedek"],
           "en": ["No account, no sign-up", "No ads, no tracking", "Everything stays on your phone", "Automatic iCloud backup"]}
# boyut adı: (CSS genişlik, CSS yükseklik, ölçek, cihaz)
SIZES = {"iphone-6.9": (440, 956, 3, "phone"), "iphone-6.5": (428, 926, 3, "phone"), "ipad-13": (1032, 1376, 2, "ipad")}
STATUS_H = {"phone": 47, "ipad": 24}          # cihazın saat/pil çubuğu (ham ekran bu kadar kısa çekilir)
RAW_VIEW = {"phone": (390, 844 - 47, 3), "ipad": (820, 1180 - 24, 2)}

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

STATUS_SVG = """<svg viewBox="0 0 74 13" height="%(h)s" fill="#fff"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0.5" width="3" height="11.5" rx="1"/>
<path d="M31 11.6l2-2.2a3 3 0 0 0-4 0zM27.6 7.9l1.3 1.4a4.6 4.6 0 0 1 6.2 0l1.3-1.4a6.6 6.6 0 0 0-8.8 0zM25.3 5.4l1.3 1.4a8 8 0 0 1 10.8 0l1.3-1.4a10 10 0 0 0-13.4 0z" transform="translate(-1 0)"/>
<rect x="47.5" y="0.75" width="22" height="11.5" rx="3.3" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.2"/><rect x="49.5" y="2.7" width="18" height="7.6" rx="1.8"/><path d="M71 4.6v3.8a2 2 0 0 0 0-3.8z" fill-opacity=".45"/></svg>"""

CSS = """@font-face { font-family: AYKD; src: url(data:font/woff2;base64,%(font)s) format('woff2'); }
*{box-sizing:border-box}
html,body{margin:0;height:100%%;overflow:hidden}
body{background:#030405;font-family:-apple-system,'Segoe UI',system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;position:relative}
body:before{content:'';position:absolute;inset:0;background:radial-gradient(90%% 45%% at 50%% 0%%, rgba(31,209,193,.30), transparent 70%%),radial-gradient(70%% 40%% at 50%% 105%%, rgba(31,209,193,.16), transparent 70%%)}
body:after{content:'';position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:%(grid)spx %(grid)spx;
  -webkit-mask-image:radial-gradient(80%% 50%% at 50%% 0%%,#000,transparent 75%%)}
.top{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;margin-top:%(top)spx}
.brand{display:flex;align-items:center;gap:%(bgap)spx;margin-bottom:%(kgap)spx}
.brand img{width:%(icon)spx;height:%(icon)spx;border-radius:22%%;box-shadow:0 6px 24px rgba(31,209,193,.35)}
.brand b{font-family:AYKD;font-style:italic;font-weight:800;color:#fff;font-size:%(bfs)spx;letter-spacing:.5px}
.kick{color:#1FD1C1;font-weight:700;font-size:%(kfs)spx;letter-spacing:.24em;text-transform:uppercase;margin-bottom:%(kgap)spx;display:flex;align-items:center;gap:10px}
.kick:before,.kick:after{content:'';width:%(line)spx;height:1.5px;background:linear-gradient(90deg,transparent,#1FD1C1)}
.kick:after{background:linear-gradient(90deg,#1FD1C1,transparent)}
h1{font-family:AYKD,'Arial Narrow',sans-serif;font-style:italic;font-weight:800;color:#fff;text-align:center;text-transform:uppercase;letter-spacing:.3px;
   font-size:%(fs)spx;line-height:1.0;margin:0 16px;white-space:nowrap}
h1 span{display:block;background:linear-gradient(90deg,#5FF5E6,#1FD1C1);-webkit-background-clip:text;color:transparent;padding-right:.08em}
"""
DEVICE_CSS = """.dev{position:relative;z-index:1;margin-top:%(gap)spx;width:%(dw)spx;padding:%(bz)spx;border-radius:%(dr)spx;
  background:linear-gradient(145deg,#3a3d42,#16171a 40%%,#0b0c0d 60%%,#2b2d31);box-shadow:0 0 0 1.5px #4a4d52 inset,0 40px 90px rgba(0,0,0,.8),0 0 120px rgba(31,209,193,.16)}
.btn{position:absolute;width:3px;border-radius:2px;background:#2b2d31}
.scr{position:relative;border-radius:%(sr)spx;overflow:hidden;background:#000}
.sb{height:%(sbh)spx;display:flex;align-items:center;justify-content:space-between;padding:0 %(sbp)spx;color:#fff;font-weight:600;font-size:%(sbf)spx;background:#000}
.island{position:absolute;top:%(it)spx;left:50%%;transform:translateX(-50%%);width:%(iw)spx;height:%(ih)spx;border-radius:99px;background:#000;z-index:2}
.scr img{display:block;width:100%%}
"""
PRIV_CSS = """.list{position:relative;z-index:1;margin-top:%(gap)spx;width:%(lw)spx;display:flex;flex-direction:column;gap:%(lg)spx}
.row{display:flex;align-items:center;gap:%(rg)spx;padding:%(rp)spx;border-radius:%(rr)spx;background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,.02));
  box-shadow:0 0 0 1px rgba(255,255,255,.08) inset}
.ic{flex:none;width:%(ics)spx;height:%(ics)spx;border-radius:%(icr)spx;background:rgba(31,209,193,.14);display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 1px rgba(31,209,193,.4) inset}
.ic svg{width:55%%;height:55%%}
.row span{color:#fff;font-weight:650;font-size:%(rfs)spx;line-height:1.2}
.logo{position:relative;z-index:1;margin-top:%(lgap)spx;width:%(licon)spx;height:%(licon)spx;border-radius:22%%;box-shadow:0 10px 40px rgba(31,209,193,.4)}
"""
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="#1FD1C1" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

def font_b64():
    import re
    src = open(FONT, encoding="utf-8").read()
    m = re.search(r"font-family:\s*['\"]?AYKDisplay['\"]?;[^}]*?url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)", src)
    return m.group(1) if m else ""

def b64(path): return base64.b64encode(open(path, "rb").read()).decode()

def page_html(lang, view, w, name, fb, icon, img):
    k, l1, l2 = CAPTIONS[lang][name]
    ph = view == "phone"; u = w / (440 if ph else 1032)   # ölçek birimi
    g = dict(font=fb, grid=int(28 if ph else 44), top=int((44 if ph else 64) * u), kfs=round((12.5 if ph else 20) * u, 1), kgap=int((12 if ph else 18) * u),
             line=int((22 if ph else 40) * u), fs=round((42 if ph else 70) * u, 1), bgap=int(10 * u), icon=int((34 if ph else 56) * u), bfs=round((24 if ph else 40) * u, 1))
    css = CSS % g
    brand = f'<div class="brand"><img src="data:image/png;base64,{icon}"><b>AYK+</b></div>' if name == "01-beslenme" else ""
    top = f'<div class="top">{brand}<div class="kick">{k}</div><h1>{l1}<span>{l2}</span></h1></div>'
    if name == "08-gizlilik":
        pc = PRIV_CSS % dict(gap=int((40 if ph else 64) * u), lw=int(w * (0.84 if ph else 0.62)), lg=int((12 if ph else 18) * u), rg=int((14 if ph else 22) * u),
                             rp=int((16 if ph else 26) * u), rr=int((20 if ph else 30) * u), ics=int((40 if ph else 64) * u), icr=int((12 if ph else 18) * u),
                             rfs=round((17 if ph else 27) * u, 1), lgap=int((44 if ph else 70) * u), licon=int((84 if ph else 130) * u))
        rows = "".join(f'<div class="row"><div class="ic">{CHECK}</div><span>{x}</span></div>' for x in PRIVACY[lang])
        return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}{pc}</style></head><body>{top}<div class="list">{rows}</div><img class="logo" src="data:image/png;base64,{icon}"></body></html>'
    dw = int(w * (0.80 if ph else 0.76)); bz = round((11 if ph else 16) * u, 1)
    sw = dw - 2 * bz
    sbh = STATUS_H[view] * sw / (390 if ph else 820)
    dc = DEVICE_CSS % dict(gap=int((30 if ph else 48) * u), dw=dw, bz=bz, dr=round((58 if ph else 40) * u, 1),
                           sr=round((48 if ph else 26) * u, 1), sbh=round(sbh, 1), sbp=round((26 if ph else 22) * u, 1), sbf=round((14 if ph else 11) * u, 1),
                           it=round(9 * u, 1) if ph else 0, iw=round(96 * u, 1) if ph else 0, ih=round(28 * u, 1) if ph else 0)
    clock = "9:41"
    sb = f'<div class="sb"><span>{clock}</span>{STATUS_SVG % {"h": round(sbh * (0.30 if ph else 0.42), 1)}}</div>'
    island = '<div class="island"></div>' if ph else ""
    btns = ('<div class="btn" style="left:-2px;top:22%;height:7%"></div><div class="btn" style="left:-2px;top:31%;height:7%"></div><div class="btn" style="right:-2px;top:26%;height:11%"></div>' if ph else "")
    dev = f'<div class="dev">{btns}<div class="scr">{island}{sb}<img src="data:image/png;base64,{img}"></div></div>'
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}{dc}</style></head><body>{top}{dev}</body></html>'

def compose(p, raw_dirs):
    fb = font_b64(); icon = b64(os.path.join(REPO, "icon-512.png")); b = p.chromium.launch()
    names = [n for n, _, _ in SHOTS] + ["08-gizlilik"]
    for lang in ("tr", "en"):
        for size, (w, h, s, view) in SIZES.items():
            d = os.path.join(OUT, lang, size); os.makedirs(d, exist_ok=True)
            for f in os.listdir(d): os.remove(os.path.join(d, f))
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=s); pg = ctx.new_page()
            for name in names:
                img = b64(os.path.join(raw_dirs[(lang, view)], name + ".png")) if name != "08-gizlilik" else ""
                pg.set_content(page_html(lang, view, w, name, fb, icon, img)); pg.wait_for_timeout(200)
                pg.evaluate("() => { const h = document.querySelector('h1'); let f = parseFloat(getComputedStyle(h).fontSize); while (h.scrollWidth > document.body.clientWidth - 28 && f > 20) { f -= 1; h.style.fontSize = f + 'px'; } "
                            "const d = document.querySelector('.dev'); if (d) { const avail = innerHeight - d.offsetTop - innerHeight * 0.035; "
                            "if (d.offsetHeight > avail) { const k = avail / d.offsetHeight; d.style.width = (d.offsetWidth * k) + 'px'; d.style.padding = (parseFloat(getComputedStyle(d).paddingTop) * k) + 'px'; "
                            "const sb = d.querySelector('.sb'); sb.style.height = (sb.offsetHeight * k) + 'px'; } } }")
                pg.screenshot(path=os.path.join(d, name + ".png"))
            ctx.close()
    b.close()

if __name__ == "__main__":
    only_compose = "--yalniz-cerceve" in sys.argv   # ham ekranlar varsa yeniden çekmeden yalnız çerçeveyi üret
    with server(REPO) as url, sync_playwright() as p:
        raw = {}
        for lang in ("tr", "en"):
            for view in ("phone", "ipad"):
                raw[(lang, view)] = os.path.join(OUT, "ham", lang, view) if only_compose else shoot_raw(p, url, lang, view)
        compose(p, raw)
    print("Bitti:", OUT)
