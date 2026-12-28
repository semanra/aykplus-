"""AYK+ 1.3 mağaza filmi: gerçek uygulamanın kare kare kaydı (Apple 2.3.4: uygulamanın kendi ekranı) + bant.
python scripts/magaza/film/akis.py --dil tr [--kare 0,4,8.5] [--bpm 104] [--alt 12] [--isci 4] [--ses x.wav]"""
import argparse, datetime, io, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
REPO = HERE.parents[2]; KOK = REPO / "build" / "magaza" / "v6" / "film"; W, H, FPS, VURUS = 886, 1920, 30, 49
PAZAR = datetime.datetime(2026, 12, 27, 19, 30)   # hikâye günü pazar: hafta dolu görünür (ekranda tarih yok)
KUR = r"""async lang => {   // uygulama içinde: örnek veri üstüne filmin durumları
  const now = Date.now(), D = 864e5; state.settings.anim = true; delete window.AYK_NO_ANIM; syncAnimClass();
  const gun = g => todayStr(new Date(now - g * D));
  state.flexLog = [72, 58, 44, 30, 16, 2].map((g, i) => ({ d: gun(g), reach: [11, 10, 9, 8, 7, 6][i], ankR: [8, 8.5, 9, 9, 9.5, 10][i], ankL: [8, 8, 8.5, 9, 9, 9.5][i], shR: [14, 13.5, 13, 12, 12, 11][i], shL: [15, 14.5, 14, 13.5, 13, 12][i] }));
  const bolge = k => { const x = mobLibAll().find(x => (MOB_LIB_REGIONS[x.m.name] || []).length === 1 && MOB_LIB_REGIONS[x.m.name][0] === k); return x ? x.m.name : "Quadruped Cat-Cow"; };
  state.mobilityLog = {}; [[0, "hip"], [1, "spine"], [1, "hamstring"], [1, "hip"], [3, "shoulder"], [5, "ankle"], [5, "chest"], [8, "hip"], [10, "spine"], [12, "hip"]].forEach(([g, k]) => { (state.mobilityLog[gun(g)] = state.mobilityLog[gun(g)] || []).push(bolge(k)); });
  state.mobilityLog[gun(5)].push("Doorway Pec & Biceps Stretch");
  for (let i = 0; i < state.weightLogs.length; i++) { const g = state.weightLogs.length - 1 - i; state.weightLogs[i].weight = +(83.9 + g * 2 * 0.058 + ((g * 7) % 5) * 0.08).toFixed(1); } state.weight = state.weightLogs[state.weightLogs.length - 1].weight;
  // bu hafta: pazartesi, salı, cuma + bugün; rekor seyrek
  const L3 = state.workoutLogs[state.workoutLogs.length - 3], d2 = state.workoutDays[2], cuma = now - 46 * 36e5, id = "filmcuma"; let vol = 0, n = 0;
  d2.exercises.forEach(ex => { const h = state.exerciseHistory[exKey(ex.name)]; if (!h || !h.length) return; const x = { ...h[h.length - 1], ts: cuma, logId: id }; h.push(x); x.sets.forEach(s => { vol += s.kg * s.reps; n++; }); });
  state.workoutLogs.push({ ...L3, id, ts: cuma, day: d2.name, volume: vol, sets: n, prs: 0 }); state.workoutLogs.slice(-3).forEach((l, i) => { l.prs = i === 1 ? 1 : 0; });
  state.workoutDays[0].exercises.forEach((ex, e) => { const h = state.exerciseHistory[exKey(ex.name)], s0 = h && h[h.length - 1]; ex.sets.forEach((s, i) => { if (!e) s.reps = String([8, 7, 7, 6][i] || 6); else if (s0) { s.kg = s0.sets[0].kg; s.reps = String((s0.sets[i] || s0.sets[s0.sets.length - 1]).reps); } }); });
  // menü: bugünkü plan + yazılan öğün hedefe otursun
  const pl = ensureDayCopy(), db = getFoodDB(), top = f => nutritionTotals(pl.filter(m => f(m))), hedef = getTargets().calTarget - 340;
  pl.filter(m => m.done).forEach(m => { const y = m.items.map(it => [it, nutritionTotals([{ items: [it] }]).f]).sort((a, b) => b[1] - a[1])[0]; if (y && y[1] > 8) y[0].amount = round1(y[0].amount / 2); });
  for (let k = 0; k < 12 && top(() => 1).cal > hedef; k++) { const m = pl.filter(m => !m.done && m.items.length > 1).sort((a, b) => nutritionTotals([b]).f - nutritionTotals([a]).f)[0]; if (!m) break; const y = m.items.map((it, i) => [i, nutritionTotals([{ items: [it] }]).cal]).sort((a, b) => a[1] - b[1])[0]; m.items.splice(y[0], 1); }
  renderAll(); window.__taban = JSON.stringify(state);
  window.__don = () => { const o = JSON.parse(window.__taban); Object.keys(state).forEach(k => { if (!(k in o)) delete state[k]; }); Object.assign(state, o); };
  window.confirmOk = () => { const b = document.getElementById('uiDlgOk'); if (b && b.offsetParent) b.click(); };
}"""
def html(dil, bpm):
    yazi = (REPO / "scripts/simge/ayk-yazi.svg").read_text(encoding="utf8"); import json
    return f"""<!doctype html><html lang="{dil}"><meta charset="utf-8"><base href="/"><link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Inter:wght@400;700&display=block" rel="stylesheet">
<style>html,body{{margin:0;padding:0;background:#000;overflow:hidden}}#app{{position:absolute;left:0;top:{240 * 390 / W}px;width:390px;height:740px;border:0;background:#000}}#film{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden;transform-origin:0 0;transform:scale({390 / W})}}
.h{{font-family:'Barlow Condensed';font-weight:800;letter-spacing:-.014em}}.ui{{font-family:Inter;font-weight:700;letter-spacing:-.025em}}.logo svg{{width:100%;height:auto;display:block}}.logo svg *{{fill:#fff!important}}</style>
<body><iframe id="app" src="/index.html"></iframe><div id="film"></div><script>window.DIL="{dil}";window.BPM={bpm};window.YAZI={json.dumps(yazi).replace("</", "<" + chr(92) + "/")}</script></body></html>"""
def ac(p, url, dil, bpm):
    import ekranlar as E
    from ortak import TEST_INIT
    b = p.chromium.launch(); cx = b.new_context(locale="tr-TR" if dil == "tr" else "en-US", color_scheme="dark", viewport={"width": 390, "height": 846}, device_scale_factor=W / 390, has_touch=True, reduced_motion="no-preference")
    cx.add_init_script("if (window.top !== window) {" + E.FAKE_NATIVE + ";" + TEST_INIT + "}"); pg = cx.new_page(); hata = []; pg.on("pageerror", lambda e: hata.append(str(e)[:400])); pg.clock.install(time=PAZAR)
    ic = html(dil, bpm); pg.route("**/film/akis.html", lambda r: r.fulfill(body=ic, content_type="text/html")); pg.goto(url.rstrip("/") + "/film/akis.html")
    f = next(x for x in pg.frames if x.url.endswith("index.html")); f.wait_for_function("window.aykBooted === true")
    f.add_style_tag(content="@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=block');body,button,input,textarea,select{font-family:Inter,sans-serif!important}*{caret-color:transparent}::-webkit-scrollbar{display:none}")
    f.evaluate(E.SETUP, dil); f.evaluate(KUR, dil)
    f.evaluate("Promise.all(['400','500','600','700','800'].map(w=>document.fonts.load(w+' 16px Inter','şğı0A')))"); pg.evaluate("Promise.all(['800 20px \"Barlow Condensed\"','700 20px Inter'].map(f=>document.fonts.load(f,'şğı0'))).then(r=>{if(!r.every(x=>x.length))throw Error('yazı tipi yok')})")
    pg.add_script_tag(path=str(HERE / "akis.js")); pg.add_script_tag(path=str(HERE / "akis-durum.js"))
    pg.clock.pause_at(PAZAR + datetime.timedelta(seconds=90)); pg.evaluate("SAHNE.isit()"); ilerlet(pg, 1500); pg.evaluate("SAHNE.basla()"); bekle(pg); ilerlet(pg, 1500); pg.evaluate("SAHNE.hazir()"); bekle(pg); ilerlet(pg, 600); pg.evaluate("SAHNE.setKaydir('1-0', 142)"); bekle(pg); ilerlet(pg, 200); print("ilk satır y:", pg.evaluate("Math.round(q('[data-set-row=\"1-0\"]').getBoundingClientRect().top)"))
    assert not hata, hata
    return b, pg, hata
