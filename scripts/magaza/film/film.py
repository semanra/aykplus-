"""AYK+ 1.3 tanıtım filmi (hareketli tasarım). Önce: python scripts/magaza/film/parca.py <klasör> tr|en
python scripts/magaza/film/film.py --dil tr [--kare 0,4,8.5] [--bpm 104] [--alt 4] [--ses x.wav]   --kare: yalnız kontrol tablosu, --alt: hareket bulanıklığı örneği"""
import argparse, io, json, os, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
REPO = HERE.parents[2]; KOK = REPO / "build" / "magaza" / "v6" / "film"; W, H, FPS, VURUS = 886, 1920, 30, 48
def sayfa(dil):
    d = json.loads((KOK / f"parca-{dil}.json").read_text(encoding="utf8")); poz = (REPO / "src/app/47-poz.js").read_text(encoding="utf8"); tab = dict((k, [int(x) for x in v.split(",")]) for k, v in re.findall(r"(\d+):(-?\d+,-?\d+,-?\d+)", poz))
    t = lambda a, b: a if dil == "tr" else b
    d["poz"] = [dict(no=n, ad=a, t=tab[str(n)], alt=s) for n, a, s in ((192, "Quadruped Cat-Cow", t("10 tekrar", "10 reps")), (d["wgs"], "World’s Greatest Stretch", t("Her tarafa 8 tekrar", "8 reps each side")), (190, "90/90 Hip Switch", t("10 tekrar", "10 reps")))]
    return d
def html(dil):
    im = (REPO / "index.html").read_text(encoding="utf8"); css = "".join(f"<style>{x}</style>" for x in re.findall(r"<style[^>]*>(.*?)</style>", im, re.S)); d = sayfa(dil); yazi = (REPO / "scripts/simge/ayk-yazi.svg").read_text(encoding="utf8")
    return f"""<!doctype html><html lang="{dil}"><meta charset="utf-8"><base href="/">{css}<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Inter:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>html,body{{margin:0;padding:0;background:#090A0B;overflow:hidden;width:{W}px;height:{H}px}}#film{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden}}#film *,#film *::before,#film *::after{{animation:none!important;transition:none!important}}
.app,.app :not(.t-display):not(.t-display *),.ui{{font-family:Inter,sans-serif}}.app .t-display{{font-family:AYKDisplay!important}}.app{{line-height:1.5;letter-spacing:-.011em}}.ui{{font-weight:800;letter-spacing:-.03em;line-height:1.1}}
.h{{font:800 100px/.93 'Barlow Condensed';letter-spacing:-.014em}}.tn{{font-variant-numeric:tabular-nums}}.logo svg{{width:100%;height:auto;display:block}}.logo svg *{{fill:#090A0B!important}}
.cumle{{font:800 118px/1.12 'Barlow Condensed';letter-spacing:-.012em}}.cumle i{{font-style:normal;position:static}}.cumle .pr{{display:inline-block;padding:0 12px;margin:0 4px 6px -12px;border-radius:20px;background:linear-gradient(#090A0B,#090A0B) 0 0/0 100% no-repeat}}.cumle .im{{position:absolute;width:8px;height:108px;background:#090A0B}}</style>
<body><div id="film"></div><script>window.DATA={json.dumps(d, ensure_ascii=False).replace("</", "<\\/")};DATA.cumle="";window.DIL="{dil}";window.YAZI={json.dumps(yazi).replace("</", "<\\/")};</script><script>Promise.all(['800 20px "Barlow Condensed"','600 20px Inter','800 20px Inter','italic 800 20px AYKDisplay'].map(f=>document.fonts.load(f,'şğı0A'))).then(()=>{{{(HERE / "film.js").read_text(encoding="utf8")};window.hazir=1}})</script></body></html>"""
def ac(p, url, dil):
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H}); hata = []; pg.on("pageerror", lambda e: hata.append(str(e)))
    ic = html(dil); pg.route("**/film/film.html", lambda r: r.fulfill(body=ic, content_type="text/html")); pg.route("**/film/kas*.png", lambda r: r.fulfill(path=str(KOK / r.request.url.rsplit("/", 1)[1])))
    pg.goto(url.rstrip("/") + "/film/film.html", wait_until="networkidle"); pg.wait_for_function("window.hazir===1", timeout=15000); assert not hata, hata
    assert pg.evaluate("Promise.all(['800 20px \"Barlow Condensed\"','600 20px Inter','italic 800 20px AYKDisplay'].map(f=>document.fonts.load(f,'şğı0'))).then(r=>r.every(x=>x.length))"), "yazı tipi yok"
    pg.evaluate("Promise.all([...document.images].map(i=>i.decode()))"); return b, pg, hata
