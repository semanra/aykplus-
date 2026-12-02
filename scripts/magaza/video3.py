# Aşama 6: App Store tanıtım videosu v3 — hızlı ve enerjik (2 Aralık 2026).
# Kullanıcı v2 için: "çerçeve içinde yakınlaştırınca garip durmuş, daha yaratıcı olun"; istenen his: hızlı, enerjik,
# izleyen "aa evet bu çok yararlı, bunu kullanırım" desin.
# v3 kurgusu: çerçeve yok, uygulama kaydı TAM EKRAN (390×844 ≈ 886×1920 oranı); kamera bütün kareyle yakınlaşır.
#   Açılış: 3 hızlı kesme (Antrenman / Beslenme / Mobilite, gerçek ekran üstünde dev kelime) → 5 özellik sahnesi
#   (yarar odaklı başlık, kelime kelime gelir, anahtar kelime vurgu renginde) → kapanış (simge + 3 kısa madde).
#   Bütün kesmeler müziğin vuruşuna oturur (vuruş müzikten ölçülür; müzik yoksa 126 BPM).
# Kayıt video.py'deki sahnelerle aynı (gerçek uygulama, DevTools ekran yayını).
# Müzik denemeleri (2 Aralık 2026, Pixabay İçerik Lisansı, build/magaza/video/muzik/): 4 Workout Instrumental (Sub_Clair, 640228),
#   5 Energetic Sport Instrumental (Sub_Clair, 630158), 6 Energetic (iepmusic, 631945), 7 Uplifting Action Sport Energetic Rock
#   (ikoliks, 619094), 8 Upbeat Electronic (AtlasAudio, 617615), 9 Sport Workout (The_Mountain, 593067), 10 Energetic (GR0ZA, 637366).
# Kullanım: python scripts/magaza/video3.py [--dil tr] [--muzik yol.mp3] [--ad ek]
#   Çıktı: build/magaza/video/<dil>/AYK-tanitim-v3-<dil>[-ek].mp4
import os, sys, base64, asyncio, subprocess, io, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, "scripts", "kontrol")); sys.path.insert(0, os.path.join(REPO, "tests"))
import numpy as np
import ekranlar as E
import video as V
from ortak import server
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from playwright.async_api import async_playwright
import imageio_ffmpeg

OUT = V.OUT; FPS = 30; VW, VH = 886, 1920; RW, RH, RS = 390, 844, 3
BASE_W = RH * VW / VH                                  # zoom 1'de görünen ham genişlik (CSS px)
FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=block" rel="stylesheet">'

# ---------- metinler ----------
TXT = {
  "tr": {"hook": ["Antrenman.", "Beslenme.", "Mobilite."],
         "antrenman": ["Setini *tek dokunuşla* kaydet.", "Dinlenme sayacı *kendi başlar.*"],
         "kas": ["*Hangi kası* çalıştırdığını gör."],
         "beslenme": ["Kalan *kalorin* hep önünde."],
         "mobilite": ["Esnemeyi *adım adım* yap."],
         "ilerleme": ["*Güçlendiğini* gör."],
         "end": ["Hesap yok", "Reklam yok", "Verilerin telefonunda"]},
  "en": {"hook": ["Training.", "Nutrition.", "Mobility."],
         "antrenman": ["Log a set in *one tap.*", "Rest timer starts *on its own.*"],
         "kas": ["See *every muscle* you worked."],
         "beslenme": ["Your *calories left,* always in view."],
         "mobilite": ["Stretch, *step by step.*"],
         "ilerleme": ["Watch yourself get *stronger.*"],
         "end": ["No account", "No ads", "Your data stays on your phone"]},
}

