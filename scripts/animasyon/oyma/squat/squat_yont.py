"""Q0_squat.npz -> Y_squat.npz. Bu klasörde python squat_yont.py çalıştırın.
Bütün fırça konumları ve genişlikleri mm. Ağ sırası ve yüz haritaları sabit.
"""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

AY = np.array([-1., 1., 1.])


def boy(v):
    return np.sqrt(np.einsum('...i,...i->...', v, v))


def gec(a, b, x):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t**3*(10. + t*(6.*t-15.))


def firca(*u):
    r = sum(t*t for t in u)
    return np.exp(-.5*r)*gec(10., 5., r)


def ic(a, b):
    return np.einsum('ij,ij->i', a, b)


def simetri(v, m, alt=None):
    """Tüm P[i]=A P[m[i]] kısıtlarını aynı anda sağla.
    Bire bir olmayan küçük dalları da bağlı oldukları çiftle birlikte çöz.
    """
    i = np.arange(len(m), dtype=np.int32)
    b = i[m[m] != i]
    a = .5*(v + v[m]*AY)
    if len(b):
        j = np.unique(np.r_[b, m[b], m[m[b]]])
        r = j.copy()
        for _ in range(16):
            if np.all(m[m[r]] == r):
                break
            r = m[m[r]]
        assert np.all(m[m[r]] == r)
        t, k = np.unique(np.minimum(r, m[r]), return_inverse=True)
        u = v[j].copy()
        s = np.where(r == t[k], 1., -1.)
        u[:, 0] *= s
        mean = np.stack([np.bincount(k, c) for c in u.T], 1)/np.bincount(k)[:, None]
        if alt is not None:
            # Ayak bileğinde zincirde en uzak iki kaynak noktasının
            # orta değeri, en büyük zorunlu kaymayı sınırlar.
            for g in np.flatnonzero(alt[t]):
                pts = u[k == g]
                dist = boy(pts[:,None]-pts[None,:])
                a1,a2 = np.unravel_index(dist.argmax(), dist.shape)
                if boy(pts-mean[g]).max() > .68:
                    mean[g] = (pts[a1]+pts[a2])*.5
        mean[t == m[t], 0] = 0.
        a[j] = mean[k]
        a[j, 0] *= s
    assert np.array_equal(a, a[m]*AY)
    return a


def yay(p, d, q, radius, rest=.8, passes=3):
    """Sınırda sönümlü örtük yüzey difüzyonu.
    Dörtgenin iki teğetinin metriğini kullan. Her yüzün hem dinlenme
    hem poz metriğinden katkı al. Katta komşu olmayan yüzler karışmaz.
    """
    use = radius > .08
    if not np.any(use):
        return
    f = q[use[q].any(1)]
    ids, inv = np.unique(f, return_inverse=True)
    f = inv.reshape(-1, 4)
    mask = use[ids]
    dt = .5*radius[ids][mask]**2/passes
    def met(X):
        a,b,c,e = X[ids][f].transpose(1,0,2)
        u = .5*((b-a)+(c-e))
        v = .5*((e-a)+(c-b))
        return np.array([ic(u,u), ic(v,v), ic(u,v)])
    E,G,F = rest*met(d)+(1.-rest)*met(p)
    area = np.sqrt(np.maximum(E*G-F*F, 1e-12))
    mass = np.bincount(f.ravel(), np.repeat(area*.25, 4))
    # Parametrik Laplasyen. Çapraz katsayılar eğik hücrelere yön verir.
    u,v,h = G/(2*area), E/(2*area), F/(2*area)
    rows = f[:,[0,1,2,3,0,1]].ravel()
    cols = f[:,[1,2,3,0,2,3]].ravel()
    val = np.stack([u,v,u,v,-h,h],1).ravel()
    T = coo_matrix((val,(rows,cols)),shape=(len(ids),)*2).tocsr()
    T = T+T.T
    L = (diags(np.asarray(T.sum(1)).ravel())-T).tocsr()[mask]
    A = (L[:,mask]+diags(mass[mask]/dt)).tocsc()
    fac = splu(A,permc_spec='MMD_AT_PLUS_A')
    a = p[ids].copy()
    for _ in range(passes):
        a[mask] -= fac.solve(L@a)
    p[ids[mask]] = a[mask]


def bolge(d, p, q, sec, w, islem):
    """Tam ağın sadece ilgili alt parçasını belleğe al."""
    f = q[sec[q].all(axis=1)]
    j, ix = np.unique(f, return_inverse=True)
    a = p[j].copy()
    islem(d[j], a, ix.reshape(-1,4), w[j])
    r = boy(a-p[j])
    print(islem.__name__, np.count_nonzero(r), 'köşe, en çok %.3f mm' % r.max(),
          'dinlenmede',d[j[r.argmax()]].round(1),flush=True)
    p[j] = a


