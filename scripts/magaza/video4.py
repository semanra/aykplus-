# v1.3 App Store tanıtım videosu, kampanya "Kaldır. Ye. Esne. +" (28 Aralık 2026). 27 sn, 120 vuruş/dk (0,5 sn = 1 vuruş), 886×1920, 30 kare.
# Görüntü gerçek uygulama kaydı (DevTools ekran yayını); her dokunuş müziğin vuruşuna oturur: kayıttaki olay anı ↔ videodaki an eşlenir, arası düz oranla.
# Kullanım: python scripts/magaza/video4.py [--dil tr] [--kayit yok] [--onizle] [--ses yol.wav]  → build/magaza/v6/video/<dil>/
import os, sys, io, base64, asyncio, subprocess, json, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import ekranlar as E, cekim as C, vitrin as VT, video as V1
from ortak import server
from playwright.async_api import async_playwright
import imageio_ffmpeg
T, G, V, INK, PAPER = VT.T, VT.G, VT.V, VT.INK, VT.PAPER
OUT = os.path.join(VT.KOK, "video"); FPS, W, H, SURE = 30, 886, 1920, 27.0; RW, RH, RS = 390, 844, 2.4
KAFA = "document.getElementById('toastWrap').innerHTML = '';"
# ---- kayıt: ad → (hazırlık, eylemler). eylem: ("dur", sn) | ("dok", olay, seçici, sıra) | ("yaz", olay, seçici, metin) | ("js", olay, kod)
KAYIT = {
  "set": ("switchTab('gym'); setGymView('today'); startWorkout(); toggleSetDone(0,0); toggleSetDone(0,1); stopTimer(); state.workoutStartedAt = Date.now() - 52 * 60e3; renderAll(); window.scrollTo(0, 90)",
    [("dur", 1.6), ("dok", "set", '[onclick="toggleSetDone(0, 2)"]', 0), ("dur", 2.2), ("dok", "arti", '#restPill button:has-text("+15")', 0), ("dur", 1.8)]),
  "kisa": ("switchTab('gym'); setGymView('today'); window.scrollTo(0, 0); openTrim(); trimPick(45)",
    [("dur", 1.2), ("dok", "otuz", '[data-trim-min="30"]', 0), ("dur", 1.4), ("dok", "kisalt", '[onclick="trimGo()"]', 0), ("dur", 1.4)]),
  "yemek": ("switchTab('nutrition'); setNutriView('today'); window.scrollTo(0, 0); nyOpen('')",
    [("dur", 0.8), ("yaz", "yaz", "#nyInp", "%CUMLE%"), ("js", "yazbit", ""), ("dur", 0.9), ("dok", "bak", "#yzGo", 0), ("dur", 1.5), ("dok", "ekle", "#yzGo", 0), ("dur", 0.2), ("js", "ust", "window.scrollTo(0, 0)"), ("dur", 3.2)]),
  "kas": ("switchTab('gym'); setGymView('today'); startWorkout(); activeDay().exercises.forEach((ex, e) => ex.sets.forEach((x, i) => { if (!x.done) toggleSetDone(e, i); })); stopTimer(); state.workoutStartedAt = Date.now() - 52 * 60e3; renderAll(); void finishAndLogWorkout()",
    [("dur", 0.8), ("dok", "bitir", "#uiDlgOk", 0), ("dur", 4.0)]),
  "olcum": ("switchTab('mobility'); state.flexLog.pop(); renderAll(); document.getElementById('flexCard').scrollIntoView({ block: 'center' }); flexOpen(0, true)",
    [("dur", 1.4), ("yaz", "gir", "#flexBody [data-flex-in]", "4"), ("dur", 0.7), ("dok", "kaydet", '#flexModal button[onclick^="flexSave"], #flexModal button[onclick^="flexNext"]', 0), ("dur", 1.8)]),
  "esneme": ("switchTab('mobility'); mobSesStart(mobRoutines()[0].id)", [("dur", 2.4), ("dok", "bitti", "#mobTDone", 0), ("dur", 3.0)]),
  "guc": ("switchTab('progress'); setProgressView('guc'); window.scrollTo(0, 0); const c = document.querySelectorAll('[onclick^=\"progSelectEx\"]')[1]; c.parentElement.scrollLeft = c.offsetLeft - 120", [("dur", 1.4), ("dok", "sec", '[onclick^="progSelectEx"]', 1), ("dur", 2.6)]),
  "gizli": ("await icloudSync(true); openProfile('data'); renderBackupStatus()", [("dur", 2.6)]),
}
# ---- kurgu: başlangıç vuruşu, vuruş sayısı, kayıt, zemin, yazı rengi, başlıklar [(vuruş kayması, TR, EN)], zaman eşleme [(vuruş kayması, olay, olaya ek sn)], kamera [(vuruş, orta y, yakınlık)]
SAHNE = [
  (4, 8, "set", T, INK, [(0, "Setini kaydet.", "Log your set."), (4, "Dinlenme kendi başlar.", "Rest starts itself.")], [(0, "set", -1.0), (2, "set", 0), (6, "arti", 0), (8, "arti", 1.0)], [(0, 452, 1.0), (3, 452, 1.0), (3, 520, 1.6, 270), (4, 520, 1.64, 270), (4, 560, 1.09), (8, 560, 1.11)]),
  (12, 4, "kisa", INK, "#fff", [(0, "30 dakikan mı var?", "Only got 30 minutes?")], [(1, "otuz", -.4), (2, "otuz", 0), (3, "kisalt", 0), (4, "kisalt", .6)], [(0, 520, 1.0), (4, 520, 1.03)]),
  (16, 8, "yemek", PAPER, INK, [(0, "Ne|yedin?", "What did|you eat?"), (4, "Tek cümle yeter.", "One sentence. Done.")], [(0, "yaz", -.1), (4, "yazbit", .1), (5, "bak", 0), (7, "ekle", 0), (8, "ekle", .25)], [(0, 700, 1.02), (4, 700, 1.02), (4.6, 520, 1.0), (6, 520, 1.0), (6, 760, 1.55, 0), (7, 760, 1.6, 0), (7, 520, 1.0), (8, 520, 1.0)], [(0, 1210), (4, 1210), (4.7, 372)]),
  (24, 4, "yemek", G, INK, [(0, "Makroların hazır.", "Macros, sorted.")], [(0, "ust", .05), (4, "ust", 2.6)], [(0, 444, 1.0), (2, 444, 1.02), (2, 292, 2.5, 88), (4, 292, 2.58, 88)]),
  (28, 4, "kas", "#1E1E21", "#fff", [(0, "Hangi kasların çalıştı?", "Which muscles worked?")], [(0, "bitir", .15), (4, "bitir", 2.4)], [(0, 503, 1.0), (1.5, 503, 1.0), (1.5, 482, 2.3), (4, 480, 2.4)]),
  (32, 4, "olcum", V, INK, [(0, "Esnekliğini ölç.", "Measure flexibility.")], [(0, "gir", -.5), (1, "gir", 0), (3, "kaydet", 0), (4, "kaydet", .7)], [(0, 440, 1.0), (2, 440, 1.02), (2, 490, 1.12), (3, 490, 1.12), (3, 503, 1.0), (4, 503, 1.0)]),
  (36, 4, "esneme", V, INK, [(0, "Adım adım esne.", "Stretch, step by step.")], [(0, "bitti", -1.1), (2, "bitti", 0), (4, "bitti", 1.3)], [(0, 340, 1.0), (1, 340, 1.0), (1, 346, 1.22), (4, 346, 1.25)]),
  (40, 4, "guc", PAPER, INK, [(0, "Güçlendiğini gör.", "See yourself get stronger.")], [(0, "sec", -1.0), (2, "sec", 0), (4, "sec", 1.4)], [(0, 456, 1.0), (2.6, 456, 1.0), (2.6, 372, 1.12), (4, 372, 1.14)]),
  (44, 4, "gizli", INK, "#fff", [(0, "Hesap yok.", "No account."), (2, "Hesap yok.|Reklam yok.", "No account.|No ads.")], [(0, "bas", .3), (4, "bas", 2.3)], [(0, 345, 1.06), (4, 345, 1.1)], [(0, 760), (4, 760)]),
]
def bant(s, x): return int(ara(s[8], x)[0]) if len(s) > 8 else BANT
BANT = 372                                     # üst renk bandı (piksel); altı tam genişlikte uygulama
async def kaydet(p, url, lang, ad):
    b = await p.chromium.launch(args=[f"--force-device-scale-factor={RS}"])
    cx = await b.new_context(locale="tr-TR" if lang == "tr" else "en-US", color_scheme="dark", viewport={"width": RW, "height": RH}, device_scale_factor=RS)
    await cx.add_init_script(E.FAKE_NATIVE); await cx.add_init_script(V1.INIT); pg = await cx.new_page(); hata = []; pg.on("pageerror", lambda e: hata.append(str(e)))
    await pg.goto(url); await pg.wait_for_function("window.aykBooted === true"); await pg.evaluate(E.SETUP, lang); await pg.evaluate(C.EK); await pg.wait_for_timeout(3300); await pg.evaluate(V1.TAP_JS)
    hz, ey = KAYIT[ad]; await pg.evaluate("async () => { " + hz + " }"); await pg.wait_for_timeout(1000); await pg.evaluate(KAFA)
    cdp = await cx.new_cdp_session(pg); kare = []
    def on(ev): kare.append((ev["metadata"]["timestamp"], ev["data"])); asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
    cdp.on("Page.screencastFrame", on); import time
    await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 93, "maxWidth": int(RW * RS), "maxHeight": int(RH * RS), "everyNthFrame": 1}); await asyncio.sleep(.2)
    ol = {"bas": time.time()}
    for a in ey:
        if a[0] == "dur": await asyncio.sleep(a[1])
        elif a[0] == "js": ol[a[1]] = time.time(); await pg.evaluate("() => { " + a[2] + " }")
        elif a[0] == "yaz":
            ol[a[1]] = time.time(); e = pg.locator(a[2]).first; m = a[3].replace("%CUMLE%", C.CUMLE[lang]); await e.focus()
            if len(m) < 4: await e.fill(m)
            else: await e.press_sequentially(m, delay=38)
        else:
            bx = await pg.locator(a[2]).nth(a[3]).bounding_box(); x, y = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
            await pg.evaluate("([x, y]) => window.__tap(x, y)", [x, y]); await asyncio.sleep(.1); ol[a[1]] = time.time(); await pg.mouse.click(x, y)
    await cdp.send("Page.stopScreencast"); d = os.path.join(OUT, "_kayit", lang, ad); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    for i, (ts, v) in enumerate(kare): open(os.path.join(d, "%04d.jpg" % i), "wb").write(base64.b64decode(v))
    json.dump({"t": [k[0] for k in kare], "ol": ol}, open(os.path.join(d, "z.json"), "w")); await b.close()
    print(f"  {lang} {ad}: {len(kare)} kare / {kare[-1][0] - kare[0][0]:.1f} sn", hata[:2])
