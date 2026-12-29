"""Gerçek çalgı kayıtları (CC0: VSCO-2-CE, VCSL; build/ses-kutuphane). python calgi.py = kayıtların perdesini ve başlangıcını ölçer"""
import json, re, warnings
from pathlib import Path
import numpy as np
from scipy.io import wavfile
warnings.filterwarnings("ignore", category=wavfile.WavFileWarning)
KOK = Path(__file__).resolve().parents[3] / "build/ses-kutuphane"; SR = 48000
AD = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def nota(s):
    m = re.fullmatch(r"([A-G]#?)(-?\d)", s); return 12 * (int(m[2]) + 1) + AD[m[1]]
def oku(f):
    sr, x = wavfile.read(f); x = x.astype(np.float64) / (1 if x.dtype.kind == "f" else np.iinfo(x.dtype).max); return sr, x if x.ndim == 2 else np.stack([x, x], 1)
def olc(f, tahmin=None):
    sr, x = oku(f); m = x.mean(1); e = np.sqrt(np.convolve(m ** 2, np.ones(96) / 96, "same")); t = e.max(); b = int(np.argmax(e > t * .06)); r = dict(b=b, sr=sr, tepe=float(np.abs(x).max()), rms=float(np.sqrt((m[b:b + sr // 4] ** 2).mean())), sure=round((len(m) - b) / sr, 2))
    if tahmin:   # beklenen notanın ve oktavlarının çevresinde harmonik toplamı
        s = m[b + sr // 25:b + sr // 25 + sr // 2]; n = 2 ** 18; P = np.abs(np.fft.rfft(s * np.hanning(len(s)), n)); P /= P.max(); L = lambda f: np.log1p(300 * P[int(f * n / sr)]) if f < sr / 2 - 9 else 0; en = (-1e9, 0)
        for o in (0, 12, 24):
            for c in np.arange(-1, 1.01, .04):
                f0 = 440 * 2 ** ((tahmin + o + c - 69) / 12); g = sum(L(k * f0) / k ** .3 for k in range(1, 8)) - .7 * sum(L((k + .5) * f0) / (k + 1) ** .3 for k in range(0, 7))
                if g > en[0]: en = (g, tahmin + o + c)
        r["perde"] = round(float(en[1]), 2)
    return r
if __name__ == "__main__":
    s = {}
    for f in sorted(KOK.rglob("*.wav")):
        m = re.search(r"_([A-G]#?-?\d)_", f.name); s[f.relative_to(KOK).as_posix()] = olc(f, nota(m[1]) if m and f.parent.name in ("pizzT", "spic", "susvib", "Pizz", "Marimba") else None)
    (KOK / "olcu.json").write_text(json.dumps(s, indent=0), encoding="utf8")
    for k in ("pizzT", "spic", "susvib", "Pizz", "Marimba"): print(k, [(re.search(r"_([A-G]#?-?\d)_", p)[1], round(v["perde"] - nota(re.search(r"_([A-G]#?-?\d)_", p)[1]), 2), v["b"], round(v["rms"], 3), v["sure"]) for p, v in s.items() if f"/{k}/" in p][:60:2])
    for k in ("Cajon", "Claps", "Woodblock", "Frame Drum", "log_drum", "Shaker, Small"): print(k, [(p.split("/")[-1][:-4], v["b"], round(v["rms"], 3), v["sure"]) for p, v in s.items() if f"/{k}/" in p][:14])