def merkez(d, p, c):
    u,v = d.mean(0), p.mean(0)
    l,_,r = np.linalg.svd((d-u).T@(p-v))
    return v + (c-u)@l@r


def omuz(d, p, q, w):
    p0 = p.copy()
    xx,y,z = d.T
    x,s = abs(xx), np.sign(xx)
    h = np.c_[x,y,z]
    g = np.load('govde2.npz',allow_pickle=True)
    om,dr = [g['head'][list(g['bones']).index(k+'.L')].astype(float)*1000
             for k in ('upperarm01','lowerarm01')]
    dom,dd = boy(h-om), boy(h-dr)
    kilit = gec(1180,1230,z)*gec(1605,1560,z)*gec(330,295,x)*gec(78,113,dd)
    kilit *= gec(65,105,x)*np.maximum(gec(1300,1350,z),gec(202,168,x))
    # Kanadın alt kenarı ve onun göğüs kafesine bağlandığı yan yüz.
    gov = gec(.54,.22,w)
    kenar = gov*firca((x-164)/34,(y-44)/44,(z-1338-.28*(y-38))/26)
    yan = gov*firca((x-136)/37,(y-17)/47,(z-1281-.3*y)/36)
    arka = firca((x-179)/23,(y-69)/33,(z-1392-.5*(y-60))/23)
    kol = firca((x-190)/23,(y-69)/32,(z-1378-.3*(y-55))/19)*gec(.28,.7,w)
    dx = -10.3*kenar+5.8*yan+2.3*arka+3.0*kol
    dy = -3.6*kenar+4.8*arka+2.4*kol
    dz = -4.1*kenar+1.6*arka+4.2*kol
    # Ön deltoid ve pektoralisin üst kola yaklaştığı hat.
    on = firca((x-216)/42,(y+52)/32,(z-1475+.46*(x-206))/36)
    gogus = firca((x-155)/31,(y+77)/26,(z-1478+.27*(x-151))/37)
    dis = firca((x-239)/31,(y+23)/32,(z-1494+.7*(x-239))/28)
    dx += 1.0*on+4.8*gogus+2.9*dis
    dy -= 10.3*on+4.4*gogus+3.6*dis
    dz += 4.2*on+1.9*gogus+3.7*dis
    # Arka omuzdan üst kolun uzun başına doğru devam eden hacim.
    tr = firca((x-224)/33,(y-85)/27,(z-1442-.12*(x-225))/26)
    dx += 3.8*tr
    dy += 5.2*tr
    dz -= 1.9*tr
    p += np.stack((dx*s,dy,dz),1)*kilit[:,None]
    lat = gov*firca((x-161)/46,(y-36)/56,(z-1337-.34*(y-38))/44)
    gecis = firca((x-184)/29,(y-71)/38,(z-1390-.3*(y-60))/29)
    omon = firca((x-194)/54,(y+56)/37,(z-1488+.35*(x-190))/42)
    omar = firca((x-221)/45,(y-80)/40,(z-1430)/40)
    yaricap = kilit*np.sqrt(25.**2*lat + 12.**2*gecis + 18.**2*omon + 14.**2*omar)
    yay(p,d,q,yaricap,.55)
    # Yatay kalan alt yüzü gövdeye doğru yatır. Duruşta aynı
    # izdüşüme sıkışan ön ve arka kenarlarda ters yönlü teğet.
    eg = gov*firca((x-162)/29,(y-12)/47,(z-1341+.34*(y-15))/31)*kilit
    p[:,2] += 6.9*np.tanh((y-20)/29)*eg
    p[:,0] += s*2.3*eg*gec(38,-16,y)
    # Koltuk dibi ile yan duvar arasında kalan kısa sırtı yuvarla.
    yum = firca((x-164)/27,(y-13)/47,(z-1345+.38*(y-15))/29)
    yay(p,d,q,17.*yum*gov*kilit,.17,3)
    # Ön koltuk kıvrımını humerusa doğru yay. Göğüs dış kenarını
    # öne-dışa al, deltoidin alt ucuyla biseps arasını yuvarla.
    kiris = firca((x-174)/34,(y+69)/25,(z-1469+.37*(x-174))/26)*kilit
    bas = firca((x-223)/30,(y+47)/23,(z-1446+.48*(x-223))/26)*kilit
    uc = firca((x-247)/28,(y+31)/20,(z-1430+.50*(x-247))/23)*kilit
    p[:,0] += s*(4.7*kiris+1.6*bas-3.6*uc)
    p[:,1] -= 6.9*kiris+4.0*bas+3.6*uc
    p[:,2] += 1.4*kiris-4.1*bas+3.0*uc
    yay(p,d,q,10.*bas+5.*kiris,.32,2)
    # Bisepsin köküyle ön omuz arasındaki kısa sıkışmayı yay.
    gecis_on = firca((x-232)/26,(y+41)/17,(z-1436+.44*(x-234))/22)*kilit
    p[:,0] -= s*2.5*gecis_on
    p[:,1] += 2.3*gecis_on
    p[:,2] -= 8.0*gecis_on
    yay(p,d,q,8.0*gecis_on,.78,2)
    # Üst kolun arka iç yüzünde sıkışmış teğetleri hafifçe aç.
    ac = 2.7*np.tanh((y-71)/13)*firca((x-182)/22,(y-71)/29,(z-1376)/25)*kilit
    p[:,0] += s*.90*ac
    p[:,2] -= .44*ac
    # Örnek betikteki omuz merkezi ölçümünü sabit tut.
    sabit = gec(145,106,dom)*gec(.10,.399,w)*kilit
    for a in (1,-1):
        j = np.flatnonzero((s==a)&(w>.4))
        i = j[np.argpartition(dom[j],20000)[:20000]]
        c = om*[a,1,1]
        hedef = merkez(d[i],p0[i],c)
        b = s==a
        for _ in range(4):
            delta = merkez(d[i],p[i],c)-hedef
            p[b] -= sabit[b,None]*delta
        print('  merkez mm',boy(merkez(d[i],p[i],c)-hedef).round(6))
    assert np.all(p[dd<78]==p0[dd<78])


