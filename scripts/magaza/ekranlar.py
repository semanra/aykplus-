# Aşama 6: App Store ekran görüntüleri (TR + EN).
# 1) Örnek içerikle (kurulumdaki örnek menü / ileri program / günlük esneme + 10 haftalık sahte geçmiş) uygulama ekranları çekilir.
# 2) Her ekran bölüm renginde zemin + üst başlıkla mağaza boyutlarına yerleştirilir: iPhone 6,9" 1320×2868, 6,5" 1284×2778, iPad 13" 2064×2752.
# v5 (1 Aralık 2026): sade ürün dili (Inter, normal cümle, efekt yok, açık vitrin/gizlilik, bazı ekranlar alttan taşar).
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
# Mağaza sırası (v5): (çıktı adı, tür, ham ekran, bölüm teması, kırpma anahtarı, yerleşim)
# yerleşim: "fit" = ekran tamamen görünür (dört köşe yuvarlak) · "bleed" = ekran alttan tuvalin dışına taşar
ORDER = [
  ("01-vitrin", "hero", None, "light", None, None),
  ("02-antrenman", "dev", "02-antrenman", "gym", "antrenman", "fit"),
  ("03-beslenme", "dev", "01-beslenme", "nutri", "beslenme", "bleed"),
  ("04-ilerleme", "dev", "04-ilerleme", "prog", "ilerleme", "bleed"),
  ("05-kas-haritasi", "dev", "03-kas-haritasi", "gym", "kas", "fit"),
  ("06-besinler", "dev", "06-besinler", "nutri", "besinler", "bleed"),
  ("07-mobilite", "dev", "05-mobilite", "mob", "mobilite", "fit"),
  ("08-gizlilik", "priv", "08-gizlilik", "light", "gizlilik", "fit"),
  ("09-paylasim", "dev", "07-paylasim", "gym", "paylasim", "fit"),
]
# Kırpma: (üst, alt[, sol, sağ]) ham ekranın CSS pikseli, telefon 390×844 / iPad 820×1180. "bleed"de alt değer yok sayılır.
CROPS = {
  "phone": {"antrenman": (0, 770), "beslenme": (0, 844), "ilerleme": (0, 844), "kas": (92, 844), "besinler": (0, 844),
            "mobilite": (0, 844), "gizlilik": (0, 378), "paylasim": (112, 770)},
  "ipad": {"antrenman": (0, 1100), "gizlilik": (0, 380, 140, 680), "kas": (212, 712, 184, 636), "paylasim": (195, 800, 184, 636)},
}
THEMES = {   # zemin, başlık, alt açıklama, vurgu, ekran kenarı
  "gym":   ("#141617", "#FFFFFF", "#A1A1AA", "#1FD1C1", "rgba(255,255,255,.10)"),
  "nutri": ("#0F1813", "#FFFFFF", "#A1A1AA", "#22C55E", "rgba(255,255,255,.10)"),
  "mob":   ("#1B1A28", "#FFFFFF", "#B4B1C8", "#B3A6FF", "rgba(255,255,255,.10)"),
  "prog":  ("#1E1F22", "#FFFFFF", "#A1A1AA", "#1FD1C1", "rgba(255,255,255,.10)"),
  "light": ("#F2F2EF", "#121212", "#55565C", "#0E7C72", "rgba(0,0,0,.10)"),
}
CAPTIONS = {   # ad: (başlık, alt açıklama) — ChatGPT + Gemini: reklam sloganı değil ürün dili, normal cümle düzeni
  "tr": {"01-vitrin": ("Tüm rutinin tek yerde.", "Antrenman, beslenme ve mobilite"),
         "02-antrenman": ("Setlerini kolayca kaydet.", "Otomatik dinlenme sayacı"),
         "03-beslenme": ("Beslenmeni takip et.", "Günlük kalori ve makro hedefleri"),
         "04-ilerleme": ("Güç gelişimini gör.", "Grafikler ve tahmini 1RM"),
         "05-kas-haritasi": ("Hangi kasların çalıştığını gör.", "Antrenman sonrası kas haritası"),
         "06-besinler": ("Yediklerini kolayca ekle.", "1.800'den fazla besin"),
         "07-mobilite": ("Esnemeye zaman ayır.", "Rehberli mobilite rutinleri"),
         "08-gizlilik": ("Verilerin sana ait.", "Hesap yok. Reklam yok."),
         "09-paylasim": ("Antrenmanını paylaş.", "Hikâye ve gönderi kartları")},
  "en": {"01-vitrin": ("Your whole routine, one app.", "Training, nutrition and mobility"),
         "02-antrenman": ("Log your sets with ease.", "Automatic rest timer"),
         "03-beslenme": ("Track your nutrition.", "Daily calorie and macro targets"),
         "04-ilerleme": ("Watch your strength grow.", "Charts and estimated 1RM"),
         "05-kas-haritasi": ("See which muscles you worked.", "Post-workout muscle map"),
         "06-besinler": ("Add what you eat, fast.", "More than 1,800 foods"),
         "07-mobilite": ("Make time to stretch.", "Guided mobility routines"),
         "08-gizlilik": ("Your data is yours.", "No account. No ads."),
         "09-paylasim": ("Share your workout.", "Story and post cards")},
}
PRIV_POINTS = {"tr": ["Hesap ve üyelik gerekmez", "Reklam ve izleme yok", "Veriler telefonunda, yedek kendi iCloud'unda"],
               "en": ["No account or sign-up needed", "No ads, no tracking", "Data on your phone, backup in your own iCloud"]}
