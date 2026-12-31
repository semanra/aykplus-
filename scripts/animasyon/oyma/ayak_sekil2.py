"""python ayak_sekil2.py  |  T0_ayakta -> ayak_sekil -> y/ay2.npz"""
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

import ayak_sekil
from ayakyaz import S, _Q, normal, sm


def profil(t, dugum, deger):
    return PchipInterpolator(dugum, deger)(np.clip(t, dugum[0], dugum[-1]))


def duzelt(ayak):
    # Her ayakta x dışa, s parmaklara, u dış kenara doğru. Birim mm.
    x, y, z = (ayak * 1000).T
    si = .195
    co = np.sqrt(1 - si**2)
    s = (x-125)*si + (30-y)*co
    u = (x-125)*co + (y-30)*si
    X = x.copy()
    Z = z.copy()

    # Yük altında topuğun alt kesitlerini sıkıştır. Arka kıvrım ve
    # kemer başlangıcında etkiyi azalt, ortada z=6 sabit kalsın.
    topuk = sm(-9, 22, y) * sm(72, 36, y)
    sikisma = CubicSpline([6, 10, 13, 16, 19, 24, 32, 42],
                          [0, 3.3, 5.5, 6.76, 6.98, 5.45, 2.4, 0],
                          bc_type=((1, .84), (1, 0.)))
    Z -= topuk * sikisma(np.clip(z, 6, 42))

    # Dış taban. İnce yük şeridi topuğun önünde başlar ve beşinci
    # tarak başında söner. İç kemerin altını yerinde bırak.
    inis = profil(s, [5, 12, 25, 35, 50, 66, 80, 95, 110, 126, 140, 146],
                     [0, 0, 1.05, 4.3, 7.1, 8.65, 8.05, 6.25, 4, 1.05, 0, 0])
    serit = sm(-7, 24 + .14*(s-50), u) * sm(55, 18, z)
    Z -= inis * serit * sm(-100, -83, y)
    # Dış yandaki yatay sırtı kesitin üst kısmına yedir.
    yan = sm(17, 35, u) * sm(-93, -47, y) * sm(54, 17, y)
    X += yan * profil(z, [7, 12, 23, 27, 39, 53, 62],
                         [0, -.35, -1.85, -1.5, .4, 0, 0])

    # İçte topuk yastığının üst kenarından bileğe kesintisiz geçiş.
    ic = sm(120, 93, x) * sm(-12, 18, y) * sm(82, 44, y)
    X += ic * ayak_sekil.egri(z, [7, 24, 37, 44, 54, 67, 80, 94],
                                 [0, .95, 2.7, 2.25, -.85, -3.95, -1.42, 0])
    # Üst yastığın enini koru.
    karsi = sm(131, 153, x) * sm(6, 37, y) * sm(77, 46, y)
    X += 1.16 * karsi * sm(12, 37, z) * sm(61, 45, z)

    # Dış bilek kemiğinin tepesini hafifçe aşağı ve dışa taşı.
    dis = sm(130, 155, x) * sm(42, 62, z) * sm(119, 92, z)
    kemik = dis * np.exp(-((y-22+.16*(z-77))/16)**2 - ((z-77)/18)**2)
    X += 2.5 * kemik
    Z -= 2.6 * kemik
    return np.column_stack((X, y, Z)) * .001


def yaz():
    # İlk turun dosyası yoksa aynı betikle T0'dan üret.
    kaynak = Path('y/ay_son.npz')
    kaynak.parent.mkdir(exist_ok=True)
    if not kaynak.exists():
        ayak_sekil.yaz('ay_son')
    with np.load(kaynak) as veri:
        P, N = veri['P'], veri['N']
    ilk = P.copy()
    for yon in (np.ones(3), S):
        m = (P[:, 0] * yon[0] > 0) & (P[:, 2] < .12)
        P[m] = duzelt(P[m] * yon) * yon
    assert P[:, 2].min() >= np.float32(.006)
    degisen = (P != ilk).any(axis=1)
    bolge = np.unique(_Q[degisen[_Q].any(axis=1)])
    n = normal(P.astype(float))[bolge]
    N[bolge] = n * np.sign((n * N[bolge]).sum())
    np.savez('y/ay2.npz', P=P, N=N)


if __name__ == '__main__':
    yaz()