def gorsel(pg, b): pg.evaluate("b=>{seek(b)}", b); return pg.screenshot(type="jpeg", quality=96)
VK = "-c:v libx264 -preset medium -crf 14 -profile:v high -level 4.0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709".split()
def parca_yaz(a):
    from playwright.sync_api import sync_playwright
    import imageio_ffmpeg
    url, dil, n0, n1, bpm, alt, yol = a; vk = bpm / 60 / FPS
    pr = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709", *VK, "-threads", "2", yol], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg, hata = ac(p, url, dil)
        for n in range(n0, n1):
            ilk = gorsel(pg, n * vk); kare = [ilk]
            if alt > 1:
                son = gorsel(pg, (n + .5) * vk)   # 180° örtücü: kare aralığının yarısı
                if son != ilk: kare += [gorsel(pg, (n + .5 * j / (alt - 1)) * vk) for j in range(1, alt - 1)] + [son]
            dz = [np.asarray(Image.open(io.BytesIO(k)).convert("RGB"), dtype=np.uint16) for k in kare]; pr.stdin.write((sum(dz) // len(dz)).astype(np.uint8).tobytes() if len(dz) > 1 else dz[0].astype(np.uint8).tobytes())
        assert not hata, hata; b.close()
    pr.stdin.close(); assert pr.wait() == 0; return yol
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dil", default="tr"); ap.add_argument("--kare"); ap.add_argument("--bpm", type=float, default=104); ap.add_argument("--alt", type=int, default=4); ap.add_argument("--ses"); ap.add_argument("--isci", type=int, default=4); ap.add_argument("--cikti"); o = ap.parse_args()
    import ekranlar   # ortak yolunu ekler
    from ortak import server
    from playwright.sync_api import sync_playwright
    import imageio_ffmpeg
    with server(str(REPO)) as url:
        if o.kare:
            bs = [float(x) for x in o.kare.split(",")]
            with sync_playwright() as p:
                b, pg, hata = ac(p, url, o.dil); w, h = 369, 800; s = Image.new("RGB", (min(8, len(bs)) * (w + 7), -(-len(bs) // 8) * (h + 7)), "gray")
                for i, x in enumerate(bs): s.paste(Image.open(io.BytesIO(gorsel(pg, x))).resize((w, h), Image.LANCZOS), (i % 8 * (w + 7), i // 8 * (h + 7)))
                b.close()
            s.save(o.cikti or KOK / f"tablo-{o.dil}.png"); print("hata", hata); return
        N = round(VURUS * 60 / o.bpm * FPS); t0 = time.time(); s = [N * i // o.isci for i in range(o.isci + 1)]
        with ProcessPoolExecutor(o.isci) as pool: pl = list(pool.map(parca_yaz, [(url, o.dil, s[i], s[i + 1], o.bpm, o.alt, str(KOK / f"_{o.dil}{i}.mp4")) for i in range(o.isci)]))
    lst = KOK / f"_{o.dil}.txt"; lst.write_text("".join(f"file '{Path(q).name}'\n" for q in pl)); yol = o.cikti or str(KOK / f"film-{o.dil}.mp4"); ses = ["-i", o.ses] if o.ses else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *ses, "-map", "0:v", "-map", "1:a", "-t", str(N / FPS), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", yol], check=True)
    for q in pl: os.unlink(q)
    print("bitti", yol, f"{N / FPS:.1f} sn film, {time.time() - t0:.0f} sn üretim")
if __name__ == "__main__": main()