# boyut adı: (CSS genişlik, CSS yükseklik, ölçek, cihaz)
SIZES = {"iphone-6.9": (440, 956, 3, "phone"), "iphone-6.5": (428, 926, 3, "phone"), "ipad-13": (1032, 1376, 2, "ipad")}
RAW_VIEW = {"phone": (390, 844, 3), "ipad": (820, 1180, 2)}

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

# v5 yazı tipi: Inter (OFL), sayfa çizilirken Google Fonts'tan (yüklenmezse üretim durur)
FONT_LINK = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&display=block" rel="stylesheet">'

CSS = """*{box-sizing:border-box}
html,body{margin:0;height:100%%;overflow:hidden}
body{background:%(bg)s;font-family:Inter,'Segoe UI',system-ui,sans-serif;position:relative;-webkit-font-smoothing:antialiased}
.top{position:absolute;left:%(m)spx;right:%(m)spx;top:%(top)spx;z-index:3}
h1{font-weight:700;color:%(tc)s;font-size:%(fs)spx;line-height:1.1;letter-spacing:-0.025em;margin:0;text-wrap:balance}
.sub{margin-top:%(sg)spx;color:%(sc)s;font-weight:500;font-size:%(ss)spx;letter-spacing:-0.01em;display:flex;align-items:center;gap:%(dg)spx}
.sub i{flex:none;width:%(dot)spx;height:%(dot)spx;border-radius:50%%;background:%(acc)s}
.scr{position:absolute;z-index:2;overflow:hidden;background:#000;border-radius:%(r)spx;background-repeat:no-repeat;
  box-shadow:0 %(sy)spx %(sb)spx rgba(0,0,0,%(so)s)}
.scr:after{content:'';position:absolute;inset:0;border-radius:inherit;box-shadow:0 0 0 1px %(edge)s inset;pointer-events:none}
.pts{position:absolute;left:%(m)spx;right:%(m)spx;z-index:3;display:flex;flex-direction:column;gap:%(pg)spx}
.pt{display:flex;align-items:center;gap:%(dg2)spx;color:%(tc)s;font-weight:600;font-size:%(ps)spx;letter-spacing:-0.01em}
.pt svg{flex:none;width:%(ck)spx;height:%(ck)spx}
"""
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10" stroke-width="1.8" opacity=".35"/><path d="M7.5 12.3l3 3 6-6.3"/></svg>'

