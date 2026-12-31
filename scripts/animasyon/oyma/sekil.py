"""python sekil.py ile y/op_{bas,orta}.npz dosyalarından y/a_{bas,orta}.npz üretir.

Y ve u metre cinsinden saklanır. Sabit bölgeler ve yardımcı alanlar kopyalanır.
Yoğun ağa uygulama ve sabit kameralar için ayrıca
    bash bak.sh a_bas bas
    bash bak.sh a_orta orta
"""
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parent

def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def gauss(*pairs):
    return np.exp(-.5*sum((d/s)**2 for d,s in pairs))

def unit(v):
    return v/np.maximum(1.e-12,np.linalg.norm(v,axis=1,keepdims=True))

class Ag:
    """Serbest bölgeyi dört komşuluk halkası ile al. Harekete R ile sınır koy."""
    def __init__(self,data):
        f=data['f4']
        r=data['R']
        for _ in range(4):
            f0=f[(r[f]>0).any(1)]
            r=r.copy()
            r[f0]=1
        ids,q=np.unique(f0,return_inverse=True)
        self.ids=ids
        self.dense=data['ids'][ids]
        self.q=q.reshape(-1,4)
        self.P=data['Y'][ids]*1000.
        self.orig=self.P.copy()
        with np.load(ROOT/'D_0_B.npz') as din:
            self.V=din['P'][self.dense].astype(float)*1000
        _,Y,Z=self.V.T
        self.mask=data['R'][ids]*sm(1130,1070,Z)*sm(747,808,Z)
        a=self.q.ravel()
        b=np.roll(self.q,-1,axis=1).ravel()
        L=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(ids),)*2)
        L=L+L.T
        self.L=L.multiply(1./np.asarray(L.sum(axis=1))).tocsr()
        self.sign=1
        # Yönü oturuştan bağımsız olarak dinlenme ağında belirle.
        self.sign=np.sign(np.sum(self.normal(self.V)[Y>65,1]))
    def normal(self,p=None):
        if p is None:
            p=self.P
        i,j,k,l=self.q.T
        a=np.cross(p[k]-p[i],p[l]-p[j])
        n=np.stack([np.bincount(self.q.ravel(),np.repeat(c,4),len(p)) for c in a.T],1)
        return self.sign*unit(n)
    def blur(self,v,steps):
        for _ in range(steps):
            v=.35*v+.65*(self.L@v)
        return v
    def push(self,field,n=10,blur=4,fair=.28):
        # Uzun hareketlerde her küçük adımda normali yeniden hesapla.
        for _ in range(n):
            N=unit(self.blur(self.normal(),blur))
            a=field(*self.P.T)
            w=sm(.01,3,abs(a))
            lap=np.sum((self.L@self.P-self.P)*N,axis=1)
            d=self.mask*(a/n+fair*w*lap)
            # Temasın içini koru, yere yaklaşırken düşey adımı azalt.
            z=self.P[:,2]
            d*=sm(24,53,z)
            self.P+=d[:,None]*N

def bas(ag):
    X=ag.V[:,0]
    # 90/90. Sağ iç alt kenarı aşağı ve merkeze, yük alan tarafı yana yay.
    def taban(x,y,z):
        sag=sm(0,-23,X)
        ic=gauss((x+52,42),(z-44,32),(y-1,65))
        dis=gauss((x+140,49),(z-66,44),(y+12,68))
        sol=gauss((x-100,38),(z-63,41),(y-3,53))
        return sm(-110,-50,y)*(sag*(24*ic+6*dis)+sm(9,54,X)*sm(-39,7,y)*10*sol)
    ag.push(taban,n=16)
    gecis(ag)
    uyluk(ag)
    sagyan(ag)

def sagyan(ag):
    # Sağda yalnız kalça kemiğinin altındaki çukur.
    def yan(x,y,z):
        return (sm(-100,-145,x)*sm(-179,-124,y)*sm(219,180,z)
                *gauss((x+165,40),(y+76,44),(z-160+.21*(y+76),28))*7.8)
    ag.push(yan,n=8,blur=9,fair=.44)

