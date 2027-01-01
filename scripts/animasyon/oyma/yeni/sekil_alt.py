"""Squat'ın alt bölümünde kalça ve diz üstü düzeltmesi.

  python sekil_alt.py kur                 # yalnız alanları yeniden üretmek için
  python sekil_alt.py uygula y/e/s_1.00.npz 1 y/alt.npz
  LIFN=lif.npz LIFS=y/alt.npz LIFSON=1 bash gor.sh y/alt.npz y/e/s_1.00_bas.npz w5_s g "alt_yan=100:5:2.2:.41:-.02=arka7=900x900"

Karede yalnız numpy gerekir. P metre, s göreli aralık, sonuk=1 özgün
çizimdir. LIFSON=1 pozun sonuk alanını okur. Ayrı bir .npy ya da
sonuk içeren .npz yolu da verilebilir. LIFSON yoksa eski çizim korunur.
Tek sahne kullanan film döngüsünde lif_s ile birlikte şu değeri güncelle:
  me.attributes["lif_son"].data.foreach_set("value", sonuk)
Önce pozun ara değerini hesapla, sonra o u için duzelt'i bir kez çağır.
"""
from pathlib import Path
from functools import lru_cache
import numpy as np

KOK = Path(__file__).resolve().parent
import os
VERI = Path(os.environ.get('SEKIL_VERI') or KOK / 'sekil_alt.npz')   # başka düzeltme alanı denemek için


def gec(x, a, b):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*(3.-2.*t)


def norm(x):
    return np.sqrt(np.einsum('ij,ij->i',x,x))


def birim(x):
    return x / np.maximum(norm(x), 1.e-16)[:,None]


def normal(p, q):
    a,b,c,d = q.T
    v = np.cross(p[c]-p[a],p[d]-p[b])
    return birim(np.column_stack([sum(np.bincount(j,w,minlength=len(p))
                                       for j in (a,b,c,d)) for w in v.T]))


@lru_cache(maxsize=1)
def _alanlar():
    with np.load(VERI) as f:
        return {k:f[k] for k in ('adet','i','q','sec','dp','d1','d2','ds','sil','hp','yan','merkez')}


def _yan_dolgu(p, destek, merkez):
    """Yakın duran iki yüzeye aynı uzaysal hareketi uygula (mm)."""
    x,y,z = p.T
    dy = y-y[merkez].mean()-4.
    dz = z-z[merkez].mean()-6.
    genislik = gec(abs(x),128,150)*gec(abs(x),202,152)
    return 3.2*np.sign(x)*destek*genislik*np.exp(-(dy/41.)**2-(dz/49.)**2)


