# Aşama 6: App Store tanıtım videosu (App Preview), TR + EN, iPhone 6,9" (886×1920, 30 fps, H.264 + stereo AAC).
# v2 (1 Aralık 2026): kullanıcı v1'e "reklam gibi olmamış, geçişler anlaşılmıyor" dedi. ChatGPT'nin kurgu planı
# (Gemini de videoyu izledi): izleyici nereye bakacağını bilmiyordu → her sahnede "özelliği göster → ilgili yere yakınlaş →
# dokun → sonucu büyüt → sonraki bölüme doğrudan kes". Ayrı açılış/kapanış kartı yok (ilk ve son karede uygulama görünür),
# başlık 7 karede 18 px kayarak belirir, zemin bölümle birlikte değişir, uzun geçiş/push yok, dokunma halkası belirgin.
# Görüntüler yalnız GERÇEK uygulama kaydı (animasyonlar açık), DevTools ekran yayınıyla (Page.startScreencast).
# Yakınlaşma hedefleri kayıt sırasında uygulamadaki öğelerin konumundan alınır ("mark").
# Çıktı: build/magaza/video/<dil>/AYK-tanitim-<dil>.mp4   Kullanım: python scripts/magaza/video.py [--dil tr] [--muzik yol]
import os, sys, base64, asyncio, subprocess, io
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, "scripts", "kontrol")); sys.path.insert(0, os.path.join(REPO, "tests"))
import ekranlar as E
from ortak import server
from ortak_tohum import TEST_INIT
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright
import imageio_ffmpeg

OUT = os.path.join(REPO, "build", "magaza", "video")
FPS = 30
VW, VH = 886, 1920                    # Apple App Preview, iPhone 6,9" / 6,7" dikey
RW, RH, RS = 390, 844, 3              # kaydedilen uygulama ekranı (CSS px, ölçek)
UI_X, UI_Y, UI_W = 43, 300, 800       # uygulama penceresi (alttan taşar)
UI_H = VH - UI_Y
BOX_RH = UI_H * RW / UI_W             # pencerenin gösterdiği ham yükseklik (CSS px, yakınlaşma 1)
CAP_IN = 7                            # başlık giriş süresi (kare)

INIT = TEST_INIT.replace("window.AYK_NO_ANIM = true;", "") + ";window.AYK_PF_FLAT = false;"
TAP_JS = """() => { if (window.__tap) return; const st = document.createElement('style');
  st.textContent = '.__tap{position:fixed;z-index:99999;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;background:rgba(255,255,255,.18);border:3px solid rgba(255,255,255,.95);box-shadow:0 0 0 2px rgba(0,0,0,.25);pointer-events:none;animation:__tp .42s ease-out forwards}@keyframes __tp{0%{transform:scale(.5);opacity:1}70%{opacity:1}100%{transform:scale(1);opacity:0}}';
  document.head.appendChild(st);
  window.__tap = (x, y) => { const d = document.createElement('div'); d.className = '__tap'; d.style.left = x + 'px'; d.style.top = y + 'px'; document.body.appendChild(d); setTimeout(() => d.remove(), 600); }; }"""

