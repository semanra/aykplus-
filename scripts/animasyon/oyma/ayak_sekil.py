"""T0_ayakta.npz -> y/ay_son.npz. Çalıştırma: python ayak_sekil.py"""
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from ayakyaz import D, S, sm, normal, _Q, _N0


def egri(t, dugum, deger):
    return CubicSpline(dugum, deger, bc_type='clamped')(
        np.clip(t, dugum[0], dugum[-1]))


def sekil(ayak):
    # Her iki tarafta da x dışa, -y öne. Hesaplar mm.
    x, y, z = (1000 * ayak).T
    # Bilek (117,22) -> tarak (153,-114). Topuğun kayması
    # giderildikten sonra topuk-tarak doğrultusu yaklaşık 11 derece.
    sin_a = .195
    cos_a = np.sqrt(1-sin_a**2)
    s = (30-y)*cos_a + (x-149)*sin_a
    # Aşilden aşağıya her yatay kesitin merkez kaçıklığını düzelt.
    kayma = egri(z, [0, 14, 32, 55, 78, 100, 134],
                    [28, 26.8, 22.2, 14.4, 7.3, 2.5, 0])
    X = x - kayma * sm(139, 12, s)
    Y = y.copy()
    # İki yastığın bağımsız z referansı. Parmakların tamamı
    # ön yastıkla aynı katı ötelemeyi alır.
    taban = np.float32(.006).astype(float)*1000
    arka = taban - z[y>0].min()
    on = taban - z[y<-75].min()
    Z = z + (arka + (on-arka)*sm(0, -75, y))*sm(175, 52, z)
    # Topuk yastığının hacmi. Merkez hattını izleyen enine
    # kesitler, arka uçta ve tarakta doğal ölçüye açılır.
    s = (X-125)*sin_a + (30-Y)*cos_a
    u = (X-125)*cos_a + (Y-30)*sin_a
    dar = egri(s, [-63, -45, -24, 0, 24, 48, 65, 90, 115, 138],
                   [.05, .11, .177, .255, .323, .37, .35, .20, .048, 0])
    duzey = egri(Z, [6, 23, 42, 63, 79, 100, 120, 153],
                     [.47, .52, .72, 1, 1.02, .68, .28, 0])
    merkez = 22*sm(-10, 66, s)*sm(150, 65, s)*sm(111, 55, Z)
    # Y doğrultusunda arka ucu sabit tut.
    X -= (u-merkez)*dar*duzey/cos_a
    Z -= egri(Z, [6, 24, 50, 70, 100, 145], [0, 3.5, 11, 14, 8, 0])*sm(72, -28, s)
    # Boyuna kemer. İçte oyuk daha yüksek, dışta yere yakın
    # bir yük hattı kalıyor. İç tarak kenarını yaya yedir.
    u = (X-125)*cos_a + (Y-30)*sin_a
    s = (X-125)*sin_a + (30-Y)*cos_a
    ic = sm(42, -16, u)
    kemer = sm(5, 73, s)*sm(146, 73, s)
    X -= 10*np.exp(-((s-67)/35)**2)*sm(9,-32,u)*sm(150, 85, Z)*sm(144,105,s)
    Z += kemer*(4.3 + 10.8*ic)*sm(78, 18, Z)

    # Bilek. Aşilin iki yanındaki oluklar baldırda sönümlenir.
    def gauss(d, r):
        return np.exp(-(d/r)**2)
    b = sm(38, 75, Z)*sm(215, 155, Z)
    asil = 111 + 8*sm(143, 48, Z)
    yan = 1-gauss(X-asil, 13)
    Y -= sm(33, 70, y)*b*(4.5*gauss(Z-91, 27) + 6.5*yan)
    X -= b*sm(-44, 10, y)*(X-118)*(
        .105*gauss(Z-137, 43) + .10*sm(30, 63, y))
    # Dış çıkıntı arkaya ve aşağı, iç çıkıntı öne ve yukarı.
    dis_kemik = gauss(y-23+.19*(Z-78), 17)*gauss(Z-78, 20)
    ic_kemik = gauss(y-9-.14*(Z-94), 18)*gauss(Z-94, 19)
    X += sm(35,55,Z)*sm(183,135,Z)*(
        9*sm(125,155,X)*dis_kemik - 9.5*sm(117,90,X)*ic_kemik)

    # Dış taban şeridi ve sırt. Kirişleri birbirine göre
    # kaydırmadan, kemerin üstündeki kesitleri incelt.
    sirt = sm(8, 85, s)*sm(175, 101, s)*sm(-147, -111, y)
    yuk = sm(14+ic*16, 56+ic*20, Z)*sm(147, 98, Z)
    Z -= 8*sirt*yuk

    # Topuğun arkasındaki oval yastık. Üstte bileğe doğru
    # daralır, aşağıda sadece yan kenarlar yuvarlanır.
    arka_yan = sm(-12, 39, y)*sm(102, 81, Z)
    uzaklik = X - (124 - .09*(Z-18) - .10*(y-44))
    X += arka_yan*uzaklik/35*(
        1.6*gauss(Z-37, 14) - 3.4*gauss(Z-64, 15))
    Z += arka_yan*sm(6, 12, Z)*sm(42, 14, Z)*(
        2.9*sm(7, 31, uzaklik) + 1.1*sm(-9, -30, uzaklik))
    Y += sm(41, 82, y)*sm(88, 65, Z)*(
        1.4*gauss(Z-23, 13) + 1.4*(1-gauss(Z-51, 15)))
    return np.column_stack([X, Y, Z])*.001


def yaz(ad):
    # ayna.npy bire bir değil. Her sağ köşeyi kendi yansıtılmış
    # koordinatında işleyerek eşlemede kalan boşlukları önle.
    P = D.copy()
    for yon in (np.ones(3), S):
        m = (D[:, 0]*yon[0] > 0) & (D[:, 2] < .24)
        P[m] = sekil(D[m]*yon)*yon
    degisen = np.linalg.norm(P-D, axis=1) > 1e-7
    P[~degisen] = D[~degisen]
    P = P.astype('f4')
    assert P[:, 2].min() >= np.float32(.006)
    assert not np.any(degisen[D[:, 2] >= .23])
    bolge = np.unique(_Q[degisen[_Q].any(axis=1)])
    N = _N0.copy()
    n = normal(P.astype(float))[bolge]
    N[bolge] = n*np.sign((n*N[bolge]).sum())
    np.savez(f'y/{ad}.npz', P=P, N=N)
    print(ad, 'değişen köşe', degisen.sum())


if __name__ == '__main__':
    yaz(sys.argv[1] if len(sys.argv)>1 else 'ay_son')
