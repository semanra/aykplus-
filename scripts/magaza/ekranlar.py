# Aşama 6: App Store ekran görüntüleri (TR + EN).
# 1) Örnek içerikle (kurulumdaki örnek menü / ileri program / günlük esneme + 10 haftalık sahte geçmiş) uygulama ekranları çekilir.
# 2) Her ekran bölüm renginde zemin + üst başlıkla mağaza boyutlarına yerleştirilir: iPhone 6,9" 1320×2868, 6,5" 1284×2778, iPad 13" 2064×2752.
# v4 (1 Aralık 2026, ChatGPT + Gemini ortak kararı): cihaz çerçevesi YOK; tek büyük gerçek ekran (yuvarlak köşe), her ekranda tek mesaj,
# aynı kart iki kez gösterilmez, bölüm renkleri uygulamadaki gibi (Mobilite lavanta), gizlilik ekranı gerçek Profil → Yedekleme sayfasıyla.
# Çıktı: build/magaza/<dil>/<boyut>/NN-ad.png  (+ build/magaza/ham/ çekilmiş ham ekranlar).
# Kullanım: python scripts/magaza/ekranlar.py [--yalniz-cerceve] [--dil tr] [--boyut iphone-6.9]
import os, sys, base64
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
# (ham ekran adı, js) — sırayla çekilir
SHOTS = [
  ("01-beslenme", "switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)"),
  ("02-antrenman", "switchTab('gym'); setGymView('today'); startWorkout(); [[0,0],[0,1],[0,2],[1,0]].forEach(([e,s]) => toggleSetDone(e,s)); state.workoutStartedAt = Date.now() - 52 * 60e3; startTimer(90); window.scrollTo(0, 0)"),
  ("03-kas-haritasi", "stopTimer(); void finishAndLogWorkout(); return new Promise(r => setTimeout(() => { document.getElementById('uiDlgOk').click(); setTimeout(r, 900); }, 300))"),
  ("04-ilerleme", "closeModal('finishModal'); switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0)"),
  ("05-mobilite", "switchTab('mobility'); mobSesStart(mobRoutines()[0].id)"),
  ("06-besinler", "mobTimerClose(); switchTab('nutrition'); setNutriView('foods'); window.scrollTo(0, 0)"),
  ("07-paylasim", "switchTab('gym'); void openShareCard(state.workoutLogs.length - 1); " + WAIT_SHARE),
  ("08-gizlilik", "closeShare(); await icloudSync(true); openProfile('data'); renderBackupStatus()"),
]
# Mağaza sırası: (çıktı adı, tür, ham ekran, bölüm teması, kırpma [üst, alt] ham ekranın CSS pikseli; None = tam ekran)
ORDER = [
  ("01-vitrin", "hero", None, "gym", None),
  ("02-antrenman", "dev", "02-antrenman", "gym", "antrenman"),
  ("03-beslenme", "dev", "01-beslenme", "nutri", "beslenme"),
  ("04-ilerleme", "dev", "04-ilerleme", "prog", "ilerleme"),
  ("05-kas-haritasi", "dev", "03-kas-haritasi", "gym", "kas"),
  ("06-besinler", "dev", "06-besinler", "nutri", "besinler"),
  ("07-mobilite", "dev", "05-mobilite", "mob", "mobilite"),
  ("08-gizlilik", "priv", "08-gizlilik", "gym", "gizlilik"),
  ("09-paylasim", "dev", "07-paylasim", "gym", "paylasim"),
]
# Kırpma: (üst, alt[, sol, sağ]) ham ekranın CSS pikseli, telefon 390×844 / iPad 820×1180. Alt değer None = ekranın sonu.
CROPS = {
  "phone": {"antrenman": (0, 770), "beslenme": (0, 770), "ilerleme": (0, 770), "kas": (92, 844), "besinler": (0, 770),
            "mobilite": (0, 844), "gizlilik": (0, 378), "paylasim": (92, 844)},
  "ipad": {"gizlilik": (0, 380, 140, 680), "kas": (212, 968, 184, 636), "paylasim": (195, 986, 184, 636)},
}
THEMES = {   # zemin, vurgu, vurgu rgb, başlık 2. satır degradesi
  "gym":   ("#040606", "#1FD1C1", "31,209,193", "#5FF5E6,#1FD1C1"),
  "nutri": ("#040705", "#22C55E", "34,197,94", "#6EE7A0,#22C55E"),
  "mob":   ("#0B0A1A", "#B3A6FF", "179,166,255", "#D9D2FF,#B3A6FF"),
  "prog":  ("#0A0B0D", "#E4E4E7", "228,228,231", "#FFFFFF,#A1A1AA"),
}
CAPTIONS = {   # ad: (üst etiket, satır 1, satır 2)
  "tr": {"01-vitrin": ("Hepsi bir arada", "Antrenman, beslenme", "esneme tek yerde"),
         "02-antrenman": ("Antrenman", "Setini gir", "sayaç otomatik başlar"),
         "03-beslenme": ("Beslenme", "Kalori ve makro", "hedefini takip et"),
         "04-ilerleme": ("İlerleme", "Güç artışını", "grafikte izle"),
         "05-kas-haritasi": ("Kas haritası", "Hangi kas çalıştı", "anında gör"),
         "06-besinler": ("Besinler", "1.800+ besin", "saniyede ekle"),
         "07-mobilite": ("Mobilite", "Rehberli", "esneme rutinleri"),
         "08-gizlilik": ("Gizlilik", "Hesap yok, reklam yok", "veriler sende"),
         "09-paylasim": ("Paylaş", "Emeğini", "paylaş")},
  "en": {"01-vitrin": ("All in one", "Workouts, macros", "and mobility"),
         "02-antrenman": ("Training", "Log every set", "rest timer auto-starts"),
         "03-beslenme": ("Nutrition", "Calories & macros", "tracked to your goal"),
         "04-ilerleme": ("Progress", "See your strength", "climb on the chart"),
         "05-kas-haritasi": ("Muscle map", "See every muscle", "you worked"),
         "06-besinler": ("Foods", "1,800+ foods", "add in seconds"),
         "07-mobilite": ("Mobility", "Guided", "stretch routines"),
         "08-gizlilik": ("Privacy", "No account, no ads", "your data stays yours"),
         "09-paylasim": ("Share", "Share your", "workout")},
}
BADGES = {"tr": ["Hesap yok", "Reklam yok", "İnternetsiz çalışır"], "en": ["No account", "No ads", "Works offline"]}
MODULES = {"tr": ["Antrenman", "Beslenme", "Mobilite", "İlerleme"], "en": ["Training", "Nutrition", "Mobility", "Progress"]}
PRIV_CHIPS = {"tr": ["Hesap ve üyelik yok", "Reklam ve izleme yok", "Veriler telefonunda, yedek iCloud'unda"],
              "en": ["No account, no sign-up", "No ads, no tracking", "Data on your phone, backup in your iCloud"]}