# Sahne: ad, tema, hazırlık JS, eylemler, yakınlaşmalar, başlıklar, süre (sn)
#  eylem: ("wait", sn) | ("tap", seçici, sıra) | ("js", kod) | ("mark", ad, seçici)  (mark: o anki konum, yakınlaşma hedefi)
#  yakınlaşma: (başla, bitir, kat, hedef) — hedef None = ekranın üstü; kat 1 = yakınlaşma yok
#  başlık: (zaman, anahtar) — anahtar CAPTIONS'taki ad ya da "_acilis" / "_kapanis"
MEAL_JS = "const b = [...document.querySelectorAll('button[onclick^=toggleMealDone]')].find(x => x.classList.contains('n-btn')); b.id = '__meal'; window.scrollTo({ top: b.getBoundingClientRect().top + scrollY - 470, behavior: 'smooth' })"
SCENES = [
  ("antrenman", "gym",
   "switchTab('gym'); setGymView('today'); startWorkout(); toggleSetDone(0,0); toggleSetDone(0,1); stopTimer(); state.workoutStartedAt = Date.now() - 52 * 60e3; renderAll(); window.scrollTo(0, 0)",
   [("wait", 1.4), ("mark", "set", '[onclick="toggleSetDone(0, 2)"]'), ("wait", 1.1), ("tap", '[onclick="toggleSetDone(0, 2)"]', 0),
    ("wait", 0.5), ("mark", "sayac", "#restPill"), ("wait", 3.0)],
   [(0.2, 1.5, 1.06, None), (1.6, 2.2, 1.15, "set"), (3.0, 3.5, 1.18, "sayac"), (5.0, 5.6, 1.0, None)],
   [(0, "_acilis"), (1.5, "02-antrenman")], 6.0),
  ("kas", "gym",
   "stopTimer(); window.scrollTo(0, 0)",
   [("wait", 0.4), ("tap", '[onclick="finishAndLogWorkout()"]', 0), ("wait", 0.8), ("tap", "#uiDlgOk", 0), ("wait", 1.0), ("mark", "harita", "#finMapBox"), ("wait", 2.4)],
   [(2.4, 3.0, 1.18, "harita"), (4.2, 4.7, 1.0, None)],
   [(0, "05-kas-haritasi")], 4.8),
  ("beslenme", "nutri",
   "closeModal('finishModal'); switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)",
   [("wait", 1.0), ("js", MEAL_JS), ("wait", 1.0), ("mark", "ogun", "#__meal"), ("wait", 0.5), ("tap", "#__meal", 0),
    ("wait", 0.5), ("js", "window.scrollTo({ top: 0, behavior: 'smooth' })"), ("wait", 0.9), ("mark", "halka", ".n-hero"), ("wait", 2.1)],
   [(2.0, 2.4, 1.15, "ogun"), (2.9, 3.3, 1.0, None), (4.0, 4.5, 1.2, "halka")],
   [(0, "03-beslenme")], 6.0),
  ("mobilite", "mob",
   "switchTab('mobility'); mobSesStart(mobRoutines()[0].id)",
   [("mark", "hareket", "#mobTimer img"), ("wait", 2.4), ("tap", "#mobTDone", 0), ("wait", 2.1)],
   [(0.4, 0.9, 1.25, "hareket"), (1.6, 2.1, 1.0, None)],
   [(0, "07-mobilite")], 4.5),
  ("ilerleme", "prog",
   "mobTimerClose(); switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0)",
   [("mark", "grafik", ".p-chart"), ("wait", 1.9), ("tap", '[onclick^="progSelectEx"]', 1), ("wait", 0.6), ("mark", "grafik2", ".p-chart"), ("wait", 2.0)],
   [(0.2, 0.7, 1.15, "grafik"), (1.4, 1.8, 1.0, None), (2.7, 3.2, 1.2, "grafik2")],
   [(0, "04-ilerleme")], 4.5),
  ("gizlilik", "light",
   "await icloudSync(true); openProfile('data'); renderBackupStatus()",
   [("mark", "icloud", "#pfICloud"), ("wait", 3.0)],
   [(0.3, 0.8, 1.12, "icloud")],
   [(0, "08-gizlilik"), (1.5, "_kapanis")], 3.0),
]
EXTRA_CAPS = {"tr": {"_acilis": ("Tüm rutinin tek yerde.", "Antrenman, beslenme ve mobilite"), "_kapanis": ("AYK+", "Hesap yok. Reklam yok.")},
              "en": {"_acilis": ("Your whole routine, one app.", "Training, nutrition and mobility"), "_kapanis": ("AYK+", "No account. No ads.")}}