def b64(path): return base64.b64encode(open(path, "rb").read()).decode()

def crop_of(view, key):
    rw, rh, _ = RAW_VIEW[view]
    cr = CROPS[view].get(key) or (0, rh)
    y0, y1 = cr[:2]; y1 = rh if y1 is None else y1
    x0, x1 = cr[2:4] if len(cr) == 4 else (0, rw)
    return x0, x1, y0, y1

def screen(img, view, key, x, y, width, mode="fit", style=""):
    """Çerçevesiz gerçek ekran. fit: kırpılan bölüm tamamen; bleed: üstten başlar, tuvalin altından taşar (boyut FIT_JS'te)."""
    rw, rh, _ = RAW_VIEW[view]
    x0, x1, y0, y1 = crop_of(view, key)
    if mode == "bleed": y1 = rh
    k = width / (x1 - x0); hh = (y1 - y0) * k
    return (f'<div class="scr" style="left:{x:.1f}px;top:{y:.1f}px;width:{width:.1f}px;height:{hh:.1f}px;'
            f'background-image:url(data:image/png;base64,{img});background-size:{rw * k:.1f}px auto;background-position:{-x0 * k:.1f}px {-y0 * k:.1f}px;{style}"></div>'), hh

def page_html(lang, view, w, h, name, kind, raw_dir, theme, crop_key, mode):
    title, sub = CAPTIONS[lang][name]
    if view != "phone" and mode == "bleed": mode = "fit"   # iPad sayfaları kısa: taşırınca altta siyah boşluk kalır
    bg, tc, sc, acc, edge = THEMES[theme]
    ph = view == "phone"; u = w / (440 if ph else 1032)
    m = (32 if ph else 84) * u
    g = dict(bg=bg, tc=tc, sc=sc, acc=acc, edge=edge, m=round(m, 1), top=round((50 if ph else 70) * u, 1),
             fs=round((37 if ph else 62) * u, 1), sg=round((12 if ph else 18) * u, 1), ss=round((16 if ph else 26) * u, 1),
             dg=round(8 * u, 1), dot=round((7 if ph else 10) * u, 1), r=round((16 if ph else 22) * u, 1),
             sy=round(10 * u, 1), sb=round(32 * u, 1), so=".35" if theme != "light" else ".14",
             pg=round((14 if ph else 22) * u, 1), dg2=round(10 * u, 1), ps=round((16.5 if ph else 27) * u, 1), ck=round((24 if ph else 38) * u, 1))
    head = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">{FONT_LINK}<style>{CSS % g}</style></head><body>'
            f'<div class="top"><h1>{title}</h1><div class="sub"><i></i>{sub}</div></div>')
    rw, rh, _ = RAW_VIEW[view]
    # Başlık bloğunun yüksekliği tarayıcıda ölçülür; ekranlar onun altına yerleşir (FIT_JS)
    if kind == "hero":
        cw_ = w * (0.64 if ph else 0.56); bw = cw_ * 0.86
        back, _ = screen(b64(os.path.join(raw_dir, "01-beslenme.png")), view, None, w - m * 0.8 - bw, 0, bw, style="z-index:1")
        front, _ = screen(b64(os.path.join(raw_dir, "02-antrenman.png")), view, None, m * 0.8, 0, cw_, style="z-index:2")
        return head + back.replace('class="scr"', 'class="scr" data-hero="back"', 1) + front.replace('class="scr"', 'class="scr" data-hero="front"', 1) + "</body></html>"
    img = b64(os.path.join(raw_dir, dict((o[0], o[2]) for o in ORDER)[name] + ".png"))
    x0, x1, y0, y1 = crop_of(view, crop_key)
    maxw = (w - 2 * m * 0.75) if ph else w * 0.80
    extra = ""
    if kind == "priv":
        pts = "".join(f'<div class="pt">{CHECK % acc}<span>{x}</span></div>' for x in PRIV_POINTS[lang])
        extra = f'<div class="pts" data-pts>{pts}</div>'
    ar = (x1 - x0) / ((rh if mode == "bleed" else y1) - y0)
    sc_, _ = screen(img, view, crop_key, 0, 0, maxw, mode)
    sc_ = sc_.replace('class="scr"', f'class="scr" data-ar="{ar:.5f}" data-maxw="{maxw:.1f}" data-mode="{mode}"', 1)
    return head + extra + sc_ + "</body></html>"