def duzelt(P, N, s, u):
    """Dört yeni dizi döndürür. Girdilere ve önceki kareye dokunmaz."""
    a, b, c = P.copy(), N.copy(), s.copy()
    sonuk = np.ones(len(P),np.float32)
    if u <= .45:
        return a,b,c,sonuk
    f = _alanlar()
    if P.shape!=(int(f['adet']),3) or N.shape!=P.shape or s.shape!=(len(P),):
        raise ValueError('B_din köşe sırası ve tam ağ boyutu gerekli')
    t = max(0., 1.-float(u))
    w = float(gec(t, .55, 0.))
    i, q, sec = f['i'], f['q'], f['sec']
    j = i[sec]
    # Aynı malzeme noktasının üç pozda taşınan vektörüne düzgün
    # bir ikinci derece eğri uyduruldu. Kare başına seçim / eşleme yok.
    v = f['dp'] + t*(f['d1'] + t*f['d2'])
    a[j] += w*v
    # Merkezi hep aynı köşeler belirler. Çukurun karşılıklı
    # yüzlerine ayrı dönüş vermek içte katlanmaya neden olur.
    a[j,0] += .001*w*_yan_dolgu(a[j].astype(float)*1000.,f['yan'],f['merkez'])
    # Yalnız değişen yüzlere ait normalleri yenile. Kenardaki bir
    # halkada ve yalnız mürekkebi değişen yerlerde kaynak değer korunur.
    hareket = np.any(a[i]!=P[i],axis=1)
    etki = np.zeros(len(i),bool)
    etki[q[hareket[q].any(1)]] = True
    ilk = normal(P[i].astype(float),q)[etki]
    nn = normal(a[i].astype(float),q)[etki]
    jj = i[etki]
    # İki poz arasında karıştırılan N, P'nin geometrik normalinden
    # ayrılabilir. Özellikle katlanmış şeritte bu farkı bir anda
    # silme. Kaynak normali uzunluğunu koruyarak yerel açı kadar döndür.
    kaynak = N[jj].astype(float)
    eksen = np.cross(ilk,nn)
    sin_v = np.cross(eksen,kaynak)
    den = 1.+np.einsum('ij,ij->i',ilk,nn)
    donmus = kaynak + sin_v + np.cross(eksen,sin_v)/np.maximum(den,1.e-8)[:,None]
    # Doğrudan ağdan gelen normalde yalnız float32 yuvarlaması var.
    pay = gec(norm(kaynak-ilk),.001,.005)
    b[jj] = nn + pay[:,None]*(donmus-nn)
    # N2, cok.py'nin kabartmayı eklediği taşıyıcı yüzeyin normalidir.
    # Sonuç tam olarak taşıyıcı + N2 * (h - w*hp). İnce oyma
    # normal hesabına girerse h ile ikinci kez büyütülür.
    a[j] -= (w*f['hp'])[:,None]*b[j]
    c[j] *= 1.+w*f['ds']
    # Aynı yerde farklı yöne giden iki demeti uzun süre üst üste
    # göstermemek için mürekkep geçişine hafif bir öncelik ver.
    sonuk[j] = 1.-(1.-(1.-w)**3)*f['sil']
    return a,b,c,sonuk


def _graf(q,n):
    from scipy.sparse import csr_matrix
    i = q.ravel()
    j = q[:,[1,2,3,0]].ravel()
    A = csr_matrix((np.ones(len(i)),(i,j)),shape=(n,n))
    A = A+A.T
    A.data /= np.repeat(np.maximum(np.asarray(A.sum(axis=1)).ravel(),1),
                        np.diff(A.indptr))
    def suz(x,adim):
        y = np.ascontiguousarray(x,dtype=float)
        for _ in range(adim):
            y = A@y
        return .5*(y+A@y)
    return suz


def _tasima(p, r, dp, q, suz):
    # Topolojiye bağlı geniş komşuluklarda en yakın katı dönüş.
    # Konumlar değil yalnız düzeltme vektörleri taşınır.
    def cati(v):
        a,b,c,d = q.T
        e = birim(v[c]-v[a])
        n = birim(np.cross(e,v[d]-v[b]))
        return np.stack([e,np.cross(n,e),n],axis=2)
    m = cati(r) @ cati(p).transpose(0,2,1)
    C = np.column_stack([sum(np.bincount(j,w,minlength=len(p)) for j in q.T)
                         for w in m.reshape(-1,9).T])
    C = suz(C,65).reshape(-1,3,3)
    U,_,V = np.linalg.svd(C)
    U[:,:,2] *= np.sign(np.linalg.det(U@V))[:,None]
    return np.einsum('ijk,ik->ij',U@V,dp)


def _aralik(p, r, q, suz, phi):
    # İzofaz aralığı değişimi, dörtgenin iki köşegeniyle.
    a,b,c,d = q.T
    df,dg = phi[c]-phi[a],phi[d]-phi[b]
    def olc(v):
        u,w = v[c]-v[a],v[d]-v[b]
        alan = norm(np.cross(u,w))
        grad = norm(df[:,None]*w-dg[:,None]*u)/np.maximum(alan,1.e-9)
        return alan,grad
    area,g0 = olc(p)
    _,g1 = olc(r)
    iyi = (g0>.12)&(g0<3.)&(g1>.1)&(g1<3.)
    def topla(w):
        return sum(np.bincount(j,w,minlength=len(p)) for j in q.T)
    w = area*iyi
    ds = np.clip(g0/np.maximum(g1,.1)-1.,-.35,.35)
    vals = suz(np.column_stack([topla(w*ds),topla(w)]),45)
    return vals[:,0]/np.maximum(vals[:,1],1.e-6)


