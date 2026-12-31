"""python kasik_ayakta.py  |  y/ay3.npz -> y/ay4.npz (metre).

Varsayılan üst sınır 0,920 m. Gerçek tavan 0,964 m'nin üzerinde.
--kemer yalnız 1,000 m sınırı onaylanırsa ayrı y/ay4_kemer.npz üretir.
"""
import argparse

import numpy as np
from scipy.interpolate import CubicSpline

from ayak_sekil3 import gauss, kaydet, sm


def adduktor(x, y, z):
    # Milimetre. Dış yüz ve arka kıvrım sabit. Alttaki dolgu iç kasla
    # yukarı çıkar. Öndeki kabartmanın daralttığı kesiti ayrıca dengele.
    k = [755, 780, 800, 820, 835, 845, 855, 865, 875, 885, 895, 905, 916]
    def egri(deger):
        return CubicSpline(k, deger, bc_type='clamped')(np.clip(z, k[0], k[-1]))

    alt = egri([0, .82, 1.83, 2.08, 1.63, 1.15, .83, .73, .72, .61, .37, .12, 0])
    on = egri([0, 0, 0, .04, .32, .85, 1.85, 2.94, 3.28, 2.62, 1.32, .32, 0])
    w = sm(80, 34, x)*sm(-105, -72, y)*sm(54, 22, y)
    return w*(alt*gauss(y+6+.25*(z-811), 46) - on*gauss(y+49, 32))


def kesit_uzunlugu(ilk, x, y, z):
    """Her y diliminde orta hattan yan duvara gerçek yay uzunluğu (mm)."""
    from scipy.interpolate import RectBivariateSpline
    from scipy.ndimage import gaussian_filter1d

    X, Y, Z = ilk.T
    m = (abs(X)<.05) & (Y>-.10) & (Y<.04) & (Z>.88) & (Z<.998)
    Q = np.load('B_din.npz')['Q']
    q = Q[m[Q].any(1)]
    # Her iç kenarı tek yönde tut. y düzlemiyle kesişimleri x-z'de sırala.
    i, j = q.ravel(), np.roll(q, -1, axis=1).ravel()
    yukari = Y[i] < Y[j]
    a = ilk[i[yukari]].astype(float)*1000
    b = ilk[j[yukari]].astype(float)*1000
    derinlik = np.arange(-94., 35.)
    u = np.linspace(0., 85., 341)
    yol, tepe = [], []
    for v in derinlik:
        sec = (a[:, 1] <= v) & (v < b[:, 1])
        p = a[sec]
        d = b[sec]-p
        xx, _, zz = (p+d*((v-p[:, 1])/d[:, 1])[:, None]).T
        sira = np.argsort(xx)
        t = np.interp(0, xx[sira], zz[sira])
        tepe.append(t)
        kesit = []
        for yon in (-1, 1):
            yan = (yon*xx>0) & (abs(xx)<46) & (zz>884)
            r, h = abs(xx[yan]), t-zz[yan]
            k = np.argsort(r+h)
            ds = np.hypot(np.diff(r[k], prepend=0.), np.diff(h[k], prepend=0.))
            kesit.append(np.interp(u, np.r_[0., (r+h)[k]], np.r_[0., ds.cumsum()]))
        yol.append(np.mean(kesit, axis=0))

    tavan = CubicSpline(derinlik, tepe)(y)
    # İki tarafa aynı parametrizasyon. Kesişen kenarların küçük farklarını süz.
    tablo = RectBivariateSpline(derinlik, u, gaussian_filter1d(yol, 1.6, axis=0))
    s = tablo.ev(y, x+(tavan-z)*sm(0, 2, x))
    return s, CubicSpline(derinlik, gaussian_filter1d(tepe, 2.5))(y)


def kemer(ilk, P):
    # Yalnız gerçek tavanın izinli bölgeye girdiği durumda çağrılır.
    X, Y, Z = ilk.T
    m = (abs(X)<.046) & (Y>-.090) & (Y<.030) & (Z>.901) & (Z<.995)
    x, y, z = ilk[m].astype(float).T*1000
    s, t = kesit_uzunlugu(ilk, abs(x), y, z)
    # Kabartma iç yanda yarıçapa yaklaşık 0,8 mm ekliyor. Orta dilimde
    # daireyi 1:8 eğimli yan yüzeye teğet bağla. Uzak dilimler daha geniş.
    radyus = 4.65 + .0049*(y+30)**2
    aci = np.arctan(8.)
    a = np.minimum(s/radyus, aci)
    kuyruk = np.maximum(s-radyus*aci, 0)
    en = radyus*np.sin(a) + kuyruk*np.cos(aci)
    kot = t - radyus*(1-np.cos(a)) - kuyruk*np.sin(aci)
    w = sm(-90, -54, y)*sm(30, -6, y)*sm(46, 30, abs(x))
    w *= sm(901, 934, z)*sm(995, 981, z)
    # Tavandaki kısa kenarları yay boyunca dağıt, duvar aşağıda eski
    # yüksekliğine dönsün. y konumu ve tepe orta çizgisi korunur.
    P[m, 0] += w*(np.sign(x)*en*.001-P[m, 0])
    P[m, 2] += w*sm(915, 950, z)*(kot-z)*.001


def yaz(ust_kemer=False):
    with np.load('y/ay3.npz') as f:
        ilk, N = f['P'], f['N']
    P = ilk.copy()
    X, Y, Z = ilk.T
    izin = (abs(X) < .10) & (Z > .74) & (Z < .92)
    x, y, z = ilk[izin].astype(float).T*1000
    yeni = abs(x)-adduktor(abs(x), y, z)
    assert yeni.min() > 1.0
    P[izin, 0] = np.sign(x)*yeni*.001
    dosya = 'y/ay4.npz'
    if ust_kemer:
        kemer(ilk, P)
        izin |= (abs(X) < .05) & (Y > -.095) & (Y < .035) & (Z > .90) & (Z < 1.)
        dosya = 'y/ay4_kemer.npz'

    # Kapanan tavanı değil, iki ayrı iç duvarı ölç.
    duvar = (P[:, 2] > .74) & (P[:, 2] < (.960 if ust_kemer else .920))
    aralik = 2*abs(P[duvar, 0]).min()*1000
    assert aralik >= 2 and P[:, 2].min() == Z.min()
    assert np.array_equal(P[~izin], ilk[~izin])
    print(f'İç duvarlar arası en az {aralik:.2f} mm')
    kaydet(dosya, ilk, N, P, izin)


if __name__ == '__main__':
    secim = argparse.ArgumentParser(description=__doc__)
    secim.add_argument('--kemer', action='store_true',
                       help='Üst sınırı yalnız kemerde 1,000 m yapar. Ayrı dosyaya yazar.')
    yaz(secim.parse_args().kemer)
