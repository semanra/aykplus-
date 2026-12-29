"""Vuruş ızgarası ve ölçü başı. python sarki_olcu.py bpm dosya.mp3 ..."""
import sys
import numpy as np, sarki_olc as S
SR = S.SR
def izgara(x, bpm):
    """en iyi hız ve ilk vuruşun anı (sn)"""
    o, fr = S.atak(x); o = np.maximum(o - np.convolve(o, np.ones(40) / 40, "same"), 0); en = (0, 0, 0)
    for b in np.arange(bpm - .3, bpm + .31, .02):
        p = 60 / b * fr; K = int(len(o) / p) - 1; k = np.arange(K) * p
        for ph in np.arange(0, p, 1):
            i = np.clip((ph + k).astype(int), 1, len(o) - 2); g = (o[i - 1] + 2 * o[i] + o[i + 1]).sum()
            if g > en[0]: en = (g, b, ph / fr + 1024 / 2 / SR)
    return en[1], en[2]
def vuruslar(x, b, ph):
    """vuruş başına: bas, orta, tiz dB ve 12 notalık renk"""
    p = 60 / b; N = int((len(x) / SR - ph) / p); F = np.fft.rfftfreq(8192, 1 / SR); nota = np.zeros(len(F), int) - 1
    m = (F > 60) & (F < 2000); nota[m] = np.round(12 * np.log2(F[m] / 440)).astype(int) % 12; E, C = [], []
    for i in range(N):
        a = int((ph + i * p) * SR); s = x[a:a + int(p * SR)]; P = np.abs(np.fft.rfft(np.pad(s * np.hanning(len(s)), (0, max(0, 8192 - len(s))))[:max(8192, len(s))], 8192)) ** 2
        E.append([10 * np.log10(P[(F >= l) & (F < h)].sum() + 1e-6) for l, h in ((30, 150), (150, 2000), (2000, 12000))]); c = np.array([P[nota == n].sum() for n in range(12)]); C.append(np.sqrt(c) / (np.linalg.norm(np.sqrt(c)) + 1e-9))
    return np.array(E), np.array(C)
if __name__ == "__main__":
    for f in sys.argv[2:]:
        x = S.oku(f); b, ph = izgara(x, float(sys.argv[1])); E, C = vuruslar(x, b, ph)
        d = np.r_[0, 1 - (C[1:] * C[:-1]).sum(1)]; yeni = np.zeros(len(C))
        for i in range(8, len(C) - 8):   # 8 vuruşluk öncesi/sonrası farkı: bölüm sınırı
            yeni[i] = np.linalg.norm(E[i:i + 8].mean(0) - E[i - 8:i].mean(0)) + 12 * np.linalg.norm(C[i:i + 8].mean(0) - C[i - 8:i].mean(0))
        s = [i for i in range(8, len(C) - 8) if yeni[i] == yeni[max(0, i - 6):i + 7].max()]; s.sort(key=lambda i: -yeni[i])
        print(f"\n{f} bpm {b:.2f} ilk vuruş {ph:.3f}")
        print(" uyum değişimi (konum 0-3):", [round(float(d[k::4].mean()), 3) for k in range(4)], " bölüm sınırı (konum):", [(i, i % 4, round(ph + i * 60 / b, 1)) for i in s[:9]])
        t = E[:, 1]; son = max(i for i in range(1, len(t)) if t[i] > t.max() - 14); print(" son güçlü vuruş", son, son % 4, round(ph + son * 60 / b, 2), " son 10 vuruş orta dB", [round(float(v)) for v in t[-14:]])