def _bicim(P,R,N,H,no,suz):
    """Alan üretimi mm cinsinden, +x her iki tarafta da dışa."""
    X,Y,Z = R.T
    X = abs(X)
    x,y,z = P.T
    x = abs(x)
    yon = np.sign(P[:,0])
    # İç yüzü ve karın temasını dışarıda tut. Etiketler keskin sınır
    # oluşturmadan yalnız bölge desteği tanımlar.
    kalca = gec(Z,853,938)*gec(Z,1114,1070)*gec(X,19,82)
    dis = gec(X,132,160)*gec(Z,1110,1050)
    kalca *= np.maximum(gec(Y,-20,28),dis*gec(Y,-111,-62))
    kalca *= gec(y,38,135)
    kalca *= gec(suz(np.isin(no,[18,19,20,22,26,27]).astype(float),35),.03,.80)
    # Diz kapağını ve diz arkasını, iç yandaki teması dışarıda bırak.
    aci = np.arctan2(X-109,-Y)
    diz = gec(Z,609,656)*gec(Z,844,721)*gec(Y,38,7)
    diz *= gec(aci,-1.47,-.58)*gec(aci,2.04,1.47)
    diz *= gec(suz(np.isin(no,[0,21,22,23]).astype(float),22),.06,.84)

    # Kısa ve uzun dalga boylarını ayır. Yalnız yerel çukurda
    # güçlü gevşetme, geniş dış yüzeyde hacim telafisi.
    hafif = suz(P,65)
    orta = suz(hafif,145)
    genis = suz(orta,255)
    normal_dis = birim(suz(N,72))
    def gauss(t): return np.exp(-t*t)
    cukur = gauss((y-178)/60)*gauss((z-451)/65)*gec(x,103,146)
    arka = gec(y,179,278)*gec(z,345,424)
    yan = gauss((y-155)/96)*gauss((z-425)/104)*gec(x,90,151)
    alt = gauss((y-194)/100)*gec(z,442,366)
    # Geniş yay, alttan hamstringe doğru uzar. Merkez çizgisi
    # ve üstte sakrum sınırı korunur.
    dg = .64*(hafif-P)+.34*(orta-hafif)+.56*cukur[:,None]*(genis-orta)
    dg += np.column_stack([yon*(6.5*yan+2.*cukur),-6.8*arka, -6.45*alt])
    dg += (1.18-.66*arka)[:,None]*normal_dis
    d = .54*(hafif-P)+.22*(orta-hafif)
    d += 1.98*normal_dis
    # TFL'nin içe katlanmış şeridini ve kasık tarafını taşıma.
    # Lif baskısı bu koruma bölgesinde de sönmeye devam edebilir.
    koru = gec(Y,8,-40)*gec(Z,959,1010)
    kg = kalca*(1.-koru)*gec(X,26,40)
    kd = diz*gec(Z,635,693)*gec(aci,-1.25,-.74)
    dp = kg[:,None]*dg + kd[:,None]*d
    # Kaynak kabartmanın geniş şişkinliğini azalt; yeni ağın
    # normalleri daha sonra tekrar hesaplanır.
    hs = suz(H,28)
    dp -= ((.36*kg+.24*kd)*hs)[:,None]*normal_dis
    # Eski hatlardan kabartmada kalmış kısa dalga boylarını süz.
    # Diz kenarındaki kalın kıvrım için daha geniş ölçekte çalış.
    hp = .93*kg*(H-suz(H,17)) + .77*kd*(H-suz(H,118))
    # Derin kıvrımdaki görünür çizgiler geometri korunsa da sönsün.
    destek = gec(X,120,149)*gec(Y,-120,-98)*gec(Z,897,994)*gec(Z,1130,1078)
    yan_alan = gec(X,113,135)*gec(Y,-118,-106)*gec(Z,916,998)*gec(Z,1120,1073)
    yan_alan *= gec(suz(np.isin(no,[14,15,21,24,25]).astype(float),18),.17,.005)
    merkez_alan = (X>154)&(Y>-66)&(Y<-15)&(Z>1020)&(Z<1060)

    # Lif yönü ve tek sığ gluteal oluk. Enine koordinat, arka
    # yüzü dış uyluğa kadar kesintisiz dolaşır.
    v = P+dp+N*(H-hp)[:,None]
    v[:,0] += _yan_dolgu(P+dp,yan_alan,merkez_alan)
    v = suz(v,82)
    a,b,c = v.T
    a = abs(a)
    # İç kenarda yalnız enine eksen, yan tarafta arkaya olan
    # mesafe baskın. Böylece sakrum yakınında yön geriye dönmez.
    yan_pay = gec(a,23,116)
    t = .78*((a-55)+(294-b)*yan_pay)
    yuk = c + yan_pay*(.21*gec(c,427,373)*(b-266) - .16*gec(c,460,535)*(b-263))
    merkez = 484.-.76*t+.00163*t*t
    faz = (yuk-merkez)/(1.10-.00112*t)
    oluk = yuk-(364.+.145*t-.0005*t*t)
    uc = gec(t,8,95)*gec(t,251,157)
    dp -= (1.65*kg*gauss(oluk/8.5)*uc)[:,None]*normal_dis
    # Eski resim ve eski lifler aynı maskeyle çapraz söner.
    g = np.maximum(gec(kalca,.015,.79),gec(destek,.08,.73)*gec(y,90,158))
    g = np.maximum(g,gec(X,12,54)*gec(Y,40,73)*gec(Z,928,967)*gec(Z,1114,1065))
    g *= 1.-.69*gec(t,207,257)*gec(c,399,456)
    g *= gec(oluk,-33,3)
    k = gec(diz,.015,.93)
    sil = np.maximum(g,k)
    # Dizdeki üç başı tek yüzey açısında aç, kirişe kadar incelt.
    cevre = 72.*aci
    h = Z-655.
    gen = 1.+.0026*h
    f_diz = (cevre-13.)/gen
    sol = cevre-(33.+.106*h-.00067*h*h)
    sag = cevre-(2.-.044*h+.00025*h*h)
    # Destek kenarını da aşarak tanımla, sıfıra inen örtünün
    # yanında faz kopukluğu olmasın.
    knee = Z<835.
    faz = np.where(knee,f_diz,faz)
    boy = np.where(knee,815.-Z,t)
    bitis = 625.+25.*gauss((cevre-12)/37.)
    ag_d = .78*gec(Z,bitis,bitis+77.)*gec(aci,2.05,1.41)
    dis_yay = t-(232.-.72*(c-410.)-.0026*(c-410.)**2)
    ust = gec(c,387,415)*gec(c,527,494)*gec(t,111,158)
    ag_g = gec(oluk,-13,13)*gec(faz,165,117)*gec(t,290,230)
    ag_g *= 1.-.37*gec(dis_yay,-24,19)*ust
    ag_g *= 1.-.42*gauss((b-172.)/28.)*gauss((c-445.)/29.)
    ag = np.where(knee,ag_d,ag_g)
    sinir = np.where(knee,sol,oluk)
    guc = np.where(knee,.47*gec(Z,656,720),.31*uc)
    sinir2 = np.where(knee,sag,dis_yay)
    guc2 = np.where(knee,.49*gec(Z,656,720),.08*ust)
    return dp,sil,np.column_stack([faz,boy,ag,sinir,guc,sinir2,guc2]),kalca,diz,hp,yan_alan,merkez_alan


