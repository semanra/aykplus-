"""Artının sesi: filme nota nota yazılmış müzik. Kaldır = Re, Ye = La, Esne = Mi; logoda üçü tek akor.
python scripts/magaza/film/beste.py [birlesik temiz agir surukle | akustik elektronik karma] [--dil tr en]   Ölçü başları film vuruşu 1, 5, 9 … 45"""
import argparse, json, subprocess
from functools import lru_cache
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
from calgi import KOK as SES, SR, oku
import sarki_kurgu as K
V = 60 / 104; N = round(K.SURE * SR); OLCU = json.loads((SES / "olcu.json").read_text(encoding="utf8")); rng = np.random.default_rng(7)
D, B_, G, A = "D", "Bm", "G", "A"
KOKLER = {D: 38, B_: 35, G: 31, A: 33}
ALT = {D: (50, 57), B_: (47, 54), G: (43, 50), A: (45, 52)}                 # Kaldır: kalın iki nota
UST = {D: (69, 66, 69, 74), B_: (66, 69, 71, 74), G: (71, 67, 71, 74), A: (69, 73, 71, 69)}   # Ye: seken cevap
AKOR = [(5, D), (9, B_), (13, G), (17, A), (21, G), (25, D), (29, D), (33, B_), (37, G), (41, A)]
def partisyon():
    """[(rol, vuruş, nota, süre, güç 0-1)]"""
    p = []; e = lambda *a: p.append(a)
    # Açılış: üç ses tek tek
    e("kaldir", 0, 50, 1.2, 1); e("kaldir", 0, 38, 1.2, .8); e("tik", .5, 0, 0, .7); e("ye", 1.25, 57, .5, 1); e("ye", 1.25, 69, .5, .6); e("esne", 2.45, 64, 2.2, 1)
    # Dokunuşlar
    for b, g in ((7.25, .5), (8.5, .7), (10.5, .6), (11.75, .7), (22.75, .5), (30.5, .5), (33.75, .8), (35.5, .9), (20.75, .5)): e("tik", b, 0, 0, g)
    for b in (5, 16.1): e("kapak", b, 0, 0, 1)
    for b0, ak in AKOR:
        k, (a1, a2) = KOKLER[ak], ALT[ak]
        if b0 in (5, 9, 29, 33, 37, 41):   # ana cümle: bas yürür, Re-Mi-La aynı kalır
            g = {5: .8, 9: .9, 29: .6, 33: .6, 37: .85, 41: 1}[b0]; yaz = b0 == 29
            for s, n in ((0, a1), (3, a2), (6, 62), (10, 64), (13, 57)):
                if yaz and 8 <= s < 15: continue
                e("kaldir", b0 + s / 4, n, .9, g * (1 if s in (0, 6) else .8))
            for s, d in ((0, 1.3), (6, .8), (10, 1.2)):
                if not (yaz and s == 10): e("bas", b0 + s / 4, k, d, g)
        if b0 in (9, 29, 33, 37, 41):
            u = UST[ak]; g = {9: .45, 29: .95, 33: .85, 37: .7, 41: .75}[b0]
            for s, i in ((2, 0), (5, 1), (8, 2), (11, 3), (14, 0)):
                if not (b0 == 29 and s >= 8): e("ye", b0 + s / 4, u[i], .4, g * (1 if s != 5 else .75))
    # Rekor + dinlen: açılan akor, sonra boşluk
    for i, n in enumerate((43, 50, 57, 62, 64)): e("kaldir", 12.75 + i * .0625, n, 2.6, .95)
    e("bas", 12.75, 31, 2.4, .9); e("parla", 12.8, 86, 2, .9); e("parla", 13.05, 88, 2, .7)
    # Kaslar: yükselen dizi
    for i, n in enumerate((57, 59, 61, 62, 64, 66, 67, 69)): e("kaldir", 17 + i / 2, n, .8, .6 + .05 * i); e("ye", 17 + i / 2, n + 12, .4, .35 + .06 * i)
    e("bas", 17, 33, 1.8, .8); e("bas", 19, 33, 1.6, .85)
    # Esneme: uzun yay
    for b, n, d, g in ((21, 62, 1.6, .85), (22.5, 69, 2.6, 1), (25, 66, 1.15, .9), (26, 64, 3, 1)): e("esne", b, n, d, g)
    for b, n, d in ((21, 43, 4.1), (21, 50, 4.1), (25, 42, 4), (25, 57, 4)): e("zemin", b, n, d, .8)
    for b in (21, 23, 25, 27): e("kaldir", b + (.5 if b % 4 == 3 else 0), 55 if b < 25 else 54, 1.5, .35)
    # Yazma: tuşlar ritim olur
    for i, g in enumerate((.6, .35, .5, .7, .35, .55, .8)): e("tus", 31 + i / 4, 0, 0, g)
    for b, n, g in ((31, 50, .45), (32, 57, .45), (32.5, 62, .5)): e("kaldir", b, n, .9, g)
    e("zemin", 30.75, 50, 2.1, .5); e("zemin", 30.75, 57, 2.1, .5); e("zemin", 12.75, 43, 2.7, .45); e("zemin", 12.75, 50, 2.7, .45)
    for i in range(4): e("sis", 31 + i / 2, 0, 0, .5)
    e("ye", 33.75, 69, .5, 1); e("ye", 35.5, 69, .5, 1); e("ye", 35.5, 76, .5, .9); e("esne", 35.9, 64, 1.5, .6)
    # Hafta: üç çizgi, üç ses; sonra hepsi birlikte
    e("kaldir", 39, 62, .8, .9); e("ye", 39.25, 69, .4, .9); e("ye", 39.5, 76, .4, .9)
    e("esne", 37, 62, 2, .6); e("esne", 39, 67, 2, .7); e("esne", 41, 64, 2.7, .85)
    for i in range(10): e("ye", 41 + i / 4, 57, .2, .25 + .05 * i)
    # Kapanış: Kaldır, Ye, Esne, +
    e("kaldir", 44.25, 50, .8, 1); e("ye", 44.5, 57, .4, 1); e("ye", 44.75, 64, .4, 1)
    for n in (38, 50, 57): e("kaldir", 45, n, 4, 1)
    e("bas", 45, 26 + 12, 4, 1); e("ye", 45, 69, .6, .9); e("esne", 45, 64, 3.6, 1); e("zemin", 45, 50, 3.6, .9); e("zemin", 45, 57, 3.6, .9); e("kapak", 45, 0, 0, 1); e("parla", 46, 86, 3, .8)
    # Davul
    for b0, ak in AKOR:
        if b0 in (5, 9, 29, 33, 37, 41, 17):
            for s, g in ((0, 1), (6, .7), (10, .8)):
                if not (b0 == 29 and s == 10) and not (b0 == 17 and s == 6): e("tok", b0 + s / 4, 0, 0, g * (.7 if b0 in (5, 29, 17) else .95))
            if b0 not in (5, 17):
                e("sap", b0 + 1, 0, 0, .8); (b0 != 29 and b0 != 41) and e("sap", b0 + 3, 0, 0, .9)
            if b0 != 5:
                for s in range(0, 16, 2 if b0 not in (37, 41, 9) else 1):
                    if not (b0 == 29 and s >= 8) and not (b0 == 41 and s >= 11): e("sis", b0 + s / 4, 0, 0, .8 if s % 4 == 2 else .45)
    for i in range(4): e("sap", 42.5 + i / 4, 0, 0, .45 + .12 * i)
    return [x for x in p if not (43.5 < x[1] < 44.2)]   # kapanıştan önce bir soluk