def legen(d,p,q,w):
    xx,y,z = d.T
    x,s = abs(xx),np.sign(xx)
    # Büyük trokanterin önündeki içe katlanmayı aç, kalça yanını koru.
    yan = firca((x-155)/35,(y+63)/38,(z-1056+.30*(y+60))/34)
    dol = firca((x-159)/36,(y+27)/47,(z-1004)/50)
    alt = firca((x-112)/49,(y-58)/30,(z-900-.65*(y-50))/38)
    p[:,0] += s*(8.6*yan+2.7*dol+1.6*alt)
    p[:,1] += 1.3*yan+1.2*dol
    p[:,2] += 3.7*yan-2.0*alt
    # Kalça önü, dış kıvrım ve alt sınır boyunca farklı genişlikler.
    kiv = firca((x-154)/37,(y+57)/37,(z-1052+.38*(y+60))/36)
    on = firca((x-109)/44,(y+117)/29,(z-1022-.12*(x-109))/50)
    yuz = firca((x-114)/48,(y-55)/35,(z-908-.6*(y-50))/40)
    # Leğen altındaki geriye dönen küçük yüzeyleri iki tarafta birden çöz.
    dip = firca(xx/33,(y+41)/53,(z-951)/40)
    iceri = firca(xx/45,(y+104)/30,(z-996)/41)
    sinir = gec(788,845,z)*gec(1160,1115,z)
    r = sinir*np.sqrt(21.**2*kiv+11.**2*on+9.**2*yuz+15.**2*dip+10.**2*iceri)
    yay(p,d,q,r,.9,4)
    # Uyluk üstü ve leğen altı birbirine dönüyor. Birbirine yapışan
    # iki tarafı kat boyunca ayır ve dışa doğru incelterek bitir.
    kat = firca((x-131)/40,(y+104)/41,(z-1051)/27)
    ac = 3.3*np.tanh((z-1051-.14*(x-130))/10)*kat
    p[:,0] -= .64*s*ac
    p[:,1] += .40*ac
    p[:,2] += .66*ac
    yay(p,d,q,4.5*kat,.9,2)
    # Dış kat ucunda küçük bir çukur kalmaması için dönüşü genişlet.
    uc = firca((x-152)/28,(y+76)/29,(z-1054)/35)
    p[:,0] += s*5.1*uc
    p[:,2] += 1.5*uc
    yay(p,d,q,25.*uc,.16,4)
    # Dar katın içte döndüğü yerde, iki yandaki farklı kabartma
    # yüksekliklerine de pay bırak.
    ic = firca((x-102)/17,(y+122)/19,(z-1042)/20)
    pay = 2.55*np.tanh((z-1038)/11)*ic
    p[:,0] -= .65*s*pay
    p[:,1] += .21*pay
    p[:,2] += .73*pay
    yay(p,d,q,14.5*ic,.68,3)
    # Leğen önüne yaklaşan uyluk. Sıkışmayı iki tarafa paylaştır.
    u = z-932-.69*(x-104)
    v = z-1148-.14*(x-118)
    bacak = firca((x-105)/29,(y+128)/27,u/30)
    govde = firca((x-118)/28,(y+105)/30,v/31)*gec(1220,1180,z)
    # Kıvrımın alt ucu öne, üst ucu yukarı dönük.
    t = gec(913,974,z)
    r = gec(1160,1110,z)
    p[:,0] += s*(6.7*(.72-.19*t)*bacak-6.1*(.68-.16*r)*govde)
    p[:,1] -= 6.7*(.68-.63*t)*bacak-6.1*(.66-.60*r)*govde
    p[:,2] -= 6.7*(.22+.64*t)*bacak-6.1*(.31+.53*r)*govde
    # Ayrıntı katmanında iki kabarık şeridin karşılaştığı kısım.
    iz = .96*firca((x-116)/14,(y+128)/21,(z-948)/14)
    p[:,0] += s*.70*iz
    p[:,1] -= .48*iz
    p[:,2] -= .53*iz
    # Basıyla yana yayılan üst uyluk ve kalça dışı.
    dis = firca((x-166)/22,(y+87)/36,(z-921)/60)*gec(785,825,z)
    p[:,0] += s*2.8*dis
    p[:,2] += 1.55*dis


