"""50 Dumbbell Romanian Deadlift: 23 ile aynı ayak ve kalça menteşesi; dambıllar uyluk önünden bacağa yakın iner."""
from poz import *; import h23
NO,AD=50,"12 Dumbbell Romanian Deadlift"; DISA,GEN=6.,.100; KAM=[112,7,5.2,.84]; YAN=[90,2,5.2,.84]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=20; KAS=h23.KAS; EG,GX=-.28,.16
def poz(u):
    F={s:ayak(s,GEN,.0,DISA) for s in "LR"}; A=F["L"][0]; e=2+69*u; diz=17+2*u
    def kur_(kap):
        r=on_yon(DISA,"L"); Kn=A+LK*(np.sin(rd(kap))*r+np.cos(rd(kap))*np.array([0,0,1])); t=rd(kap-diz); H=Kn+LU*np.array([0,-np.sin(t),np.cos(t)]); q=yeni(); govde(q,[0,H[1],H[2]],egim=e,bel=2*u,boyun=-26*u); kusak(q,yukari=-2,geri=6); [basan(q,s,*F[s],DISA) for s in "LR"]; return q
    def eller_(q):
        O=h23.bacak_on(q); S=omuz(q,"L"); y=-.2; z=S[2]-.64
        for _ in range(10):
            m=abs(O[:,2]-z)<.050; y=(O[m,1].min() if m.any() else A[1]-.1)-.052+.018; L=LA+LO+.088; dx=GX-S[0]; z=S[2]-np.sqrt(max(L*L-dx*dx-(y-S[1])**2,.01))
        return np.array([GX,y,z])
    def den(k): q=kur_(k); b=eller_(q)*[0,1,1]; return agirlik_merkezi(q,[(40.,b)])[1]-(A[1]-.055)
    kap=coz1(den,-14,22,16); d=kur_(kap); b=eller_(d)+[0,0,.012]; A_={}; L9=np.sqrt(LA*LA+LO*LO+2*LA*LO*np.cos(rd(9)))
    def boy(zz): q=dict(d); B=b+[0,0,zz]; kavrat(q,"L",B,[-1,EG,0],un(B-omuz(d,"L")),[.5,.9,-.1],ince=False); T=kur(q); return L9-no(T["onL"][0]@WR["L"]+T["onL"][1]-omuz(d,"L"))
    b=b+[0,0,coz1(boy,-.045,.045,9)]      # dirsek her fazda 9 derece kalsın
    for s in "LR": k=k_[s]; B=b*[k,1,1]; kavrat(d,s,B,[-k,EG,0],un(B-omuz(d,s)),[.5*k,.9,-.1],ince=False); A_["d"+s]=tutamak(d,s)
    return d,A_
