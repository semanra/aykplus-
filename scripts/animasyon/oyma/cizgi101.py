"""python -B cizgi101.py  |  D_0_B dinlenme koordinatları, mm.
Dört yüzeye aynı köşe numaralarında işle. Resimler ve UV'ler salt okunur.
"""
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

NOKTA = 2397665
KAYNAK = ('w4_s','t4_bas','t4_orta','t4_bit')


def gec(a,b,x):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def g(x):
    return np.exp(-x*x)


def iz(t,q,a):
    return PchipInterpolator(t,q)(a.clip(t[0],t[-1]))


def suz(u,v,veri,su,sv):
    # Açılmış yüzey üzerindeki 1 mm ızgarada ağırlıklı örnekle.
    a,b = u-u.min()+1,v-v.min()+1
    m,n = a.astype(int),b.astype(int)
    grid = np.zeros((m.max()+2,n.max()+2,1+len(veri)))
    f = np.vstack((np.ones_like(u),veri)).T
    for di,wi in ((0,1-a+m),(1,a-m)):
        for dj,wj in ((0,1-b+n),(1,b-n)):
            np.add.at(grid,(m+di,n+dj),(wi*wj)[:,None]*f)
    out = gaussian_filter(grid,(su,sv,0))
    q = np.array([map_coordinates(s,[a,b],order=1) for s in out.transpose(2,0,1)])
    return q[1:]/np.maximum(1.e-10,q[:1])


def boya(k,h,j,t,taban,ton,soluk=1.):
    # Üç resim bileşeninden lifler YS'den çok az etkilenir.
    # Haritadaki kopuk lifleri de kendi ağırlıklarıyla söndür.
    h[:,j] += t*(taban-h[:,j])
    k['YT'][j] += t*(ton-k['YT'][j])
    k['YS'][j] += t*(1-k['YS'][j])
    for b in range(6):
        k['w'+str(b)][j] *= 1-soluk*t


def ciz(k,j,kanal,d,guc,izin):
    # Kazanç bittikten sonra işaretli mesafeyi birkaç köşe daha sürdür.
    # Böylece dörtgen içinde ara değer alınırken sahte sıfır oluşmaz.
    D,G = k['YD'+str(kanal)],k['YG'+str(kanal)]
    sec = izin & (abs(d)<8) & (G[j]==0)
    assert not ((guc>.001)&(abs(d)<3)&~sec).any()
    D[j[sec]] = d[sec]
    G[j[sec]] = (guc*gec(5,2.8,abs(d)))[sec]