# boyut adı: (CSS genişlik, CSS yükseklik, ölçek, cihaz)
SIZES = {"iphone-6.9": (440, 956, 3, "phone"), "iphone-6.5": (428, 926, 3, "phone"), "ipad-13": (1032, 1376, 2, "ipad")}
RAW_VIEW = {"phone": (390, 844, 3), "ipad": (820, 1180, 2)}
HERO_CROP = {"phone": 600, "ipad": 820}   # vitrinde dört bölümün üst kısmı

# Mağazadaki ürün iPhone uygulaması: ekranlar uygulama kipinde çekilir (iCloud yedeği yüklenmiş görünür; test_v87_icloud.py'deki taklit)
FAKE_NATIVE = """(() => { const st = { text: null, mod: 0 };
  window.Capacitor = { isNativePlatform: () => true, Plugins: { StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: true, exists: st.text != null, modified: st.mod, uploaded: true, uploadError: '' }),
      write: async o => { st.text = o.text; st.mod = Date.now(); return { ok: true, modified: st.mod, uploaded: true }; },
      read: async () => { if (st.text == null) { const e = new Error('notfound'); e.code = 'notfound'; throw e; } return { text: st.text }; } } } };
})();"""

def shoot_raw(p, url, lang, view):
    w, h, s = RAW_VIEW[view]
    b = p.chromium.launch()
    ctx = b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": w, "height": h}, device_scale_factor=s)
    ctx.add_init_script(FAKE_NATIVE)
    ctx.add_init_script(NO_ANIM + ";window.AYK_PF_FLAT = false;")
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_function("window.aykBooted === true"); pg.evaluate(SETUP, lang); pg.wait_for_timeout(500)
    d = os.path.join(OUT, "ham", lang, view); os.makedirs(d, exist_ok=True)
    for name, js in SHOTS:
        pg.evaluate("async () => { " + js + " }"); pg.wait_for_timeout(700)
        pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        pg.screenshot(path=os.path.join(d, name + ".png"))
    b.close()
    if errs: print("SAYFA HATASI", lang, view, errs[:3])
    return d