CIDDI = [(5, "Dm"), (9, "Bb"), (13, "Gm"), (17, "C"), (21, "Bb"), (25, "F"), (29, "Dm"), (33, "Bb"), (37, "F"), (41, "C")]
KC = {"Dm": 38, "Bb": 34, "Gm": 31, "C": 36, "F": 29}; TEL = {"Dm": (50, 57, 52), "Bb": (46, 53, 50), "Gm": (43, 50, 57), "C": (48, 55, 52), "F": (45, 53, 52)}
def ciddi(tur):
    """Koyu ve ağır yorum (kullanıcı: "çocukça olmasın"): pes teller, minör, marimba ve tıkırtı yok. agir = boşluklu · surukle = onaltılık teller"""
    p = []; e = lambda *a: p.append(a); sr = tur == "surukle"
    e("kaldir", 0, 50, 2, 1); e("kaldir", 0, 38, 2, 1); e("darbe", 0, 0, 0, .8); e("tel", 1.25, 57, .5, 1); e("tel", 1.25, 45, .5, .9); e("darbe", 1.25, 0, 0, .45); e("esne", 2.45, 64, 2.3, .9); e("esne", 2.45, 52, 2.3, .7)
    for b, g in ((5, 1), (16.1, .9)): e("kapak", b, 0, 0, g)
    for b0, ak in CIDDI:
        k, (a, b, c) = KC[ak], TEL[ak]; dolu = b0 in (9, 33, 37, 41)
        if b0 in (5, 9, 29, 33, 37, 41):
            g = {5: .75, 9: .9, 29: .7, 33: .8, 37: .95, 41: 1}[b0]
            if sr:   # 3+3+4+3+3 vurgulu onaltılıklar
                for i in range(16):
                    v = i in (0, 3, 6, 10, 13); e("tel", b0 + i / 4, {0: a, 3: a, 6: b, 10: c, 13: a}.get(i, a), .22, g * (.95 if v else .42))
                    if v and dolu: e("tel", b0 + i / 4, {0: a, 3: a, 6: b, 10: c, 13: a}[i] - 12, .3, g * .75)
            else:
                for i, n in ((0, a), (3, a), (6, b), (10, c)): e("kaldir", b0 + i / 4, n, 1.4, g); dolu and e("tel", b0 + i / 4, n, .4, g * .8)
            e("bas", b0, k, 2.3, g); e("bas", b0 + 2.5, k, 1.4, g * .9)
            e("darbe", b0, 0, 0, g); e("darbe", b0 + 2.5, 0, 0, g * .75); dolu and e("vurus", b0 + 2, 0, 0, g * .9)
            if dolu:
                for i in range(1, 16, 2) if sr else range(2, 16, 4): e("sis", b0 + i / 4, 0, 0, .55)
                e("zemin", b0, a, 3.9, .55); e("zemin", b0, b, 3.9, .5)
    # Rekor: tek ağır akor, sonra gerçekten dinlenir
    for n in (43, 50, 57): e("kaldir", 12.8, n, 3, 1); e("tel", 12.8, n, .5, .8)
    e("darbe", 12.8, 0, 0, .9); e("bas", 12.8, 31, 2.6, .9); e("esne", 12.8, 62, 2.6, .7); e("zemin", 12.8, 50, 2.9, .6)
    # Kaslar: her vuruşta bir basamak, pesten
    for i, n in enumerate((48, 50, 52, 55)):
        e("tel", 17 + i, n, .5, .7 + .1 * i); e("tel", 17 + i, n - 12, .5, .6 + .1 * i); e("kaldir", 17 + i, n, .9, .7 + .1 * i); e("darbe", 17 + i, 0, 0, .4 + .12 * i)
        if sr: [e("tel", 17 + i + j / 4, n, .22, .32 + .06 * i) for j in (1, 2, 3)]
    e("zemin", 17, 48, 3.9, .5); e("bas", 17, 36, 3.6, .7)
    # Esneme: yay öne çıkar, davul susar
    for b, n, d, g in ((21, 62, 1.6, .85), (22.5, 65, 2.6, 1), (25, 64, 3.9, 1)): e("esne", b, n, d, g)
    for b, n, d in ((21, 46, 4.1), (21, 53, 4.1), (25, 45, 4), (25, 53, 4), (25, 57, 4)): e("zemin", b, n, d, .85)
    for b, n in ((21, 34), (25, 29)): e("bas", b, n, 3.8, .55)
    # Kayıt onayları ve halka
    for b, g in ((33.75, .8), (35.5, 1)): e("tel", b, 57, .4, g); e("tel", b, 64, .4, g * .7)
    e("esne", 35.75, 62, 1.4, .7); e("esne", 37, 60, 2, .75); e("esne", 39, 62, 2, .85); e("esne", 41, 64, 2.6, 1)
    for i in range(6): e("vurus", 42 + i / 4, 0, 0, .3 + .1 * i)
    # Kapanış
    e("tel", 44.25, 50, .4, 1); e("kaldir", 44.25, 50, .7, 1); e("tel", 44.5, 57, .4, 1); e("tel", 44.75, 64, .4, 1)
    for n in (38, 50, 57): e("kaldir", 45, n, 4, 1)
    e("kapak", 45, 0, 0, 1); e("darbe", 45, 0, 0, 1); e("bas", 45, 38, 3.8, 1); e("esne", 45, 64, 3.7, .9)
    for n in (38, 50, 57): e("zemin", 45, n, 3.7, .95)
    return [x for x in p if not (43.45 < x[1] < 44.2)]