def uyluk(p,mi,k,h):
    x,y,z = p.T
    i = np.flatnonzero((x>0)&(x<95)&(z>729)&(z<961))
    a = 90*np.arctan2(y[i]+32,96-x[i])
    b = z[i]
    # Önde kemerin altı, arkada kalça kıvrımının altı.
    tavan = iz([-96,-68,-43,-20,10,40,65,85,110],
                [959,958,955,952,949,949,947,939,934],a)
    # Arka uyluğun uzun oluğu ve alttaki çapraz dal dışarıda.
    sinir = iz([740,800,833,855,871,886,904,922,940,960],
                [38,46,54,60,81,95,98,101,103,103],b)
    m = (gec(-87,-64,a)*gec(sinir,sinir-18,a)*gec(tavan,tavan-13,b)
         *gec(741,811,b))
    # Üstten kırık gelen ince çaprazın kalan ucunu kas yönünde söndür.
    m *= gec(789,825,b)+(1-gec(789,825,b))*gec(47,21,a)
    i,a,b,m = (v[m>0] for v in (i,a,b,m))
    assert np.array_equal(mi[mi[i]],i) and np.all(x[mi[i]]<0)
    assert (x[i]<62).all()
    # Sol iç yüzü örnek al. Büyük ölçekli hacmi koru.
    H = np.load('w4_s_h.npy',mmap_mode='r')[:,i].astype(float)
    ince = suz(a,b,H,5.4,7.5)
    genis = suz(a,b,H,9,12)
    taban = np.array([1.42*ince[0]-.42*genis[0],np.zeros_like(a)])
    ton = .009*np.sin((a-.30*(930-b))/3.6)+.008
    # Komşu arka kasın geniş açık tonunu ve üzerindeki hafif lifleri
    # sürdür. Koyu resim lekeleri bu ton geçişine girmez.
    arka = gec(12,78,a)*gec(943,913,b)*gec(830,876,b)
    ton += arka*(.129+.018*np.sin(.83*(a+.21*b))+.009*np.sin(.53*a+.19*b))
    # Sırasıyla önden arkaya. Uçlar aynı hizada bitmez.
    durak = [740,785,825,860,900,930,960]
    lifler = [
        (764,955,.192,1.04,[-33,-42,-50,-56,-62,-66,-66]),
        (786,948,.244,1.16,[-12,-21,-32,-39,-47,-51,-52]),
        (756,946,.176, .99,[  5,  1, -7,-14,-22,-28,-32]),
        (816,944,.211,1.17,[ 80, 73, 66, 29,  3,  1, -3]),
        (838,943,.281,1.27,[104,100, 92, 65, 36, 35, 39]),
    ]
    traces = []
    for n,(fin,deb,amp,en,lieu) in enumerate(lifler):
        s = gec(fin,fin+49,b)*gec(deb,deb-29,b)
        if n==4:
            merkez = iz([820,850,860,868,876,898,930,960],
                        [96,77,65,54,46,35,32,36],b)
        else:
            merkez = iz(durak,lieu,b)
        devam = gec(909,862,b) if n>=3 else 0
        d = (a-merkez)/(en*(.74+.26*s+.51*devam))
        if n==4:
            amp += .18*devam
            s = gec(848,859,b)*gec(deb,deb-28,b)
        traces.append((n%3,d,amp*s*m))
        taban[0] -= .28*s*g(d/3.6)
        ton -= .037*s*g(d/3.1)
    for u,egim,son in [(57,.15,866),(68,.19,855),(82,.13,878)]:
        d = a-u-egim*(920-b)
        f = gec(939,914,b)*gec(son,son+33,b)
        ton -= f*(.147*g(d/1.45)+.043*g(d/3.8))
        taban[0] -= .29*f*g(d/3.6)
    # İç uyluğun zemine oturması için daha önce verilmiş poza özgü
    # yükseklik farkını taşı. Temas yakınında dışa ek kabartma yok.
    Q = np.load('Q0_bas.npz')
    bas = np.load('t4_bas_h.npy',mmap_mode='r')[0]
    cift = np.stack([i,mi[i]])
    yer = (1000*Q['P'][cift,2]+Q['N'][cift,2]*bas[cift]).min(0)
    # Sabit resim oyması iki tarafta farklı. İki tarafın da hedefi
    # soldaki temiz yükseklik, yalnız pozun kendi temas farkı saklı.
    eski = np.load('w4_s_h.npy',mmap_mode='r')[0]
    for j in cift:
        dh = m*(taban[0]-eski[j])
        dh = np.minimum(0,dh)+gec(18.5,23.5,yer)*np.maximum(0,dh)
        dh = np.minimum(dh,np.maximum(0,yer-18.3))
        yeni = h[0,j].astype(float)+dh
        boya(k,h,j,m,taban,ton)
        h[0,j] = yeni
        for ch,d,kuv in traces:
            ciz(k,j,ch,d,kuv,m>0)
    return np.r_[i,mi[i]]


