# Aşama 6: App Store tanıtım videosu (App Preview), TR + EN, iPhone 6,9" (886×1920, 30 fps, H.264 + stereo AAC).
# Plan (1 Aralık 2026, ChatGPT + Gemini ortak senaryosu): ~25 sn, yalnız GERÇEK uygulama kaydı (animasyonlar açık),
# 6 sahne: set kaydı + dinlenme sayacı → kas haritası → beslenme halkası → mobilite → güç grafiği → gizlilik.
# Her sahnenin üstünde mağaza görselleriyle (ekranlar.py v5) aynı başlık + alt açıklama, düz bölüm zemini.
# 1) Uygulama Chromium'da açılır, her sahne DevTools ekran yayınıyla (Page.startScreencast) gerçek zamanlı kaydedilir.
# 2) Kareler 30 fps'e örneklenir, şablonun üstüne yuvarlak köşeli yerleştirilir (Pillow), sahneler arası 0,25 sn geçiş.
# 3) ffmpeg (imageio-ffmpeg içindeki) ile MP4; sessiz ses izi (müzik sonra eklenecek, --muzik dosya.m4a).
# Çıktı: build/magaza/video/<dil>/AYK-tanitim-<dil>.mp4   Kullanım: python scripts/magaza/video.py [--dil tr] [--muzik yol]
import os, sys, base64, json, asyncio, subprocess, shutil, io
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
VW, VH = 886, 1920                 # Apple App Preview, iPhone 6,9" / 6,7" dikey
RAW = (390, 844, 3)                # kaydedilen uygulama ekranı (CSS px, ölçek)
XF = 8                             # sahne geçişi (kare)

# Uygulama animasyonları AÇIK (testlerdeki AYK_NO_ANIM kaldırılır); açılış ekranı yine atlanır
INIT = TEST_INIT.replace("window.AYK_NO_ANIM = true;", "") + ";window.AYK_PF_FLAT = false;"
TAP_JS = """() => { if (window.__tap) return; const st = document.createElement('style');
  st.textContent = '.__tap{position:fixed;z-index:99999;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.35);border:2px solid rgba(255,255,255,.75);pointer-events:none;animation:__tp .45s ease-out forwards}@keyframes __tp{0%{transform:scale(.55);opacity:1}100%{transform:scale(1.25);opacity:0}}';
  document.head.appendChild(st);
  window.__tap = (x, y) => { const d = document.createElement('div'); d.className = '__tap'; d.style.left = x + 'px'; d.style.top = y + 'px'; document.body.appendChild(d); setTimeout(() => d.remove(), 600); }; }"""

# (sahne, başlık anahtarı, tema, hazırlık JS'i, eylemler, süre sn)
# eylem: ("wait", sn) | ("tap", seçici, sıra) | ("js", kod)
SCENES = [
  ("antrenman", "02-antrenman", "gym",
   "switchTab('gym'); setGymView('today'); startWorkout(); toggleSetDone(0,0); toggleSetDone(0,1); stopTimer(); state.workoutStartedAt = Date.now() - 52 * 60e3; renderAll(); window.scrollTo(0, 0)",
   [("wait", 1.1), ("tap", '[onclick="toggleSetDone(0, 2)"]', 0), ("wait", 3.2)], 4.6),
  ("kas", "05-kas-haritasi", "gym",
   "stopTimer(); void finishAndLogWorkout()",
   [("wait", 0.7), ("tap", "#uiDlgOk", 0), ("wait", 3.6)], 4.6),
  ("beslenme", "03-beslenme", "nutri",
   "closeModal('finishModal'); switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0)",
   [("wait", 0.8), ("js", "const b = [...document.querySelectorAll('button[onclick^=toggleMealDone]')].find(x => x.classList.contains('n-btn')); b.id = '__meal'; window.scrollTo({ top: b.getBoundingClientRect().top + scrollY - 470, behavior: 'smooth' })"),
    ("wait", 0.9), ("tap", "#__meal", 0), ("wait", 0.5),
    ("js", "window.scrollTo({ top: 0, behavior: 'smooth' })"), ("wait", 2.0)], 4.8),
  ("mobilite", "07-mobilite", "mob",
   "switchTab('mobility'); mobSesStart(mobRoutines()[0].id)",
   [("wait", 1.4), ("tap", "#mobTDone", 0), ("wait", 2.6)], 4.2),
  ("ilerleme", "04-ilerleme", "prog",
   "mobTimerClose(); switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0)",
   [("wait", 1.0), ("tap", '[onclick^="progSelectEx"]', 1), ("wait", 3.0)], 4.2),
  ("gizlilik", "08-gizlilik", "light",
   "await icloudSync(true); openProfile('data'); renderBackupStatus()",
   [("wait", 3.4)], 3.4),
]