NOISE = ("data:image/svg+xml;base64," + base64.b64encode(b'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>').decode())

CSS = """@font-face { font-family: AYKD; src: url(data:font/woff2;base64,%(font)s) format('woff2'); }
*{box-sizing:border-box}
html,body{margin:0;height:100%%;overflow:hidden}
body{background:%(bg)s;font-family:-apple-system,'Segoe UI',system-ui,sans-serif;position:relative}
body:before{content:'';position:absolute;inset:0;background:radial-gradient(75%% 38%% at 50%% 8%%, rgba(%(rgb)s,.26), transparent 70%%),
  radial-gradient(90%% 40%% at 50%% 100%%, rgba(%(rgb)s,.12), transparent 70%%)}
body:after{content:'';position:absolute;inset:0;opacity:.045;background-image:url(%(noise)s);background-size:%(nz)spx %(nz)spx;pointer-events:none;z-index:9}
.top{position:absolute;left:0;right:0;top:%(top)spx;z-index:3;display:flex;flex-direction:column;align-items:center}
.brand{display:flex;align-items:center;gap:%(bgap)spx;margin-bottom:%(kgap)spx}
.brand img{width:%(icon)spx;height:%(icon)spx;border-radius:22%%;box-shadow:0 6px 24px rgba(%(rgb)s,.35)}
.brand b{font-family:AYKD;font-style:italic;font-weight:800;color:#fff;font-size:%(bfs)spx;letter-spacing:.5px}
.kick{color:%(acc)s;font-weight:700;font-size:%(kfs)spx;letter-spacing:.24em;text-transform:uppercase;margin-bottom:%(kgap)spx;display:flex;align-items:center;gap:10px;opacity:.9}
.kick:before,.kick:after{content:'';width:%(line)spx;height:1.5px;background:linear-gradient(90deg,transparent,%(acc)s)}
.kick:after{background:linear-gradient(90deg,%(acc)s,transparent)}
h1{font-family:AYKD,'Arial Narrow',sans-serif;font-style:italic;font-weight:800;color:#fff;text-align:center;text-transform:uppercase;letter-spacing:.3px;
   font-size:%(fs)spx;line-height:.98;margin:0 %(m)spx;white-space:nowrap}
h1 span{display:block;background:linear-gradient(90deg,%(grad)s);-webkit-background-clip:text;color:transparent;padding-right:.08em}
.pills{display:flex;gap:%(bdg)spx;margin-top:%(bdm)spx;flex-wrap:nowrap}
.pills i{font-style:normal;color:#fff;font-weight:650;font-size:%(bdf)spx;padding:%(bdp)spx %(bdp2)spx;border-radius:99px;background:rgba(%(rgb)s,.14);box-shadow:0 0 0 1px rgba(%(rgb)s,.45) inset;white-space:nowrap}
.pills.mods i{background:rgba(255,255,255,.06);box-shadow:0 0 0 1px rgba(255,255,255,.14) inset;color:#E4E4E7}
.scr{position:absolute;z-index:2;overflow:hidden;background:#000;border-radius:%(r)spx;
  box-shadow:0 0 0 1px rgba(255,255,255,.10) inset,0 %(sy)spx %(sb)spx rgba(0,0,0,.6),0 0 %(gl)spx rgba(%(rgb)s,.18);background-repeat:no-repeat}
.scr:after{content:'';position:absolute;inset:0;border-radius:inherit;box-shadow:0 0 0 1px rgba(255,255,255,.10) inset}
.chips{position:absolute;left:0;right:0;z-index:3;display:flex;flex-direction:column;align-items:center;gap:%(cg)spx}
.chip{display:flex;align-items:center;gap:%(rg)spx;width:%(cw)spx;padding:%(cp)spx %(cp2)spx;border-radius:%(cr)spx;
  background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.025));box-shadow:0 0 0 1px rgba(%(rgb)s,.30) inset}
.chip .ic{flex:none;width:%(ics)spx;height:%(ics)spx;border-radius:50%%;background:rgba(%(rgb)s,.16);display:flex;align-items:center;justify-content:center}
.chip .ic svg{width:60%%;height:60%%}
.chip span{color:#fff;font-weight:650;font-size:%(rfs)spx;line-height:1.25}
"""
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