def temiz(_):
    """İkisinin ortası: ciddi ama temiz ve modern. Akılda kalan cümle orta perdede hep aynı (Re-La-Mi), altında bas yürür; zemin yalnız esnemede ve sonda"""
    p = []; e = lambda *a: p.append(a)
    e("kanca", 0, 50, .5, 1); e("kaldir", 0, 50, 1.4, 1); e("darbe", 0, 0, 0, .8); e("kanca", 1.25, 57, .5, 1); e("tel", 1.25, 57, .4, .9); e("kanca", 2.45, 64, .5, .8); e("yay", 2.45, 64, 2.2, .9)
    HK = ((0, 62), (3, 69), (6, 64), (10, 62), (13, 57)); G = {5: .7, 9: .85, 29: .7, 33: .85, 37: .95, 41: 1}
    for b0, ak in CIDDI:
        if b0 not in G: continue
        k, g = KC[ak], G[b0]; dolu = b0 != 5 and b0 != 29
        for i, n in HK: e("kanca", b0 + i / 4, n, .5, g * (1 if i in (0, 3, 6) else .75))
        for i in (0, 6) if dolu else (0,): e("kaldir", b0 + i / 4, k + 12 if k > 33 else k + 24, 1.1, g * .8)
        if b0 in (37, 41):   # son yükseliş: yay sekizlikler
            for i in range(0, 16, 2): e("tel", b0 + i / 4, 57 if i % 4 else 50, .25, .45 + .025 * i + (.1 if b0 == 41 else 0))
        for i, d in ((0, 1.3), (6, .8), (10, 1.3)): e("bas", b0 + i / 4, k if k > 33 else k + 12, d, g * .9)
        for i, v in ((0, 1), (6, .7), (10, .85)) if dolu else ((0, 1), (10, .7)): e("darbe", b0 + i / 4, 0, 0, g * v)
        if b0 != 5:
            for i in (4, 12) if dolu else (12,): e("sak", b0 + i / 4, 0, 0, g * .85)
            for i in range(2, 16, 4) if b0 in (9, 29) else range(0, 16, 2): e("sis", b0 + i / 4, 0, 0, .8 if i % 4 == 2 else .5)
    e("kapak", 5, 0, 0, .55); e("kapak", 16.1, 0, 0, .5)
    # Rekor
    for n in (50, 57, 64): e("kanca", 12.8, n, 1, 1); e("kaldir", 12.8, n, 2.6, .8)
    e("bas", 12.8, 43, 2.2, .8); e("darbe", 12.8, 0, 0, .9); e("yay", 13, 69, 2.6, .6)
    # Kaslar: cümle basamak basamak açılır
    for i, (n, m) in enumerate(((55, 60), (57, 62), (60, 64), (62, 67))):
        for j, v in ((0, 1), (.75, .6)): e("kanca", 17 + i + j, m, .5, (.65 + .1 * i) * v)
        e("kaldir", 17 + i, n, .9, .6 + .1 * i); e("darbe", 17 + i, 0, 0, .4 + .12 * i); i and e("sis", 17.5 + i, 0, 0, .7)
    e("bas", 17, 36, 1.8, .75); e("bas", 19, 36, 1.8, .85)
    # Esneme
    for b, n, d, g in ((21, 62, 1.6, .85), (22.5, 65, 2.6, 1), (25, 64, 3.9, .95)): e("yay", b, n, d, g)
    for b, n in ((21, 46), (25, 41)): e("bas", b, n, 1.6, .7); e("bas", b + 2, n, 1.6, .55); e("zemin", b, n + 12, 3.9, .6); e("zemin", b, 57 if b > 21 else 62, 3.9, .45)
    for b, n in ((21, 62), (22.5, 69), (25, 64), (26.5, 69)): e("kanca", b, n, .5, .3)
    # Eklendi, halka, hafta
    for b, n, g in ((33.75, 69, .7), (35.5, 69, .9), (35.5, 64, .9), (39, 62, .8), (39.25, 69, .8), (39.5, 76, .8)): e("kanca", b, n, .5, g)
    e("yay", 35.75, 62, 1.3, .5); e("yay", 37, 60, 3.9, .55); e("yay", 41, 64, 2.6, .8)
    for i in range(6): e("sak", 42.25 + i / 4, 0, 0, .25 + .1 * i)
    # Kapanış
    for b, n in ((44.25, 50), (44.5, 57), (44.75, 64)): e("kanca", b, n, .5, 1); e("tel", b, n, .4, .8)
    for n in (50, 57, 64): e("kanca", 45, n, 2, .9); e("kaldir", 45, n, 3.5, .9)
    e("darbe", 45, 0, 0, 1); e("bas", 45, 38, 3.4, 1); e("yay", 45, 64, 3.6, .8); e("zemin", 45, 50, 3.6, .7); e("zemin", 45, 57, 3.6, .7)
    return [x for x in p if not (43.9 < x[1] < 44.2)]