FIT_JS = """(o) => { const W = innerWidth, H = innerHeight, top = document.querySelector('.top');
  let y = top.getBoundingClientRect().bottom + o.gap;
  const pts = document.querySelector('[data-pts]');
  if (pts) { pts.style.top = (y + o.gap * 0.1) + 'px'; y = pts.getBoundingClientRect().bottom + o.gap * 1.1; }
  const scale = (e, k) => { e.style.width = parseFloat(e.style.width) * k + 'px'; e.style.height = parseFloat(e.style.height) * k + 'px';
    e.style.backgroundSize = parseFloat(e.style.backgroundSize) * k + 'px auto';
    const bp = e.style.backgroundPosition.split(' ').map(parseFloat); e.style.backgroundPosition = (bp[0] * k) + 'px ' + (bp[1] * k) + 'px'; };
  const hero = [...document.querySelectorAll('[data-hero]')];
  if (hero.length) { const f = hero.find(e => e.dataset.hero === 'front'), b = hero.find(e => e.dataset.hero === 'back');
    const avail = H - y - o.bot, fh = parseFloat(f.style.height), k = Math.min(1, avail / (fh + o.gap * 2.2));
    scale(f, k); scale(b, k);
    b.style.left = (W - o.m * 0.8 - parseFloat(b.style.width)) + 'px'; b.style.top = y + 'px';
    f.style.top = (H - o.bot - parseFloat(f.style.height)) + 'px'; return; }
  const s = document.querySelector('.scr[data-ar]'); if (!s) return;
  const ar = +s.dataset.ar, maxw = +s.dataset.maxw, w0 = parseFloat(s.style.width);
  let wd, hh;
  if (s.dataset.mode === 'bleed') { wd = maxw; } else { const avail = H - y - o.bot; wd = Math.min(maxw, avail * ar); }
  scale(s, wd / w0);
  if (s.dataset.mode === 'bleed') { s.style.height = (H - y + 40) + 'px'; s.style.top = y + 'px';
    const fd = document.createElement('div'); fd.style.cssText = 'position:absolute;left:0;right:0;bottom:0;height:' + o.fade + 'px;z-index:3;background:linear-gradient(rgba(0,0,0,0),' + getComputedStyle(document.body).backgroundColor + ' 85%)'; document.body.appendChild(fd); }
  else { hh = parseFloat(s.style.height); const free = H - o.bot - y - hh; s.style.top = (y + Math.max(0, free) * (pts ? 0.2 : 0.35)) + 'px'; }
  s.style.left = (W - wd) / 2 + 'px'; }"""

def compose(p, raw_dirs, langs, sizes):
    b = p.chromium.launch()
    for lang in langs:
        for size in sizes:
            w, h, s, view = SIZES[size]; ph = view == "phone"; u = w / (440 if ph else 1032)
            d = os.path.join(OUT, lang, size); os.makedirs(d, exist_ok=True)
            for f in os.listdir(d): os.remove(os.path.join(d, f))
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=s); pg = ctx.new_page()
            for name, kind, _, theme, crop_key, mode in ORDER:
                pg.set_content(page_html(lang, view, w, h, name, kind, raw_dirs[(lang, view)], theme, crop_key, mode), wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                assert pg.evaluate("document.fonts.check('700 20px Inter')"), "Inter yazı tipi yüklenemedi (internet?)"
                pg.evaluate(FIT_JS, {"gap": (30 if ph else 46) * u, "bot": (34 if ph else 52) * u, "m": (32 if ph else 84) * u, "fade": (120 if ph else 170) * u})
                pg.wait_for_timeout(100)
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