# ---------- kurgu (vuruş sayısıyla) ----------
# sahne: ad, tema, vuruş, kayıttan başlangıç (sn), hız, kamera [(etiket, kayma, süre, kat, hedef)], başlık değişimi [(etiket, kayma)]
CUT = [
  ("antrenman", "gym", 10, 1.0, 1.0,
   [("set", 0.5, 0.22, 1.2, "set"), ("tap0", 0.45, 0.22, 1.22, "sayac"), ("tap0", 2.0, 0.3, 1.0, None)],
   [(None, 0), ("tap0", 0.35)]),
  ("kas", "gym", 7, 1.55, 1.0,
   [("harita", 0.05, 0.25, 1.15, "harita"), ("harita", 1.9, 0.3, 1.05, None)], [(None, 0)]),
  ("beslenme", "nutri", 9, 0.9, 1.2,
   [("ogun", 0.05, 0.22, 1.3, "ogun"), ("tap0", 0.35, 0.25, 1.0, None), ("halka", 0.0, 0.28, 1.28, "halka")], [(None, 0)]),
  ("mobilite", "mob", 6, 0.15, 1.3,
   [("hareket", 0.15, 0.25, 1.28, "hareket"), ("tap0", -0.35, 0.25, 1.0, None)], [(None, 0)]),
  ("ilerleme", "prog", 7, 0.0, 1.2,
   [("grafik", 0.15, 0.25, 1.25, "grafik"), ("tap0", -0.3, 0.22, 1.0, None), ("grafik2", 0.25, 0.28, 1.3, "grafik2")], [(None, 0)]),
]
HOOK_BEATS = 2; END_BEATS = 7
ACC = {k: v[3] for k, v in E.THEMES.items()}
BG = {k: v[0] for k, v in E.THEMES.items()}

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def ease_out(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = max(0.0, min(1.0, x)); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

# ---------- müzik: tempo ve başlangıç ----------
def beat_grid(path):
    """Döner: (vuruş süresi sn, müzikte başlangıç sn). Başlangıç bir vuruşa denk, en enerjik bölümün başı."""
    ff = imageio_ffmpeg.get_ffmpeg_exe(); sr = 11025
    raw = subprocess.run([ff, "-loglevel", "error", "-i", path, "-t", "120", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); hop, win = 128, 1024
    n = (len(x) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n] * np.hanning(win)
    mag = np.log1p(np.abs(np.fft.rfft(fr, axis=1)) * 10)
    flux = np.maximum(mag[1:] - mag[:-1], 0).sum(1); flux = flux - np.convolve(flux, np.ones(16) / 16, "same"); flux = np.maximum(flux, 0)
    rate = sr / hop
    ac = np.correlate(flux[:int(rate * 60)], flux[:int(rate * 60)], "full")[len(flux[:int(rate * 60)]) - 1:]
    best, bp = -1, 0
    for bpm in np.arange(90, 170, 0.25):
        lag = rate * 60 / bpm; i = int(lag); f = lag - i
        v = ac[i] * (1 - f) + ac[i + 1] * f
        v *= math.exp(-0.5 * (math.log2(bpm / 124) / 0.5) ** 2)     # 124 civarını yeğle (yarım/çift tempo karışmasın)
        if v > best: best, bp = v, bpm
    period = rate * 60 / bp
    phases = [sum(flux[int(p + k * period)] for k in range(int((len(flux) - p) / period) - 1)) for p in np.arange(0, period, 0.5)]
    ph = np.arange(0, period, 0.5)[int(np.argmax(phases))]
    rms = np.sqrt(np.convolve(x ** 2, np.ones(sr) / sr, "valid")[::sr // 10])   # 0,1 sn adımlı
    need = 26.0; beats = [(ph + k * period) / rate for k in range(400)]
    cands = [b for b in beats if 0 <= b <= min(60, len(x) / sr - need - 1)]
    cands = cands[::4] or [0.0]                                                   # ölçü başları (4 vuruş)
    score = lambda b: rms[int(b * 10):int((b + need) * 10)].mean()
    start = max(cands, key=score)
    print(f"  müzik: {bp:.2f} BPM, başlangıç {start:.2f} sn")
    return 60 / bp, start

# ---------- kayıt (video.py'deki kayıt + eylem zamanları) ----------
async def record(p, url, lang, work):
    b = await p.chromium.launch(args=[f"--force-device-scale-factor={RS}"])
    ctx = await b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": RW, "height": RH}, device_scale_factor=RS)
    await ctx.add_init_script(E.FAKE_NATIVE); await ctx.add_init_script(V.INIT)
    pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(url); await pg.wait_for_function("window.aykBooted === true")
    await pg.evaluate(E.SETUP, lang); await pg.wait_for_timeout(3500)
    await pg.evaluate(V.TAP_JS)
    cdp = await ctx.new_cdp_session(pg); frames = []
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
    cdp.on("Page.screencastFrame", on_frame)
    out = {}; loop = asyncio.get_event_loop()
    for name, _, prep, acts, *_ in V.SCENES:
        await pg.evaluate("async () => { " + prep + " }"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getElementById('toastWrap').innerHTML = ''")
        frames.clear(); marks = {}; times = {}; ntap = 0
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": RW * RS, "maxHeight": RH * RS, "everyNthFrame": 1})
        t0 = loop.time(); await asyncio.sleep(0.12)
        for a in acts:
            if a[0] == "wait": await asyncio.sleep(a[1])
            elif a[0] == "js": await pg.evaluate("() => { " + a[1] + " }")
            elif a[0] == "mark":
                bx = await pg.locator(a[2]).first.bounding_box()
                if not bx: raise RuntimeError(f"{name}: işaret yok: {a[2]}")
                marks[a[1]] = (bx["x"], bx["y"], bx["width"], bx["height"]); times[a[1]] = loop.time() - t0
            elif a[0] == "tap":
                bx = await pg.locator(a[1]).nth(a[2]).bounding_box()
                if not bx: raise RuntimeError(f"{name}: dokunulacak öğe yok: {a[1]}")
                cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
                await pg.evaluate("([x, y]) => window.__tap(x, y)", [cx, cy]); times[f"tap{ntap}"] = loop.time() - t0; ntap += 1
                await asyncio.sleep(0.14); await pg.mouse.click(cx, cy)
        await asyncio.sleep(0.4)
        await cdp.send("Page.stopScreencast"); await asyncio.sleep(0.2)
        if not frames: raise RuntimeError(f"{name}: kare gelmedi")
        base = frames[0][0]; t_first = 0.0
        d = os.path.join(work, lang, name); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(os.path.join(d, f))
        lst = []
        for i, (ts, data) in enumerate(frames):
            fp = os.path.join(d, f"{i:04d}.jpg"); open(fp, "wb").write(base64.b64decode(data)); lst.append((ts - base, fp))
        # ekran yayınının ilk karesi ≈ t0 + 0,05 sn; eylem zamanlarını kare zamanına çevir
        times = {k: v - 0.05 for k, v in times.items()}
        out[name] = (lst, marks, times)
        print(f"  {lang} {name}: {len(lst)} kare, {lst[-1][0]:.1f} sn, olaylar " + ", ".join(f"{k}={v:.2f}" for k, v in times.items()))
    await b.close()
    if errs: print("SAYFA HATASI", lang, errs[:3])
    return out

# ---------- yazı görselleri ----------
CSS = """*{box-sizing:border-box}html,body{margin:0;background:transparent}body{font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.cap{width:443px;padding:0 26px;font-weight:900;font-size:%(fs)spx;line-height:1.04;letter-spacing:-.035em;color:#fff;text-wrap:balance}
.cap b{color:%(acc)s;font-weight:900}.w{display:inline-block;transition:none}.h{opacity:0}
.hook{width:443px;text-align:center;font-weight:900;font-size:%(hs)spx;letter-spacing:-.045em;color:#fff;line-height:1}
.end{width:443px;display:flex;flex-direction:column;align-items:center;gap:0;padding:10px 0}
.end img{width:118px;height:118px;border-radius:26px;box-shadow:0 18px 60px rgba(31,209,193,.35)}
.end .n{font-weight:900;font-size:64px;letter-spacing:-.04em;color:#fff;margin:22px 0 26px}
.chip{display:flex;align-items:center;gap:10px;font-weight:800;font-size:23px;color:#fff;margin:7px 0;letter-spacing:-.01em}
.chip i{width:26px;height:26px;border-radius:50%%;background:#1FD1C1;display:flex;align-items:center;justify-content:center}
.chip i:after{content:"";width:11px;height:6px;border-left:3px solid #00201D;border-bottom:3px solid #00201D;transform:translateY(-1px) rotate(-45deg)}"""

def words_html(text):
    out, hl = [], False
    for w in text.split(" "):
        s = w.startswith("*"); e = w.endswith("*") or w.endswith("*.") or w.endswith("*,")
        w2 = w.replace("*", ""); on = hl or s
        out.append(f'<span class="w">{"<b>" if on else ""}{w2}{"</b>" if on else ""}</span>')
        hl = on and not e
    return out

async def render_texts(p, lang):
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 443, "height": 600}, device_scale_factor=2)
    icon = base64.b64encode(open(os.path.join(REPO, "icon-512.png"), "rb").read()).decode()
    T = TXT[lang]; res = {}
    async def shot(html, sel, theme="gym"):
        await pg.set_content(f'<!doctype html><html><head><meta charset="utf-8">{FONT}<style>{CSS % dict(fs=FS, acc=ACC[theme], hs=HS)}</style></head><body>{html}</body></html>', wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        assert await pg.evaluate("document.fonts.check('900 20px Inter')"), "Inter yüklenemedi"
        return Image.open(io.BytesIO(await pg.locator(sel).screenshot(omit_background=True))).convert("RGBA")
    global FS, HS
    HS = 74
    for i, w in enumerate(T["hook"]): res[("hook", i)] = await shot(f'<div class="hook">{w}</div>', ".hook")
    for name, theme, *_ in CUT:
        for ci, text in enumerate(T[name]):
            ws = words_html(text); FS = 46
            while True:   # en fazla 3 satır, 190 px
                res_full = await shot('<div class="cap">' + " ".join(ws) + "</div>", ".cap", theme)
                if res_full.height <= 2 * 158 or FS <= 36: break
                FS -= 2
            for k in range(1, len(ws) + 1):
                html = " ".join(x if j < k else x.replace('class="w"', 'class="w h"') for j, x in enumerate(ws))
                res[(name, ci, k)] = await shot('<div class="cap">' + html + "</div>", ".cap", theme)
            res[(name, ci, "n")] = len(ws)
    chips = "".join(f'<div class="chip c{j}"><i></i>{c}</div>' for j, c in enumerate(T["end"]))
    for k in range(0, len(T["end"]) + 1):
        hide = "".join(f".c{j}{{opacity:0}}" for j in range(k, len(T['end'])))
        res[("end", k)] = await shot(f'<style>{hide}</style><div class="end"><img src="data:image/png;base64,{icon}"><div class="n">AYK+</div>{chips}</div>', ".end")
    await b.close(); return res
FS, HS = 46, 74

# ---------- kare üretimi ----------
class Clip:
    def __init__(self, rec): self.lst, self.marks, self.times = rec; self.cache = {}
    def at(self, r):
        j = 0
        lo, hi = 0, len(self.lst) - 1
        while lo < hi:
            m = (lo + hi + 1) // 2
            if self.lst[m][0] <= r: lo = m
            else: hi = m - 1
        fp = self.lst[lo][1]
        if fp not in self.cache:
            if len(self.cache) > 3: self.cache.clear()
            self.cache[fp] = Image.open(fp).convert("RGB")
        return self.cache[fp]
    def tref(self, label, off): return (0.0 if label is None else self.times[label]) + off

def view(z, mk, marks):
    w = BASE_W / z; h = RH / z
    if mk is None: return ((RW - w) / 2, 0.0, w, h)
    x, y, bw, bh = marks[mk]; cx, cy = x + bw / 2, y + bh / 2
    return (min(max(cx - w / 2, 0), RW - w), min(max(cy - h * 0.6, 0), RH - h), w, h)   # hedef başlığın altında kalsın

def cam(r, keys, clip):
    cur = view(1.0, None, clip.marks)
    for lab, off, dur, z, mk in keys:
        s = clip.tref(lab, off)
        if r <= s: break
        k = ease_out((r - s) / dur)
        tgt = view(z, mk, clip.marks); cur = tuple(a + (b - a) * k for a, b in zip(cur, tgt))
        if r < s + dur: break
    return cur

def shot_of(img, v, scale=1.0):
    sc = img.width / RW; x0, y0, w, h = v
    if scale != 1.0:
        cx, cy = x0 + w / 2, y0 + h / 2; w, h = w / scale, h / scale; x0, y0 = cx - w / 2, cy - h / 2
    return img.crop((round(x0 * sc), round(y0 * sc), round((x0 + w) * sc), round((y0 + h) * sc))).resize((VW, VH), Image.BICUBIC)

_scrims = {}
def scrim(theme, hgt=600, solid=400):
    """Başlık şeridi: üstte tam opak (uygulama yazısı başlığın arkasından görünmesin), altta yumuşak geçiş."""
    if (theme, hgt) not in _scrims:
        c = rgb(BG[theme]); g = Image.new("RGBA", (VW, hgt), c + (0,)); d = ImageDraw.Draw(g)
        for y in range(hgt): d.line((0, y, VW, y), fill=c + (255 if y < solid else int(255 * (1 - (y - solid) / (hgt - solid)) ** 1.6),))
        _scrims[(theme, hgt)] = g
    return _scrims[(theme, hgt)]

def paste_alpha(fr, img, xy, a):
    if a <= 0: return
    if a < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    fr.paste(img, xy, img)

def caption(fr, T, name, ci, u):
    """u: başlığın görünmeye başlamasından beri geçen sn. Kelimeler 0,075 sn arayla, her biri 4 karede belirir."""
    n = T[(name, ci, "n")]; per = 0.075
    k = min(n, int(u / per) + 1); a = min(1.0, (u - (k - 1) * per) * FPS / 4)
    prev = T[(name, ci, k - 1)] if k > 1 else None; cur = T[(name, ci, k)]
    y = 150 + round(26 * (1 - ease_out(u * FPS / 7)))
    if prev is not None and a < 1: paste_alpha(fr, prev, (0, y), 1.0)
    paste_alpha(fr, cur, (0, y), a)

def motion_blur_shift(img, dy):
    """Dikey kayma + hareket bulanıklığı (5 kopya ortalaması)."""
    out = Image.new("RGB", (VW, VH)); acc = None
    for i in range(5):
        o = Image.new("RGB", (VW, VH)); o.paste(img, (0, int(dy + (i - 2) * abs(dy) * 0.04)))
        a = np.asarray(o, np.float32); acc = a if acc is None else acc + a
    return Image.fromarray((acc / 5).astype(np.uint8))

def build(rec, T, lang, beat, fdir):
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(fdir): os.remove(os.path.join(fdir, f))
    clips = {n: Clip(rec[n]) for n in rec}; N = [0]
    def save(fr): fr.save(os.path.join(fdir, f"{N[0]:05d}.png"), compress_level=1); N[0] += 1
    bf = beat * FPS                                     # vuruş (kare, kesirli)
    gpos = [0.0]                                       # genel konum (kare) — kesmeler vuruşa otursun diye kesirli birikir
    slow = beat > 0.56                                 # yavaş tempo (< 107 BPM): 30 sn'yi aşmasın diye sahneler daha az vuruş
    def frames_for(nbeats, scene=True):
        if slow and scene: nbeats = max(5, round(nbeats * 0.8))
        s = round(gpos[0]); gpos[0] += nbeats * bf; return round(gpos[0]) - s

    # 1) Açılış: üç hızlı kesme
    hook_src = [("antrenman", "gym", 1.0), ("beslenme", "nutri", 4.0), ("mobilite", "mob", 0.9)]
    for i, (sc, theme, r) in enumerate(hook_src):
        img = clips[sc].at(r); nf = frames_for(HOOK_BEATS, False)
        for k in range(nf):
            z = 1.18 - 0.08 * (k / nf)
            fr = shot_of(img, view(1.0, None, clips[sc].marks), z)
            fr = ImageEnhance.Brightness(fr).enhance(0.38)
            tint = Image.new("RGB", (VW, VH), rgb(ACC[theme])); fr = Image.blend(fr, tint, 0.10)
            w = T[("hook", i)]; s = 1.0 + 0.25 * (1 - ease_out(k / 5))
            ww = w.resize((round(w.width * s), round(w.height * s)), Image.BICUBIC)
            paste_alpha(fr, ww, ((VW - ww.width) // 2, (VH - ww.height) // 2), min(1.0, (k + 1) / 3))
            bar = Image.new("RGBA", (120, 10), rgb(ACC[theme]) + (255,))
            paste_alpha(fr, bar, ((VW - 120) // 2, (VH + w.height) // 2 + 40), min(1.0, k / 4))
            save(fr)
    last = None
    # 2) Özellik sahneleri
    for si, (name, theme, nb, r0, speed, keys, capchg) in enumerate(CUT):
        clip = clips[name]; nf = frames_for(nb)
        cap_times = [(clip.tref(l, o) if l else r0, ci) for ci, (l, o) in enumerate(capchg)]
        for k in range(nf):
            u = k / FPS; r = r0 + u * speed
            fr = shot_of(clip.at(r), cam(r, keys, clip))
            # dokunuşta kısa sarsıntı (ölçek 1→1,02→1)
            for lab, tv in clip.times.items():
                if lab.startswith("tap") and 0 <= r - tv - 0.14 < 0.2:
                    q = (r - tv - 0.14) / 0.2; fr = shot_of(fr.resize((RW * 3, round(RW * 3 * VH / VW))), (0, 0, RW, RW * VH / VW), 1 + 0.02 * math.sin(q * math.pi)); break
            fr = fr.convert("RGBA"); fr.alpha_composite(scrim(theme)); fr = fr.convert("RGB")
            tstart, ci = [c for c in cap_times if r >= c[0]][-1]
            caption(fr, T, name, ci, (r - tstart) / speed)
            # giriş geçişi
            if k < 7:
                q = ease_io((k + 1) / 7)
                if si == 0:      # açılıştan: büyükten oturma + beyaz parlama
                    fr = shot_of(fr.resize((RW * 3, round(RW * 3 * VH / VW))), (0, 0, RW, RW * VH / VW), 1 + 0.25 * (1 - q))
                    fr = Image.blend(fr, Image.new("RGB", (VW, VH), (255, 255, 255)), 0.55 * (1 - q))
                else:            # sahneden sahneye: yukarı hızlı kaydırma
                    dy = VH * (1 - q); canvas = motion_blur_shift(last, -(VH - dy)) if last else Image.new("RGB", (VW, VH))
                    new = motion_blur_shift(fr, dy) if k < 6 else fr
                    canvas.paste(new.crop((0, 0, VW, VH - int(dy))), (0, int(dy))); fr = canvas
            save(fr)
        last = fr
    # 3) Kapanış
    nf = frames_for(END_BEATS - (1 if slow else 0), False); bg = Image.new("RGB", (VW, VH), (8, 10, 11))
    glow = Image.new("L", (VW, VH), 0); ImageDraw.Draw(glow).ellipse((VW / 2 - 520, VH / 2 - 700, VW / 2 + 520, VH / 2 + 300), fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(160)); bg.paste(Image.new("RGB", (VW, VH), rgb("#1FD1C1")), (0, 0), glow)
    nchips = len(TXT[lang]["end"])
    for k in range(nf):
        b_ = k / bf; fr = bg.copy()
        kk = 0 if b_ < 1.5 else min(nchips, int((b_ - 1.5) / 1.0) + 1)
        img = T[("end", kk)]; s = 1.0 + 0.3 * (1 - ease_out(k / 6))
        im2 = img.resize((round(img.width * s), round(img.height * s)), Image.BICUBIC)
        paste_alpha(fr, im2, ((VW - im2.width) // 2, (VH - im2.height) // 2 - 60), min(1.0, (k + 1) / 4))
        if k < 7:
            canvas = motion_blur_shift(last, -VH * ease_io((k + 1) / 7)); dy = VH * (1 - ease_io((k + 1) / 7))
            canvas.paste(fr.crop((0, 0, VW, VH - int(dy))), (0, int(dy))); fr = canvas
        save(fr)
    return N[0]

def encode(fdir, n, out_mp4, music=None, start=0.0):
    ff = imageio_ffmpeg.get_ffmpeg_exe(); dur = n / FPS
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%05d.png")]
    cmd += ["-ss", f"{start:.3f}", "-i", music] if music else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    af = f"loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=out:st={dur - 1.2:.2f}:d=1.2" if music else "anull"
    cmd += ["-filter:a", af, "-t", f"{dur:.3f}", "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)

async def main():
    a = sys.argv
    langs = [a[a.index("--dil") + 1]] if "--dil" in a else ["tr", "en"]
    musics = [a[i + 1] for i, x in enumerate(a) if x == "--muzik"]
    reuse = "--kayitli" in a                       # ham kayıt varsa yeniden kaydetme (yalnız kurgu/müzik değişti)
    work = os.path.join(OUT, "_ham3")
    import pickle
    with server(REPO) as url:
        async with async_playwright() as p:
            for lang in langs:
                pk = os.path.join(work, f"{lang}.pkl")
                if reuse and os.path.exists(pk): rec = pickle.load(open(pk, "rb"))
                else:
                    rec = await record(p, url, lang, work); pickle.dump(rec, open(pk, "wb"))
                T = await render_texts(p, lang)
                for mi, m in enumerate(musics or [None]):
                    beat, start = beat_grid(m) if m else (60 / 126, 0.0)
                    fdir = os.path.join(OUT, "_kare3", lang)
                    n = build(rec, T, lang, beat, fdir)
                    od = os.path.join(OUT, lang); os.makedirs(od, exist_ok=True)
                    tag = ("-" + os.path.splitext(os.path.basename(m))[0]) if m else ""
                    mp4 = os.path.join(od, f"AYK-tanitim-v3-{lang}{tag}.mp4")
                    encode(fdir, n, mp4, m, start)
                    print(f"{lang}: {n} kare, {n / FPS:.1f} sn → {mp4}")

if __name__ == "__main__":
    asyncio.run(main())