async def record(p, url, lang, work):
    """Her sahneyi gerçek zamanlı kaydeder; döner: {sahne: ([(zaman, jpeg), ...], {işaret: (x, y, w, h)})}"""
    b = await p.chromium.launch(args=[f"--force-device-scale-factor={RS}"])   # yoksa ekran yayını 1x (390 px) gelir
    ctx = await b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": RW, "height": RH}, device_scale_factor=RS)
    await ctx.add_init_script(E.FAKE_NATIVE); await ctx.add_init_script(INIT)
    pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(url); await pg.wait_for_function("window.aykBooted === true")
    await pg.evaluate(E.SETUP, lang); await pg.wait_for_timeout(3500)   # başlıktaki AYK+ açılış animasyonu kayıttan önce bitsin
    await pg.evaluate(TAP_JS)
    cdp = await ctx.new_cdp_session(pg)
    frames = []
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
    cdp.on("Page.screencastFrame", on_frame)
    out = {}
    for name, _, prep, acts, *_ in SCENES:
        await pg.evaluate("async () => { " + prep + " }"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        frames.clear(); marks = {}
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": RW * RS, "maxHeight": RH * RS, "everyNthFrame": 1})
        await asyncio.sleep(0.12)
        for a in acts:
            if a[0] == "wait": await asyncio.sleep(a[1])
            elif a[0] == "js": await pg.evaluate("() => { " + a[1] + " }")
            elif a[0] == "mark":
                bx = await pg.locator(a[2]).first.bounding_box()
                if not bx: raise RuntimeError(f"{name}: işaret yok: {a[2]}")
                marks[a[1]] = (bx["x"], bx["y"], bx["width"], bx["height"])
            elif a[0] == "tap":
                bx = await pg.locator(a[1]).nth(a[2]).bounding_box()
                if not bx: raise RuntimeError(f"{name}: dokunulacak öğe yok: {a[1]}")
                cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
                await pg.evaluate("([x, y]) => window.__tap(x, y)", [cx, cy]); await asyncio.sleep(0.14)
                await pg.mouse.click(cx, cy)
        await asyncio.sleep(0.15)
        await cdp.send("Page.stopScreencast"); await asyncio.sleep(0.2)
        if not frames: raise RuntimeError(f"{name}: kare gelmedi")
        base = frames[0][0]
        d = os.path.join(work, lang, name); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(os.path.join(d, f))
        lst = []
        for i, (ts, data) in enumerate(frames):
            fp = os.path.join(d, f"{i:04d}.jpg"); open(fp, "wb").write(base64.b64decode(data)); lst.append((ts - base, fp))
        out[name] = (lst, marks)
        print(f"  {lang} {name}: {len(lst)} kare, {lst[-1][0]:.1f} sn, işaretler {list(marks)}")
    await b.close()
    if errs: print("SAYFA HATASI", lang, errs[:3])
    return out

CAP_CSS = """*{box-sizing:border-box}html,body{margin:0;background:transparent}
.c{width:%(w)spx;padding:0 24px;font-family:Inter,'Segoe UI',system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.brand{display:flex;align-items:center;gap:10px;margin-bottom:12px}.brand img{width:34px;height:34px;border-radius:22%%}
.brand b{font-weight:700;font-size:20px;color:%(tc)s;letter-spacing:-.01em}
h1{font-weight:700;color:%(tc)s;font-size:%(fs)spx;line-height:1.1;letter-spacing:-0.025em;margin:0;text-wrap:balance}
.sub{margin-top:10px;color:%(sc)s;font-weight:500;font-size:16px;display:flex;align-items:center;gap:8px}
.sub i{width:7px;height:7px;border-radius:50%%;background:%(acc)s}"""

async def captions(p, lang):
    """Başlık görselleri (saydam, 886 px genişlik). Döner: {(anahtar, tema): Image}"""
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": VW // 2, "height": 300}, device_scale_factor=2)
    icon = base64.b64encode(open(os.path.join(REPO, "icon-512.png"), "rb").read()).decode()
    res = {}
    for name, theme, _, _, _, caps, _ in SCENES:
        bg, tc, sc, acc, _ = E.THEMES[theme]
        for _, key in caps:
            if (key, theme) in res: continue
            title, sub = (EXTRA_CAPS[lang].get(key) or E.CAPTIONS[lang][key])
            fs = 34
            while True:
                if key == "_kapanis":
                    body = f'<div class="brand" style="margin-bottom:14px"><img src="data:image/png;base64,{icon}" style="width:52px;height:52px"><b style="font-size:36px">AYK+</b></div>'
                else:
                    body = (f'<div class="brand"><img src="data:image/png;base64,{icon}"><b>AYK+</b></div>' if key == "_acilis" else "") + f"<h1>{title}</h1>"
                html = (f'<!doctype html><html><head><meta charset="utf-8">{E.FONT_LINK}<style>{CAP_CSS % dict(w=VW // 2, tc=tc, sc=sc, acc=acc, fs=fs)}</style></head><body><div class="c">'
                        + body + f'<div class="sub"><i></i>{sub}</div></div></body></html>')
                await pg.set_content(html, wait_until="networkidle"); await pg.evaluate("document.fonts.ready")
                assert await pg.evaluate("document.fonts.check('700 20px Inter')"), "Inter yüklenemedi"
                hgt = await pg.evaluate("document.querySelector('.c').getBoundingClientRect().height")
                if hgt <= 118 or fs <= 26: break
                fs -= 1
            png = await pg.locator(".c").screenshot(omit_background=True)
            res[(key, theme)] = Image.open(io.BytesIO(png)).convert("RGBA")
    await b.close()
    return res

def ease(x): x = max(0.0, min(1.0, x)); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

def view_at(t, zooms, marks):
    """t anında gösterilecek ham bölge: (x0, y0, w, h) CSS px."""
    def target(z, mk):
        w = RW / z; h = BOX_RH / z
        if mk is None: return ((RW - w) / 2, 0, w, h)
        x, y, bw, bh = marks[mk]
        cx, cy = x + bw / 2, y + bh / 2
        return ((RW - w) / 2, min(max(cy - h * 0.45, 0), RH - h), w, h)   # yatayda hep ortada: yazılar yandan kesilmesin
    cur = target(1.0, None)
    for s, e, z, mk in zooms:
        if t <= s: break
        tgt = target(z, mk); k = ease((t - s) / (e - s)) if t < e else 1.0
        cur = tuple(a + (b - a) * k for a, b in zip(cur, tgt))
        if t < e: break
    return cur

def ui_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h + r), r, fill=255); return m

