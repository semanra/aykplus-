"""python sekil3.py  ->  y/a3_orta.npz
Yoğun ağ ve sabit kameralar için bash bak.sh a3_orta orta.
"""
import numpy as np
from sekil import ROOT, Ag, gauss, sm, unit


def genislet(a):
    """Yük alan yan yüzü genişlet, ön tarafta uyluğa doğru söndür."""
    x, y, z = a.orig.T
    r = abs(x)
    yan = sm(64, 151, r) * sm(-193, -89, y) * sm(191, 118, z)
    ic = sm(75, 130, z) * sm(-48, -99, y)
    yan *= 1-ic*(1-sm(128, 160, r))
    alan = (16.6 * gauss((z-57, 52), (y+64, 78))
            + 6.4 * gauss((z-130, 33), (y+64, 31)))
    alan *= yan * sm(21, 54, z)
    # Uylukla yan kalçanın neredeyse temas ettiği kıvrımda iki
    # yüzün ortak dış normalini al. Karşılıklı yüzleri sıkıştırma.
    ortak = sm(69, 113, z) * sm(-42, -90, y) * sm(-162, -113, y)
    dis = np.column_stack((np.sign(x), 0*x, 0*x))
    for _ in range(18):
        n = unit(a.blur(a.normal(), 10))
        n = unit(n + ortak[:, None]*(dis-n))
        lap = np.sum(n*(a.L@a.P-a.P), axis=1)
        d = alan/18 + .35*lap*sm(0, 4, alan)*(1-ortak)
        d *= a.yan_mask * sm(18.9, 28, a.P[:, 2] + n[:, 2]*a.h)
        a.P += n*d[:, None]


def oturt(a):
    """Arka çıkıntıyı azalt, yükü aşağıya ve geniş bir tabana yay."""
    n = unit(a.blur(a.normal(), 5))
    x, y, z = (a.P + n*a.taban_h[:, None]).T
    r = abs(x)
    w = a.mask * sm(-205, -132, y) * sm(104+45*sm(-83, -31, y), 69, z)
    # Oturma kemikleri altındaki eti yere yaklaştır. Üstteki çıkıntıyı
    # geri alırken orta yarığı ve iki yanın en geniş yerini koru.
    alt = 10.5*np.exp(-(z-18)/19)*sm(6, 47, r)*sm(183, 129, r)
    arka = 3.3*gauss((z-83, 43), (y-12, 34))*sm(13, 64, r)
    pay = z-19.18
    # Taban ile yuvarlanan kenar arasında yumuşak minimum.
    d = -2.2*np.logaddexp(-(alt-arka)/2.2, -pay/2.2)
    for _ in range(16):
        n = unit(a.blur(a.normal(), 5))
        lap = np.sum(n*(a.L@a.P-a.P), axis=1)
        adim = w*(d/16 + .26*lap*sm(22, 44, z))
        a.P += n*adim[:, None]


def yap():
    with np.load(ROOT/'y/a2_orta.npz') as src:
        data = dict(src)
    a = Ag(data)
    a.yan_mask = data['R'][a.ids] * sm(1157, 1080, a.V[:, 2])
    h = np.load(ROOT/'temel63/p_orta_h.npy', mmap_mode='r')[0, a.dense]
    a.h = a.blur(h.astype(float), 5)
    a.taban_h = a.blur(np.maximum(h.astype(float), 0), 2)
    genislet(a)
    oturt(a)

    degisti = (a.P != a.orig).any(axis=1)
    j = a.ids[degisti]
    assert np.isfinite(a.P).all() and np.all(data['R'][j] > 0)
    assert np.min(a.P[degisti, 2]) >= 18
    yeni = a.P[degisti]/1000
    data['u'][j] += yeni-data['Y'][j]
    data['Y'][j] = yeni
    np.savez(ROOT/'y/a3_orta.npz', **data)
    print(len(j), 'köşe, en büyük fark (mm)', np.linalg.norm(a.P-a.orig, axis=1).max())


if __name__ == '__main__':
    yap()
