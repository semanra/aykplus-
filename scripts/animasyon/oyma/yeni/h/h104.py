"""104 Reverse Fly: gövde eğik ve sabit, dirsek hafif bükük, kollar omuz hizasına yana açılır."""
from poz import *
NO,AD=104,"19 Reverse Fly"; KAM=[142,9,5.5,.84,-.05]; YAN=[90,2,5.5,.84]; ON=[0,3,5.5,.84]; AYK=[130,14,1.9,.10]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=7; KAS={4:1.,10:.6,12:.55,3:.35}; YAVAS="geri"
def poz(u):
    d=mentese(.100,7,62,22,dict(yukari=-2,geri=4),bel=1,boy=-22,yuk=lambda q:[(14,omuz(q,"L")*[0,1,1]+[0,0,-.4])]); kusak(d,yukari=-2+5*u,geri=-5+20*gec(.15,1,u)); T=kur(d); R=T["gogus"][0]; A={}
    for s in "LR":
        k=k_[s]; th=rd(4+82*u); yan=un(np.array([k,0,0])+R@np.array([0,0,.10])); v=un(np.cos(th)*np.array([0,0,-1.])+np.sin(th)*yan); ek=un(R@np.array([0,0,1.])); kolla(d,s,v,17,ek*(1-.0*u)+np.array([0,-.35*(1-u),0]),un(np.array([.25*k,.0,.0])+np.array([0,.9*(1-u),.9*u+.05]))); A["d"+s]=tutamak(d,s)
    return d,A