def kur(cikti=VERI):
    d = np.load(KOK/'B_din.npz')
    R, Q = d['P'], d['Q']
    bolge = (R[:,2]>.55)&(R[:,2]<1.192)&(abs(R[:,0])<.226)
    q = Q[bolge[Q].all(1)]
    i,q = np.unique(q.ravel(),return_inverse=True)
    q = q.reshape(-1,4).astype('i4')
    suz = _graf(q,len(i))
    def poz(ad):
        return np.load(KOK/('y/e/s_'+ad+'.npz'))['P'][i].astype(float)*1000.
    P = poz('1.00')
    N = np.load(KOK/'y/e/s_1.00.npz')['N'][i].astype(float)
    H = np.load(KOK/'w5_s_h.npy',mmap_mode='r')[0,i].astype(float)
    no = np.load(KOK/'etiket.npz')['no'][i]
    dp,sil,iz,g,k,hp,yan,merkez = _bicim(P,R[i].astype(float)*1000,N,H,no,suz)
    # Tam sıfır desteği, bir halka normal hesabı ve bir ek halka
    # (kısmi yüzlerden normal üretilmesin).
    hareket = (norm(dp)>0)|(sil>0)|(hp!=0)|(yan>0)|merkez
    sec = np.unique(q[hareket[q].any(1)]).astype('i4')
    gereken = np.zeros(len(i),bool)
    gereken[sec] = True
    q2 = q[gereken[q].any(1)]
    ids,yer = np.unique(q2.ravel(),return_inverse=True)
    assert not np.any(np.isin(no[sec],[14,15]))
    print('alan',len(i),'etkin',len(sec),flush=True)
    for ad,maske in [('kalça',g),('diz',k)]:
        m = maske>0
        print(ad,'mm',np.percentile(norm(dp[m]),[50,95,100]).round(2),
              'etiket',np.unique(no[m]),flush=True)
    v75 = _tasima(P,poz('0.750'),dp,q,suz)
    v50 = _tasima(P,poz('0.50'),dp,q,suz)
    d2 = 8.*(v50-2*v75+dp)
    d1 = 4.*(v75-dp)-.25*d2
    duz = P+dp
    duz[:,0] += _yan_dolgu(duz,yan,merkez)
    n = normal(duz,q)
    n *= np.sign(np.einsum('ij,ij->i',n,N))[:,None]
    ds = _aralik(P+N*H[:,None],duz+n*(H-hp)[:,None],q,suz,
                  np.load(KOK/'lif.npz')['phi'][i].astype(float))
    ds *= np.maximum(g,k)
    def kes(v): return v[sec].astype('f4')
    np.savez(cikti,adet=len(R),i=i[ids].astype('i4'),q=yer.reshape(-1,4).astype('i4'),
             sec=np.searchsorted(ids,sec).astype('i4'),dp=kes(dp*.001),
             d1=kes(d1*.001),d2=kes(d2*.001),ds=kes(ds),sil=kes(sil),iz=kes(iz),
             hp=kes(hp*.001),yan=kes(yan),merkez=merkez[sec])
    _alanlar.cache_clear()