def gecis(ag):
    # Sol yan kalçada, geniş ölçekteki normal boyunca sığ bir geçiş.
    X=ag.V[:,0]
    x,y,z=ag.P.T
    t=.766*x-.643*y
    r=.643*x+.766*y
    bolge=(sm(42,90,t)*sm(213,159,t)*sm(-15,22,r)*sm(162,112,z)
           *sm(10,43,z)*sm(98,138,X)*ag.mask)
    hedef=72+.04*(t-120)-.0047*(z-93)**2
    # Kıvrımın iki yamacına ortak dış normal. Derinliği monoton dönüştür.
    d=.88*7*np.logaddexp(0,(hedef-r)/7)
    ag.P+=(bolge*d)[:,None]*unit(np.array([[.643,.766,0.]]))

def uyluk(ag):
    # Uyluk boyunca kesitleri yuvarla. Sabit rölyefin yüksekliğini hesaba kat.
    X,_,Z=ag.V.T
    x,y,z=ag.P.T
    h=ag.blur(np.load(ROOT/'temel63/p_bas_h.npy')[0,ag.dense].astype(float),6)
    bolge=(ag.mask*sm(94,134,x)*sm(52,118,z)*sm(1043,990,Z)
           *sm(763,828,Z)*sm(-305,-228,y))
    duzelt(ag,bolge,h,43,(Z<1025)&(X>0)&(z>48))

def duzelt(ag,bolge,h,sigma,sec):
    # Yerel teğet düzlemde ikinci derece yüzey uydur. Aynı tarafa bakan
    # komşuları kullan ve yalnız normal doğrultusundaki farkı uygula.
    N=unit(ag.blur(ag.normal(),10))
    P=ag.P+N*h[:,None]
    idx=np.flatnonzero(sec)
    agac=cKDTree(P[idx])
    d=np.zeros(len(P))
    for i in np.flatnonzero(bolge>0):
        j=idx[agac.query_ball_point(P[i],2.6*sigma)]
        if len(j)<25: continue
        v=(P[j]-P[i])/sigma
        n=N[i]
        a=np.cross(n,[0,1,0] if abs(n[1])<.8 else [1,0,0])
        a/=np.linalg.norm(a)
        u=v@a
        w=v@np.cross(n,a)
        B=np.column_stack((np.ones(len(j)),u,w,u*u,w*w,u*w))
        wt=np.exp(-.5*(v*v).sum(1))*sm(.08,.72,N[j]@n)
        T=B.T*wt
        d[i]=sigma*np.linalg.solve(T@B+.002*np.eye(6),T@(v@n))[0]
    ag.P+=(bolge*d)[:,None]*N

def orta(ag):
    oturus(ag)
    kasik(ag)

def kasik(ag):
    # Ön yüzeyin derinlik farkını azalt, iki yandaki kıvrımı yumuşat.
    x,y,z=ag.P.T
    w=ag.mask*sm(92,42,abs(x))*sm(52,91,z)*sm(193,140,z)*sm(106,158,-y)
    for _ in range(58):
        ag.P+=.55*w[:,None]*(ag.L@ag.P-ag.P)

def oturus(ag):
    # Dizler kalkıkken her iki yana yük yayılır. Alt temas yüzeyi sabit.
    def taban(x,y,z):
        return (sm(65,120,abs(x))*sm(-136,-78,y)*sm(149,102,z)*sm(30,50,z)
                *gauss((abs(x)-148,55),(y+53,61),(z-78,55))*13.5)
    ag.push(taban,n=13,blur=8,fair=.32)

def yap(poz):
    with np.load(ROOT/'y'/f'op_{poz}.npz') as src:
        data=dict(src)
    ag=Ag(data)
    {'bas':bas,'orta':orta}[poz](ag)
    degisti=(ag.P!=ag.orig).any(1)
    j=ag.ids[degisti]
    assert (data['R'][j]>0).all()
    new=ag.P[degisti]/1000
    assert np.isfinite(new).all()
    data['u'][j]+=new-data['Y'][j]
    data['Y'][j]=new
    np.savez(ROOT/'y'/f'a_{poz}.npz',**data)
    print(poz,len(j),'köşe, maksimum mm',np.linalg.norm(ag.P-ag.orig,axis=1).max())

if __name__=='__main__':
    for poz in ('bas','orta'):
        yap(poz)
