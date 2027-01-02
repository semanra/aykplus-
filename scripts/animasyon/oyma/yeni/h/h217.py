"""217 Calf Raise: ayak kalça genişliği, uçlar düz; topuk dikey kalkar, parmaklar yerde, diz düz; el duvarda hafif destek. Uygulamada mor."""
from poz import *; import poz as PZ
NO,AD=217,"28 Calf Raise"; RENK="mor"; WY=-.617; KAM=[104,5,5.6,.88,-.20]; YAN=[90,2,5.6,.88,-.20]; ON=[180,2,5.6,.88]; AYK=[115,8,1.5,.10]; ALET=[("duvar","duvar",dict(en=.42,yuk=2.05))]; TUTUS="duz"; KAS={28:1.,29:1.,30:.95}; YAVAS="geri"; DUR=(6,9); DUVAR=M4(np.diag([-1.,-1,1]),[0,WY,0])
def poz(u):
    d=yeni(); to=35*u; F={s:ayak(s,.100,0,2,to) for s in "LR"}; A=F["L"][0]; L=(LU+LK)*.9985; y=A[1]-.030-.022*u; z=A[2]+np.sqrt(L*L-(A[1]-y)**2-.00)+0.0; govde(d,[0,0,1],egim=1.5,bel=0,boyun=0); T=kur(d); H=T["pelvis"][0]@HC["L"]+T["pelvis"][1]; d["pt"]=np.array([0,y-H[1],1+z-H[2]]); kusak(d,yukari=-1,one=5)
    for s in "LR": basan(d,s,*F[s],2)
    for s in "LR":
        k=k_[s]; f,p,n=eller.eksen(s); R=don2(f,n,[-.12*k,0,1.],[0,-1.,0])@PZ._D["Rd"+s]; W=np.array([.235*k,0,1.235]); W[1]=WY-float((TB["el"+s]@R.T)[:,1].min())+.0; kol(d,s,W,[.45*k,.1,-1.],R)
    return d,{"duvar":DUVAR}
