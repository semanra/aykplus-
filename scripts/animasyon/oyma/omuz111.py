"""Q0_bas ve Q0_orta için yerel yüzey düzeltmesi. Çalıştırma: python omuz111.py

Şekil alanları dinlenme ağında mm ile tarif edilir. Çıktılar metre, float32.
İsteğe bağlı tek argüman çıktı önekidir (varsayılan Y).
"""
import sys
import numpy as np


def gec(a, b, x):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*t*(10. + t*(6.*t-15.))


def yumusak(*u):
    r2 = sum(v*v for v in u)
    return np.exp(-.5*r2) * gec(10., 5., r2)


def norm(v):
    return np.linalg.norm(v, axis=-1)


def merkez(d, p, c):
    """elolc.nokta ile aynı katı dönüş uyumu."""
    a, b = d.mean(0), p.mean(0)
    u, _, v = np.linalg.svd((d-a).T @ (p-b))
    r = (u @ np.diag([1., 1., np.sign(np.linalg.det(u@v))]) @ v).T
    return b + r@(c-a)


def alan(d, kol, orta):
    xx, y, z = d.T
    x, s = abs(xx), np.sign(xx)
    # Oturuşta üst gövdenin yataydaki yönü, Q0'daki karşılıklı dilimlerden.
    aci = 0. if orta else np.deg2rad(6.5)
    yan = np.array([np.cos(aci), np.sin(aci), 0.])
    arka = np.array([-np.sin(aci), np.cos(aci), 0.])

    # Kanadın alt dış köşesini geriden öne doğru incelt, aşağıya
    # yumuşak bağla. Koltuk içinin doğal girintisini koru.
    govde = gec(.44, .16, kol)
    kanat = govde * yumusak((x-160)/35, (y-39)/48, (z-1331-.14*(y-35))/24)
    yanbel = govde * yumusak((x-131)/32, (y-16)/51, (z-1276)/32)
    en = -5.9*kanat + 1.35*yanbel
    derinlik = -2.9*kanat*gec(5, 72, y)

    # Arka koltuk kıvrımı. Uzun başın iç kenarını biraz dışa al.
    kolici = gec(.37, .76, kol)*yumusak((x-183)/25, (y-75)/33, (z-1366)/21)
    en += 6.5*kolici
    derinlik -= 1.4*kolici

    # Arka deltoid ile triseps arasında eğimli ve kısa bir geçiş.
    omuz = yumusak((x-230)/32, (y-84)/29, (z-1436-.25*(x-230))/20)
    en += 2.9*omuz
    derinlik += (6.55 if orta else 5.75)*omuz

    # Göğüs altındaki ilk karın dilimi. Kaburga yanını ve alt sırayı tut.
    gogus = gec(-88, -135, y)*yumusak((xx/100)**2, (z-1376-.0005*(x*x-2500))/15)
    derinlik += (7.65 if orta else 7.35)*gogus
    derinlik -= 1.85*gec(-112, -141, y)*yumusak(xx/95, (z-1411)/21)
    # Yalnız başlangıçtaki bel kavsi. Omurga oluğu boyunca aynı alan.
    if not orta:
        bel = gec(-20, 44, y)*gec(145, 65, x)*yumusak((z-1189)/46)
        derinlik += 5.7*bel

    # Kol içi ve omuz arkasındaki sıkışmanın ana doğrultularını,
    # 12 mm çevrelerde dinlenme -> poz teğet dönüşümünden ölçtük.
    # Teğet boyunca yelpaze gibi hafifçe aç, derin oluğa yük bindirme.
    if orta:
        u = .86*(y-22) + .34*(z-1367) - .33*(x-191)
        ac = 5.6*np.tanh(u/17)*yumusak((x-191)/25, (y-22)/36,
                                      (z-1367-.25*(y-22))/23)
    else:
        # Başlangıçta sıkışan sol kolun ön tarafına doğru biraz daha uzan.
        u = .87*(y-12) + .34*(z-1369) - .35*(x-193)
        ac = 8.*np.tanh(u/25)*yumusak((x-193)/25, (y-12)/45, (z-1369)/23)
        ac[s < 0] = 0.
    ac *= gec(.03, .52, kol)
    en -= (.4 if orta else .1)*ac
    derinlik += .35*ac
    yuk = .89*ac
    u = .64*(x-230) - .47*(y-84) - .61*(z-1447)
    ac = 4.8*np.tanh(u/15)*yumusak((x-230)/37, (y-84)/34, (z-1447)/32)
    en += .60*ac
    derinlik += (.12 if orta else -.18)*ac
    yuk -= .77*ac
    v = (en*s)[:, None]*yan + derinlik[:, None]*arka
    v[:, 2] += yuk
    oluk = np.sqrt((x-172)**2 + (.8*(y-77))**2 + (z-1403)**2)
    v *= gec(7, 35, oluk)[:, None]
    return v


