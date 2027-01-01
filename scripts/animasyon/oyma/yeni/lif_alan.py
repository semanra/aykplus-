"""python lif_alan.py [lif.npz]  •  B_din yüzeyinde milimetreyle lif koordinatları.
psi: kasın iki ucu arasında 0..1. phi: enine mesafe. ag: örtü × mürekkep.
aralik: ince lif adımı, demet adımı bunun üç katı. grad: |d phi|.
uzun: kas boyunca 0..1 boy koordinatı. demet: kanalın örtüsü.
Kaynak dörtgenler değişmez. Yalnız hesap sırasında üçgenlere ayrılır.
"""
import sys
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components, dijkstra
from tohum import KAS

# tohum.KAS sırası. Yerel x dışa, y arkaya, z yukarı. Başlangıçtan
# yapışmaya uzanan kiriş, iki uçtaki Dirichlet yaylarını seçer.
EKSEN = {
    1:(1,.25,.03), 2:(.6,.25,-1), 3:(.2,0,-1), 4:(.7,-.25,-1),
    5:(.42,0,-1), 6:(.4,0,-1), 7:(.42,0,-1), 8:(.48,-.3,-1), 9:(.48,-.3,-1),
    10:(1,.05,.55), 11:(.8,-.44,1), 12:(1,-.1,.25), 13:(0,0,1),
    14:(0,0,1), 15:(-.35,-.65,-1), 16:(.65,.65,-.38), 17:(-.25,0,-1),
    18:(1,-.44,-.84), 19:(.38,-.18,-1), 20:(.15,.26,-1),
    21:(0,.07,-1), 22:(0,-.23,-1), 23:(.24,0,-1), 24:(-.15,.25,-1),
    25:(.03,.19,-1), 26:(.11,-.12,-1), 27:(0,-.13,-1),
    28:(-.06,.12,-1), 29:(.09,.16,-1), 30:(0,.2,-1), 31:(-.1,0,-1),
    32:(-.08,0,-1), 33:(1,0,-.75), 34:(0,0,-1)
}
# Örtü, mm. 34 yalnız çalışma belleğindeki etiketsiz diz yaması.
AYAR = {5:(.55,3.45), 6:(.47,3.42), 7:(.54,3.53),
        15:(.79,3.34), 18:(.115,3.95), 19:(.96,3.23), 20:(.93,3.15),
        21:(1.,3.32), 22:(.98,3.55), 23:(1.,3.2), 24:(.96,3.04),
        25:(1.,3.18), 26:(.96,3.30), 27:(.94,3.26), 28:(.79,3.28),
        29:(.80,3.21), 30:(.52,3.38), 31:(.32,3.6), 32:(.39,3.52),
        34:(.64,4.)}
DEMET = {5:.66,6:.49,7:.64,15:.84,19:.96,20:.98,21:1.,22:1.,
         23:1.,24:.95,25:.98,26:1.,27:1.,28:.90,29:.91,30:.64,31:.38,32:.46}