async def yazilar(p, lang):   # başlıklar satır satır, saydam
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 1200}); r = {}
    async def ciz(k, html, css=""):
        await pg.set_content(f'<!doctype html><meta charset="utf-8">{VT.FONT}<style>body{{margin:0;background:transparent}}#a{{display:inline-block;font:800 170px/1.0 "Barlow Condensed";letter-spacing:-.014em;white-space:nowrap;padding:14px 8px 26px 0;{css}}}#a svg{{display:block;width:100%;height:auto}}</style><div id="a">{html}</div>', wait_until="networkidle")
        assert await pg.evaluate("document.fonts.load('800 20px \"Barlow Condensed\"', 'şığ').then(r => r.length)") or "svg" in html
        r[k] = Image.open(io.BytesIO(await pg.locator("#a").screenshot(omit_background=True))).convert("RGBA")
    for s in SAHNE:
        for i, (_, tr, en) in enumerate(s[5]):
            m = tr if lang == "tr" else en; hh = bant(s, s[5][i][0])
            async def dene(kl, en_buyuk):
                px = en_buyuk
                while True:
                    await ciz((s[0], i), "<br>".join(kl), f"font-size:{px}px;line-height:{1 if len(kl) == 1 else .9};color:{s[4]}"); im = r[(s[0], i)]
                    if im.width <= W - 80 and im.height <= hh - 40: return px
                    px = max(60, min(px - 4, int(px * (W - 80) / im.width) if im.width > W - 80 else px - 4))
            if "|" in m: await dene(m.split("|"), 460 if hh > 1000 else 330); continue
            if await dene([m], 200) < 140:
                kl = m.split(" "); n = min(range(1, len(kl)), key=lambda q: abs(len(" ".join(kl[:q])) - len(" ".join(kl[q:])))); await dene([" ".join(kl[:n]), " ".join(kl[n:])], 176)
    for k, tr, en in (("k", "Kaldır.", "Lift."), ("y", "Ye.", "Eat."), ("e", "Esne.", "Stretch.")):
        await ciz(k, tr if lang == "tr" else en, f"font-size:200px;color:{INK}"); await ciz(k + "B", tr if lang == "tr" else en, f"font-size:{dict(k=330, y=500, e=400) [k] if lang == 'tr' else dict(k=500, y=500, e=270)[k]}px;color:{INK}")
    await ciz("otuz", "30", f"font-size:1000px;line-height:.86;letter-spacing:-.035em;color:{T}"); await ciz("otuzy", "dakikan<br>mı var?" if lang == "tr" else "minutes<br>today?", "font-size:200px;line-height:.92;color:#fff")
    sv = VT.YAZI.replace("#FFFFFF", INK); await ciz("logo", sv, "width:225px"); await ciz("logoB", VT.YAZI, "width:620px"); await b.close(); return r