def baldir(p,mi,k,h):
    x,y,z = p.T
    i = np.flatnonzero((x>0)&(x<189)&(z>265)&(z<557))
    a = 65*np.arctan2(x[i]-115,y[i]-22)
    b = z[i]
    # Arkada a sağa (dışa) büyür. Kanca iç yüzün ön tarafına dönüyor.
    # Merkezde iki eski oluğun dipleri z=382 ve 401 mm.
    kanca = (gec(-160,-136,a)*gec(-68,-88,a)*gec(450,476,b)*gec(555,502,b))
    orta = gec(484,445,b)*gec(412,436,b)*gec(25,10,abs(a+8))
    ic = gec(-91,-72,a)*gec(0,-6,a)*gec(357,382,b)*gec(455,427,b)
    dis = gec(-19,-7,a)*gec(54,40,a)*gec(378,399,b)*gec(456,428,b)
    # Aşil'in iki kenarına ve dış yan kontura yaklaşma.
    alt = gec(268,329,b)*gec(460,434,b)*gec(-48,-29,a)*gec(30,16,a)
    izin = np.maximum.reduce([ic,dis,orta,alt,kanca])>0
    assert np.array_equal(mi[mi[i[izin]]],i[izin])
    s = suz(a,b,np.vstack([h[:,i],k['YT'][i]]),7.2,8.5)
    i,a,b,ic,dis,orta,alt,kanca,s = (v[...,izin] for v in (i,a,b,ic,dis,orta,alt,kanca,s))
    # Sınırlar başlarda güçlü, dibe indikçe incelir ve tekrar yukarı
    # kancalanmadan söner. Geniş kas kabarıklığını koru.
    yayic = ic*gec(374,382,b)
    yaydis = dis*gec(391,401,b)
    sol = gec(-73,-23,a)*(.38+.62*gec(378,418,b))
    sag = gec(46,7,a)*(.42+.58*gec(398,428,b))
    azalt = np.maximum.reduce([orta*.73,yayic*(.95-.51*sol),yaydis*(.95-.50*sag)])
    # İç baş ucunun altındaki eski gölgeyi de dağıt.
    yum = np.maximum(azalt,ic*gec(-26,-67,a)*.85)
    yum *= gec(364,380,b)*gec(57,41,a)
    lifler = [
        (315,448, .094,[-21,-26,-33,-40,-43]),
        (282,434, .075,[-14,-18,-23,-26,-28]),
        (330,438, .092,[ -8,-10,-13,-16,-18]),
        (304,435, .080,[ -2, -1,  1,  4,  7]),
        (346,454, .111,[  4,  6, 10, 15, 19]),
        (365,443, .078,[ 10, 14, 19, 26, 33])]
    for j in (i,mi[i]):
        # G0 dış ve orta, G1 iç. G1 ayrıca Aşil'in dış sınırı.
        for no,maske in enumerate((np.maximum(orta,yaydis),yayic)):
            w = maske*(1-(.52*sag if no==0 else .54*sol))
            if no==0:
                w = np.maximum(w,orta*gec(479,435,b)*.87)
            k['YG'+str(no)][j] *= 1-w
            k['YD'+str(no)][j] *= 1+.65*w
        h[0,j] += yum*(s[0]-h[0,j])
        k['YT'][j] += yum*(.43*s[2]+.015-k['YT'][j])
        boya(k,h,j,kanca,np.array([s[0],s[1]*.12]),.018,.75)
        # V'nin kökü üst orta çizgiye katılır, iki dalın açılma hızları farklı.
        for yon in [-1,1]:
            mes = (a+8.0-yon*iz([407,419,433,446,460],[8 if yon<0 else 6,4,1.65,.4,0],b))
            w = gec(409,427,b)*gec(460,443,b)*orta
            sec = (a+8)*yon>0
            ciz(k,j,2,yon*mes/1.05,.25*w*sec,sec&(orta>0)&(b>405))
            k['YT'][j] -= .042*w*g(mes/3.8)
            h[0,j] -= .25*w*g(mes/4.8)
        # Lifler Aşil'in geniş beyaz tabanına doğru seyrelerek iner.
        for n,(fin,deb,amp,noktalar) in enumerate(lifler):
            d = a-iz([270,325,370,410,455],noktalar,b)
            f = gec(fin,fin+57,b)*gec(deb,deb-53,b)*np.maximum.reduce([alt,ic,dis])
            k['YT'][j] -= amp*f*(.83*g(d/1.18)+.24*g(d/3.1))
            h[0,j] -= .175*f*g(d/2.7)
    return np.r_[i,mi[i]]


