"""109 Dumbbell Shrug: kol düz, omuz dümdüz yukarı; yuvarlama yok."""
from poz import *
NO,AD=109,"10 Dumbbell Shrug"; KAM=[22,6,5.3,.90]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=22; KAS={33:1.,10:.45,8:.35,9:.35}; YAVAS="geri"
def poz(u):
    d=yeni(); dik(d); kusak(d,yukari=-4+22*u,geri=3); A={}
    for s in "LR": k=k_[s]; kolla(d,s,[.19*k,-.03,-1],7,[0,-1,0],[.3*k,1,0]); A["d"+s]=tutamak(d,s)
    return d,A
