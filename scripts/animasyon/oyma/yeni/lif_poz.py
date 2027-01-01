"""python lif_poz.py durus.npz cikti.npz [lif.npz]
s, komşu iki phi izoçizgisinin yüzeydeki uzaklık oranıdır. Demet
ve ince lif aynı fazı kullandığından iki katman için de tek s yeter.
Yalnız o duruşun P,N verisini okur, duruşu değiştirmez.
"""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from lif_alan import bolgeler, ucgenler, geometri, turev, norm


def uzaklik_orani(p, q, t, phi):
    # Kayma da varsa bir kenarı takip etmek yanlış olur. Yüzeye
    # taşınan kovektörün ters normu eşfaz çizgilerinin dik aralığıdır.
    a,_,g = geometri(p,t)
    ilk = norm(turev(g,t,phi))
    _,_,g = geometri(q,t)
    son = norm(turev(g,t,phi))
    iyi = (ilk>.15)&(ilk<2.5)&(son>1.e-6)
    return a*iyi, np.clip(ilk/np.maximum(son,1.e-6),.15,7.)


def yuzey_ort(p, alan, toplam):
    # Dinlenmedeki sık yüzeyi 3 mm hücrelere alan ağırlığıyla topla.
    # Aynı çekirdek paya ve paydaya uygulanır (FWHM 23.5 mm).
    # Karşı bacak, kol ve gövde temaslarında gruplar ayrı tutulur.
    xyz = ((p-p.min(0))/3).T
    hucre = np.rint(xyz).astype(int)
    boyut = tuple(hucre.max(1)+2)
    i = np.ravel_multi_index(hucre,boyut)
    def suz(v):
        grid = np.bincount(i,v,minlength=np.prod(boyut)).reshape(boyut)
        gaussian_filter(grid,10/3,output=grid,mode='constant',truncate=3)
        return map_coordinates(grid,xyz,order=1,mode='nearest')
    a = suz(alan)
    return np.divide(suz(toplam),a,out=np.ones_like(a),where=a>1.e-8)


def hesapla(durus, cikti, lif='lif.npz'):
    d,k,f = np.load('B_din.npz'),np.load(durus),np.load(lif)
    # Bölge eşiklerinde lif_alan ile aynı hassasiyette çalış.
    p = d['P'].astype(float)*1000
    b = bolgeler(p)
    t = ucgenler(d['Q'],b)
    phi = f['phi']
    P,N = k['P'],k['N']
    if phi.shape!=(len(p),) or P.shape!=p.shape or N.shape!=p.shape:
        raise ValueError('Köşe sayıları uyuşmuyor')
    # Dinlenmede phi, B_din üzerinde tanımlı. Çizimdeki kabartmayı
    # yalnız hedef yüzeyde hesaba kat (cok.py ile aynı koordinatlar).
    q = (P+N*(np.load('w5_s_h.npy')[0].astype('f4')*.001)[:,None])*1000
    alan = np.zeros(len(p))
    toplam = np.zeros(len(p))
    for start in range(0,len(t),180000):
        u = t[start:start+180000]
        a,r = uzaklik_orani(p,q,u,phi)
        for v,w in ((alan,a),(toplam,a*r)):
            v += np.bincount(u.ravel(),np.repeat(w,3),minlength=len(p))
    s = np.ones(len(p),'f4')
    m = abs(b)
    grup = np.sign(b)*np.select([(m>=2)&(m<=9), ((m>=18)&(m<=32))|(m==34)], [1,2],3)
    for j in (-3,-2,-1,1,2,3):
        i = (grup==j)&(alan>0)
        if i.any():
            s[i] = yuzey_ort(p[i],alan[i],toplam[i])
    assert np.isfinite(s).all()
    np.savez_compressed(cikti,s=s)
    for j in (5,6,7,15,18,19,20,21,22,23,24,25,26,27,28,29,30,34):
        print(j,np.round(np.percentile(s[(m==j)&(alan>0)],[1,50,95,99,100]),2))


if __name__=='__main__':
    hesapla(*sys.argv[1:])