def compose(rec, caps, fdir):
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(fdir): os.remove(os.path.join(fdir, f))
    mask = ui_mask(UI_W, UI_H, 40); n = 0
    for name, theme, _, _, zooms, capsched, dur in SCENES:
        lst, marks = rec[name]; bg = E.THEMES[theme][0]; light = theme == "light"
        base = Image.new("RGB", (VW, VH), bg)
        rgb = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5))
        fade = Image.new("RGBA", (VW, 220), (0, 0, 0, 0)); fd = ImageDraw.Draw(fade)
        for yy in range(220): fd.line((0, yy, VW, yy), fill=rgb + (int(255 * min(1, (yy / 220) ** 1.6 * 1.15)),))
        edge = Image.new("RGBA", (UI_W, UI_H), (0, 0, 0, 0))
        ImageDraw.Draw(edge).rounded_rectangle((0, 0, UI_W - 1, UI_H + 40), 40, outline=(0, 0, 0, 28) if light else (255, 255, 255, 30), width=2)
        j = 0; cache = {}
        for k in range(int(round(dur * FPS))):
            t = k / FPS
            while j + 1 < len(lst) and lst[j + 1][0] <= t: j += 1
            fp = lst[j][1]
            if fp not in cache: cache.clear(); cache[fp] = Image.open(fp).convert("RGB")
            sc = cache[fp].width / RW
            x0, y0, w, h = view_at(t, zooms, marks)
            crop = cache[fp].crop((round(x0 * sc), round(y0 * sc), round((x0 + w) * sc), round((y0 + h) * sc))).resize((UI_W, UI_H), Image.BICUBIC)
            fr = base.copy(); fr.paste(crop, (UI_X, UI_Y), mask); fr.paste(edge, (UI_X, UI_Y), edge)
            fr.paste(fade, (0, VH - 220), fade)
            ts_, key = [c for c in capsched if t >= c[0]][-1]
            img = caps[(key, theme)]
            pr = ease(min(1.0, (t - ts_) * FPS / CAP_IN))
            a = img.copy(); a.putalpha(a.getchannel("A").point(lambda v: int(v * pr)))
            cy = 64 + round((UI_Y - 64 - 30 - img.height) / 2) + round(18 * (1 - pr))
            fr.paste(a, (24, cy), a)
            fr.save(os.path.join(fdir, f"{n:05d}.png"), compress_level=1); n += 1
    return n

def encode(fdir, n, out_mp4, music=None):
    ff = imageio_ffmpeg.get_ffmpeg_exe(); dur = n / FPS
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%05d.png")]
    cmd += ["-i", music] if music else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    af = f"afade=t=in:d=0.4,afade=t=out:st={dur - 1.5:.2f}:d=1.5" if music else "anull"
    cmd += ["-filter:a", af, "-t", f"{dur:.3f}", "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)

async def main():
    langs = [sys.argv[sys.argv.index("--dil") + 1]] if "--dil" in sys.argv else ["tr", "en"]
    music = sys.argv[sys.argv.index("--muzik") + 1] if "--muzik" in sys.argv else None
    work = os.path.join(OUT, "_ham")
    with server(REPO) as url:
        async with async_playwright() as p:
            for lang in langs:
                rec = await record(p, url, lang, work)
                caps = await captions(p, lang)
                fdir = os.path.join(OUT, "_kare", lang)
                n = compose(rec, caps, fdir)
                od = os.path.join(OUT, lang); os.makedirs(od, exist_ok=True)
                mp4 = os.path.join(od, f"AYK-tanitim-{lang}.mp4")
                encode(fdir, n, mp4, music)
                print(f"{lang}: {n} kare, {n / FPS:.1f} sn → {mp4}")

if __name__ == "__main__":
    asyncio.run(main())