class Kayit:
    def __init__(s, lang, ad):
        s.d = os.path.join(OUT, "_kayit", lang, ad); z = json.load(open(os.path.join(s.d, "z.json"))); s.t, s.ol, s.c = z["t"], z["ol"], (None, None)
    def al(s, t):
        i = max(0, bisect.bisect_right(s.t, t) - 1)
        if s.c[0] != i: s.c = (i, Image.open(os.path.join(s.d, "%04d.jpg" % i)).convert("RGB"))
        return s.c[1]
def ara(kf, x):   # kare: (vuruş, orta y, yakınlık, orta x); aynı vuruşta iki kare = ani kesme
    kf = [k if len(k) != 3 else (*k, RW / 2) for k in kf]
    if x <= kf[0][0]: return kf[0][1:]
    for a, b in zip(kf, kf[1:]):
        if x < b[0]: q = V1.ease((x - a[0]) / (b[0] - a[0])); return tuple(m + (n - m) * q for m, n in zip(a[1:], b[1:]))
    return kf[-1][1:]
def esle(kay, es, x):   # vuruş → kayıt zamanı (parça parça düz oran)
    p = [(a, kay.ol[o] + e) for a, o, e in es]
    for a, b in zip(p, p[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return p[-1][1]
def bolge(im, cy, z, w, h, cx=RW / 2):   # tam genişlik, orta y; z yakınlık
    k = im.width / RW; bw = RW / z; bh = bw * h / w; x0 = min(max(cx - bw / 2, 0), RW - bw); y0 = min(max(cy - bh / 2, 0), RH - bh)
    return im.resize((w, h), Image.LANCZOS, box=(max(0, x0 * k), max(0, y0 * k), min(im.width, (x0 + bw) * k), min(im.height, (y0 + bh) * k)))
def cik(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 4
def yaz(fr, im, x, y, q, ust, alt):   # maskeli alttan çıkış
    dy = int((1 - q) * (im.height + 20)); k = im.crop((0, 0, im.width, max(1, min(im.height, alt - (y + dy))))) if y + dy < alt else None
    if k: fr.paste(k, (x, y + dy), k)
def kareler(lang, yz, hedef):
    K = {ad: Kayit(lang, ad) for ad in KAYIT}; P = H // 3
    def uclu(fr, n, b):   # açılış / kapanış panelleri; n = görünen panel
        pan = [(T, "k", "set", ("set", b * .5 - .55), 422, 1.0), (G, "y", "yemek", ("ust", .3 + b * .5), 292, 1.0), (V, "e", "esneme", ("bitti", -1.6 + b * .5), 255, 1.0)]
        for i, (c, a, ky, (o, e), cy, z) in enumerate(pan[:n]):
            y = i * P; fr.paste(c, (0, y, W, y + P)); q = cik((b - i) * 15 / 6); im = bolge(K[ky].al(K[ky].ol[o] + e), cy, z, W - 80, P - 226)
            yy = y + 226 + int((1 - q) * 120)
            if yy < y + P: fr.paste(im.crop((0, 0, im.width, y + P - yy)), (40, yy))
            yaz(fr, yz[a], 40, y + 8, q, y, y + 226)
    for n in range(*hedef):
        b = n / FPS * 2; fr = Image.new("RGB", (W, H), INK)
        if b < 4:
            [fr.paste(c, (0, i * P, W, (i + 1) * P)) for i, c in enumerate((T, G, V))]; uclu(fr, min(3, int(b) + 1), b)
            if b >= 3: l = yz["logo"]; fr.paste(l, (W - l.width - 34, 2 * P + 88), l)
        elif b >= 48:
            x = b - 48
            if x < 3:
                [fr.paste(c, (0, i * P, W, (i + 1) * P)) for i, c in enumerate((T, G, V))]
                for i, (c, a) in enumerate(((T, "kB"), (G, "yB"), (V, "eB"))):
                    if x >= i: fr.paste(c, (0, i * P, W, (i + 1) * P)); im = yz[a]; yaz(fr, im, 40, i * P + (P - im.height) // 2, cik((x - i) * 15 / 6), i * P, (i + 1) * P)
            else: l = yz["logoB"]; fr.paste(l, ((W - l.width) // 2, (H - l.height) // 2), l)
        elif 12 <= b < 13:   # dev "30"
            a, c = yz["otuz"], yz["otuzy"]; yaz(fr, a, (W - a.width) // 2, 330, cik((b - 12) * 15 / 5), 0, H); fr.paste(c, (60, 1230), c)
        else:
            s = [q for q in SAHNE if q[0] <= b][-1]; x = b - s[0]; cy, z, mx = ara(s[7], x); kr = K[s[2]].al(esle(K[s[2]], s[6], x))
            bt = bant(s, x); fr.paste(bolge(kr, cy, z, W, H - bt, mx), (0, bt)); fr.paste(s[3], (0, 0, W, bt)); i = max(j for j, c in enumerate(s[5]) if c[0] <= x); im = yz[(s[0], i)]
            alt = "|" in s[5][i][1] and i > 0   # ikinci satır eklenirken ilk satır yerinde kalır
            y0 = 36 if bt > BANT + 40 and s[0] == 44 else 30 + (bt - 40 - im.height) // 2 if bt <= 700 or s[0] == 44 else bt - im.height - 40
            if alt: hy = im.height // 2 + 4; fr.paste(im.crop((0, 0, im.width, hy)), (40, y0), im.crop((0, 0, im.width, hy))); yaz(fr, im.crop((0, hy, im.width, im.height)), 40, y0 + hy, cik((x - s[5][i][0]) * 15 / 6), 0, bt)
            else: yaz(fr, im, 40, max(24, y0), cik((x - s[5][i][0]) * 15 / 6), 0, bt)
        yield fr
VK = ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
def parca(a):
    lang, yz, n0, n1, yol = a; ff = imageio_ffmpeg.get_ffmpeg_exe()
    pr = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709", *VK, "-threads", "2", yol], stdin=subprocess.PIPE)
    for n, fr in enumerate(kareler(lang, yz, (n0, n1)), n0):
        pr.stdin.write(fr.tobytes())
        if n % 15 == 7: fr.resize((221, 480)).save(os.path.join(OUT, lang, "_k%02d.jpg" % (n // 15)))
    pr.stdin.close(); assert pr.wait() == 0; return yol
def kodla(lang, yz, ses, yol):
    from concurrent.futures import ProcessPoolExecutor
    top = int(SURE * FPS); s = [top * i // 4 for i in range(5)]; d = os.path.join(OUT, lang)
    with ProcessPoolExecutor(4) as x: pl = list(x.map(parca, [(lang, yz, s[i], s[i + 1], os.path.join(d, f"_p{i}.mp4")) for i in range(4)]))
    lst = os.path.join(d, "_l.txt"); open(lst, "w").write("".join(f"file '_p{i}.mp4'\n" for i in range(4))); g = ["-i", ses] if ses else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, *g, "-map", "0:v", "-map", "1:a", "-t", str(SURE), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", yol], check=True)
    for q in pl: os.remove(q)
    print("bitti", yol)
async def ana():
    ses = E.arg("--ses", [None])[0]; diller = E.arg("--dil", ["tr,en"])[0].split(","); yal = [x for y in E.arg("--sahne", []) for x in y.split(",")]
    async with async_playwright() as p:
        if "yok" not in E.arg("--kayit", []):
            with server(E.REPO) as url:
                isler = [(l, a) for l in diller for a in (yal or KAYIT)]
                for i in range(0, len(isler), 3): await asyncio.gather(*[kaydet(p, url, l, a) for l, a in isler[i:i + 3]])
        for l in diller:
            os.makedirs(os.path.join(OUT, l), exist_ok=True); kodla(l, await yazilar(p, l), ses, os.path.join(OUT, l, f"AYK-tanitim-1.3-{l}.mp4"))
if __name__ == "__main__": asyncio.run(ana())