def lif_son(yol, poz, adet, ozn, oku, M, lf, iz, cz, oyuk, tn, r, links):
    """cok.py'den çağrılır. Hareket eden tek ek öznitelik lif_son."""
    f = poz if yol=='1' else np.load(yol)
    son = f if isinstance(f,np.ndarray) else f['sonuk']
    if son.shape!=(adet,):
        raise ValueError('LIFSON: köşe sayısı uyuşmuyor')
    def alan(ad,v):
        ozn(ad,v)
        return oku(ad).outputs['Fac']
    def mul(x,y): return M('MULTIPLY',x,y)
    def add(x,y): return M('ADD',x,y)
    def mad(x,y,z): return M('MULTIPLY_ADD',x,y,z)
    def sin(x): return M('SINE',x)
    def gauss(x,k):
        return M('EXPONENT',mul(mul(x,x),-1./(k*k)))
    eski = alan('lif_son',np.clip(son,0.,1.))
    yeni = mad(eski,-1.,1.)
    lf, cz, tn = [mul(v,eski) for v in (lf,cz,tn)]
    if iz is None:
        return lf,None,cz,None,tn
    iz,oyuk = mul(iz,eski),mul(oyuk,eski)
    if not VERI.exists():
        return lf,iz,cz,oyuk,tn
    # Eski çizgilerin gölgesi kav içine de gömülmüş. Yalnız
    # yeni örtünün altında bu gölgeyi nötr yüzeye yaklaştır.
    kav = oku('kav').outputs['Fac']
    links.new(add(mul(kav,eski),mul(yeni,.668)),r.inputs[0])
    with np.load(VERI) as d:
        j = d['i'][d['sec']]
        a = np.zeros(adet,'f4')
        fields = []
        for ad,v in zip(('faz','boy','ag','oluk','sinir','yay','guc'),d['iz'].T):
            a[j] = v
            fields.append(alan('alt_'+ad,a))
    faz,boy,ag,oluk,sinir,yay,guc = fields
    faz = mad(faz,.248,mul(sin(mad(faz,.197,mul(boy,.009))),.139))
    # Çizgi kimliği faza sabitlenir. İnce iz ve sığ demet
    # aynı yüzey koordinatını kullanır, kamera yönüne bağlı değildir.
    def ciz(k):
        u = mul(faz,1./k)
        i = M('FLOOR',add(u,.5))
        def zar(x):
            return M('FRACT',mul(sin(mad(i,x,1.41)),357.82))
        x,y,z = zar(4.121),zar(7.13),zar(1.538)
        a = sin(mad(boy,mad(x,.029,.015),mul(y,6.283)))
        b = sin(mad(boy,mad(z,.051,.022),mul(x,6.283)))
        w = add(.685,add(mul(a,.32),mul(b,.225)))
        d = M('SUBTRACT',u,add(i,mad(z,.19,-.095)))
        d = mad(d,3.41*k,mul(a,.19))
        d = M('DIVIDE',d,mad(w,.74,.35))
        val = mul(mad(y,.33,.67),w)
        if k==1.:
            return mul(val,add(mul(gauss(d,.34),.79),mul(gauss(d,.72),.21)))
        return mul(val,add(mul(gauss(d,.86),.71),mul(gauss(d,1.52),.29)))
    ince,kalin = ciz(1.),ciz(3.)
    w = mul(mul(yeni,ag),mad(eski,-.68,1.))
    if float(os.environ.get('SEKIL_GEC','1.5')):   # iki lif yönü üst üste binmesin: eski lif çabuk söner, yeni lif geç belirir
        k_ = float(os.environ.get('SEKIL_GEC','1.5')); w = mul(w,M('POWER',yeni,k_)); iz,oyuk = [mul(v,M('POWER',eski,k_)) for v in (iz,oyuk)]
    iz = add(iz,mul(w,M('MAXIMUM',mul(ince,1.02),mul(kalin,1.05))))
    oyuk = add(oyuk,mul(w,kalin))
    cz = add(cz,mul(yeni,M('MAXIMUM',mul(sinir,gauss(oluk,1.35)),mul(guc,gauss(yay,1.45)))))
    return lf,iz,cz,oyuk,tn


def uygula(yol,u,cikti):
    d = dict(np.load(yol))
    d['P'],d['N'],d['s'],d['sonuk'] = duzelt(d['P'],d['N'],d['s'],float(u))
    np.savez(cikti,**d)


if __name__=='__main__':
    import sys
    if sys.argv[1:] == ['kur']:
        kur()
    elif len(sys.argv)==5 and sys.argv[1]=='uygula':
        uygula(*sys.argv[2:])
    else:
        print(__doc__)