def gec(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def birim(x):
    return x/np.maximum(norm(x), 1.e-10)[:, None]


def ucgenler(q, bolge):
    t = np.concatenate((q[:, [0,1,2]], q[:, [0,2,3]]))
    a,b,c = bolge[t].T
    return t[(a != 0) & (a == b) & (b == c)]


def geometri(p, t):
    a,b,c = p[t].transpose(1,0,2)
    n = np.cross(b-a, c-a)
    alan2 = np.maximum(norm(n), 1.e-10)
    n /= alan2[:,None]
    # Doğrusal şekil fonksiyonlarının üç yüzey gradyanı
    g = np.cross(n[:,None,:], np.stack((c-b,a-c,b-a),axis=1))/alan2[:,None,None]
    return alan2*.5, n, g


def turev(g, t, u):
    return np.einsum('ijk,ij->ik', g, u[t])


def cozum(p, t, kenar, no, yan, yd, yg):
    n = len(p)
    alan, normal, g = geometri(p,t)
    ij = (t.repeat(3,axis=1).ravel(), np.tile(t,(1,3)).ravel())
    def mat(v):
        return sp.coo_matrix((v.ravel(),ij),shape=(n,n)).tocsc()
    def toplam(v):
        return np.bincount(t.ravel(),v.ravel(),minlength=n)
    def agir(v):
        return toplam(np.repeat(v,3))
    kutle = agir(alan)/3
    L = mat(alan[:,None,None]*(g @ g.transpose(0,2,1)))
    # 1. Laplace-Beltrami. Yan sınırda doğal (sıfır akı) koşulu.
    eksen = birim(np.array([EKSEN[no]])*[yan,1,1])[0]
    u = p @ eksen
    lo,hi = np.percentile(u,[.5,99.5])
    boy = max(hi-lo,1.)
    oran = {19:.16, 15:.16, 18:.17, 1:.16, 34:.21}.get(no,.084)
    sabit = kenar & ((u<=lo+oran*boy) | (u>=hi-oran*boy))
    sabit[[u.argmin(),u.argmax()]] = True
    psi = np.zeros(n)
    psi[sabit] = u[sabit] > (lo+hi)*.5
    serbest = ~sabit
    psi[serbest] = spsolve(L[serbest][:,serbest], -(L@psi)[serbest])
    # Harmonik akışın yönünü süz. Uçlardaki durağan noktalarda ve
    # teleksi kaslarda anatomik doğrultudan destek al.
    v = turev(g,t,psi)*boy
    v /= np.maximum(.20,norm(v))[:,None]
    hedef = np.broadcast_to(eksen,v.shape).copy()
    if no == 19:  # iliak krestten trokantere
        hedef = birim([171*yan,-12,940]-p[t].mean(axis=1))
    if no in (22,23):  # dış ve iç vastuslar patellaya doğru eğilir
        asagi = birim(np.cross(normal,np.cross([0,0,-1],normal)))
        egim = -.465
        if no==23:
            # İç kenardan yaklaşırken teleksi eğim azalır. Komşu
            # sartorius ile kesişmek yerine kirişe doğru birlikte kapanır.
            x = abs(p[t,0].mean(1))
            egim = (.06+.335*gec(x,72,99))[:,None]
        hedef = asagi + egim*yan*np.cross(normal,asagi)
    destek = {15:.60,18:.56,19:.72,20:.46,22:.91,23:.91,25:.52,34:.92}.get(no,.23)
    v = (1-destek)*v + destek*hedef
    def suz(v, r):
        sag = np.column_stack([agir(alan*vi/3) for vi in v.T])
        return spsolve(sp.diags(kutle,format='csc')+r*r*L,sag)
    v = suz(v,10. if no in (21,23,24) else 5.)[t].mean(axis=1)
    en = birim(np.cross(normal,v))*yan
    # YD imzalı mesafe değişirken yer yer kanal da değişir. Yalnız
    # geçerli, sürekli parçaların NORMALİ enine ekseni yönlendirsin.
    etki = np.zeros(len(t))
    for d,w in zip(yd,yg):
        gr = turev(g,t,d)
        guc = w[t].min(1)*gec(abs(d[t].mean(1)),13.,1.)*gec(abs(norm(gr)-1),.6,.18)
        dot = (birim(gr)*en).sum(1)
        if no in (21,22,23,24):
            # Bir YD çizgisinin bittiği yerde dönüp uç kapağını izleme.
            guc *= gec(abs(dot),.62,.94)
        yon = birim(gr)*np.sign(dot)[:,None]
        a = np.where(guc>etki, np.minimum(1,guc*2.2),0)
        en = birim(en+(yon-en)*a[:,None])
        etki = np.maximum(etki,guc)
    # 2. En küçük kareler Poisson. Lif boyunca türevi ve YD
    # yakınında teğetsel kaymayı daha güçlü cezalandır.
    teget = np.cross(normal,en)
    proj = np.einsum('ijk,ik->ij',g,teget)
    ceza = 2.8 if no in (22,23) else 1.35
    H = L + mat((alan*(ceza+16*etki))[:,None,None] * proj[:,:,None]*proj[:,None,:])
    sag = toplam(alan[:,None]*np.einsum('ijk,ik->ij',g,en))
    phi = np.r_[0.,spsolve(H[1:,1:],sag[1:])]
    phi -= np.average(phi,weights=kutle)
    if no in (21,22,23,24):
        # Enine türevi yüzeyde yay, ardından skaler faza geri yansıt.
        # Fazı doğrudan süzmek kenarlarda çizgileri dışa büker.
        r = {21:14.,22:8.,23:12.,24:10.}[no]
        gr = suz(turev(g,t,phi),r)[t].mean(axis=1)
        sag = toplam(alan[:,None]*np.einsum('ijk,ik->ij',g,gr))
        phi = spsolve(L+sp.diags(kutle/38**2,format='csc'),sag+kutle*phi/38**2)
    # Yüzeyde sınıra uzaklık. Sınırı geçen yüzlerin tüm ağırlıkları sıfır.
    i,j = ij
    graf = sp.csr_matrix((np.ones(len(i)),(i,j)),shape=(n,n))
    ii,jj = graf.nonzero()
    graf.data[:] = norm(p[ii]-p[jj])
    uzak = dijkstra(graf,indices=np.flatnonzero(kenar),min_only=True,limit=4.)
    grad = suz(norm(turev(g,t,phi))[:,None],1.65).ravel()
    # Özellikle eğik vastuslarda Poisson izdüşümünün ortak ölçek
    # kaybını gider. Sabit çarpan izoçizgilerin yönünü değiştirmez.
    olcek = np.clip(np.median(grad),.8,1.2)
    phi /= olcek
    grad /= olcek
    ag = gec(uzak,0,2.8)*gec(grad,.34,.72)*gec(grad,1.85,1.24)
    if no in (15,19,20,21,22,23,24,25,26,27,34):
        # Kas ucunda aynı hizada biten izlerin koyuluğunu hafifçe dağıt.
        ag *= .35+.65*gec(np.minimum(psi,1-psi),0,.038)
    for d,w in zip(yd,yg):
        ag *= 1-gec(w,.045,.21)*gec(abs(d),4.,1.15)
    if no==34:
        x,y,z = p.T
        kapak = ((abs(x)-111)/27)**2+((z-620)/32)**2
        ag *= gec(kapak,.96,1.84)*gec(z,550,574)*gec(z,720,684)*gec(y,10,-36)
    kuvvet,aralik = AYAR.get(no,(.10,3.8))
    # Harmonik koordinat dar kirişlerde hızlanır. Demet uzunluklarını
    # kasın gerçek eksenine göre dağıtıp uçları tek noktada toplama.
    psi = np.clip(psi,0,1)
    uzun = np.clip(.84*(u-lo)/boy+.16*psi,0,1)
    demet = ag*DEMET.get(no,0.)*gec(boy,35.,75.)
    return dict(phi=phi,psi=psi,grad=grad,ag=ag*kuvvet,boy=boy,aralik=aralik,
                uzun=uzun,demet=demet)


def bolgeler(p):
    e = np.load('etiket.npz')
    no, yan = e['no'],e['yan']
    x,y,z = p.T
    diz = (no==0)&(z>549)&(z<721)&(y<11)&(abs(x)<195)
    no = np.where(diz,34,no)
    # İç dizde 23/24 sınırı iki farklı YD izinin arasında birden
    # atlıyor. Sartorius şeridini kavalın iç yüzüne sürekli döndür.
    i = ((no==23)|(no==24)|(no==25)) & (z>640) & (z<774) & (y<-15)
    h = z[i]
    ic = np.interp(h,[650,680,700,720,740,760,789],[42,42,45,52,59,62,63])
    dis = np.interp(h,[650,665,682,700,720,740,760,789],[75,73,72,72,72,73,74,79])
    a = abs(x[i])
    serit = np.where(a<ic,25,np.where(a<dis,24,23))
    no[i] = np.where((h<680)&(no[i]==25),25,serit)
    return no*yan


def hesapla(yol):
    d = np.load('B_din.npz')
    p,q = d['P'].astype(float)*1000,d['Q']
    kat = np.load('w5_s_katman.npz')
    yd,yg = [[kat[k] for k in kat if k.startswith(ad)] for ad in ('YD','YG')]
    bolge = bolgeler(p)
    kenar = np.zeros(len(p),bool)
    fark = (bolge[q]!=bolge[q[:,:1]]).any(1)
    kenar[q[fark]] = True
    t = ucgenler(q,bolge)
    et = bolge[t[:,0]]
    sonuc = {k:np.zeros(len(p),'f4') for k in ('phi','psi','ag','grad','aralik','boy','uzun','demet')}
    sonuc['aralik'][:] = 4
    for no in sorted([m[0] for m in KAS]+[34]):
        for yan in (1,-1):
            idx,yer = np.unique(t[et==no*yan].ravel(),return_inverse=True)
            yer = yer.astype('i4').reshape(-1,3)
            graf = sp.coo_matrix((np.ones(yer.size),(yer.ravel(),yer[:,[1,2,0]].ravel())),shape=(len(idx),)*2)
            _,parca = connected_components(graf,directed=False)
            for k in np.flatnonzero(np.bincount(parca)>=40):
                ids = idx[parca==k]
                uc = np.searchsorted(ids,idx[yer[parca[yer[:,0]]==k]])
                v = cozum(p[ids],uc,kenar[ids],no,yan,[a[ids] for a in yd],[a[ids] for a in yg])
                for ad,x in v.items():
                    sonuc[ad][ids] = x
        sec = (abs(bolge)==no)&(sonuc['ag']>0)
        print(no,sec.sum(),np.round(np.percentile(sonuc['grad'][sec],[5,50,95]),2),flush=True)
    # İç uyluktaki iki soluk YD izine destek. Kaynak YD ve YG değişmez.
    x,y,z = p.T
    sonuc['ic'] = (gec(abs(x),58,35)*gec(z,758,800)*gec(z,972,930)*gec(y,36,10)).astype('f4')
    assert all(np.isfinite(x).all() for x in sonuc.values())
    np.savez_compressed(yol,**sonuc)


if __name__=='__main__':
    hesapla(sys.argv[1] if len(sys.argv)>1 else 'lif.npz')