def ustu():
    """5-karma parçasının üstüne, film anlarına oturan sesler (parça yarım ses yukarıda: notalar +1)"""
    p = []; e = lambda r, b, n, d, g: p.append((r, b, n + 1 if n else 0, d, g))
    e("kaldir", 0, 50, 1.6, 1); e("darbe", 0, 0, 0, .8); e("tel", 1.25, 57, .4, 1); e("kaldir", 1.25, 57, .8, .7); e("yay", 2.45, 64, 2.1, 1)
    e("kapak", 5, 0, 0, .7)
    for n in (50, 57, 64): e("kaldir", 12.8, n, 2.8, .9)
    e("darbe", 12.8, 0, 0, .8); e("yay", 13, 57, 2.6, .5); e("kapak", 16.1, 0, 0, .7); e("bas", 12.8, 38, 2.4, .8)
    for b, n, d, g in ((21, 62, 1.6, .7), (22.5, 69, 2.6, .8), (25, 65, 1.6, .7), (26.5, 62, 1.6, .7)): e("yay", b, n, d, g)
    for b, g in ((29, .8), (31.5, .6)): e("darbe", b, 0, 0, g); e("bas", b, 38, 1.6, g * .8)
    e("sak", 32, 0, 0, .7); [e("sis", 30 + i / 2, 0, 0, .7) for i in range(6)]
    for i, n in enumerate((50, 52, 57, 62)): e("kaldir", 17 + i, n, .9, .6 + .1 * i); e("tel", 17 + i, n, .35, .5 + .1 * i)
    for b, n, g in ((33.75, 57, .7), (35.5, 57, .8), (35.5, 64, .8), (39, 50, .7), (39.25, 57, .7), (39.5, 64, .8)): e("tel", b, n, .4, g); e("kaldir", b, n, .8, g)
    for b, n in ((44.25, 50), (44.5, 57), (44.75, 64)): e("tel", b, n, .4, 1); e("kaldir", b, n, .7, .9)
    for n in (38, 50, 57): e("kaldir", 45, n, 3.6, 1)
    e("darbe", 45, 0, 0, .9); e("bas", 45, 38, 3.2, .8); e("yay", 45, 64, 4, 1); e("zemin", 45, 50, 4, 1); e("zemin", 45, 57, 4, 1); e("kaldir", 46, 62, 2.5, .8); e("kapak", 45, 0, 0, .8)
    return p
