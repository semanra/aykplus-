"""Uzun şarkıyı 28,27 sn'lik filme keser, sesi −14 LUFS'a getirir ve filme koyar (görüntü yeniden çizilmez).
python scripts/magaza/film/sarki_kurgu.py [1 2 3 4] [--dil tr en]"""
import argparse, re, subprocess, wave
from pathlib import Path
import imageio_ffmpeg, numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt
import sarki_olc as S, sarki_olcu as U
FF = imageio_ffmpeg.get_ffmpeg_exe(); KOK = Path(__file__).resolve().parents[3] / "build/magaza/v6"; SR, BPM, SURE = 48000, 104, 848 / 30; V = 60 / BPM
# (film vuruşu, şarkı vuruşu); son satır kapanıştaki son vuruş. Film: 4 başlık · 13 rekor · 15 kaslar · 21 esneme · 29,5 besin · 39 hafta · 44 kapanış · 46 logo
# yanki: vuruştan bu kadar vuruş sonra şarkı susar, salonun yankısı kalır (None = şarkının kendi uzayan sesi)
SARKI = {
    "1-blues":      dict(bpm=104, plan=[(0, 6), (8, 46), (20, 138), (26, 148), (28, 150), (40, 186)], son=(46, 192), yanki=None),
    "2-filme-ozel": dict(bpm=105, plan=[(0, 4), (20, 80), (28, 24), (36, 40), (40, 182)], son=(46, 188), yanki=.2),
    "3-piyano":     dict(bpm=105, plan=[(0, 16), (4, 72), (16, 88), (20, 128), (26, 158), (28, 160), (40, 194)], son=(46, 200), yanki=None),
    "4-soul-funk":  dict(bpm=103, plan=[(0, 0), (26, 34), (28, 36), (40, 142)], son=(46, 148), yanki=.9),
    "5-karma":      dict(bpm=104, plan=[(0, 0), (5, 48), (13, 76), (17, 80), (21, 16), (28, 47), (29, 8), (33, 64), (41, 104)], son=(45, 108), yanki=None),   # kesik elektronik + çello, Mi bemol minör
    # sözsüz ritimler. bogul = (film vuruşu, bitiş, Hz): ses o aralıkta duvarın arkasına çekilir
    "9-ritim":      dict(bpm=102, plan=[(0, 19), (5, 0), (13, 24), (16, 23), (17, 16), (21, 8), (29, 0), (37, 16)], son=(45, 24), yanki=None, bogul=[(21, 28.9, 420)]),
    "10-ritim":     dict(bpm=105, plan=[(0, 26), (2, 1), (5, 4), (13, 12), (21, 20), (29, 28), (36, 11), (37, 4), (43, 33)], son=(45, 35), yanki=.9, bogul=[(13, 16, 500), (21, 28.9, 420)]),
}
def ff(*a, giris=None): return subprocess.run([FF, "-hide_banner", "-y", *map(str, a)], input=giris, capture_output=True, check=True)
def kur(ad):
    k = SARKI[ad]; f = KOK / f"sarki/{ad}.mp3"; b, ilk = U.izgara(S.oku(str(f)), k["bpm"]); hiz = BPM / b
    y = np.frombuffer(ff("-loglevel", "error", "-i", f, "-af", f"aresample=48000,asetrate={48000 * hiz:.3f},aresample=48000", "-ac", 2, "-f", "f32le", "-").stdout, np.float32).reshape(-1, 2)
    ilk /= hiz; N = round(SURE * SR); o = np.zeros((N + SR, 2)); on, g = int(.022 * SR), int(.024 * SR)   # ek yeri vuruşun 22 ms önünde, 24 ms geçiş
    pl = k["plan"] + [k["son"]]; assert k["son"][1] - pl[-2][1] == k["son"][0] - pl[-2][0]; pl = pl[:-1]
    for i, (fv, sv) in enumerate(pl):
        a = round(fv * V * SR) - (on if i else 0); z = (round(pl[i + 1][0] * V * SR) - on + g) if i + 1 < len(pl) else N
        ka = round((ilk + sv * V) * SR) - (on if i else 0)
        if ka < 0: a -= ka; ka = 0
        p = y[ka:ka + z - a].copy(); e = np.ones(len(p)); w = np.sin(np.linspace(0, np.pi / 2, g))
        if i: e[:g] = w
        if i + 1 < len(pl): e[-g:] *= w[::-1]
        o[a:a + len(p)] += p * e[:, None]
    h = round(k["son"][0] * V * SR)
    if k["yanki"]:
        c = h + round(k["yanki"] * V * SR); q = int(.12 * SR); kuru = o[h - on:c].copy(); r = np.random.default_rng(3); t = np.arange(int(3 * SR)) / SR
        ir = r.standard_normal((len(t), 2)) * (10 ** (-3 * t / 5))[:, None]; ir = np.stack([np.convolve(ir[:, j], np.ones(7) / 7, "same") for j in (0, 1)], 1); ir[:int(.012 * SR)] = 0
        y2 = np.stack([fftconvolve(kuru[:, j], ir[:, j]) for j in (0, 1)], 1); y2 *= .75 * np.sqrt((kuru ** 2).mean()) / np.sqrt((y2[:SR // 2] ** 2).mean()); o[c:c + q] *= np.linspace(1, 0, q)[:, None] ** 1.5; o[c + q:] = 0
        n = min(len(y2), len(o) - h + on); o[h - on:h - on + n] += y2[:n]
    o = o[:N]; vu = np.arange(N) / SR / V
    for a, z, hz in k.get("bogul", []):
        e = np.interp(vu, (a - .05, a + .4, z - .5, z), (0, 1, 1, 0))[:, None]; o = o * (1 - e) + 1.25 * sosfiltfilt(butter(2, hz, "low", fs=SR, output="sos"), o, axis=0) * e
    q = int(.9 * SR); o[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 1.3; o[:48] *= np.linspace(0, 1, 48)[:, None]
    son = KOK / f"sarki/{ad}-film.wav"; return son, usta(o, KOK / f"sarki/{ad}-ham.wav", son)
def usta(o, ham, son):   # −14 LUFS, tepe −1,9 dB
    ff("-f", "f32le", "-ar", SR, "-ac", 2, "-i", "-", "-c:a", "pcm_f32le", ham, giris=o.astype(np.float32).tobytes()); kaz = -14 - olc(ham)[0]
    for _ in range(4):
        ff("-i", ham, "-af", f"volume={kaz:.2f}dB,aresample=192000,alimiter=limit=.8:attack=4:release=90:level=0,aresample=48000", "-c:a", "pcm_s16le", son); L = olc(son)
        if abs(L[0] + 14) < .1: break
        kaz += -14 - L[0]
    ham.unlink(); return L
def koy(ses, dil, hedef): ff("-i", KOK / f"film/akis-{dil}.mp4", "-i", ses, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, "-movflags", "+faststart", hedef)
def olc(f):
    t = ff("-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode(errors="ignore").split("Summary:")[1]
    return [float(re.search(d + r":\s+(-?[\d.]+)", t)[1]) for d in ("I", "LRA", "Peak")]
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("no", nargs="*"); ap.add_argument("--dil", nargs="*", default=["tr"]); a = ap.parse_args()
    for ad in SARKI:
        if a.no and ad.split("-")[0] not in a.no: continue
        ses, L = kur(ad); print(f"{ad}: {L[0]} LUFS, değişim {L[1]}, tepe {L[2]} dB")
        for d in a.dil: koy(ses, d, KOK / f"sarki/{ad}-{d}.mp4")
