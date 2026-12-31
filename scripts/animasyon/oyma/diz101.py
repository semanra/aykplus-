"""python -B diz101.py  |  önce cizgi101.py ile yüzeyleri yaz.
Koordinatlar ve yerel kabartılar mm. Çıktıda P metre, N birim vektör.
"""
import numpy as np


def gec(a,b,x):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def g(t):
    return np.exp(-t*t)


def bolge(p):
    x,y,z = p.T
    i = np.flatnonzero((x>34)&(x<159)&(z>482)&(z<655))
    x,y,z = p[i].T
    a = 58*np.arctan2(x-106,-y-14)
    # Eski kapak ve bağın çevresi. İçteki iki çaprazın tüm uzunluğuna
    # sadece yüzey maskesi uzanır. İç baldır kancasına değmez.
    maske = (gec(652,636,z)*gec(489,528,z)*gec(-59,-28,a)*gec(42,24,a)
             *gec(-30,-51,y))
    capraz = (gec(-122,-79,a)*gec(16,-7,a)
              *gec(52,22,abs(z-529+.51*a))*gec(494,519,z)
              *np.maximum(gec(-30,-42,y),gec(555,568,z)))
    m = np.maximum(maske,capraz)
    return tuple(q[m>0] for q in (i,maske,capraz,a))


def profil(q):
    x,y,z = q.T
    # Yuvarlak köşeli ters üçgen: küçük iç üçgen + 14 mm yarıçap (d2, 9 mm köşeler sivri duruyordu).
    v = (z-611.5)*1.035
    u = (x-102.5+.078*v)*1.045
    X = abs(u)
    t = np.clip((9.5*X+17*(v+8.5))/(9.5**2+17**2),0,1)
    d1 = np.hypot(X-9.5*t,v+8.5-17*t)
    d2 = np.hypot(np.maximum(X-9.5,0),v-8.5)
    d = np.minimum(d1,d2)*np.where((v<=8.5)&(17*X<=9.5*(v+8.5)),-1,1)-14
    # Üst düzlem hafif kavisli, yan yüzlerin geçişi alt uca doğru açılır.
    d -= 1.85*g((v+1)/10)+(.95-.12*u)*g((v-21)/8)*g(u/18)
    w = gec(589,542,z)
    r = x-(103.5+10*w)
    # Uyluk ucuna doğru kademeli geçiş, altta kirişe oturan dar uç.
    kemik = .5-.5*np.tanh((d+1.5)/6.8)
    bag = gec(600,581,z)*gec(524,553,z)
    kiris = bag*np.exp(-.69*abs(r/(9.5+.95*g((z-582)/11)))**3)
    cikinti = g(r/10)*g((z-545)/14)
    cukur = g((abs(r)-17)/7.3)*g((z-574)/18)
    yan = g((d-5)/5.5)*gec(7,18,X)
    return u,v,d,r,kemik,bag,kiris,cikinti,cukur,yan


def yerel(q):
    u,v,d,r,kemik,bag,kiris,cikinti,cukur,yan = profil(q)
    tepe = g(u/19)*g((v-4)/20)
    n = 3.10*kemik+.84*tepe+1.58*kiris+1.09*cikinti-.78*cukur-.32*yan
    # Yüzeyi üst yanlarda aç, altta merkeze topla.
    en = .52*np.tanh(u/13)*np.tanh((v+3)/13)*kemik-.21*kiris
    boy = -.46*kemik*g(u/12)*g((v+14)/12)+.26*kiris
    return np.stack([n,en,boy],1)


def birim(x):
    return x/np.maximum(1.e-15,np.linalg.norm(x,axis=1,keepdims=True))


def komsu(Q,i,sayi):
    s = np.full(sayi,-1,np.int32)
    s[i] = np.arange(len(i))
    q = Q[(s[Q]>=0).any(1)]
    a,b = q.ravel(),np.roll(q,-1,axis=1).ravel()
    a,b = np.r_[a,b],np.r_[b,a]
    m = s[a]>=0
    return s[a[m]],b[m]