def ilerlet(pg, ms):
    for _ in range(ms // 50): pg.clock.run_for(50)
    pg.evaluate("[...document.getElementById('app').contentWindow.document.getAnimations()].forEach(x => { try { x.finish() } catch (e) { x.cancel() } })")
def bekle(pg):   # gerçek iş (görsel çözme, tuval boyama) bitsin; uygulamanın saati durur
    pg.wait_for_timeout(260); pg.evaluate("Promise.all([...document.getElementById('app').contentWindow.document.images].filter(i => i.src && i.offsetParent).map(i => { i.loading = 'eager'; return i.decode().catch(() => 0) }))")
def foto(pg): return pg.screenshot(type="jpeg", quality=96, clip={"x": 0, "y": 0, "width": 390, "height": H * 390 / W})
def yurut(pg, n, n_ms):
    t = round(pg.evaluate("n => uygMs(n)", n + 1))
    if t > n_ms: pg.clock.run_for(t - n_ms)
    if pg.evaluate("n => olaylar(n)", n): bekle(pg)
    pg.evaluate("n => adim(n, 0)", n); return t
def dizi(j):
    a = np.asarray(Image.open(io.BytesIO(j)).convert("RGB")); return a[:H, :W]
VK = "-c:v libx264 -preset medium -crf 14 -profile:v high -level 4.0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709".split()
def parca_yaz(a):
    from playwright.sync_api import sync_playwright
    import imageio_ffmpeg
    url, dil, n0, n1, bpm, alt, yol = a
    pr = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709", *VK, "-threads", "2", yol], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg, hata = ac(p, url, dil, bpm); ms = 0
        for n in range(0, n1):
            ms = yurut(pg, n, ms)
            if n < n0:
                if alt > 1: pg.evaluate("n => adim(n, .5)", n)
                continue
            ilk = foto(pg); kare = [ilk]
            if alt > 1:
                pg.evaluate("n => adim(n, .25)", n); orta = foto(pg)
                if orta != ilk:
                    kare = [ilk]
                    for j in range(1, alt): pg.evaluate("([n, s]) => adim(n, s)", [n, .5 * j / (alt - 1)]); kare.append(foto(pg))
                else: pg.evaluate("n => adim(n, .5)", n)
            pr.stdin.write((sum(dizi(k).astype(np.uint16) for k in kare) // len(kare)).astype(np.uint8).tobytes())
        assert not hata, hata; b.close()
    pr.stdin.close(); assert pr.wait() == 0; return yol
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dil", default="tr"); ap.add_argument("--kare"); ap.add_argument("--bpm", type=float, default=104); ap.add_argument("--alt", type=int, default=12); ap.add_argument("--ses"); ap.add_argument("--isci", type=int, default=4); ap.add_argument("--cikti"); o = ap.parse_args()
    import ekranlar   # ortak yolunu ekler
    from ortak import server
    from playwright.sync_api import sync_playwright
    import imageio_ffmpeg
    N = round(VURUS * 60 / o.bpm * FPS)
    with server(str(REPO)) as url:
        if o.kare:
            bs = [float(x) for x in o.kare.split(",")]; hedef = {min(N - 1, round(x * 60 / o.bpm * FPS)): i for i, x in enumerate(bs)}; w, h = 369, 800; s = Image.new("RGB", (min(8, len(bs)) * (w + 7), -(-len(bs) // 8) * (h + 7)), "gray")
            with sync_playwright() as p:
                b, pg, hata = ac(p, url, o.dil, o.bpm); ms = 0
                try:
                    for n in range(max(hedef) + 1):
                        ms = yurut(pg, n, ms)
                        if n in hedef: i = hedef[n]; s.paste(Image.fromarray(dizi(foto(pg))).resize((w, h), Image.LANCZOS), (i % 8 * (w + 7), i // 8 * (h + 7)))
                except Exception as e: print("DURDU kare", n, "vuruş", round(n * o.bpm / 60 / FPS, 2), str(e)[:600])
                b.close()
            s.save(o.cikti or KOK / f"akis-tablo-{o.dil}.png"); print("hata", hata[:5]); return
        t0 = time.time(); pay = [0, .3, .56, .8, 1] if o.isci == 4 else [i / o.isci for i in range(o.isci + 1)]; s = [round(N * x) for x in pay]
        with ProcessPoolExecutor(o.isci) as pool: pl = list(pool.map(parca_yaz, [(url, o.dil, s[i], s[i + 1], o.bpm, o.alt, str(KOK / f"_a{o.dil}{i}.mp4")) for i in range(o.isci)]))
    lst = KOK / f"_a{o.dil}.txt"; lst.write_text("".join(f"file '{Path(x).name}'\n" for x in pl)); yol = o.cikti or str(KOK / f"akis-{o.dil}.mp4"); ses = ["-i", o.ses] if o.ses else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *ses, "-map", "0:v", "-map", "1:a", "-t", str(N / FPS), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", yol], check=True)
    for x in pl: os.unlink(x)
    print("bitti", yol, f"{N / FPS:.1f} sn film, {time.time() - t0:.0f} sn üretim")
if __name__ == "__main__": main()
