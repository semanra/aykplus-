"""python cizgi84.py  |  t_bas, w_s -> t2_bas, w2_s

Konumlar B_din dinlenme ağında mm. Duruş, normal ve resimler salt okunur.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter


def gec(a, b, x):
    t = np.clip((x - a) / (b - a), 0., 1.)
    return t * t * (3 - 2 * t)


def kalca(p):
    x, y, z = p.T
    # Yan görünüşte u kirişten kas gövdesine, v liflere enine gider.
    u = .8 * (y - 17) + .6 * (z - 1000)
    v = .8 * (z - 1000) - .6 * (y - 17)
    dis = (gec(-102, -121, x) * gec(-179, -165, x)
           * gec(969, 987, z) * gec(1120, 1094, z)
           * gec(-7, 9, u) * gec(106, 63, u)
           * gec(-48, -28, v) * gec(46 + .4*u, 20 + .4*u, v))
    i = np.flatnonzero(dis > 0)
    a, b = u[i], v[i]

    # Mevcut olukların enine kesitlerinden izlenen uzun lifler.
    # Aralarındaki kısa lifler önce söner. Uzunların uçları aynı hizada
    # bitmesin ve genişlikleri kirişe doğru azalsın.
    durak = [20, 35, 50, 65, 80, 95, 105]
    izler = [
        (27, 73, [-29, -37, -39, -33, -25, -19, -16]),
        (16, 74, [-14, -16, -17, -17, -16, -11, -6]),
        (21, 69, [-4, -5, -5, -4, -2, 1, 4]),
        (14, 64, [4, 6, 7.5, 11, 15, 21, 25]),
        (25, 68, [17, 22, 26, 31, 37, 43, 49]),
        (18, 68, [29, 39, 44, 49, 54, 60, 66]),
    ]
    koru = np.zeros_like(a)
    for son, bas, iz in izler:
        t = gec(son, bas, a)
        d = b - PchipInterpolator(durak, iz)(a.clip(20, 105))
        koru = np.maximum(koru, t * np.exp(-(d / (2.2 + 1.65*t))**4))
    sil = dis[i] * (1 - .88*koru)
    return i, sil, u, v


def suz(p, h, i, u, v):
    # Dinlenme ağının yan izdüşümünde 1 mm ızgara. İki Gauss süzgeciyle
    # geniş eğimi koruyup yalnız oluk ölçeğindeki ayrıntıyı ayır.
    x, y, z = p.T
    j = np.flatnonzero((x < -72) & (x > -205) & (z > 925) & (z < 1160)
                       & (u > -42) & (u < 140) & (abs(v) < 119))

    def komsu(k):
        a, b = u[k]+43, v[k]+120
        m, n = np.floor(a).astype(int), np.floor(b).astype(int)
        s, t = a-m, b-n
        for di, wi in [(0, 1-s), (1, s)]:
            for dj, wj in [(0, 1-t), (1, t)]:
                yield (m+di, n+dj), (wi*wj)[:, None]

    grid = np.zeros((185, 241, 3))
    veri = np.column_stack((np.ones(len(j)), h[:, j].T))
    for ind, w in komsu(j):
        np.add.at(grid, ind, w*veri)

    def ort(sigma):
        g = gaussian_filter(grid, (sigma, sigma, 0))
        q = sum(w*g[ind] for ind, w in komsu(i))
        return q[:, 1:] / q[:, :1]

    return (1.6*ort(4.2) - .6*ort(6.86)).T


def topuk(p):
    # Eski taban geçişinin z=20 mm'de kalan yarım halka tonu.
    # Aynı profil iki ayakta da uygulanır. Bant ve kirişler dışarıda.
    x, y, z = p.T
    m = gec(6, 15, z)*gec(34, 25, z)*gec(-2, 32, y)
    j = np.flatnonzero(m > 0)
    return j, m[j]


def kontrol(kosul, mesaj):
    if not kosul:
        raise ValueError(mesaj)


def denetle(kaynak, hedef, maske, ayak):
    # Çıktıyı diskten geri oku. NaN yükü ve işaretli sıfır dahil
    # tüm baytları karşılaştır. Yalnız beklenen kanallara izin ver.
    say = {}

    def karsilastir(ad, eski, yeni, izin):
        kontrol(eski.shape == yeni.shape and eski.dtype == yeni.dtype, ad)
        if izin is None:
            kontrol(eski.tobytes() == yeni.tobytes(), ad + ' değişti')
            return
        fark = eski.view('u4') != yeni.view('u4')
        kontrol(not np.any(fark & ~izin), ad + ' sınır dışında değişti')
        kontrol(np.isfinite(yeni[fark]).all(), ad + ' geçersiz değer')
        say[ad] = int(fark.sum())

    h = np.load(kaynak+'_h.npy')
    h2 = np.load(hedef+'_h.npy')
    kontrol(h.shape == h2.shape == (2, len(maske)), 'h boyutu')
    karsilastir('h[0]', h[0], h2[0], maske & ~ayak)
    karsilastir('h[1]', h[1], h2[1], maske)
    with np.load(kaynak+'_katman.npz') as a, np.load(hedef+'_katman.npz') as b:
        kontrol(a.files == b.files, 'katman listesi')
        for key in a.files:
            izin = None
            if key == 'YS':
                izin = maske
            elif key in ('w4', 'YT'):
                izin = maske & ~ayak
            karsilastir(key, a[key], b[key], izin)
        kontrol(np.all((b['YS'] >= 0) & (b['YS'] <= 1.000001)), 'YS sınırı')
    print(hedef, say, 'Bölge dışında tüm diziler bit bit aynı.')


def yaz():
    p = np.load('B_din.npz')['P'].astype(float)*1000
    i, sil, u, v = kalca(p)
    j, yay = topuk(p)
    ayak = np.zeros(len(p), bool)
    ayak[j] = True
    kontrol(np.all((p[i, 0] < -102) & (p[i, 2] > 969) & (p[i, 2] < 1120)),
            'kalça sınırı')
    for ad in ('B_din', 'D_0_B', 'y/ay2'):
        kontrol(np.all(np.load(ad+'.npz')['P'][j, 2] < .24), ad+' ayak sınırı')
    print('Sağ dış kalça', len(i), 'topuklar', len(j))
    for kaynak, hedef in [('w_s', 'w2_s'), ('t_bas', 't2_bas')]:
        h = np.load(kaynak+'_h.npy')
        with np.load(kaynak+'_katman.npz') as a:
            k = dict(a)
        s = k['YS']
        maske = ayak.copy()
        if kaynak == 't_bas':
            maske[i] = True
            yum = suz(p, h, i, u, v)
            h[:, i] += sil * (yum - h[:, i])
            # YS=1 iken de ince lifin %95'i kalır. Yan resimde bu lif
            # kanalında da halkalar var. Arkadan gelen uzunları koru.
            s[i] += sil * (1 - s[i])
            k['w4'][i] *= 1 - .76*sil**1.15
            # Yan resim hafifleyince kirişte eksilen açık tonu geri ver.
            k['YT'][i] += .027*sil*np.exp(-((u[i]-7)/22)**2 - (v[i]/31)**2)
        h[1, j] *= 1-yay
        s[j] += yay*(1-s[j])
        np.save(hedef+'_h.npy', h)
        np.savez(hedef+'_katman.npz', **k)
        denetle(kaynak, hedef, maske, ayak)
    # Bileğin yukarısındaki kaynak farklarını kopyalama. Yalnız
    # düzeltilen köşelerde iki çıktı bütün kanallarda aynı olmalı.
    kontrol(np.load('w2_s_h.npy')[:, j].tobytes() ==
            np.load('t2_bas_h.npy')[:, j].tobytes(), 'topuk h farkı')
    with np.load('w2_s_katman.npz') as a, np.load('t2_bas_katman.npz') as b:
        kontrol(a.files == b.files, 'duruş katmanları')
        for key in a.files:
            if key != 'ad':
                kontrol(a[key][j].tobytes() == b[key][j].tobytes(),
                        'topuk farkı ' + key)
    print('Topuk düzeltmesi z < .24 ve iki duruşta bit bit aynı.')


if __name__ == '__main__':
    yaz()
