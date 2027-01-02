"""41 Bent-Over Row: gövde sabit ve eğik; bar karın üstüne çekilir, dirsek geriye."""
from poz import *
NO,AD=41,"18 Bent-Over Row"; KAM=[62,8,5.4,.80,-.06]; ALET=[("bar","bar",dict(pr=.155))]; BAR_KG=45; KAS={11:1.,10:1.,12:.9,4:.55,5:.45,8:.4,13:.35}; EX=.318; YAVAS="geri"
def poz(u):
    kw=dict(yukari=-2,geri=-6+22*gec(.1,1,u)); d=mentese(.100,7,54,21,dict(yukari=-2,geri=6),bel=1,boy=-20,yuk=lambda q:[(BAR_KG,omuz(q,"L")*[0,1,1]+[0,-.0,-.45])]); kusak(d,**kw); T=kur(d); S=omuz(d,"L")
    L=LA+LO-.002+.092; dx=EX-S[0]; yb=S[1]+.015; b0=np.array([0,yb,S[2]-np.sqrt(L*L-dx*dx-.015**2)]); b1=T["gogus"][0]@np.array([0,-.168,1.085])+T["gogus"][1]; b1[0]=0; b=b0+(b1-b0)*u+np.array([0,-.018*np.sin(np.pi*u),0])
    for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[-k,0,0],un(b+[EX*k,0,0]-S*[k,1,1]) if u<.3 else [0,-.15,-1],[(.55-.15*u)*k,.9,.35*u])
    return d,{"bar":M4(t=b)}
