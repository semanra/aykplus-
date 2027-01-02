"""94 Good Morning: bar üst sırt kasının üstünde; diz az bükük, kalça geriye, sırt düz, gövde paralele yaklaşır."""
from poz import *; import squat_d as SQ
NO,AD=94,"13 Good Morning"; DISA,GEN=6.,.100; KAM=[74,5,5.4,.86,.06]; ALET=[("bar","bar",dict(pr=.155))]; BAR_KG=35; KAS={26:1.,27:1.,18:1.,19:.6,13:.6}; EX=.345; BY=None
def poz(u):
    global BY
    F={s:ayak(s,GEN,0,DISA) for s in "LR"}; A=F["L"][0]; e=3+72*u; diz=13+8*u
    if BY is None: d0,b0,_=SQ.squat(0.); T=kur(d0); BY=T["gogus"][0].T@(b0-T["gogus"][1])      # barın sırttaki yeri: squat'takiyle aynı (göğüs eksenine göre)
    def kur_(kap):
        r=on_yon(DISA,"L"); Kn=A+LK*(np.sin(rd(kap))*r+np.cos(rd(kap))*np.array([0,0,1])); t=rd(kap-diz); H=Kn+LU*np.array([0,-np.sin(t),np.cos(t)]); q=yeni(); govde(q,[0,H[1],H[2]],egim=e,bel=2*u,boyun=-24*u-2); [q.__setitem__("kus"+s,np.array(SQ.squat(0.)[0]["kus"+s])) for s in ()]; kusak(q,yukari=3,geri=12); [basan(q,s,*F[s],DISA) for s in "LR"]; return q
    bar=lambda q:(lambda T:T["gogus"][0]@BY+T["gogus"][1])(kur(q))
    kap=coz1(lambda k:agirlik_merkezi(kur_(k),[(BAR_KG,bar(kur_(k)))])[1]-(A[1]-.055),-16,22,16); d=kur_(kap); b=bar(d); R=kur(d)["gogus"][0]
    for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[-k,0,0],R@un([-.05*k,.12,1.]),R@un([.45*k,.0,-1.]))
    return d,{"bar":M4(t=b)}
