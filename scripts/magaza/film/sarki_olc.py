"""Şarkıyı ölçer: süre, tempo, ilk vuruş, vuruş ızgarası sapması, enerji ve son vuruş. python sarki_olc.py a.mp3 [b.mp3 ...]"""
import subprocess, sys
import imageio_ffmpeg, numpy as np
SR, HOP = 44100, 256
def oku(f, sr=SR):
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)
def atak(x):   # spektral akı
    n = 1024; k = (len(x) - n) // HOP; w = np.hanning(n); o = np.zeros(k); p = 0
    for i in range(0, k, 2000):
        S = np.log1p(50 * np.abs(np.fft.rfft(np.stack([x[j * HOP:j * HOP + n] * w for j in range(i, min(k, i + 2000))]))))
        S = np.vstack([p if i else S[:1], S]); o[i:i + len(S) - 1] = np.maximum(np.diff(S, axis=0), 0).sum(1); p = S[-1:]
    return o / (o.max() + 1e-9), SR / HOP
def tempo(o, fr):   # öz ilinti: 16 vuruş boyunca en tutarlı hızlar
    o = np.maximum(o - np.convolve(o, np.ones(40) / 40, "same"), 0); n = len(o); a = np.fft.irfft(abs(np.fft.rfft(o - o.mean(), 4 * n)) ** 2)[:n]; a /= a[0]; r = []; v = []
    for b in np.arange(60, 180, .1): p = 60 / b * fr; r.append((round(float(b), 1), sum(a[int(round(p * k)) - 1:int(round(p * k)) + 2].max() for k in range(1, 17)) / 16))
    for b, g in sorted(r, key=lambda q: -q[1]):
        if all(abs(b - x) > 2 for x, _ in v): v.append((b, round(float(g), 2)))
        if len(v) == 4: return v
def olc(f):
    x = oku(f); o, fr = atak(x); sur = len(x) / SR; ses = np.abs(x) > .02; ilk = ses.argmax() / SR
    rms = [20 * np.log10(np.sqrt((x[int(a * SR):int((a + 1) * SR)] ** 2).mean()) + 1e-6) for a in range(int(sur))]
    d = 1024 / 2 / SR; tepe = [round(i / fr + d, 2) for i in range(1, len(o) - 1) if o[i] > .45 and o[i] == o[max(0, i - 20):i + 21].max()]
    print(f"\n{f}\n süre {sur:.2f}  ilk ses {ilk:.3f}  hız {tempo(o, fr)}\n saniyelik dB", " ".join(f"{r:.0f}" for r in rms), "\n güçlü ataklar", tepe[:6], "...", tepe[-8:])
if __name__ == "__main__": [olc(f) for f in sys.argv[1:]]