def normaller(p, n0, degisti):
    # Yer değiştiren köşelerin bir halkasındaki TÜM yüzlerin alan katkısı.
    # Diğer köşelerde hazır N bit düzeyinde korunur.
    q = np.load('B_din.npz')['Q']
    komsu = np.zeros(len(p), bool)
    komsu[q[degisti[q].any(1)].ravel()] = True
    i = np.flatnonzero(komsu)
    q = q[komsu[q].any(1)]
    a = np.cross(p[q[:, 2]].astype(float)-p[q[:, 0]],
                 p[q[:, 3]].astype(float)-p[q[:, 1]])
    n = np.stack([np.bincount(q.ravel(), v.repeat(4), len(p))[i] for v in a.T], 1)
    n /= norm(n)[:, None]
    n *= np.sign((n*n0[i]).sum())
    assert np.isfinite(n).all()
    print('  normal açı farkı en çok %.2f derece' %
          np.degrees(np.arccos(np.clip((n*n0[i]).sum(1).min(), -1., 1.))))
    n0[i] = n
    return n0


def yap(poz, onek, D, w, mi, ek):
    orta = poz == 'orta'
    kaynak = np.load('Q0_'+poz+'.npz')
    p = kaynak['P']
    # Ön kol ve el alanın dışında. Dirsek çevresini de tümüyle kilitle.
    j = np.flatnonzero((D[:, 2] > 1.10) & (D[:, 2] < 1.60) & (abs(D[:, 0]) < .37))
    d = D[j].astype(float)*1000
    kol = w[j]
    x, y, z = d.T
    sag = x < 0
    yerel = d.copy()
    yerel[:, 0] = abs(x)
    omuz, dirsek = ek['L']
    do = norm(yerel-omuz)
    dd = norm(yerel-dirsek)
    sinir = gec(1105, 1155, z)*gec(1595, 1570, z)*gec(340, 300, abs(x))
    sinir *= gec(70, 105, dd)*np.maximum(gec(1330, 1355, z), gec(205, 160, abs(x)))
    v = alan(d, kol, orta)*sinir[:, None]
    r = norm(v)
    fazla = r > 7.3
    v[fazla] *= ((7.3+.57*np.tanh((r[fazla]-7.3)/.57))/r[fazla])[:, None]
    # Omuz merkezinin ölçüldüğü 20 bin köşenin tamamında sabit,
    # dışında kademeli sönen çok küçük bir öteleme ile merkezi sabitle.
    sabit = gec(145, 107, do)*gec(.12, .399, kol)*sinir
    olcum = []
    for taraf, mask in [('L', ~sag), ('R', sag)]:
        c, e = ek[taraf]
        a = np.flatnonzero(mask & (kol > .4))
        r = norm(d[a]-c)
        i = a[np.argpartition(r, 20000)[:20000]]
        assert np.all(sabit[i] == 1)
        pp = p[j[i]].astype(float)*1000
        once = merkez(d[i], pp, c)
        fark = merkez(d[i], pp+v[i], c) - once
        v[mask] -= sabit[mask, None]*fark
        olcum.append((i, c, once))
    if orta:
        # Sadece eklenen alanı aynala. Q0'ın korunan kısımlarına dokunma.
        ters = np.full(len(p), -1, np.int32)
        ters[j] = np.arange(len(j))
        k = ters[mi[j]]
        assert np.all((k >= 0) | (norm(v) == 0))
        v[k < 0] = 0.
        m = k >= 0
        v[m] = .5*(v[m] + v[k[m]]*[-1., 1., 1.])
    v[norm(v) < .0001] = 0.
    yeni = (p[j].astype(float)+v*.001).astype('f4')
    mm = norm(yeni.astype(float)-p[j])*1000
    degisti = np.zeros(len(p), bool)
    degisti[j] = mm > 0
    print(poz, 'köşe', degisti.sum(), 'en çok %.3f mm'%mm.max())
    assert mm.max() <= 8 and np.all(mm[dd <= 70] == 0)
    for i, c, once in olcum:
        hata = norm(merkez(d[i], yeni[i].astype(float)*1000, c)-once)
        print('  omuz merkezi farkı %.6f mm'%hata)
        assert hata < .001
    p[j] = yeni
    n = normaller(p, kaynak['N'], degisti)
    np.savez(onek+'_'+poz+'.npz', P=p, N=n)


if __name__ == '__main__':
    D = np.load('D_0_B.npz')['P']
    mi = np.load('ayna.npy')
    veri = np.load('agirlik.npz')
    w = veri['W']
    ad = list(veri['ad'])
    kol = sum(w[:, ad.index(a)] for a in ('klL','elL','klR','elR')) / w.sum(1)
    del w
    g = np.load('govde2.npz', allow_pickle=True)
    ek = {s: [g['head'][list(g['bones']).index(k+'.'+s)].astype(float)*1000
              for k in ('upperarm01','lowerarm01')] for s in 'LR'}
    for poz in ('bas', 'orta'):
        yap(poz, sys.argv[1] if len(sys.argv)>1 else 'Y', D, kol, mi, ek)