def modern(rol, n, dur, g):
    f = 440 * 2 ** ((n - 69) / 12); z = lambda s: np.arange(int(s * SR)) / SR
    if rol == "kanca":   # susturulmuş, koyu tel benzeri vuruş: açılıp hemen kapanan süzgeç
        t = z(.9 if dur < 1 else 2.2); d = .13 if dur < 1 else .6; R = []
        for q in (-5, 5):
            y = dalga(f * 2 ** (q / 1200), t, "testere") + .6 * dalga(f * 2 ** (-q / 2400), t, "kare"); hi, lo = suz(y, "low", min(8000, f * 7 + 500), 2), suz(y, "low", f * 2.2 + 120, 2); R.append(hi * np.exp(-t / .035) + lo * np.exp(-t / d))
        y = np.stack(R, 1) * np.minimum(1, t / .0015)[:, None]; return [(esit(y), 0, 0, .2), (np.concatenate([np.zeros((int(.75 * V * SR), 2)), esit(y)]) * np.array([.4, 1]), -15, .3, .3)]
    if rol == "bas": t = z(dur * V + .12); y = np.tanh(1.5 * (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t / .006) * np.exp(-t / 1.4); return [(esit(sus(np.stack([y, y], 1), dur * V, .1)), -1, 0, 0)]
    if rol == "darbe": t = z(.3); fz = 2 * np.pi * np.cumsum(50 + 150 * np.exp(-t / .018)) / SR; y = np.tanh(2 * np.sin(fz) * np.exp(-t / .1)); y += .3 * suz(rng.standard_normal(len(t)), "band", (1500, 5000)) * np.exp(-t / .003); return [(esit(np.stack([y, y], 1)), 1, 0, 0)]
    if rol == "sak": return [(suz(vur("Claps", ["SoloClap_vl4", "SoloClap_vl3"], .92), "high", 500), -5, .06, .22), (sentez("sap", 0, 0, g)[0][0], -11, 0, .15)]
    if rol == "sis": return [(s, -15, -.2, .03) for s, *_ in sentez("sis", 0, 0, g)]
    if rol == "tel": return [(suz(cal("spic", n, g, .35, .12), "high", 110), -4, .1, .12)]
    if rol == "kaldir": return [(suz(cal("pizzT", n, g, max(dur, .8), .5), "high", 70), -2, -.1, .16)]
    if rol == "yay": return [(suz(cal("susvib", n, 1, dur, .6), "high", 160), 0, -.05, .3)]
    if rol == "zemin": return [(s, -9, 0, .3) for s, *_ in sentez("zemin", n, dur, g)]
    return [(s, d - 4, y, r) for s, d, y, r in sentez(rol, n, dur, g)]
def koyu(rol, n, dur, g):   # gerçek teller + pes elektronik
    if rol == "tel": return [(cal("spic", n, g, .5, .18), -1, .12 if n > 50 else -.12, .16)]
    if rol == "darbe": return [(s, -1, 0, .05) for s, *_ in sentez("tok", 0, 0, g)] + [(vur("Frame Drum", ["HDrumL_Hit_v3"], .62), -5, 0, .25)]
    if rol == "vurus": return [(vur("Cajon", ["hit3_f"], .8), -3, 0, .3), (vur("Claps", ["Clap_rr"], .72), -8, 0, .35), (suz(sentez("sap", 0, 0, g)[0][0], "low", 3200), -7, 0, .3)]
    if rol == "sis": return [(suz(sentez("sis", 0, 0, g)[0][0], "low", 9500), -17, -.25, .05)]
    if rol == "kaldir": return [(cal("pizzT", n, g, max(dur, .9), .6), -1, -.08, .18), (sentez("bas", n, max(dur, .8), g)[0][0], -7, 0, .05)]
    if rol == "esne": return [(cal("susvib", n, 1, dur, .7), 0, -.05, .4), (cal("susvib", n - 12, 1, dur, .7), -7, .1, .35), (sentez("esne", n - 12, dur, g)[0][0], -12, 0, .4)]
    if rol == "zemin": return [(cal("susvib", max(n, 36), 1, dur, .8), -8, .2 if n > 50 else -.2, .35), (sentez("zemin", n, dur, g)[0][0], -11, 0, .35)]
    return sentez(rol, n, dur, g)
# ---------- ortak araçlar
def suz(x, tip, f, o=2): return sosfilt(butter(o, f, tip, fs=SR, output="sos"), x, axis=0)
def guc(x):   # LUFS ağırlıklı (kabaca), en yüksek 120 ms
    m = x.mean(1); m = suz(m, "high", 70) + .55 * suz(m, "high", 1700, 1); y = m ** 2; k = min(len(y), int(.12 * SR)); c = np.cumsum(np.r_[0, y]); return np.sqrt((c[k:] - c[:-k]).max() / k)
def sus(x, dur, birak):
    n = min(len(x), int((dur + birak) * SR)); x = x[:n].copy(); q = min(n, int(birak * SR)); x[-q:] *= (np.cos(np.linspace(0, np.pi, q))[:, None] + 1) / 2; return x
def esit(x): return x / (guc(x) + 1e-9) * .1
# ---------- gerçek çalgılar
def sec(kl, n, g):
    c = {}
    for p, v in OLCU.items():
        if f"/{kl}/" in p and "perde" in v: c.setdefault(round(abs(v["perde"] - n)), []).append((p, v))
    d = c[min(c)]; d.sort(key=lambda x: x[1]["rms"]); d = d[len(d) // 2:] if g > .3 else d[:max(1, len(d) // 2)]; return d
@lru_cache(None)
def ornek(p, oran):
    v = OLCU[p]; sr, x = oku(SES / p); x = x[max(0, v["b"] - int(.004 * sr)):]; h = sr / SR * oran; t = np.arange(0, len(x) - 2, h); i = t.astype(int); f = (t - i)[:, None]; x = x[i] * (1 - f) + x[i + 1] * f; x[:96] *= np.linspace(0, 1, 96)[:, None]; return x
def cal(kl, n, g, dur, birak=.25):
    d = sec(kl, n, g); p, v = d[rng.integers(len(d))]; return esit(sus(ornek(p, round(2 ** ((n - v["perde"]) / 12), 5)), dur * V, birak))
def vur(kl, ad, oran=1.0):
    d = [p for p in OLCU if f"/{kl}/" in p and any(a in p for a in ad)]; return esit(ornek(d[rng.integers(len(d))], oran))
def akustik(rol, n, dur, g):
    """rol → [(ses, dB, yön, yankı)]"""
    if rol == "kaldir": return [(cal("pizzT", n, g, max(dur, .9), .5), 0, -.1, .14)] + ([(cal("Pizz", n - 12 if n >= 50 else n, g, max(dur, .8), .4), -5, 0, .08)] if n <= 50 else [])
    if rol == "bas": return [(cal("Pizz", n, g, dur, .3), -1, 0, .05)]
    if rol == "ye": return [(cal("Marimba", n, g, max(dur, .8), .4), -2, .28, .16), (cal("spic", min(n, 76), g, .4, .25), -6, .1, .14)]
    if rol == "esne": return [(cal("susvib", n, 1, dur, .55), 0, -.05, .3)]
    if rol == "zemin": return [(cal("susvib", n, 1, dur, .7), -8, .15, .3)]
    if rol == "parla": return [(cal("Marimba", n, 1, dur, .8), -7, .3, .5), (cal("Marimba", n - 12, 1, dur, .8), -8, -.3, .5)]
    if rol == "tik": return [(vur("Woodblock", ["click_f_rr", "click_ff"], .9), -5, .1, .12)]
    if rol == "tus": return [(vur("Woodblock", ["click3", "click_mp"], 1.25), -8, .2, .1)]
    if rol == "kapak": return [(vur("Frame Drum", ["HDrumL_Hit_v3"], .8), 3, 0, .25), (vur("Cajon", ["hit1_fff"]), 0, 0, .15)]
    if rol == "tok": return [(vur("Cajon", ["hit1_f_", "hit1_fff"]), -2, 0, .06), (vur("Frame Drum", ["HDrumL_HitMuted_v3"], .85), -5, 0, .08)]
    if rol == "sap": return [(vur("Claps", ["Clap_rr"]), -3, 0, .2), (vur("Cajon", ["hit3_f"]), -7, .1, .1)]
    if rol == "sis": return [(vur("Shaker, Small", ["Double_Down", "HighFaster_Down"]), -13, -.3, .06)]
# ---------- elektronik
def dalga(f, t, tur):
    """bant sınırlı dalga; f sabit veya dizi"""
    fz = np.cumsum(np.broadcast_to(f, t.shape)) / SR; fm = np.max(f); y = np.zeros_like(t)
    for k in range(1, min(60, int(16000 / fm)) + 1):
        if tur == "kare" and k % 2 == 0: continue
        y += np.sin(2 * np.pi * k * fz + k * .7) / k
    return y
def sentez(rol, n, dur, g):
    f = 440 * 2 ** ((n - 69) / 12); d = dur * V; st = lambda y, w=0: np.stack([y, y if not w else np.roll(y, w)], 1)
    z = lambda s: np.arange(int(s * SR)) / SR
    if rol in ("kaldir", "bas"):
        t = z(max(d, .35) + .5); y = sum(dalga(f * 2 ** (c / 1200), t, "testere") for c in (-7, 6)); a = np.exp(-t / .16); y = suz(y, "low", min(9000, f * 9 + 700)) * a + suz(y, "low", f * 2.5 + 150) * np.exp(-t / (.5 if rol == "kaldir" else .7)) * 1.2
        y += np.sin(2 * np.pi * f * t) * np.exp(-t / .45) * 1.5; y *= np.minimum(1, t / .002)
        return [(esit(sus(st(y, 11), max(d, .35), .2)), 0 if rol == "kaldir" else -3, -.08 if rol == "kaldir" else 0, .16 if rol == "kaldir" else 0)]
    if rol == "ye":
        t = z(.9); y = np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t / .05) * np.sin(2 * np.pi * f * 4 * t)) * np.exp(-t / .22) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .1); y *= np.minimum(1, t / .0015); return [(esit(st(y, 17)), -2, .25, .26)]
    if rol in ("esne", "zemin"):
        t = z(d + .8); vib = 2 ** (.12 * np.sin(2 * np.pi * 5.1 * t) * np.minimum(1, t / .8) / 12); kay = 2 ** (-(2 if rol == "esne" else 0) * np.exp(-t / .05) / 12); R = []
        for q in (0, 1):
            y = sum(dalga(f * 2 ** ((c + (3 if q else -3)) / 1200) * vib * kay, t, "testere") for c in (-9, 0, 8)); ac = np.minimum(1, t / max(.4, d * .7)); lo, hi = suz(y, "low", f * 2 + 300), suz(y, "low", f * 6 + 1800); R.append(lo * (1 - .6 * ac) + hi * .6 * ac)
        y = np.stack(R, 1) * np.minimum(1, t / (.05 if rol == "esne" else .25))[:, None]; return [(esit(sus(y, d, .5)), 0 if rol == "esne" else -7, 0, .34)]
    if rol == "parla": t = z(2.4); y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t / (.7 / k)) / k ** 1.3 for k in (1, 2.76, 5.4) if f * k < 18000); return [(esit(st(y, 29)), -8, .2, .6)]
    if rol == "tok": t = z(.45); fz = 2 * np.pi * np.cumsum(47 + 130 * np.exp(-t / .028)) / SR; y = np.tanh(1.8 * np.sin(fz) * np.exp(-t / .16)) + .25 * rng.standard_normal(len(t)) * np.exp(-t / .003); return [(esit(st(y)), 1, 0, 0)]
    if rol == "kapak": t = z(1.3); fz = 2 * np.pi * np.cumsum(41 + 160 * np.exp(-t / .04)) / SR; y = np.tanh(2.2 * np.sin(fz) * np.exp(-t / .42)); x = suz(rng.standard_normal((len(t), 2)), "band", (300, 2600)) * np.exp(-t / .07)[:, None]; return [(esit(st(y)), 2, 0, .05), (esit(x), -6, 0, .4)]
    if rol == "sap": t = z(.4); a = sum(np.exp(-np.maximum(0, t - s) / .007) * (t >= s) for s in (0, .011, .022)) + 1.3 * np.exp(-np.maximum(0, t - .03) / .07) * (t >= .03); y = suz(rng.standard_normal((len(t), 2)), "band", (900, 6500)) * a[:, None]; return [(esit(y), -4, 0, .22), (vur("Claps", ["Clap_rr"]), -8, 0, .15)]
    if rol == "sis": t = z(.1); y = suz(rng.standard_normal((len(t), 2)), "high", 7500) * np.exp(-t / .022)[:, None]; return [(esit(y), -14, -.2, .04)]
    if rol in ("tik", "tus"): t = z(.12); h = 1750 if rol == "tik" else rng.choice([1450, 1900, 2300]); y = np.sin(2 * np.pi * h * t) * np.exp(-t / .008) + .4 * suz(rng.standard_normal(len(t)), "high", 3000) * np.exp(-t / .004); return [(esit(st(y)), -5 if rol == "tik" else -9, .15, .12)]
