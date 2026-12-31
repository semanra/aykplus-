"""Yalnız dizler yukarıda, iki yan kıvrım. Tüm uzunluklar mm.

Kasık denemeleri görünür izi artırdı. Orada a3 korunur.
python sekil4.py
python uygula.py y/a4_orta.npz orta y/B_a4_orta.npz
bash obak.sh a4o y/B_a4_orta.npz
python denetim.py orta T0_orta.npz y/B_a4_orta.npz
"""
import numpy as np
from scipy.sparse import eye, diags
from scipy.sparse.linalg import spsolve
from sekil3 import ROOT, Ag, sm


def ger(a, w, boy, gerilim):
    """Sabit çevrede eşit komşulu Laplace ve iki kat Laplace enerjisi.

    Konumları çöz, sonra yalnız serbest köşelerin farkını al. Çevrenin
    hemen dışındaki Laplace satırları da eğim sürekliliğini sağlar.
    """
    serbest = np.flatnonzero(w > 1.e-4)
    L = eye(len(w), format='csr') - a.L
    H = L.T @ L + gerilim * (L + L.T) * .5
    satir = H.tocsr()[serbest]
    koru = 1 / (16 * (boy * w[serbest])**4)
    A = satir[:, serbest] + diags(koru)
    a.P[serbest] -= spsolve(A.tocsc(), satir @ a.P)


def yan(a):
    x, y, z = a.orig.T
    # Sadece iki tepenin arasını serbest bırak. Ön-arka doğrultuda
    # ters dönmüş sıraları aç, düşeydeki yükseklikleri koru.
    w = (sm(90, 113, z) * sm(183, 132, z) * sm(101, 142, abs(x))
         * sm(-123, -101, y) * sm(-67, -89, y) * a.mask)
    ger(a, w, 4.2, .036)
    a.P[:, 2] = z
    # Dışarı bakan iki dudağın arasındaki taban, yükseklikle
    # birlikte derinleşir. Yanlara doğru türevi sürekli geçiş.
    r = abs(x)
    v = a.P[:, 1] + 97 - .08*(z-110)
    taban = 184.6 - .012*(z-99)**2 - .004*v*v - .14*v
    yaricap = 2.8
    dolgu = yaricap * np.logaddexp(0, (taban-r)/yaricap)
    agirlik = (sm(90, 112, z) * sm(181, 146, z) * sm(110, 146, r)
               * sm(-124, -101, y) * sm(-69, -91, y) * a.mask)
    a.P[:, 0] = x + np.sign(x)*agirlik*dolgu
    ger(a, w, 1.65, .004)


def yap():
    with np.load(ROOT / 'y/a3_orta.npz') as src:
        data = dict(src)
    a = Ag(data)
    yan(a)
    degisti = (a.P != a.orig).any(axis=1)
    j = a.ids[degisti]
    assert np.isfinite(a.P).all() and np.all(data['R'][j] > 0)
    assert (abs(a.orig[degisti, 0]) > 101).all()
    assert a.P[degisti, 2].min() > 80.
    yeni = a.P[degisti] / 1000
    data['u'][j] += yeni - data['Y'][j]
    data['Y'][j] = yeni
    np.savez(ROOT / 'y/a4_orta.npz', **data)
    print(len(j), 'köşe, en büyük fark (mm)', np.linalg.norm(a.P-a.orig, axis=1).max())


if __name__ == '__main__':
    yap()
