# Şema adım 2 (py): Gemini kas şemasını (tasarimlar/_paylasim/3d/kaynak-3d-gemini-tam.jpg) gövdenin UV dokusuna işler -> tx_kas / tx_oluk / tx_yukseklik. Çalıştır: py scripts/animasyon/sema_doku.py 4096
# Şemayı (Gemini 3D kas haritası) MPFB gövdesinin UV dokusuna işler.
import os, sys, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "animasyon", "sema"))
from PIL import Image
from scipy import ndimage
sys.path.insert(0, r"C:\Users\aykaraali\Desktop\Project AYK+\AYK-Plus-v12-yedek\scripts\gorsel")
import kas_3d
K = r"C:\Users\aykaraali\Desktop\Project AYK+\AYK-Plus-v12-yedek\tasarimlar\_paylasim\3d\kaynak-3d-gemini-tam.jpg"
TEX = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
im = np.asarray(Image.open(K).convert("RGB")).astype(np.float32) / 255
lab, v = kas_3d.labels(im)
H, W = v.shape
fig = ndimage.binary_fill_holes(ndimage.binary_closing(v > 0.13, iterations=3))
fig_ic = ndimage.binary_fill_holes(ndimage.binary_closing(v > 0.13, iterations=12))
ic = ndimage.binary_erosion(fig_ic, iterations=4)
bth = ndimage.grey_closing(v, size=(13, 13)) - v
oluk = ic & ((v < 0.17) | (bth > 0.10))
oluk = ndimage.binary_opening(oluk, structure=np.ones((2, 2)))
oluk_y = ndimage.gaussian_filter(oluk.astype(np.float32), 1.6)
# yükseklik: oluktan uzaklık → yastık
d = ndimage.distance_transform_edt(~oluk)
R = 22.0
yuk = 1 - (1 - np.clip(d / R, 0, 1)) ** 2
yuk[~fig_ic] = 0
# oluk içindeki etiket: en yakın kas pikseli
kasm = lab >= 1
_, (iy, ix) = ndimage.distance_transform_edt(~(kasm & ~oluk), return_indices=True)
lab2 = lab[iy, ix]
np.save("lab2.npy", lab2)

def segs(row):
    r = np.concatenate([[0], row.astype(np.int8), [0]])
    dd = np.diff(r); s = np.where(dd == 1)[0]; e = np.where(dd == -1)[0]
    keep = (e - s) >= 3
    return list(zip(s[keep], e[keep]))

def harita(silu, sema, x_off):
    """silu (1000x1000 bool) pikselinden şema piksel koordinatına (mx, my) yoğun eşleme."""
    ys, xs = np.where(silu); b0, b1 = ys.min(), ys.max()
    yy, _ = np.where(sema); a0, a1 = yy.min(), yy.max()
    sc = (a1 - a0) / (b1 - b0)
    mx = np.full(silu.shape, np.nan, np.float32); my = np.full(silu.shape, np.nan, np.float32)
    rows = {}
    for r in range(b0, b1 + 1):
        ry = int(round(a0 + (r - b0) * sc))
        sm, ss = segs(silu[r]), segs(sema[min(ry, H - 1)])
        rows[r] = (sm, ss, ry)
    matched = [r for r, (sm, ss, _) in rows.items() if len(sm) == len(ss) and sm]
    matched = np.array(matched)
    for r in range(b0, b1 + 1):
        sm_r, _, ry = rows[r]
        my[r, :] = a0 + (r - b0) * sc
        # bu satırın segmentleri için en yakın eşleşmiş satırı kullan
        if not sm_r: continue
        ayni = matched[[len(rows[q][0]) == len(sm_r) for q in matched]]
        if len(ayni) == 0: ayni = matched
        rr = ayni[np.argmin(np.abs(ayni - r))]
        sm, ss, _ = rows[rr]
        ss_now = segs(sema[min(ry, H - 1)])
        if len(ss_now) == len(sm_r): sm, ss = sm_r, ss_now
        for (s0, e0) in (sm_r if sm_r else []):
            cx = (s0 + e0) / 2
            # rr satırında bu segmente en yakın segment
            j = int(np.argmin([abs((a + b) / 2 - cx) for a, b in sm]))
            (m0, m1), (t0, t1) = sm[j], ss[j]
            # kendi segment sınırlarını rr'nin hedef segmentine eşle
            xs_ = np.arange(s0, e0)
            f = (xs_ - s0 + 0.5) / max(e0 - s0, 1)
            mx[r, s0:e0] = t0 + f * (t1 - t0) + x_off
    # silüet dışını en yakın içeri değerle doldur
    ok = ~np.isnan(mx)
    _, (iy, ix) = ndimage.distance_transform_edt(~ok, return_indices=True)
    return mx[iy, ix], my[iy, ix]

