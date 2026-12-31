"""python kalca93.py [y/h_son.npz]  |  y/L30b.npz -> oturma teması ve sağ bel."""
import sys
import numpy as np
from scipy.spatial import cKDTree


def gec(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def bel(p):
    # Gövde çevresinde yay uzunluğu ve yükseklik. Yerel ikinci derece
    # yüzey, belin geniş kavsini tutarken kısa yatay kırışıkları alır.
    x,y,z = p.T
    r = np.hypot(x+8, y+112)
    a = 140*np.arctan2(y+112, -x-8)
    w = gec(-17,31,a)*gec(202,138,a)*gec(152,183,z)*gec(250,221,z)
    i = np.flatnonzero(w>0)
    j = np.flatnonzero((a>-58)&(a<245)&(z>110)&(z<299))
    uv = np.c_[a/9, z/10]
    tree = cKDTree(uv[j])
    delta = np.zeros(len(r))
    for k in np.array_split(i, 1+len(i)//250):
        d,l = tree.query(uv[k],k=420)
        u,v = (uv[j[l]]-uv[k,None]).transpose(2,0,1)
        A = np.stack([np.ones_like(u), u, v, u*v, u*u, v*v], axis=1)
        B = A*np.exp(-.5*d[:,None]**2)
        fit = np.linalg.solve(B@A.transpose(0,2,1), B@r[j[l]][:,:,None])
        delta[k] = (fit[:,0,0]-r[k])*w[k]
    return delta[:,None]*np.c_[x+8,y+112,0*z]/r[:,None]


def otur(p):
    x,y,z = p.T
    # Pozdaki oluk aşağıya doğru x=-26 mm civarında, arkaya doğru eğik.
    u = x+26+.13*y
    w = gec(-110,-23,y)*gec(136,64,z)*gec(201,146,abs(u))
    ic = -.40*u*np.exp(-(u/52)**2)*gec(100,44,z)
    yan = 1.92*np.tanh(u/80)*gec(45,108,abs(u))
    arka = 4.1*gec(-86,18,y)*(.74+.26*gec(0,35,abs(u)))
    # Düzleşmeyi temas alanından dışa taşır. Alt yüzün iki yanında
    # kabartma kalınlığı farklı olduğundan iki farklı eşik kullanılır.
    h = z-19.1-3.2*gec(-12,52,u)
    bas = -.51*np.logaddexp(0,h*1.4)/1.4*np.exp(-(h/24)**2)
    return w[:,None]*np.c_[ic+yan, arka, bas]


def normal(P,N,degis):
    Q = np.load("B_din.npz")["Q"]
    q = Q[degis[Q].any(1)]
    a,b,c,d = P[q].astype(float).transpose(1,0,2)
    v = np.cross(c-a,d-b)
    m = np.zeros_like(P,dtype=float)
    for i in q.T:
        np.add.at(m,i,v)
    m = m[degis]
    m /= np.linalg.norm(m,axis=1,keepdims=True)
    m *= np.sign(np.sum(m*N[degis]))
    out = N.copy()
    out[degis] = m
    return out


def aralik(p, q, h):
    # y=0 ve z=h mm doğrusu ile dörtgenlerin üçgenlerinin kesişimi
    t = p[np.vstack((q[:,[0,1,2]],q[:,[0,2,3]]))].astype(float)*1000
    a,b,c = t.transpose(1,0,2)
    u,v = b-a,c-a
    det = u[:,1]*v[:,2]-u[:,2]*v[:,1]
    with np.errstate(divide='ignore', invalid='ignore'):
        s = (-a[:,1]*v[:,2]-(h-a[:,2])*v[:,1])/det
        r = ((h-a[:,2])*u[:,1]+a[:,1]*u[:,2])/det
    m = (s>=0)&(r>=0)&(s+r<=1)
    x = np.sort((a[:,0]+s*u[:,0]+r*v[:,0])[m])
    return np.diff(x).item() if len(x)==2 else np.nan


def olc(P,O):
    # İç yöndeki hareketler eni artırmaz. Dışa doğru olanları ayrı ölç.
    x,y,z = P.T*1000
    u = x+26+.13*y
    dx = (O[:,0]-P[:,0])*1000
    print('dışa mm', -dx[u<0].min(), dx[u>0].max())
    assert dx[u>0].max()-dx[u<0].min()<=4
    Q = np.load('B_din.npz')['Q']
    q = Q[((abs(u)<90)&(abs(y)<8)&(z<100))[Q].any(1)]
    for h in (30,35,40,45,50,55,60):
        once,son = aralik(P,q,h),aralik(O,q,h)
        assert 0 < son < once
        print('y=0, z=%d mm aralık %.2f -> %.2f'%(h,once,son))
    # İki üçgenin de yönü korunmalı.
    q = Q[np.any((P!=O).any(1)[Q],axis=1)]
    for f in (q[:,[0,1,2]],q[:,[0,2,3]]):
        def alan(A):
            a,b,c = A[f].astype(float).transpose(1,0,2)
            return np.cross(b-a,c-a)
        assert ((alan(P)*alan(O)).sum(1)>0).all()


def yap(hedef):
    veri = np.load('y/L30b.npz')
    P,N = veri['P'],veri['N']
    X,Y,Z = np.load('D_0_B.npz')['P'].T*1000
    W = np.load('agirlik.npz')['W']
    govde = (W[:,[6,7,9,10]].sum(1)<.05*W.sum(1)) & (abs(X)<220)
    kal = govde & (Z>885)&(Z<1100)&(Y>0)&(P[:,1]>-.110)&(P[:,2]<.136)
    sag = govde & (X<-30)&(Z>970)&(Z<1175)&(P[:,2]>.138)
    assert not (kal&sag).any()
    O = P.copy()
    for maske,fonk in [(kal,otur),(sag,bel)]:
        i = np.flatnonzero(maske)
        p = 1000*P[i].astype(float)
        if fonk==otur:
            w = gec(0,36,Y[i])*gec(885,937,Z[i])*gec(1100,1070,Z[i])
        else:
            w = gec(-30,-75,X[i])*gec(970,1020,Z[i])*gec(1175,1140,Z[i])
        ofset = fonk(p)*w[:,None]
        O[i] = (p+ofset)*.001
        print(fonk.__name__, 'mm', ofset.min(0).round(3), ofset.max(0).round(3))
    fark = (P!=O).any(1)
    M = normal(O,N,fark)
    dis = ~(kal|sag)
    assert np.isfinite(M).all() and np.isfinite(O).all()
    assert np.array_equal(P[dis],O[dis]) and np.array_equal(N[dis],M[dis])
    print('bölge dışı fark P,N 0 | değişen',fark.sum())
    olc(P,O)
    print('normal açı farkı',np.rad2deg(np.arccos((M[fark]*N[fark]).sum(1).clip(-1,1))).max())
    np.savez(hedef,P=O,N=M)


if __name__=='__main__':
    yap(sys.argv[1] if len(sys.argv)>1 else 'y/h_son.npz')
