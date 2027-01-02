"""23 Romanian Deadlift: kalça menteşesi; diz az bükük ve sabit, bar bacağa yapışık, kollar düz."""
from poz import *; import kukla as KK
NO,AD=23,"01 Romanian Deadlift"; DISA,GEN=6.,.100; EX=.275; KAM=[118,7,5.2,.84]; YAN=[90,2,5.2,.84]; ALET=[("bar","bar",dict(pr=.165))]; BAR_KG=60.
KAS={26:1.,27:1.,18:1.,19:.7,13:.5,8:.3,9:.28}
LEGZ=None
def bacak_on(d):      # bacağın ön yüzü: z -> en öndeki y (kukla ile)
    global LEGZ
    if LEGZ is None: z=np.load("kukla_w.npz"); w=z["W"]; i=np.flatnonzero((w[:,0]+w[:,1]+w[:,2]+w[:,3]>.5)&(abs(z["P"][:,0])<.30))[::40]; LEGZ=KK.Kukla(i)
    O,_=LEGZ.bas(KK.poz_veri(d)); return O
def poz(u):
    e=2+70*u; diz=17+2*u; d=yeni(); F={s:ayak(s,GEN,.0,DISA) for s in "LR"}; A=F["L"][0]; hed=-.055+A[1]
    def kur_(kap):      # kap: kavalın öne eğimi
        r=on_yon(DISA,"L"); Kn=A+LK*(np.sin(rd(kap))*r+np.cos(rd(kap))*np.array([0,0,1])); t=rd(kap-diz); H=Kn+LU*np.array([0,-np.sin(t),np.cos(t)]); q=yeni(); govde(q,[0,H[1],H[2]],egim=e,bel=2*u,boyun=-26*u); kusak(q,yukari=-2,geri=6)
        # kalça genişliği: dizler kalçanın önünde değil, ayağın üstünde
        for s in "LR": basan(q,s,*F[s],DISA)
        return q
    def bar_yeri(q):
        O=bacak_on(q); S=omuz(q,"L"); y,z=-.16,S[2]-.64
        for _ in range(12):
            m=abs(O[:,2]-z)<.016; y=(O[m,1].min() if m.any() else A[1]-.1)-.0135-.003; c,D,f,p,n=el_ekseni("L"); L=LA+LO-.0010+c@f; dx=EX-S[0]; z=S[2]-np.sqrt(max(L*L-dx*dx-(y-S[1])**2,.01))
        return np.array([0,y,z])
    def den(k): q=kur_(k); b=bar_yeri(q); return agirlik_merkezi(q,[(BAR_KG,b)])[1]-hed
    kap=coz1(den,-14,22,16); d=kur_(kap); b=bar_yeri(d)
    for s in "LR": kk=k_[s]; kavrat(d,s,b+[EX*kk,0,0],[-kk,0,0],un(b+[EX*kk,0,0]-omuz(d,s)),[.35*kk,.9,-.1])
    d["_bilgi"]=dict(kaval=kap,bar=b.round(3)); return d,{"bar":M4(t=b)}
