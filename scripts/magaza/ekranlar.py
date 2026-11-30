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
# Mağaza sırası (ChatGPT + Gemini eleştirisi, 30 Kasım 2026): ilk ekran "hepsi tek uygulamada + hesap yok / reklam yok" vitrini,
# önemli bölge büyütülmüş kartla (callout) gösterilir, başlıklar fayda odaklı. (çıktı adı, tür, ham ekran, büyütülecek bölge seçicisi)
ORDER = [
  ("01-vitrin", "hero", None, None),
  ("02-antrenman", "dev", "02-antrenman", None),
  ("03-beslenme", "dev", "01-beslenme", ".n-hero"),
  ("04-kas-haritasi", "dev", "03-kas-haritasi", "#finMapBox"),
  ("05-ilerleme", "dev", "04-ilerleme", ".p-chart"),
  ("06-besinler", "dev", "06-besinler", None),
  ("07-mobilite", "dev", "05-mobilite", None),
  ("08-gizlilik", "priv", None, None),
  ("09-paylasim", "dev", "07-paylasim", None),
]
CALLOUT_SEL = {o[2]: o[3] for o in ORDER if o[3]}
CAPTIONS = {   # ad: (bölüm etiketi, satır 1, satır 2)
  "tr": {"01-vitrin": ("AYK+", "Antrenman, beslenme", "esneme tek yerde"), "02-antrenman": ("Antrenman", "Setini saniyede gir", "sayaç kendiliğinden"),
         "03-beslenme": ("Beslenme", "Kalori ve makro", "hedefine göre"), "04-kas-haritasi": ("Kas haritası", "Hangi kas çalıştı", "anında gör"),
         "05-ilerleme": ("İlerleme", "Güç artışını izle", "tahmini 1RM ile"), "06-besinler": ("Besinler", "1.800+ besin", "saniyede ekle"),
         "07-mobilite": ("Mobilite", "Esnemeyi atlama", "rehberli rutinler"), "08-gizlilik": ("Gizlilik", "Hesap yok. Reklam yok.", "veriler sende"),
         "09-paylasim": ("Paylaş", "Emeğini", "paylaş")},
  "en": {"01-vitrin": ("AYK+", "Workouts, macros, mobility", "all in one app"), "02-antrenman": ("Training", "Log sets in seconds", "auto rest timer"),
         "03-beslenme": ("Nutrition", "Hit your macros", "built for your goal"), "04-kas-haritasi": ("Muscle map", "See every muscle", "you worked"),
         "05-ilerleme": ("Progress", "Track your strength", "with estimated 1RM"), "06-besinler": ("Foods", "1,800+ foods", "log in seconds"),
         "07-mobilite": ("Mobility", "Never skip mobility", "guided routines"), "08-gizlilik": ("Privacy", "No account. No ads.", "your data stays yours"),
         "09-paylasim": ("Share", "Show your", "hard work")},
}
BADGES = {"tr": ["Hesap yok", "Reklam yok", "İnternetsiz çalışır"], "en": ["No account", "No ads", "Works offline"]}
PRIVACY = {"tr": ["Hesap yok, üyelik yok", "Reklam ve izleme yok", "Veriler telefonunda", "Kendi iCloud'una otomatik yedek"],
           "en": ["No account, no sign-up", "No ads, no tracking", "Data stays on your phone", "Automatic backup to your own iCloud"]}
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
    boxes = {}
    for name, js, root in SHOTS:
        pg.evaluate("async () => { " + js + " }"); pg.wait_for_timeout(700)
        pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        pg.screenshot(path=os.path.join(d, name + ".png"))
        sel = CALLOUT_SEL.get(name)
        if sel:
            boxes[name] = pg.evaluate("s => { const e = [...document.querySelectorAll(s)].find(x => x.getBoundingClientRect().height > 0); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }", sel)
    json.dump(boxes, open(os.path.join(d, "kutular.json"), "w"))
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
.top{position:relative;z-index:3;display:flex;flex-direction:column;align-items:center;margin-top:%(top)spx}
.brand{display:flex;align-items:center;gap:%(bgap)spx;margin-bottom:%(kgap)spx}
.brand img{width:%(icon)spx;height:%(icon)spx;border-radius:22%%;box-shadow:0 6px 24px rgba(31,209,193,.35)}
.brand b{font-family:AYKD;font-style:italic;font-weight:800;color:#fff;font-size:%(bfs)spx;letter-spacing:.5px}
.kick{color:#1FD1C1;font-weight:700;font-size:%(kfs)spx;letter-spacing:.24em;text-transform:uppercase;margin-bottom:%(kgap)spx;display:flex;align-items:center;gap:10px}
.kick:before,.kick:after{content:'';width:%(line)spx;height:1.5px;background:linear-gradient(90deg,transparent,#1FD1C1)}
.kick:after{background:linear-gradient(90deg,#1FD1C1,transparent)}
h1{font-family:AYKD,'Arial Narrow',sans-serif;font-style:italic;font-weight:800;color:#fff;text-align:center;text-transform:uppercase;letter-spacing:.3px;
   font-size:%(fs)spx;line-height:1.0;margin:0 16px;white-space:nowrap}
h1 span{display:block;background:linear-gradient(90deg,#5FF5E6,#1FD1C1);-webkit-background-clip:text;color:transparent;padding-right:.08em}
.badges{display:flex;gap:%(bdg)spx;margin-top:%(bdm)spx}
.badges i{font-style:normal;color:#E7FFFC;font-weight:650;font-size:%(bdf)spx;padding:%(bdp)spx %(bdp2)spx;border-radius:99px;background:rgba(31,209,193,.14);box-shadow:0 0 0 1px rgba(31,209,193,.45) inset}
.stage{position:relative;z-index:1;flex:1;width:100%%}
.dev{position:absolute;padding:var(--bz);border-radius:var(--dr);
  background:linear-gradient(145deg,#3a3d42,#16171a 40%%,#0b0c0d 60%%,#2b2d31);box-shadow:0 0 0 1.5px #4a4d52 inset,0 40px 90px rgba(0,0,0,.8),0 0 120px rgba(31,209,193,.16)}
.scr{position:relative;border-radius:var(--sr);overflow:hidden;background:#000}
.sb{display:flex;align-items:center;justify-content:space-between;color:#fff;font-weight:600;background:#000}
.scr img{display:block;width:100%%}
.co{position:absolute;z-index:4;border-radius:%(cor)spx;overflow:hidden;box-shadow:0 0 0 1.5px rgba(31,209,193,.7),0 30px 70px rgba(0,0,0,.85),0 0 60px rgba(31,209,193,.25);background-repeat:no-repeat}
.list{position:relative;z-index:1;margin-top:%(lgap0)spx;width:%(lw)spx;display:flex;flex-direction:column;gap:%(lg)spx}
.row{display:flex;align-items:center;gap:%(rg)spx;padding:%(rp)spx;border-radius:%(rr)spx;background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,.02));box-shadow:0 0 0 1px rgba(255,255,255,.08) inset}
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

def device(view, img, dw, u, style=""):
    """Cihaz çerçevesi; dw = dış genişlik (px). Konum style ile verilir."""
    ph = view == "phone"; rw = RAW_VIEW[view][0]
    bz = dw * (0.031 if ph else 0.02); sw = dw - 2 * bz; k = sw / rw
    sbh = STATUS_H[view] * k
    sb = (f'<div class="sb" style="height:{sbh:.1f}px;padding:0 {sw * 0.075:.1f}px;font-size:{sbh * (0.32 if ph else 0.5):.1f}px">'
          f'<span>9:41</span>{STATUS_SVG % {"h": round(sbh * (0.30 if ph else 0.42), 1)}}</div>')
    vars_ = f"--bz:{bz:.1f}px;--dr:{dw * (0.165 if ph else 0.04):.1f}px;--sr:{sw * (0.135 if ph else 0.025):.1f}px;width:{dw:.1f}px;"
    return f'<div class="dev" style="{vars_}{style}"><div class="scr">{sb}<img src="data:image/png;base64,{img}"></div></div>', bz, sbh, k

def page_html(lang, view, w, h, name, kind, raw_dir, fb, icon):
    k, l1, l2 = CAPTIONS[lang][name]
    ph = view == "phone"; u = w / (440 if ph else 1032)
    g = dict(font=fb, grid=int(28 if ph else 44), top=int((40 if ph else 60) * u), kfs=round((12.5 if ph else 20) * u, 1), kgap=int((11 if ph else 16) * u),
             line=int((22 if ph else 40) * u), fs=round((40 if ph else 66) * u, 1), bgap=int(10 * u), icon=int((34 if ph else 56) * u), bfs=round((24 if ph else 40) * u, 1),
             bdg=int(8 * u), bdm=int((14 if ph else 22) * u), bdf=round((12.5 if ph else 20) * u, 1), bdp=int((6 if ph else 9) * u), bdp2=int((12 if ph else 18) * u),
             cor=int((18 if ph else 22) * u), lgap0=int((40 if ph else 64) * u), lw=int(w * (0.84 if ph else 0.62)), lg=int((12 if ph else 18) * u), rg=int((14 if ph else 22) * u),
             rp=int((16 if ph else 26) * u), rr=int((20 if ph else 30) * u), ics=int((40 if ph else 64) * u), icr=int((12 if ph else 18) * u),
             rfs=round((16.5 if ph else 27) * u, 1), lgap=int((44 if ph else 70) * u), licon=int((84 if ph else 130) * u))
    css = CSS % g
    head = f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}</style></head><body>'
    if kind == "hero":
        badges = "".join(f"<i>{x}</i>" for x in BADGES[lang])
        top = f'<div class="top"><div class="brand"><img src="data:image/png;base64,{icon}"><b>AYK+</b></div><h1>{l1}<span>{l2}</span></h1><div class="badges">{badges}</div></div>'
        cw = w * (0.66 if ph else 0.47); sw_ = w * (0.54 if ph else 0.40)
        side = lambda nm, st: device(view, b64(os.path.join(raw_dir, nm + ".png")), sw_, u, st)[0]
        left = side("01-beslenme", f"left:{-w * (0.05 if ph else 0.0):.0f}px;top:{h * 0.07:.0f}px;transform:rotate(-10deg);filter:brightness(.8)")
        right = side("03-kas-haritasi", f"right:{-w * (0.05 if ph else 0.0):.0f}px;top:{h * 0.07:.0f}px;transform:rotate(10deg);filter:brightness(.8)")
        center = device(view, b64(os.path.join(raw_dir, "02-antrenman.png")), cw, u, f"left:{(w - cw) / 2:.0f}px;top:{h * 0.02:.0f}px;z-index:2")[0]
        return head + top + f'<div class="stage">{left}{right}{center}</div></body></html>'
    top = f'<div class="top"><div class="kick">{k}</div><h1>{l1}<span>{l2}</span></h1></div>'
    if kind == "priv":
        rows = "".join(f'<div class="row"><div class="ic">{CHECK}</div><span>{x}</span></div>' for x in PRIVACY[lang])
        return head + top + f'<div class="list">{rows}</div><img class="logo" src="data:image/png;base64,{icon}"></body></html>'
    raw = dict((o[0], o[2]) for o in ORDER)[name]
    img = b64(os.path.join(raw_dir, raw + ".png"))
    dw = w * (0.80 if ph else 0.74)
    dev, bz, sbh, kk = device(view, img, dw, u, f"left:{(w - dw) / 2:.0f}px;top:{int((26 if ph else 40) * u)}px")
    co = ""
    boxes = json.load(open(os.path.join(raw_dir, "kutular.json")))
    bx = boxes.get(raw)
    if bx:
        x, y, bw, bh = bx; pad = 6; x -= pad; y -= pad; bw += 2 * pad; bh += 2 * pad
        scale = (w * (0.90 if ph else 0.62)) / bw          # büyütülmüş kart genişliği
        cw_, ch_ = bw * scale, bh * scale
        rw = RAW_VIEW[view][0]; full_w = rw * scale
        top_px = int((26 if ph else 40) * u) + bz + sbh + (y + bh) * kk - ch_ * 0.35   # kartın alt kısmı cihazdaki yerine yakın
        co = (f'<div class="co" style="left:{(w - cw_) / 2:.0f}px;top:{top_px:.0f}px;width:{cw_:.0f}px;height:{ch_:.0f}px;'
              f'background-image:url(data:image/png;base64,{img});background-size:{full_w:.1f}px auto;background-position:{-x * scale:.1f}px {-y * scale:.1f}px"></div>')
    return head + top + f'<div class="stage">{dev}{co}</div></body></html>'

FIT_JS = """() => { const h = document.querySelector('h1'); let f = parseFloat(getComputedStyle(h).fontSize);
  while (h.scrollWidth > document.body.clientWidth - 28 && f > 18) { f -= 1; h.style.fontSize = f + 'px'; }
  const st = document.querySelector('.stage'); if (!st) return;
  st.querySelectorAll('.dev').forEach(d => { const r = d.getBoundingClientRect(); const lim = innerHeight * 0.975;
    if (r.bottom > lim && !d.style.transform) { const k = (lim - r.top) / r.height; const w = parseFloat(d.style.width) * k;
      const L = (innerWidth - w) / 2; d.style.width = w + 'px'; d.style.left = L + 'px';
      d.style.setProperty('--bz', parseFloat(getComputedStyle(d).getPropertyValue('--bz')) * k + 'px');
      const sb = d.querySelector('.sb'); sb.style.height = sb.offsetHeight * k + 'px'; } }); }"""

def compose(p, raw_dirs):
    fb = font_b64(); icon = b64(os.path.join(REPO, "icon-512.png")); b = p.chromium.launch()
    for lang in ("tr", "en"):
        for size, (w, h, s, view) in SIZES.items():
            d = os.path.join(OUT, lang, size); os.makedirs(d, exist_ok=True)
            for f in os.listdir(d): os.remove(os.path.join(d, f))
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=s); pg = ctx.new_page()
            for name, kind, _, _ in ORDER:
                pg.set_content(page_html(lang, view, w, h, name, kind, raw_dirs[(lang, view)], fb, icon)); pg.wait_for_timeout(200)
                pg.evaluate(FIT_JS)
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