def diz(d,p,q,w):
    xx,y,z = d.T
    x = abs(xx)
    # Popliteal kıvrımın yalnızca arka yüzünde dönüşe küçük bir yarıçap ver.
    kat = firca((x-106)/29,(z-635)/15)*gec(21,35,y)*gec(621,630,z)
    ac = 1.7*gec(627,642,z)*kat
    p[:,0] -= .14*np.sign(xx)*ac
    p[:,1] += .28*ac
    p[:,2] += .95*ac
    yay(p,d,q,4.8*kat,.9,2)
    # Baldır sabit. Temas diskinin merkezini uyluğun içine al,
    # iki kenara daha sığ bir kabarıklık ver.
    a = (x-106)/18
    b = (z-740+.12*(x-106))/21
    r = np.sqrt(a*a+b*b)
    t = (3.96*firca(a,b)-.68*firca((r-1.94)/.50))*gec(19,41,y)
    t *= gec(682,707,z)*gec(801,776,z)
    p += t[:,None]*np.stack((-.30*np.sign(xx),np.full(len(t),.40),
                              np.full(len(t),.866)),1)


def normal(p, q, m, n0):
    # Dörtgen köşegenlerinin vektörel çarpımıyla alan ağırlıklı normal.
    nn = np.zeros_like(p,dtype=float)
    for f in np.array_split(q,8):
        a = np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]])
        for k in range(3):
            nn[:,k] += np.bincount(f.ravel(),a[:,k].repeat(4),minlength=len(p))
    if ic(nn,n0).sum()<0:
        nn *= -1
    nn = simetri(nn,m)
    # Bu ağda eşleme sonrası her gruba en az bir alan katkısı gelir.
    assert np.all(boy(nn)>1.e-12)
    nn /= boy(nn)[:,None]
    assert np.isfinite(nn).all()
    return nn.astype('f4')


def yap():
    kaynak = np.load('Q0_squat.npz')
    q = np.load('B_din.npz')['Q']
    m = np.load('ayna.npy')
    d = np.load('D_0_B.npz')['P'].astype(float)*1000
    p0 = kaynak['P'].astype(float)*1000
    assert len(d)==len(m)==len(p0)==2397665
    assert q.shape[1]==4 and np.min(q)==0 and np.max(q)==len(p0)-1
    W = np.load('agirlik.npz')
    a = list(W['ad'])
    w = W['W'].astype(float)
    kol = w[:,[a.index(k) for k in ('klL','klR','elL','elR')]].sum(1)/w.sum(1)
    del w
    p = p0.copy()
    x,y,z = d.T
    bolge(d,p,q,(z>1160)&(z<1625)&(abs(x)>45)&(abs(x)<350),kol,omuz)
    bolge(d,p,q,(z>775)&(z<1230)&(kol<.05),kol,legen)
    bolge(d,p,q,(z>602)&(z<812)&(kol<.05)&(y>10),kol,diz)
    # Korunan bölgelerde yalnız zorunlu aynalama farkına izin ver.
    sabit = (z<620) | (z>1605) | (abs(x)>330) | ((z<705)&(y<10))
    assert np.array_equal(p[sabit],p0[sabit])
    p = (simetri(p,m,z<400)*.001).astype('f4')
    n = normal(p.astype(float)*1000,q,m,kaynak['N'])
    for a in (p,n):
        assert a.shape==(2397665,3) and np.array_equal(a,a[m]*AY)
    print('Q0 farkı en çok %.3f mm'%boy(p.astype(float)*1000-p0).max())
    np.savez('Y_squat.npz',P=p,N=n)


if __name__ == '__main__':
    yap()

