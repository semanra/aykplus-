"""6 Dumbbell Lateral Raise: dirsek 15 derece sabit, kol 15 derece önde, omuz hizasında durur; omuz kulağa çıkmaz."""
from poz import *
NO,AD=6,"02 Dumbbell Lateral Raise"; GEN,DISA=.100,7.; KAM=[24,5,5.3,.90]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=8
KAS={3:1.,2:.35,33:.5,4:.25}
def poz(u):
    d=yeni(); th=rd(13+75*u); pl=rd(15); F={s:ayak(s,GEN,0,DISA) for s in "LR"}; A=F["L"][0]; A_={}
    govde(d,[0,A[1]-.016,HC["L"][2]-.0030],egim=0,bel=0,boyun=0); kusak(d,yukari=13*gec(.25,1.05,u)-1,geri=3)
    for s in "LR":
        k=k_[s]; basan(d,s,*F[s],DISA,ic=-2); v=np.array([np.sin(th)*np.cos(pl)*k,-np.sin(th)*np.sin(pl)-.02,-np.cos(th)]); kolla(d,s,v,16,[-.25*k*u-.13*k,-1,.20-.14*u],[.15*k,1.,.25*u-.1]); A_["d"+s]=tutamak(d,s)
    return d,A_