def diz(p,mi,k,h):
    from diz101 import bolge,profil
    i,m,capraz,a = bolge(p)
    u,v,d,r,kemik,bag,kiris,cikinti,cukur,yan = profil(p[i])
    z = p[i,2]
    assert np.array_equal(mi[mi[i]],i)
    # Eski dikdörtgen ve kirişin alçak frekanslı tabanını yeniden kur.
    # Kubbenin kabartısı üç pozun P'sinde, gölge ve ton bu katmanda.
    devam = g((r-1)/8.3)*gec(558,530,z)
    duz = (1.8-.71*np.tanh(u/16)*g((z-610)/31)
           +.32*kemik+.30*kiris+.52*cikinti-.33*cukur+.83*devam)
    ton = (.016+.038*kemik-.046*yan-.074*cukur+.063*kiris+.014*cikinti
           -.030*g((d-1)/4.6)*gec(25,4,v)+.04*devam)
    ton += (.014*np.cos(r*1.35)+.011*np.cos(r*.83))*bag*kiris
    # Yalnız alttan ve iki yandan belli olan hafif kemik kenarı.
    kenar = .62*(.155+.045*np.tanh(u/11))*gec(24,5,v)*(.23+.77*gec(0,10,abs(u)))
    kiris_yan = abs(r)-10.2-.95*g((z-580)/12)
    suzme = suz(a,z,np.vstack([h[:,i],k['YT'][i]]),9,8)
    for j in (i,mi[i]):
        # Eğik çizgilerden geriye hafif, dağınık bir ton bırak.
        boya(k,h,j,.76*capraz,np.array([suzme[0],suzme[1]*.14]),.012,.74)
        boya(k,h,j,m,np.array([duz,np.zeros_like(duz)]),ton,.69)
        # Eski U, parlak leke ve uzun kaval oluğunun üst ucunu söndür.
        for n in range(3):
            azalt = np.maximum(m,capraz*.70)
            if n==0:
                azalt *= 1-.86*gec(569,523,z)*gec(5,14,a)
            k['YG'+str(n)][j] *= 1-azalt
        ciz(k,j,2,(d-.9)/1.23,m*kenar,(z>582))
        ciz(k,j,2,kiris_yan/1.07,.169*m*bag*gec(582,568,z),(z<=582))
    return np.r_[i,mi[i]]


def denetle(kaynak,hedef,izin):
    def bak(ad,a,b):
        assert a.shape==b.shape and a.dtype==b.dtype, ad
        if ad.startswith('uv') or ad=='ad':
            assert a.tobytes()==b.tobytes(), ad
            return
        f = a.view('u4')!=b.view('u4')
        assert not f[...,~izin].any(), ad+' bölge dışı fark'
        assert np.isfinite(b[f]).all(), ad
        if ad=='YS':
            assert b.min()>=0 and b.max()<=1.000001
    bak('h',np.load(kaynak+'_h.npy'),np.load(hedef+'_h.npy'))
    with np.load(kaynak+'_katman.npz') as a,np.load(hedef+'_katman.npz') as b:
        assert a.files==b.files
        for ad in a.files:
            bak(ad,a[ad],b[ad])
    print(hedef,'bölge dışı fark 0. UV ve resim listesi aynı.',flush=True)


def yaz(adim=3,tek=False):
    p = np.load('D_0_B.npz')['P'].astype(float)*1000
    mi = np.load('ayna.npy')
    assert p.shape==(NOKTA,3)
    ortak = {}
    for kaynak in KAYNAK[:1 if tek else 4]:
        hedef = kaynak.replace('4','5')
        with np.load(kaynak+'_katman.npz') as a:
            k = dict(a)
        h = np.load(kaynak+'_h.npy')
        izin = np.zeros(NOKTA,bool)
        for fonk in [uyluk,baldir,diz][:adim]:
            i = fonk(p,mi,k,h)
            assert not izin[i].any()
            izin[i] = True
            print(fonk.__name__,len(i),p[i].min(0).round(1),p[i].max(0).round(1))
        # Oturuşlarda eski olukların YG'si farklı. Sadece değişen
        # mesafe ve güçleri sol ayakta yüzeyinden her eşe aynen taşı.
        with np.load(kaynak+'_katman.npz') as eski:
            for key in ('YD0','YG0','YD1','YG1','YD2','YG2'):
                degis = k[key]!=eski[key]
                assert np.array_equal(degis,degis[mi]) and not degis[~izin].any()
                j = np.flatnonzero(degis & (p[:,0]>0))
                if kaynak==KAYNAK[0]:
                    ortak[key] = (j,k[key][j].copy())
                sol,deger = ortak[key]
                assert np.array_equal(sol,j)
                k[key][j] = k[key][mi[j]] = deger
        np.save(hedef+'_h.npy',h)
        np.savez(hedef+'_katman.npz',**k)
        del k
        denetle(kaynak,hedef,izin)


if __name__=='__main__':
    yaz(int(sys.argv[1]) if len(sys.argv)>1 else 3,'tek' in sys.argv)