def font_b64():
    import re
    src = open(FONT, encoding="utf-8").read()
    m = re.search(r"font-family:\s*['\"]?AYKDisplay['\"]?;[^}]*?url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)", src)
    return m.group(1) if m else ""

def b64(path): return base64.b64encode(open(path, "rb").read()).decode()

def screen(img, view, crop, x, y, width, style=""):
    """Çerçevesiz gerçek ekran: ham görüntünün [üst, alt] kısmı, genişlik width (CSS px)."""
    rw, rh, _ = RAW_VIEW[view]
    y0, y1 = crop if crop else (0, rh)
    y1 = rh if y1 is None else y1
    k = width / rw; hh = (y1 - y0) * k
    return (f'<div class="scr" style="left:{x:.1f}px;top:{y:.1f}px;width:{width:.1f}px;height:{hh:.1f}px;'
            f'background-image:url(data:image/png;base64,{img});background-size:{width:.1f}px auto;background-position:0 {-y0 * k:.1f}px;{style}"></div>'), hh

def page_html(lang, view, w, h, name, kind, raw_dir, theme, crop_key, fb, icon):
    k, l1, l2 = CAPTIONS[lang][name]
    bg, acc, rgb, grad = THEMES[theme]
    ph = view == "phone"; u = w / (440 if ph else 1032)
    m = (24 if ph else 60) * u                        # yan boşluk
    g = dict(font=fb, bg=bg, acc=acc, rgb=rgb, grad=grad, noise=NOISE, nz=int(160 * u / 3 * (3 if ph else 2)),
             top=int((36 if ph else 56) * u), kfs=round((11 if ph else 18) * u, 1), kgap=int((10 if ph else 16) * u), line=int((22 if ph else 40) * u),
             fs=round((40 if ph else 64) * u, 1), m=int(m), bgap=int(10 * u), icon=int((30 if ph else 48) * u), bfs=round((22 if ph else 36) * u, 1),
             bdg=int((7 if ph else 12) * u), bdm=int((14 if ph else 22) * u), bdf=round((12 if ph else 19) * u, 1), bdp=int((6 if ph else 9) * u), bdp2=int((12 if ph else 18) * u),
             r=round((20 if ph else 26) * u, 1), sy=int(14 * u), sb=int(36 * u), gl=int(60 * u),
             cg=int((10 if ph else 16) * u), cw=int(w - 2 * m), cp=int((13 if ph else 20) * u), cp2=int((16 if ph else 26) * u), cr=int((18 if ph else 26) * u),
             rg=int((12 if ph else 18) * u), ics=int((30 if ph else 46) * u), rfs=round((15 if ph else 24) * u, 1))
    css = CSS % g
    head = f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}</style></head><body>'
    title_h = g["fs"] * 0.98 * 2
    if kind == "hero":
        pills = "".join(f"<i>{x}</i>" for x in BADGES[lang])
        top = (f'<div class="top"><div class="brand"><img src="data:image/png;base64,{icon}"><b>AYK+</b></div>'
               f'<h1>{l1}<span>{l2}</span></h1><div class="pills">{pills}</div></div>')
        y_top = g["top"] + g["icon"] + g["kgap"] + title_h + g["bdm"] + g["bdf"] * 1.3 + 2 * g["bdp"] + (30 if ph else 46) * u
        gap = (10 if ph else 18) * u; lab = (26 if ph else 38) * u; m = (16 if ph else 48) * u
        tiles = [("02-antrenman", "gym"), ("01-beslenme", "nutri"), ("05-mobilite", "mob"), ("04-ilerleme", "prog")]
        rw, rh, _ = RAW_VIEW[view]; ch = HERO_CROP[view]
        avail = h - (26 if ph else 40) * u - y_top
        tw = min((w - 2 * m - gap) / 2, ((avail - gap - 2 * lab) / 2) * rw / ch); th = tw * ch / rw
        x0 = (w - 2 * tw - gap) / 2; y0 = y_top + max(0, (avail - (2 * th + gap + 2 * lab)) * 0.4)
        out = ""
        for i, (raw, th_key) in enumerate(tiles):
            cx = x0 + (i % 2) * (tw + gap); cy = y0 + (i // 2) * (th + lab + gap)
            sc, _ = screen(b64(os.path.join(raw_dir, raw + ".png")), view, (0, ch), cx, cy, tw)
            ac = THEMES[th_key][1]
            out += sc + (f'<div style="position:absolute;z-index:3;left:{cx:.1f}px;top:{cy + th:.1f}px;width:{tw:.1f}px;height:{lab:.1f}px;display:flex;align-items:center;justify-content:center;'
                         f'gap:{6 * u:.1f}px;color:#fff;font-weight:700;font-size:{g["bdf"]}px"><i style="width:{7 * u:.1f}px;height:{7 * u:.1f}px;border-radius:50%;background:{ac};box-shadow:0 0 {8 * u:.1f}px {ac}"></i>{MODULES[lang][i]}</div>')
        return head + top + out + "</body></html>"
    top = f'<div class="top flow"><div class="kick">{k}</div><h1>{l1}<span>{l2}</span></h1></div>'
    img = b64(os.path.join(raw_dir, dict((o[0], o[2]) for o in ORDER)[name] + ".png"))
    rw, rh, _ = RAW_VIEW[view]
    cr = CROPS[view].get(crop_key) or (0, rh)
    y0, y1 = cr[:2]; y1 = rh if y1 is None else y1
    x0, x1 = cr[2:4] if len(cr) == 4 else (0, rw)            # isteğe bağlı yatay kırpma (iPad'de ortadaki dar içerik)
    ch = y1 - y0; cw_ = x1 - x0; posy = 0 if ch >= rh else y0 / (rh - ch) * 100; posx = 0 if cw_ >= rw else x0 / (rw - cw_) * 100
    maxw = (w - 2 * m if ph else w * 0.56) if kind == "priv" else ((w - 2 * m) if ph else w * 0.64)
    extra = ""
    if kind == "priv":
        chips = "".join(f'<div class="chip"><div class="ic">{CHECK % acc}</div><span>{x}</span></div>' for x in PRIV_CHIPS[lang])
        extra = f'<div class="chips flow">{chips}</div>'
    logo = ""
    scr = (f'<div class="stage" data-k="{("p" if kind == "priv" else 0.4)}"><div class="scr" data-ar="{cw_ / ch:.5f}" data-maxw="{maxw:.1f}" '
           f'style="background-image:url(data:image/png;base64,{img});background-size:{rw / cw_ * 100:.3f}% auto;background-position:{posx:.3f}% {posy:.3f}%"></div>{logo}</div>')
    gap = int((24 if ph else 36) * u); bot = int((30 if ph else 44) * u)
    lay = (f'<style>body{{display:flex;flex-direction:column;align-items:center}} .flow{{position:relative;top:auto;margin-top:{g["top"]}px}}'
           f' .chips.flow{{margin-top:{gap}px}} .stage{{flex:1;min-height:0;width:100%;display:flex;justify-content:center;align-items:flex-start;padding:{gap}px 0 {bot}px;position:relative;z-index:2}}'
           f' .stage .scr{{position:relative}}</style>')
    return head + lay + top + extra + scr + "</body></html>"

FIT_JS = """() => { document.querySelectorAll('h1, .pills').forEach(h => { let f = parseFloat(getComputedStyle(h.tagName === 'H1' ? h : h.firstElementChild).fontSize);
  while (h.scrollWidth > document.body.clientWidth - 24 && f > 10) { f -= 0.5; if (h.tagName === 'H1') h.style.fontSize = f + 'px'; else h.querySelectorAll('i').forEach(i => i.style.fontSize = f + 'px'); } });
  document.querySelectorAll('.stage .scr').forEach(s => { const st = s.parentElement, cs = getComputedStyle(st);
    const H = st.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom), ar = +s.dataset.ar;
    const wd = Math.min(+s.dataset.maxw, H * ar); s.style.width = wd + 'px'; s.style.height = wd / ar + 'px';
    const free = H - wd / ar, lg = st.querySelector('.plogo');
    if (lg) lg.style.top = (parseFloat(cs.paddingTop) + wd / ar + free / 2) + 'px'; else if (free > 0 && st.dataset.k === 'p') { const c = document.querySelector('.chips'); c.style.marginTop = (parseFloat(getComputedStyle(c).marginTop) + free * 0.42) + 'px'; }
    else if (free > 0) s.style.marginTop = free * +st.dataset.k + 'px'; }); }"""

def compose(p, raw_dirs, langs, sizes):
    fb = font_b64(); icon = b64(os.path.join(REPO, "icon-512.png")); b = p.chromium.launch()
    for lang in langs:
        for size in sizes:
            w, h, s, view = SIZES[size]
            d = os.path.join(OUT, lang, size); os.makedirs(d, exist_ok=True)
            for f in os.listdir(d): os.remove(os.path.join(d, f))
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=s); pg = ctx.new_page()
            for name, kind, _, theme, crop_key in ORDER:
                pg.set_content(page_html(lang, view, w, h, name, kind, raw_dirs[(lang, view)], theme, crop_key, fb, icon)); pg.wait_for_timeout(200)
                pg.evaluate(FIT_JS)
                pg.screenshot(path=os.path.join(d, name + ".png"))
            ctx.close()
    b.close()

def arg(flag, default):
    return [sys.argv[sys.argv.index(flag) + 1]] if flag in sys.argv else default

if __name__ == "__main__":
    only_compose = "--yalniz-cerceve" in sys.argv   # ham ekranlar varsa yeniden çekmeden yalnız yerleşimi üret
    langs = arg("--dil", ["tr", "en"]); sizes = arg("--boyut", list(SIZES))
    views = sorted({SIZES[s][3] for s in sizes})
    with server(REPO) as url, sync_playwright() as p:
        raw = {}
        for lang in langs:
            for view in views:
                raw[(lang, view)] = os.path.join(OUT, "ham", lang, view) if only_compose else shoot_raw(p, url, lang, view)
        compose(p, raw, langs, sizes)
    print("Bitti:", OUT)