def karma(rol, n, dur, g):   # gerçek tel ve yay önde, elektronik zemin ve davul altta
    if rol in ("tok", "bas", "sis", "kapak", "zemin"): return sentez(rol, n, dur, g)
    a = akustik(rol, n, dur, g)
    if rol == "kaldir": a += [(s, db - 7, y, r) for s, db, y, r in sentez(rol, n, dur, g)]
    if rol == "esne": a += [(s, db - 8, y, r) for s, db, y, r in sentez(rol, n, dur, g)]
    return a
ROL_DB = dict(kanca=0, yay=-1, sak=-1, tel=-1, darbe=1, vurus=-2, kaldir=0, bas=-3, ye=-1.5, esne=1, zemin=0, parla=0, tik=-1, tus=0, kapak=1, tok=0, sap=-2, sis=0)
@lru_cache(None)
def hedef():   # dengeli bir parçanın üçte bir oktav eğrisi: bugünkü Gemini parçalarının ortalaması
    return np.mean([egri(oku(K.KOK / f"sarki/{a}-film.wav")[1]) for a in list(K.SARKI)[:4]], 0)
MER = 32 * 2 ** (np.arange(27) / 3)
def egri(x):
    f = np.fft.rfftfreq(8192, 1 / SR); P = np.mean([np.abs(np.fft.rfft(x[i:i + 8192].mean(1) * np.hanning(8192))) ** 2 for i in range(0, len(x) - 8192, 4096)], 0); y = np.array([10 * np.log10(P[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-9) for c in MER]); return y - 10 * np.log10((10 ** (y / 10)).sum())
def dengele(x, oran=.75, sinir=9):   # yavaş değişen tek eğriyle ton dengesi
    k = np.clip((hedef() - egri(x)) * oran, -sinir, sinir); k = np.convolve(np.pad(k, 1, mode="edge"), (.25, .5, .25), "valid"); n = 2 ** int(np.ceil(np.log2(len(x) + SR))); f = np.fft.rfftfreq(n, 1 / SR); g = 10 ** (np.interp(np.log2(np.maximum(f, 1)), np.log2(MER), k) / 20); h = np.fft.irfft(g, n); h = np.roll(h, 2048)[:4096] * np.hanning(4096); return np.stack([fftconvolve(x[:, j], h)[2048:2048 + len(x)] for j in (0, 1)], 1)
def yap(ad):
    f = dict(akustik=akustik, elektronik=sentez, karma=karma).get(ad, modern if ad in ("temiz", "birlesik") else koyu); nota_ = partisyon() if ad in ("akustik", "elektronik", "karma") else ustu() if ad == "birlesik" else (temiz if ad == "temiz" else ciddi)(ad); kuru = np.zeros((N + 4 * SR, 2)); yan = kuru.copy(); alt = kuru.copy(); kick = []
    for rol, b, n, dur, g in nota_:
        for s, db, yon, r in f(rol, n, dur, g):
            i = round(b * V * SR); kz = 10 ** ((db + ROL_DB[rol]) / 20) * g ** 1.3; y = s * kz * np.array([np.sqrt((1 - yon) / 2), np.sqrt((1 + yon) / 2)]) * 1.41; m = min(len(y), len(kuru) - i)
            (alt if rol in ("esne", "yay", "kanca", "zemin", "bas", "kaldir", "tel") else kuru)[i:i + m] += y[:m]; yan[i:i + m] += y[:m] * r
        if rol in ("tok", "darbe"): kick.append(b)
    if ad != "akustik":   # davul vururken zemin hafif çekilir
        t = np.arange(len(kuru)) / SR; e = np.ones(len(kuru))
        for b in kick: u = t - b * V; e = np.where((u >= 0) & (u < .3), np.minimum(e, 1 - .4 * np.exp(-np.maximum(u, 0) / .09)), e)
        alt *= e[:, None]
    sn = dict(akustik=.9, elektronik=1.7, karma=1.3, temiz=1.2, birlesik=1.2).get(ad, 2.1); t = np.arange(int(sn * 1.3 * SR)) / SR; ir = suz(rng.standard_normal((len(t), 2)), "low", 6500, 1) * (10 ** (-3 * t / sn))[:, None]; ir[:int(.014 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    yan = suz(yan, "high", 180); o = kuru + alt + np.stack([fftconvolve(yan[:, j], ir[:, j])[:len(yan)] for j in (0, 1)], 1) * 1.6; o = suz(o, "high", 32)[:N]
    if ad == "birlesik":   # altta parça, üstte film sesleri
        y = oku(K.kur("5-karma")[0])[1][:N]; t = np.arange(N) / SR / V; ara = lambda x, d: np.interp(t, x, d)[:, None]
        y = y * 10 ** (ara((0, 4.9, 5, 9, 12.9, 13, 16, 20.9, 21, 28, 28.95, 29, 32.9, 33, 44.9, 45, 49), (2, 2, -1.5, -1, 0, 3, 0, 0, 3, 3, 3, 5, 5, 0, .5, 0, 0)) / 20)
        kap = ara((20.6, 21.2, 27.5, 28, 33, 33.4, 36.5, 37), (0, 1, 1, 0, 0, .55, .55, 0)); y = y * (1 - kap) + suz(y, "low", 1500) * kap   # esneme ve yazma: üst tınılar geri çekilir
        gor = ara((0, 12.6, 12.8, 14, 16, 21, 43.5, 44.2, 49), (-5, -5, -2, -4, -5, -5, -5, -2, -2)); o = y + o * (np.sqrt((y ** 2).mean()) / np.sqrt((o ** 2).mean())) * 10 ** (gor / 20)
        o = o - .3 * suz(o, "band", (180, 350), 1)   # kutu gibi tınlayan bölge
    o = dengele(o)
    if nota_ and ad not in ("akustik", "elektronik", "karma", "temiz", "birlesik"):   # bölüm düzeyi: ritimli yerler önde, esneme geride
        o *= 10 ** (np.interp(np.arange(len(o)) / SR / V, (0, 4.8, 5, 8.8, 9, 12.6, 16, 20.8, 21.1, 28.7, 29, 32.8, 33, 44.9, 45, 49), (1, 1, 3, 3, 1.5, 0, 2.5, 2.5, -2.5, -2.5, 3, 3, 1, 0, 1, 1)) / 20)[:, None]
    q = int((.45 if ad == "birlesik" else .7) * SR); o[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 1.3; o /= np.abs(o).max() * 1.2; h, s = K.KOK / f"sarki/beste-{ad}-ham.wav", K.KOK / f"sarki/beste-{ad}.wav"; return s, K.usta(o, h, s)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("tur", nargs="*"); ap.add_argument("--dil", nargs="*", default=["tr"]); a = ap.parse_args()
    for ad in a.tur or ["temiz"]:
        s, L = yap(ad); print(ad, L)
        for d in a.dil: K.koy(s, d, K.KOK / f"sarki/beste-{ad}-{d}.mp4")