veri = np.load("govde.npz")
co, nor, tv, tuv = veri["co"], veri["nor"], veri["tv"], veri["tuv"]
HAR = {}
for ad, isaret, off in (("on", 1, 0), ("arka", -1, W // 2)):
    silu = np.asarray(Image.open(f"silu_{ad}.png").convert("L")) > 128
    sema = fig[:, off:off + W // 2]
    HAR[ad] = harita(silu, sema, off) + (isaret,)
    print(ad, "eşleme tamam")

def ornekle(ad, P):
    mx, my, isaret = HAR[ad]
    px = 500 + isaret * P[:, 0] * 500; py = 500 - (P[:, 2] - 0.95) * 500
    pxi = np.clip(px, 0, 999); pyi = np.clip(py, 0, 999)
    x0 = np.floor(pxi).astype(int); y0 = np.floor(pyi).astype(int)
    x1 = np.minimum(x0 + 1, 999); y1 = np.minimum(y0 + 1, 999)
    fx = pxi - x0; fy = pyi - y0
    def bl(a):
        return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
    return bl(mx), bl(my)

# UV taraması
T = TEX
pos = np.zeros((T, T, 3), np.float32); nrm = np.zeros((T, T, 3), np.float32); dolu = np.zeros((T, T), bool)
for k in range(len(tv)):
    uv = tuv[k] * T; P = co[tv[k]]; N = nor[tv[k]]
    x0, y0 = np.floor(uv.min(0)).astype(int); x1, y1 = np.ceil(uv.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, T - 1), min(y1, T - 1)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = uv
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-12: continue
    l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
    l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
    l3 = 1 - l1 - l2
    m = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4)
    if not m.any(): continue
    L = np.stack([l1[m], l2[m], l3[m]], -1)
    yy = (gy[m] - 0.5).astype(int); xx = (gx[m] - 0.5).astype(int)
    pos[yy, xx] = L @ P; nrm[yy, xx] = L @ N; dolu[yy, xx] = True
print("tarama tamam", dolu.mean())
ii = np.where(dolu)
P = pos[ii]; N = nrm[ii] / (np.linalg.norm(nrm[ii], axis=1, keepdims=True) + 1e-9)
fx_, fy_ = ornekle("on", P); bx_, by_ = ornekle("arka", P)
def samp(a, x, y, nearest=False):
    xi = np.clip(np.round(x).astype(int), 0, W - 1); yi = np.clip(np.round(y).astype(int), 0, H - 1)
    return a[yi, xi]
wf = np.clip(0.5 - N[:, 1] * 2.0, 0, 1)   # -Y önden bakar
def bil(a, x, y):
    x = np.clip(x, 0, W - 2); y = np.clip(y, 0, H - 2); x0 = x.astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
    return a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy
yk = bil(yuk, fx_, fy_) * wf + bil(yuk, bx_, by_) * (1 - wf)
ok_ = np.clip((bil(oluk_y, fx_, fy_) * wf + bil(oluk_y, bx_, by_) * (1 - wf)) * 1.6, 0, 1)
lf_ = samp(lab2, fx_, fy_); lk_ = samp(lab2, bx_, by_)
lb = np.where(wf >= 0.5, lf_, lk_)
diger = np.where(wf >= 0.5, lk_, lf_)
yan = np.abs(N[:, 1]) < 0.55
lb = np.where(yan & (lb <= 1) & (diger >= 2), diger, lb)
g = np.clip((np.abs(N[:, 1]) - 0.22) / 0.33, 0, 1); g = g * g * (3 - 2 * g)
ok_ = ok_ * g
yk = yk * g + 0.85 * (1 - g)
bas = P[:, 2] > 0.895 * co[:, 2].max()
lb[bas] = 1; ok_[bas] = 0; yk[bas] = 0.85
ok_[lb == 0] = 0
lb[lb == 0] = 1
def kaydet(ad, deger, mod="L", nearest=False):
    a = np.zeros((T, T), np.float32); a[ii] = deger
    # UV dikiş taşması: doluyu 8 px genişlet
    _, (iy, ix) = ndimage.distance_transform_edt(~dolu, return_indices=True)
    a = a[iy, ix]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img.transpose(Image.FLIP_TOP_BOTTOM).save(ad)  # Blender UV: v yukarı
kaydet("tx_yukseklik.png", yk * 255)
kaydet("tx_oluk.png", ok_ * 255)
kaydet("tx_kas.png", lb * 17)
print("bitti")

pal = np.array([(0,0,0),(110,110,110)] + [(230,40,40),(40,200,230),(240,220,40),(40,200,60),(150,50,210),(130,80,30),(40,90,230),(230,40,220),(240,130,40),(150,230,60),(200,255,150),(30,140,255),(255,60,150)], np.float32)
rgb = pal[lb] * (1 - 0.85 * ok_[:, None])
a = np.zeros((T, T, 3), np.float32); a[ii] = rgb
_, (iy, ix) = ndimage.distance_transform_edt(~dolu, return_indices=True)
Image.fromarray(a[iy, ix].astype(np.uint8)).transpose(Image.FLIP_TOP_BOTTOM).save("tx_kontrol.png")
