# v1.3 tanıtım videosunun sesi: imza sesler (metal, porselen, nefes, sessizlik) + Gemini'de üretilen özgün parça, 120 vuruş/dk.
# Kullanım: python scripts/magaza/ses4.py parça.mp3 çıktı.wav   (imza sesler burada sıfırdan üretilir; hazır örnek ses yok)
import sys, subprocess, re, wave, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; SURE = 27.0; rng = np.random.default_rng(4)
def oku(f): return np.frombuffer(subprocess.run([FF, "-loglevel", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2).astype(float)
def suz(x, a, b): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (a / np.maximum(f, 1)) ** 4) / (1 + (f / b) ** 4); return np.fft.irfft(F, len(x))
def modlar(sn, liste, vur): t = np.arange(int(sn * SR)) / SR; y = sum(g * np.sin(2 * np.pi * f * t + p) * np.exp(-t / d) for f, g, d, p in liste); n = suz(rng.standard_normal(len(t)), 900, 9000) * np.exp(-t / .004) * vur; y = y + n; y[:24] *= np.linspace(0, 1, 24); return y / np.abs(y).max()
def metal():   # iki plakanın kısa, tok çarpması
    a = modlar(.42, [(188, 1, .05, 0), (412, .8, .07, 1), (957, .75, .11, 2), (1613, .6, .09, .5), (2480, .5, .07, 1.7), (3391, .35, .05, 2.2), (5120, .2, .03, .3)], 1.2)
    b = np.zeros_like(a); k = int(.021 * SR); b[k:] = a[:-k] * .55; y = np.tanh(1.6 * (a + b)); return y / np.abs(y).max()
def porselen(): return modlar(.3, [(2093, 1, .045, 0), (3420, .55, .035, 1), (5310, .4, .025, 2), (7650, .2, .015, .4)], .5)
def nefes():
    n = int(.44 * SR); t = np.arange(n) / SR; g = rng.standard_normal(n); y = suz(g, 380, 1500) + .45 * suz(g, 1800, 4200); z = np.minimum(1, t / .05) * np.exp(-np.maximum(0, t - .09) / .11) * np.minimum(1, (.44 - t) / .06); y *= z; return y / np.abs(y).max()
def koy(x, y, t, g, pan=0.): i = int(round(t * SR)); m = min(len(y), len(x) - i); x[i:i + m, 0] += y[:m] * g * (1 - max(0, pan)); x[i:i + m, 1] += y[:m] * g * (1 + min(0, pan))
def dususu(s, a=7.8, b=8.3): m = np.abs(s[int(a * SR):int(b * SR)]).max(1); return a + int(np.argmax(m > .35 * m.max())) / SR
def main(giris, cikis):
    s = oku(giris); d = dususu(s); print("parçanın girişi %.3f sn" % d); x = np.zeros((int(SURE * SR), 2))
    a, b = 2.0, 24.0; i0 = int((d - .004) * SR); L = int((b - a + .004) * SR); p = s[i0:i0 + L].copy(); p[:96] *= np.linspace(0, 1, 96)[:, None]; f = int(.018 * SR); p[-f:] *= np.linspace(1, 0, f)[:, None]
    j = int((a - .004) * SR); x[j:j + L] += p / np.sqrt((p ** 2).mean()) * .14
    for t in (0., 24.): koy(x, metal(), t, .5); koy(x, porselen(), t + .5, .42, .15); koy(x, nefes(), t + 1., .5)
    for t, g in ((3., .2), (5., .14), (6.5, .14), (7.5, .16), (12.5 - 2, .12), (11.5, .14)): koy(x, porselen(), t, g, .2)   # ekrandaki dokunuşlar
    x[int(25.5 * SR):] = 0; ham = cikis + ".ham.wav"
    def yaz(f, v):
        with wave.open(f, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v, -1, 1) * 32767).astype("<i2").tobytes())
    def olc(f): e = subprocess.run([FF, "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; e = e[e.rindex("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", e)[1])
    yaz(ham, x * .7); I, _ = olc(ham); g = .7 * 10 ** ((-14 - I) / 20); y = x * g; tav = 10 ** (-1.6 / 20); y = np.where(np.abs(y) > .7, np.sign(y) * (.7 + (tav - .7) * np.tanh((np.abs(y) - .7) / (tav - .7))), y); yaz(cikis, y); import os; os.remove(ham); print("ses düzeyi / tepe:", olc(cikis))
main(*sys.argv[1:3])
