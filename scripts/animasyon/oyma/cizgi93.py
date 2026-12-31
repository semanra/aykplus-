"""python cizgi93.py | 3. yüzeylerden 4. yüzeylere. Poz ve resimler salt okunur."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image


def gec(a,b,x):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def lifler(p,k):
    # Önceki oluğun kas gövdesindeki yönünü izle. Kirişte uçlar
    # birbirine yaklaşmadan, her biri başka bir uzunlukta söner.
    x,y,z = p.T
    u = .8*(y-17)+.6*(z-1000)
    v = .8*(z-1000)-.6*(y-17)
    maske = (x<-102)&(x>-179)&(z>969)&(z<1120)&(u>0)&(u<84)&(v>-53)&(v<71)
    i = np.flatnonzero(maske)
    a,b = u[i],v[i]
    sinir = gec(-102,-119,x[i])*gec(-179,-166,x[i])*gec(969,981,z[i])
    izler = [
        (11,65,.104, .92,[-23,-24,-27,-28,-25,-20]),
        ( 5,57,.123, .84,[-11,-11,-10,-11,-10, -8]),
        (10,70,.095, .74,[  0,  0, .4,1.3,3.4,  7]),
        ( 4,52,.116, .93,[ 11, 11, 14, 17, 23, 28]),
        ( 7,62,.126,1.01,[ 24, 24, 29, 35, 40, 46]),
        (16,70,.098,1.09,[ 38, 39, 47, 54, 59, 62]),
    ]
    # Üç mevcut mesafe kanalını sırayla kullan. Aynı kanalda iki
    # oluğun işaret değiştirdiği yerde kazanç sıfır kalır.
    for n,(son,bas,guc,en,iz) in enumerate(izler):
        merkez = PchipInterpolator([5,20,35,50,65,80],iz)(a)
        t = gec(son,son+19,a)*gec(bas,bas-26,a)
        d = (b-merkez)/(en*(.75+.25*gec(son,bas,a)))
        g = guc*t*sinir*gec(6,3,abs(d))
        m = (abs(d)<9)&(a>son-5)&(a<bas+5)
        j = i[m]
        ch = str(n%3)
        assert np.all(k['YG'+ch][j]==0)
        k['YD'+ch][j] = d[m]
        k['YG'+ch][j] = g[m]
    return maske


def serit(p):
    # 4oncap'ta ölçülen dikişin B_din'deki izi. Yalnız kaburga altı
    # ve leğen arasındaki yan yüzey. Eş köşeler aynı katsayıları alır.
    x,y,z = p.T
    W = np.load('agirlik.npz')['W']
    m = (x>65)&(x<190)&(y>-158)&(y<44)&(z>1060)&(z<1380)
    m &= W[:,[6,7,9,10]].sum(1)<.05*W.sum(1)
    j = np.flatnonzero(m)
    a,b,c = p[j].T
    iz = PchipInterpolator(
        [1080,1100,1120,1148,1170,1195,1235,1250,1275,1300,1320,1350],
        [-52,-51,-58,-67,-63,-56,-56,-55,-47,-34,-21,-6])(c)
    d = b-iz
    kat = (gec(1118,1149,c)*gec(1343,1310,c)*gec(87,116,a)
           *gec(181,163,a)*gec(-128,-104,b)*gec(15,-6,b))
    dalga = 3.8*np.sin((c-1131)/14)+2.2*np.sin((c-.65*b)/6.4)
    kar = gec(-35,35,d+8+dalga)
    kap = kat*gec(48,26,abs(d))
    yum = kat*gec(35,8,abs(d))
    mi = np.load('ayna.npy')
    assert m[mi[j]].sum()==0 and np.array_equal(mi[mi[j]],j)
    return (j,mi[j]),b,c,kap,kar,yum


def bel(k,h,bolge):
    iki,b,c,kap,kar,yum = bolge
    sec = kap>0
    maske = np.zeros(h.shape[1],bool)
    # dyan2b'nin yeşil kanalı lif yönünü dikişin önünde de koruyor.
    # UV koordinatları değişmez. Aynı örnekleri sağa aynala.
    with Image.open(str(k['ad'][4])) as res:
        F = np.asarray(res.getchannel('G'),dtype=float)/255-.5
    u,v = k['uv4'][iki[0]].T
    lif = map_coordinates(F,[F.shape[0]*(1-v)-.5,F.shape[1]*u-.5],order=1)
    # 1 mm aralıklı yan izdüşüm. Ağırlıklı süzme köşe sıklığından
    # bağımsızdır. Yükseklik ve tonu ayrı ölçeklerde yumuşat.
    a,r = b+160,c-1058
    l,n = a.astype(int),r.astype(int)
    def grid(A):
        g = np.zeros((208,326,len(A)))
        for di,wi in ((0,1-a+l),(1,a-l)):
            for dj,wj in ((0,1-r+n),(1,r-n)):
                np.add.at(g,(l+di,n+dj),(wi*wj)[:,None]*A.T)
        return g

    def oku(g,sy,sz):
        fil = gaussian_filter(g,(sy,sz,0))
        q = np.array([map_coordinates(v,[a,r],order=1)
                      for v in fil.transpose(2,0,1)])
        return q[1:]/np.maximum(1e-10,q[:1])

    L = grid(np.array([np.ones_like(b),lif]))
    # Yan resimdeki lif eğimi kaburgaya doğru artar. Lif boyunca
    # örnekleri birleştirerek kısa lekeleri ve kesintileri süz.
    def detay(s):
        q = gaussian_filter(L,(s,s,0))
        return q[:,:,1]/np.maximum(1e-10,q[:,:,0])
    bant = detay(.85)-detay(4.4)
    egim = np.clip(.50+.0073*(c-1170),.35,1.44)
    f = sum(w*map_coordinates(bant,[a+t,r+t*egim],order=1)
            for t,w in [(-4,.10),(-2,.23),(0,.34),(2,.23),(4,.10)])
    ust = gec(1150,1178,c)
    f = .057*np.tanh(f/.057)*ust
    # Ön tarafta yan resmin açık tonunu dengele. YT'ye dokunma.
    ton_farki = .126*gec(-38,-14,b+56)*gec(-26,-58,b)*ust*gec(1320,1270,c)
    for j in iki:
        i = j[sec]
        maske[i] = True
        # Geçişte d6b'nin iki görünüşünün kendi oranını ve toplam
        # ağırlığı koru. Arka ve ön resimlerin ağırlıkları değişmez.
        on = k['w0'][i]+k['w1'][i]
        yan = k['w4'][i]
        toplam = on+yan
        pay = kap[sec]*(kar[sec]*toplam-yan)
        oran = np.divide(k['w0'][i],on,out=np.zeros_like(on),where=on>0)
        k['w0'][i] = np.maximum(0,oran*(on-pay))
        k['w1'][i] = np.maximum(0,(1-oran)*(on-pay))
        k['w4'][i] = np.maximum(0,yan+pay)
        assert np.max(abs(k['w0'][i]+k['w1'][i]+k['w4'][i]-toplam))<1e-6
        g = grid(np.vstack([np.ones_like(b),h[:,j]]))
        taban = ust*oku(g,14,4)[0]+(1-ust)*oku(g,9,1.7)[0]
        ton = oku(g,8,3.5)[1]
        hedef = np.array([taban+11.2*f,ton+6.7*f-ton_farki])
        h[:,i] += yum[sec]*(hedef[:,sec]-h[:,i])
    return maske


def denetle(kaynak,hedef,izin):
    # Diske yazılanı yeniden aç. İşaretli sıfırlar ve NaN dahil bayt denetimi.
    def bak(ad,a,b):
        assert a.shape==b.shape and a.dtype==b.dtype, ad
        if ad not in izin:
            assert a.tobytes()==b.tobytes(), ad
            return
        f = a.view('u4')!=b.view('u4')
        assert not f[...,~izin[ad]].any(), ad+' bölge dışı fark'
        assert np.isfinite(b[f]).all(), ad
        print(ad,int(f.sum()),end='  ')
    bak('h',np.load(kaynak+'_h.npy'),np.load(hedef+'_h.npy'))
    with np.load(kaynak+'_katman.npz') as a,np.load(hedef+'_katman.npz') as b:
        assert a.files==b.files
        for ad in a.files:
            bak(ad,a[ad],b[ad])
    print(hedef,'bölge dışında tüm diziler bit bit aynı.')


def yaz(kaynak,hedef,p,bolge):
    with np.load(kaynak+'_katman.npz') as a:
        k = dict(a)
    h = np.load(kaynak+'_h.npy')
    yan = bel(k,h,bolge)
    izin = {ad:yan for ad in ('w0','w1','w4','h')}
    if kaynak=='t3_bas':
        m = lifler(p,k)
        izin.update({ad:m for ad in k if ad[:2] in ('YD','YG')})
    np.save(hedef+'_h.npy',h)
    np.savez(hedef+'_katman.npz',**k)
    del k
    denetle(kaynak,hedef,izin)


if __name__=='__main__':
    p = np.load('B_din.npz')['P'].astype(float)*1000
    bolge = serit(p)
    for kaynak in ('w3_s','t3_bas','t3_orta','t3_bit'):
        yaz(kaynak,kaynak.replace('3','4'),p,bolge)
