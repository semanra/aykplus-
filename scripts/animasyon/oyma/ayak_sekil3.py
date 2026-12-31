"""P0_ayakta.npz -> y/ay3.npz. Proje dizininde python ayak_sekil3.py."""
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline


def sm(a, b, t):
    r = np.clip((t-a)/(b-a), 0, 1)
    return r**3*(10+r*(-15+6*r))


def gauss(t, r):
    return np.exp(-(t/r)**2)


def kaydet(dosya, eski, N, P, izin):
    """Değişen yüzlerin köşelerinde, komşu yüzleri de katarak normal hesabı."""
    m = (eski != P).any(1)
    assert np.isfinite(P).all() and not m[~izin].any()
    Q = np.load('B_din.npz')['Q']
    halka = np.zeros(len(P), bool)
    halka[Q[m[Q].any(1)]] = True
    assert not halka[~izin].any()
    q = Q[halka[Q].any(1)]
    i, j = np.unique(q.ravel(), return_inverse=True)
    j = j.reshape(q.shape)
    a, b, c, d = P[i].astype(float)[j.T]
    v = np.cross(c-a, d-b)
    n = np.stack([np.bincount(j.ravel(), w.repeat(4)) for w in v.T], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
    n *= np.sign((n*N[i]).sum())
    N = N.copy()
    N[i[halka[i]]] = n[halka[i]]
    Path(dosya).parent.mkdir(exist_ok=True)
    np.savez(dosya, P=P, N=N)
    print(dosya, 'köşe', m.sum(), 'en büyük kayma (mm)',
          round(float(np.linalg.norm(P[m]-eski[m], axis=1).max())*1000, 3))


def topuk(x, y, z):
    # Yük alanının çevresinde ilerleyen eğik koordinat. Düz tabanda da
    # dik yanakta da tek değerli. Yönler taban elipsinin yarıçapları.
    u = (x - 125 + .105*(y-32))/(24.2 + 3.1*sm(101, 150, x))
    v = (y-30)/27.2
    r = np.hypot(u, v)
    t = z + 13*(r-1)
    w = sm(-7, 20, y) * sm(42, 35, z) * sm(.35, .76, r)
    # Temasın iç ucundan başlayıp yastığın en geniş kesitine teğet bağla.
    def profil(deger):
        a = [-6, 2, 6, 10, 15, 21, 27, 34, 41, 50]
        return w*CubicSpline(a, deger, bc_type='clamped')(np.clip(t, a[0], a[-1]))

    dr = profil([0, -.29, -.41, -.09, 1.02, 1.84, 1.87, 1.19, .37, 0])
    dz = profil([0, .18, .36, .19, -.44, -.94, -.89, -.49, -.14, 0])
    # Geniş kesiti yastığın üst yarısına yay. Temas yüzü ile arka uç sabit.
    en = sm(9, 28, z)*sm(78, 52, z)*sm(-16, 14, y)*gauss(z-41, 21)
    dx = en*(2.09*sm(126, 154, x)*gauss(y-43, 31)
             - .51*sm(119, 95, x)*gauss(y-31, 19))
    # İç yandaki teğet değişimini yay. Arka kesitlerin merkezini,
    # Aşil ile yerdeki yük merkezi arasında aynı eğimde tut.
    dx -= (sm(124, 96, x)*sm(1, 24, y)*sm(72, 49, y)*sm(13, 26, z)
           *sm(67, 50, z)*.61*gauss(z-36, 12))
    dx += sm(33, 66, y)*sm(5, 15, z)*sm(86, 61, z)*(
        .86*gauss(z-14, 12)-.78*gauss(z-43, 17))
    return dx + dr*u/np.maximum(.5, r), dr*v/np.maximum(.5, r), dz


def bilek(x, y, z):
    # Arkadaki topuk kabarıklığının iç kenarını incelt. Önden bakınca
    # daha yukarıdaki medial malleol tek başına silüet versin.
    ic = sm(119, 97, x)*sm(-16, 17, y)*sm(21, 39, z)*sm(91, 70, z)
    dx = ic*(4.05*gauss(y-64, 23)*gauss(z-44, 17)
             + 1.65*gauss(y-30, 30)*gauss(z-57, 21))
    # Dış malleol ile Aşil arasındaki çukuru kesite yaklaşık dik doldur.
    # Baldırda geriye, kemik altında hafif öne doğru yayılsın.
    dis = sm(115, 133, x)*sm(10, 34, y)*sm(32, 67, z)*sm(199, 132, z)
    d = .8*(y-47) - .6*(x-141) - 5 - 9*sm(65, 119, z)
    dolgu = dis*gauss(d, 15+6*gauss(z-62, 18))*(
        2.84*gauss(z-105, 59)+1.08*gauss(z-67, 17))
    # Kemiğin arka dudağını alıp alt ucu çapraz bir kavisle kapat.
    dudak = (sm(127, 151, x)*sm(44, 69, z)*sm(175, 128, z)
             *gauss(y-34-.08*(z-79), 10)*gauss(z-87, 49))
    return dx + .84*dolgu - .87*dudak, .54*dolgu*sm(82, 65, y)


def yaz():
    with np.load('P0_ayakta.npz') as f:
        ilk, N = f['P'], f['N']
    P = ilk.copy()
    izin = ilk[:, 2] < .24
    # ayna.npy bazı köşeleri birden fazla kez eşliyor. İki ayağı aynı
    # yerel koordinatlara taşı, her köşeyi kendi konumundan işle.
    m = izin & (ilk[:, 1] > -.025) & (ilk[:, 2] < .205)
    x, y, z = ilk[m].astype(float).T*1000
    yon = np.sign(x)
    x = abs(x)
    dx, dy, dz = topuk(x, y, z)
    bx, by = bilek(x, y, z)
    P[m] = np.column_stack((yon*(x+dx+bx), y+dy+by, z+dz))*.001
    assert P[:, 2].min() == ilk[:, 2].min()
    kaydet('y/ay3.npz', ilk, N, P, izin)


if __name__ == '__main__':
    yaz()