async def record(p, url, lang, work):
    """Her sahneyi gerçek zamanlı kaydeder; döner: {sahne: [(zaman, jpeg_yolu), ...]}"""
    w, h, s = RAW
    b = await p.chromium.launch()
    ctx = await b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": w, "height": h}, device_scale_factor=s)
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
    for name, _, _, prep, acts, dur in SCENES:
        await pg.evaluate("async () => { " + prep + " }"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        frames.clear()
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": w * s, "maxHeight": h * s, "everyNthFrame": 1})
        await pg.wait_for_timeout(150)
        t0 = None
        loop = asyncio.get_event_loop(); start = loop.time()
        for a in acts:
            if a[0] == "wait": await asyncio.sleep(a[1])
            elif a[0] == "js": await pg.evaluate("() => { " + a[1] + " }")
            elif a[0] == "tap":
                loc = pg.locator(a[1]).nth(a[2]); bx = await loc.bounding_box()
                if not bx: raise RuntimeError(f"{name}: dokunulacak öğe yok: {a[1]}")
                cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
                await pg.evaluate("([x, y]) => window.__tap(x, y)", [cx, cy]); await asyncio.sleep(0.12)
                await pg.mouse.click(cx, cy)
        await cdp.send("Page.stopScreencast"); await asyncio.sleep(0.2)
        if not frames: raise RuntimeError(f"{name}: kare gelmedi")
        base = frames[0][0]
        d = os.path.join(work, lang, name); os.makedirs(d, exist_ok=True)
        lst = []
        for i, (ts, data) in enumerate(frames):
            fp = os.path.join(d, f"{i:04d}.jpg"); open(fp, "wb").write(base64.b64decode(data)); lst.append((ts - base, fp))
        out[name] = (lst, dur)
        print(f"  {lang} {name}: {len(lst)} kare, {lst[-1][0]:.1f} sn")
    await b.close()
    if errs: print("SAYFA HATASI", lang, errs[:3])
    return out

TPL_CSS = """*{box-sizing:border-box}html,body{margin:0;width:%(w)spx;height:%(h)spx;overflow:hidden}
body{background:%(bg)s;font-family:Inter,'Segoe UI',system-ui,sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.top{position:absolute;left:%(m)spx;right:%(m)spx;top:%(top)spx}
h1{font-weight:700;color:%(tc)s;font-size:%(fs)spx;line-height:1.1;letter-spacing:-0.025em;margin:0;text-wrap:balance}
.sub{margin-top:%(sg)spx;color:%(sc)s;font-weight:500;font-size:%(ss)spx;display:flex;align-items:center;gap:8px}
.sub i{width:7px;height:7px;border-radius:50%%;background:%(acc)s}"""

async def templates(p, lang):
    """Her sahne için zemin + başlık şablonu (PNG) ve ekranın yeri. CSS 443×960, ölçek 2 = 886×1920."""
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": VW // 2, "height": VH // 2}, device_scale_factor=2)
    res = {}
    for name, key, theme, *_ in SCENES:
        title, sub = E.CAPTIONS[lang][key]; bg, tc, sc, acc, edge = E.THEMES[theme]
        css = TPL_CSS % dict(w=VW // 2, h=VH // 2, bg=bg, tc=tc, sc=sc, acc=acc, m=32, top=46, fs=36, sg=11, ss=16)
        await pg.set_content(f'<!doctype html><html><head><meta charset="utf-8">{E.FONT_LINK}<style>{css}</style></head><body>'
                             f'<div class="top"><h1>{title}</h1><div class="sub"><i></i>{sub}</div></div></body></html>', wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        assert await pg.evaluate("document.fonts.check('700 20px Inter')"), "Inter yüklenemedi"
        bottom = await pg.evaluate("document.querySelector('.top').getBoundingClientRect().bottom")
        png = await pg.screenshot()
        y = (bottom + 26) * 2; avail = VH - y - 30 * 2
        sw = min(VW - 2 * 24 * 2, avail * RAW[0] / RAW[1]); sh = sw * RAW[1] / RAW[0]
        x = (VW - sw) / 2; y = y + max(0, avail - sh) * 0.35
        res[name] = (Image.open(io.BytesIO(png)).convert("RGB"), (round(x), round(y), round(sw), round(sh)), edge)
    await b.close()
    return res

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def compose(rec, tpls, fdir):
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(fdir): os.remove(os.path.join(fdir, f))
    n = 0; prev = None
    for name, *_ in SCENES:
        lst, dur = rec[name]; tpl, (x, y, sw, sh), edge = tpls[name]
        mask = rounded_mask(sw, sh, 34)
        shadow = Image.new("L", (sw, sh), 0)
        border = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); bd = ImageDraw.Draw(border)
        light = edge.startswith("rgba(0")
        bd.rounded_rectangle((0, 0, sw - 1, sh - 1), 34, outline=(0, 0, 0, 30) if light else (255, 255, 255, 30), width=2)
        k = 0; total = int(round(dur * FPS)); j = 0; cache = {}
        for k in range(total):
            t = k / FPS
            while j + 1 < len(lst) and lst[j + 1][0] <= t: j += 1
            fp = lst[j][1]
            if fp not in cache:
                cache.clear(); cache[fp] = Image.open(fp).convert("RGB").resize((sw, sh), Image.LANCZOS)
            fr = tpl.copy(); fr.paste(cache[fp], (x, y), mask); fr.paste(border, (x, y), border)
            if prev is not None and k < XF: fr = Image.blend(prev, fr, (k + 1) / (XF + 1))
            fr.save(os.path.join(fdir, f"{n:05d}.png"), compress_level=1); n += 1
            last = fr
        prev = last
    return n

def encode(fdir, n, out_mp4, music=None):
    ff = imageio_ffmpeg.get_ffmpeg_exe(); dur = n / FPS
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%05d.png")]
    if music: cmd += ["-i", music]
    else: cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    af = f"afade=t=in:d=0.5,afade=t=out:st={dur - 1.2:.2f}:d=1.2" if music else "anull"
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
                tpls = await templates(p, lang)
                fdir = os.path.join(OUT, "_kare", lang)
                n = compose(rec, tpls, fdir)
                od = os.path.join(OUT, lang); os.makedirs(od, exist_ok=True)
                mp4 = os.path.join(od, f"AYK-tanitim-{lang}.mp4")
                encode(fdir, n, mp4, music)
                print(f"{lang}: {n} kare, {n / FPS:.1f} sn → {mp4}")

if __name__ == "__main__":
    asyncio.run(main())
