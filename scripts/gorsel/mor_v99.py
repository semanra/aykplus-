"""v99: mobilite görsellerindeki (189–292) lavanta kas rengini elektrik mora (#A364FF) çevirir.
Yalnız mor tonlu pikseller değişir; gri çizim, gölge ve saydamlık aynı kalır. Girdi asıl (lavanta) dosyalardır: çevrilmiş dosyaya ikinci kez uygulanmaz.
Asıllar: git show 6e17b2f:img/hareket/<no>.webp
  python scripts/gorsel/mor_v99.py <asıl klasörü> <çıktı klasörü> [no ...]"""
import os, sys
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

NOS = range(189, 293)
ESKI, YENI = (0xB3, 0xA6, 0xFF), (0xA3, 0x64, 0xFF)
M1 = np.array([[.4122214708, .5363325363, .0514459945], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)

def oklab(rgb):
    c = np.asarray(rgb, np.float64) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ M1.T) @ M2.T

def linrgb(lab):
    return ((lab @ I2.T) ** 3) @ I1.T

def srgb(lin):
    c = np.clip(lin, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255

def cevir(rgb):
    lab = oklab(rgb); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C, H = np.hypot(a, b), np.degrees(np.arctan2(b, a)) % 360
    e, y = oklab(ESKI), oklab(YENI); Ce, Cy = np.hypot(*e[1:]), np.hypot(*y[1:])
    He, Hy = [np.degrees(np.arctan2(v[2], v[1])) % 360 for v in (e, y)]; fark = (H - He + 180) % 360 - 180
    w = np.clip((C - .012) / .03, 0, 1); w = w * w * (3 - 2 * w)                 # griye yakın pikseller (JPEG izi) canlanmaz
    w = w * np.clip((110 - np.abs(fark)) / 20, 0, 1)                            # mor ve içindeki pembe / mavi lekeler
    s = np.minimum(1, C / Ce) * w                                               # rengin payı: koyulaşma buna göre, parlak uçlar açık kalır
    L2 = L * (1 - (1 - y[0] / e[0]) * s)
    C2, H2 = C * (1 + (Cy / Ce - 1) * w), np.radians(H + (Hy - He - .65 * fark) * w)   # ton farkı kısılır: lekeler de aynı mora yaklaşır
    lo, hi = np.zeros_like(C2), np.ones_like(C2)                                # ekranın gösteremediği renk: ton ve ışık korunur, doygunluk kısılır
    dene = lambda k: linrgb(np.stack([L2, C2 * k * np.cos(H2), C2 * k * np.sin(H2)], -1))
    ok = np.all((dene(hi) >= -1e-4) & (dene(hi) <= 1 + 1e-4), -1)
    for _ in range(12):
        k = (lo + hi) / 2; iyi = np.all((dene(k) >= -1e-4) & (dene(k) <= 1 + 1e-4), -1)
        lo, hi = np.where(iyi, k, lo), np.where(iyi, hi, k)
    out = srgb(dene(np.where(ok, 1, lo)))
    return np.where((w > 0)[..., None], out, rgb), w

def bir(job):
    n, src, dst = job
    im = Image.open(os.path.join(src, f"{n}.webp")).convert("RGBA"); A = np.asarray(im)
    m = A[..., 3] > 0; o = A.copy(); rgb, w = cevir(A[m][:, :3].astype(np.float64)); o[m, :3] = np.round(rgb)
    p = os.path.join(dst, f"{n}.webp"); Image.fromarray(o, "RGBA").save(p, "WEBP", quality=86, method=6, use_sharp_yuv=True)
    return n, os.path.getsize(os.path.join(src, f"{n}.webp")), os.path.getsize(p), int((w > .5).sum())

if __name__ == "__main__":
    src, dst = sys.argv[1:3]; ns = [int(x) for x in sys.argv[3:]] or list(NOS)
    assert os.path.abspath(src) != os.path.abspath(dst), "asıl dosyaların üstüne yazılmaz"
    os.makedirs(dst, exist_ok=True)
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(bir, [(n, src, dst) for n in ns]))
    print(len(R), "görsel ·", sum(r[1] for r in R) // 1024, "KB →", sum(r[2] for r in R) // 1024, "KB · en az boyanan", min(R, key=lambda r: r[3])[::3])
