"""26 Pull-Up: el omuzdan geniş, avuç karşıya; altta kol düz, üstte çene barı geçer; bacaklar sakin."""
from poz import *
NO,AD=26,"25 Pull-Up"; BZ=2.30; KAM=[142,4,7.0,1.20]; YAN=[90,2,7.0,1.2]; ON=[0,2,7.0,1.2]; AYK=[130,6,2.4,.55,.15]; ALET=[("kule","barfiks",dict(h=BZ,en=.72))]; KAS={11:1.,10:.6,12:.55,5:.55,8:.4,4:.35}; EX=.430; YAVAS="geri"; B_=np.array([0,0,BZ]); HAVADA=True
def poz(u):
    d=yeni(); govde(d,[0,0,1],egim=-3-9*np.sin(np.pi*u*.5),bel=-3*u,boyun=-4-5*u); kusak(d,yukari=22*(1-u)**1.2-3,geri=2+12*u); S=omuz(d,"L"); L=LA+LO-.0012+.0925; dx=EX-S[0]; alt=np.sqrt(L*L-dx*dx-.03**2); zS=BZ-alt+u*(alt-.118); yS=.03+.115*u**1.0; d["pt"]=d["pt"]+np.array([0,yS-S[1],zS-S[2]])
    for s in "LR":
        k=k_[s]; T=kur(d); H=T["pelvis"][0]@HC[s]+T["pelvis"][1]; f1,f2=rd(4),rd(38); Kn=H+LU*np.array([.02*k,-np.sin(f1),-np.cos(f1)]); A_=Kn+LK*np.array([0,np.sin(f2-f1),-np.cos(f2-f1)]); bacak(d,s,A_,np.array([.05*k,-1,0]),ex([rd(38-4+28),0,0])@ex([0,0,rd(-5)*k]))
        kavrat(d,s,B_+[EX*k,0,0],[-k,0,0],[0,0,1.],[.75*k,-.25+.35*u,-1.])
    return d,{"kule":M4(t=B_)}