def cerceve(p,n,i,l,b,agirlik):
    # Dinlenmede dışarı doğru teğeti komşu kenarların doğrusal
    # birleşimiyle tanımla. Aynı katsayılarla pozdaki teğeti bul.
    N = birim(n[i].astype(float))
    kenar = (p[b].astype(float)-p[i[l]])*1000
    if agirlik is None:
        U = birim((np.array([1.,0.,0.])-N*N[:,0,None])*np.sign(p[i,:1]))
        V = np.cross(N,U)
        A = np.stack([(kenar*e[l]).sum(1) for e in (U,V)],1)
        mat = np.zeros((len(i),2,2))
        np.add.at(mat,l,A[:,:,None]*A[:,None,:])
        agirlik = (A*np.linalg.inv(mat)[l,:,0]).sum(1)
    T = np.zeros_like(N)
    np.add.at(T,l,kenar*agirlik[:,None])
    U = birim(T-N*(T*N).sum(1)[:,None])
    V = np.cross(N,U)*np.sign(P0[i,:1])
    return np.stack([N,U,V],1),agirlik


def normaller(p,n,Q,i):
    sec = np.zeros(len(p),bool)
    sec[i] = True
    q = Q[sec[Q].any(1)]
    a,b,c,d = p[q].astype(float).transpose(1,0,2)
    v = np.cross(c-a,d-b)
    s = np.zeros_like(p,dtype=float)
    for j in q.T:
        np.add.at(s,j,v)
    m = birim(s[i])
    m *= np.sign((m*n[i]).sum())
    son = n.copy()
    son[i] = m
    return son,q


def uygula(ad,i,yer,Q,l,b,agirlik):
    with np.load('Q0_'+ad+'.npz') as veri:
        p,n = veri['P'],veri['N']
    F,_ = cerceve(p,n,i,l,b,agirlik)
    delta = np.einsum('ij,ijk->ik',yer,F)
    oran = {'ayakta':1.,'bas':.78,'orta':.82}[ad]
    o = p.copy()
    o[i] = p[i]+delta*(oran*.001)
    son,q = normaller(o,n,Q,i)
    for f in (q[:,[0,1,2]],q[:,[0,2,3]]):
        def alan(a):
            v,w,u = a[f].astype(float).transpose(1,0,2)
            return np.cross(w-v,u-v)
        assert ((alan(p)*alan(o)).sum(1)>0).all()
    buyuk = np.linalg.norm(o[i]-p[i],axis=1).max()*1000
    assert buyuk<=4 and np.isfinite(son).all()
    if ad=='bas':
        def dene(u,v):
            fark = np.maximum(0,18-v)-np.maximum(0,18-u)
            assert fark.max()<=1.e-5, fark.max()
            print('Temas, en az z (mm)',u.min(),v.min(),'ek batma',fark.max())
        dene(1000*p[i,2],1000*o[i,2])
        h0,h1 = [np.load('t'+no+'_bas_h.npy')[0] for no in '45']
        dene(1000*p[:,2]+n[:,2]*h0,1000*o[:,2]+son[:,2]*h1)
    dosya = 'Y_'+ad+'.npz'
    np.savez(dosya,P=o,N=son)
    dis = np.ones(len(p),bool)
    dis[i] = False
    with np.load(dosya) as test:
        for isim,eski in [('P',p),('N',n)]:
            yeni = test[isim]
            assert yeni.shape==eski.shape==(2397665,3) and yeni.dtype==eski.dtype
            assert np.array_equal(yeni.view('u4')[dis],eski.view('u4')[dis])
    print(dosya,'en büyük yer değiştirme mm',round(float(buyuk),3),'bölge dışı P,N farkı 0',flush=True)


if __name__=='__main__':
    D = np.load('D_0_B.npz')
    P0,N0 = D['P'],D['N']
    Q = np.load('B_din.npz')['Q']
    mi = np.load('ayna.npy')
    p = P0.astype(float)*1000
    i,m,_,a = bolge(p)
    s = m*gec(643,636,p[i,2])*gec(510,533,p[i,2])*gec(39,28,abs(a))
    yer = yerel(p[i])*s[:,None]
    sec = np.linalg.norm(yer,axis=1)>1.e-4
    i,yer = i[sec],yer[sec]
    assert np.array_equal(mi[mi[i]],i)
    i,yer = np.r_[i,mi[i]],np.vstack([yer,yer])
    print('Dizler',len(i),p[i].min(0),p[i].max(0))
    l,b = komsu(Q,i,len(P0))
    _,agirlik = cerceve(P0,N0,i,l,b,None)
    for ad in ['ayakta','bas','orta']:
        uygula(ad,i,yer,Q,l,b,agirlik)
