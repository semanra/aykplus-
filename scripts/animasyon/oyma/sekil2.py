"""python sekil2.py ile y/a_{bas,orta}.npz -> y/a2_{bas,orta}.npz.

İlk turdaki sekil.py'nin komşuluk ve normal hesaplarını kullanır.
Tam çözünürlük ve sabit kameralar için bash bak.sh a2_bas bas
ve bash bak.sh a2_orta orta çalıştırılır.
"""
import sys
import numpy as np
from sekil import ROOT, Ag, unit, sm, gauss, duzelt


def oturt(a):
    """Sağ tabanın altına hacim ver. Yüzey yüksekliği için pay bırak."""
    x,y,z = a.orig.T
    X = a.V[:,0]
    bolge = a.mask*sm(-128,-56,y)*sm(-217,-139,x)*sm(-27,-61,x)*sm(-3,-20,X)
    basinc = bolge*sm(144,65,z)*16.6*np.exp(-np.maximum(z-34,0)/29)
    for _ in range(20):
        N = unit(a.blur(a.normal(),6))
        lap = ((a.L@a.P-a.P)*N).sum(1)
        kalan = a.P[:,2]-19.1-np.maximum(0,-N[:,2]*a.h)
        d = (basinc/20 + .44*lap*sm(0,2,basinc))*sm(0,3,kalan)
        a.P += N*d[:,None]


def yay(a):
    """Alt kalçayı geniş bir alanda yana ve arkaya yay."""
    x,y,z = a.P.copy().T
    X = a.V[:,0]
    sol = sm(4,64,X)*sm(-94,-24,y)*sm(244,148,x)
    sag = sm(-3,-32,X)*sm(-136,-46,y)*sm(-236,-180,x)
    yan = (sol*gauss((x-125,55),(y+9,61)) +
           sag*gauss((x+167,55),(y+26,65)))
    arka = (sol*gauss((x-33,65),(y-47,45)) +
            sag*gauss((x+84,61),(y-35,42)))
    kuvvet = (14*yan*gauss((z-85,79)) + 6.5*arka*gauss((z-64,55)))
    kuvvet *= sm(213,140,z)*sm(21,54,z)
    # Sıkışan iki yaprağın birbirine girmemesi için yan kalçada
    # kıvrımın orta normalini kullan. Tabana doğru tekrar yüzeyi izle.
    w = sm(80,136,x)*sm(21,70,z)*sm(38,-22,y)
    dis = np.array([.643,.766,0.])
    for _ in range(16):
        N = unit(a.blur(a.normal(),10))
        N = unit(N*(1-w[:,None])+dis*w[:,None])
        lap = ((a.L@a.P-a.P)*N).sum(1)
        d = a.mask*(kuvvet/16+.32*lap*sm(0,3,kuvvet)*(1-w))
        d *= sm(22,47,a.P[:,2])
        a.P += N*d[:,None]


def sol_gecis(a):
    """Sol uyluğu kesen kısa izleri ortak normal boyunca sığlaştır."""
    x,y,z = a.P.copy().T
    t = .766*x-.643*y
    r = .643*x+.766*y
    w = (a.mask*sm(46,97,t)*sm(230,162,t)*sm(4,47,r)
         *sm(20,47,z)*sm(128,75,z)*sm(90,129,a.V[:,0]))
    hedef = 92-.0048*(z-87)**2-.038*(t-136)
    d = 4*np.logaddexp(0,(hedef-r-a.h)/4)
    a.P += (.51*w*d)[:,None]*np.array([.643,.766,0.])
    # Alt köşenin keskin dönüşünü komşu kesitlerle eşleştir.
    w = a.mask*sm(47,97,t)*sm(203,143,t)*sm(20,57,r)*sm(20,36,z)*sm(96,51,z)
    for _ in range(24):
        N = unit(a.blur(a.normal(),5))
        lap = ((a.L@a.P-a.P)*N).sum(1)
        a.P += (.55*w*lap)[:,None]*N


def on_kivrim(a):
    """Öndeki bacağın kökünde kasık çizgisinin iki yamacını yumuşat."""
    x,y,z = a.P.copy().T
    X,Y,Z = a.V.T
    w = (a.mask*sm(9,57,x)*sm(195,127,x)*sm(-67,-126,y)
         *sm(215,165,z)*sm(63,106,z)*sm(839,913,Z)*sm(42,-17,Y))
    # Sıkışmış halkaları açarken sabit rölyefin ince sırtlarını hesaba kat.
    for _ in range(82):
        a.P += (.53*w)[:,None]*(a.L@a.P-a.P)
    N = unit(a.blur(a.normal(),4))
    a.P += (.94*w*(a.blur(a.h,38)-a.h))[:,None]*N


def koseler(a):
    """İki yandaki alt köşenin eğriliğini komşu kesitlerle eşleştir."""
    x,y,z = a.P.copy().T
    w = (a.mask*sm(79,135,abs(x))*sm(-176,-108,y)
         *sm(28,48,z)*sm(132,84,z))
    duzelt(a,w,a.h,33,(z<194)&(abs(x)>55))
    # Yüzey uydurmanın daralttığı genişliği köşenin üstüne yay.
    N = unit(a.blur(a.normal(),8))
    a.P += (w*gauss((z-85,30))*3.4)[:,None]*N


def yap(poz):
    with np.load(ROOT/'y'/f'a_{poz}.npz') as src:
        data = dict(src)
    a = Ag(data)
    h = np.load(ROOT/'temel63'/f'p_{poz}_h.npy',mmap_mode='r')[0,a.dense]
    a.h = a.blur(h.astype(float),5)
    if poz == 'bas':
        oturt(a)
        yay(a)
        sol_gecis(a)
        on_kivrim(a)
    elif poz == 'orta':
        koseler(a)
    else:
        raise ValueError(poz)
    degisti = np.any(a.P != a.orig,axis=1)
    j = a.ids[degisti]
    assert np.all(data['R'][j]>0) and np.isfinite(a.P).all()
    assert np.all(a.P[degisti,2] >= 18.)
    yeni = a.P[degisti]/1000
    data['u'][j] += yeni-data['Y'][j]
    data['Y'][j] = yeni
    np.savez(ROOT/'y'/f'a2_{poz}.npz',**data)
    print(poz,len(j),'köşe, maksimum mm',np.linalg.norm(a.P-a.orig,axis=1).max())


if __name__ == '__main__':
    for poz in sys.argv[1:] or ('bas','orta'):
        yap(poz)
