"""190 (90/90 Hip Switch): sol figürün karnı kaynak çizimde okun parıltısı yüzünden solmuştu, koyu temada boş görünüyordu.
Solan yerler sağdaki figürün aynasından tamamlanır. İki figür aynı hizada değil (göğüste ~11, kalçada ~4 px): ayna, ölçülen
kaymalara göre bükülerek oturtulur; yalnız solan pikseller değişir, ok en üste yeniden konur.
Girdi mor sürümdür (69c3553), onarılmış dosyaya ikinci kez uygulanmaz:
  git show 69c3553:img/hareket/190.webp > girdi.webp && python scripts/gorsel/onar_190.py girdi.webp cikti.webp"""
import sys
import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import binary_dilation, binary_opening, gaussian_filter, label, map_coordinates

# (x, y) → aynadaki yatay kayma: yerel eşleştirme (iç çizgiler) + bel kenarı ölçümü
KAYMA = [(166,222,-8),(182,222,-10),(198,222,-11),(214,222,-11.5),(230,222,-11.5),(246,222,-11),(262,222,-9),(278,222,-8.5),
         (182,243,-10),(198,243,-11),(214,243,-11),(230,243,-11),(246,243,-10),(262,243,-8),
         (159,262,-6.3),(182,264,-9),(198,264,-10),(214,264,-10.5),(230,264,-10),(246,264,-10),(266,262,-7.3),
         (165,283,-5.6),(182,280,-8),(246,278,-9),(260,283,-6.7),
         (165,306,-5),(182,306,-7),(198,306,-7.5),(214,306,-8),(230,306,-8),(262,308,-5),
         (165,325,-5),(198,320,-7),(214,320,-7),(230,320,-7),(268,325,-4.2),
         (160,345,-3.8),(198,334,-6),(214,334,-5.2),(230,336,-4.6),(270,345,-4.1),(285,360,-4.1),(214,350,-5),(175,370,-3)]
X0, Y0, X1, Y1 = 146, 236, 288, 356          # yalnız gövde

def main(src, dst):
    A = np.asarray(Image.open(src).convert("RGBA")).astype(float); H, W = A.shape[:2]
    al = A[..., 3] / 255; P = np.dstack([A[..., :3] * al[..., None], al * 255])        # önceden çarpılmış
    beyaz = P[..., :3] + 255 * (1 - al[..., None])
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    k = np.array(KAYMA, float); f = RBFInterpolator(k[:, :2], k[:, 2], smoothing=20, kernel="thin_plate_spline")
    zy, zx = np.mgrid[Y0:Y1, X0:X1]; dx = f(np.stack([zx.ravel(), zy.ravel()], -1).astype(float)).reshape(zy.shape)
    M = P.copy(); ay = P[:, ::-1]
    for c in range(4): M[Y0:Y1, X0:X1, c] = np.clip(map_coordinates(ay[..., c], [zy, zx + dx], order=3, mode="nearest"), 0, 255)
    M[..., :3] = np.minimum(M[..., :3], M[..., 3:4])
    # ok: doygun mor parça, bir piksellik kendi açık kenarıyla (mor kalçadan böyle ayrılır); aslı aynen geri konur
    G, B = beyaz[..., 1], beyaz[..., 2]
    lab, _ = label((G < 150) & (B - G > 90)); n = lab[288, 212]; assert n, "ok bulunamadı"
    cek = lab == n; ok = P * binary_dilation(cek, structure=np.ones((3, 3)))[..., None]
    # solan yer: aynadan belirgin açık ya da yarı saydam
    Mb = M[..., :3] + (255 - M[..., 3:4]); fark = gaussian_filter(beyaz.mean(-1) - Mb.mean(-1), 1.5)
    kutu = np.zeros((H, W), bool); kutu[Y0 + 6:Y1 - 3, X0 + 3:X1 - 3] = True
    kutu &= xx < np.interp(yy[:, 0], [236, 300, 325, 356], [272, 272, 282, 288])[:, None]           # sağ kola değmez
    sol = kutu & (M[..., 3] > 20) & ((al < .97) | (fark > 22)); sol |= kutu & binary_dilation(cek, iterations=5)
    sol = binary_opening(sol, iterations=1); L, m = label(sol); buyuk = np.bincount(L.ravel()); buyuk[0] = 0
    sol = np.isin(L, np.flatnonzero(buyuk > 60))
    w = np.clip(gaussian_filter(binary_dilation(sol, iterations=2).astype(float), 1.1), 0, 1) * kutu
    w *= np.clip(gaussian_filter(binary_dilation(M[..., 3] > 128).astype(float), .6), 0, 1)       # gövdenin dışı (okun kuyruğu, zemin) olduğu gibi kalır
    out = P * (1 - w[..., None]) + M * w[..., None]
    out = ok + out * (1 - ok[..., 3:4] / 255)
    a = out[..., 3:4]; son = A.copy(); d = w > 0
    rgba = np.dstack([np.where(a > 0, out[..., :3] / np.maximum(a / 255, 1e-6), 0), a]); son[d] = rgba[d]
    son = np.clip(np.round(son), 0, 255).astype(np.uint8)
    Image.fromarray(son, "RGBA").save(dst, "WEBP", quality=86, method=6, use_sharp_yuv=True)
    return d

if __name__ == "__main__":
    d = main(*sys.argv[1:3]); ys, xs = np.nonzero(d); print("değişen", d.sum(), "piksel · x", xs.min(), xs.max(), "· y", ys.min(), ys.max())
