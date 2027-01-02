"""47 Goblet Squat: dambıl dik, göğse yapışık, üst başı iki elle alttan kavranmış; gövde dik, dirsekler dizlerin arasına iner, topuk kalkmaz."""
from poz import *
NO,AD=47,"11 Goblet Squat"; GEN,DISA=.190,18.; KAM=[48,7,5.2,.84]; ALET=[("d","dambil",dict(tut=.055,r=.068,boy=.075))]; D_KG=20; ACI=8.; TUTUS="kase"; KAS={21:1.,22:1.,23:1.,18:1.,19:.6,25:.5}
def poz(u):
    d=yeni(); F={s:ayak(s,GEN,0,DISA) for s in "LR"}; A=F["L"][0]; z=HC["L"][2]-.008-.450*u; eg=2+24*gec(0,.9,u)
    def kur_(y): q=yeni(); govde(q,[0,y,z],egim=eg,bel=2-5*u,boyun=-.55*eg); kusak(q,yukari=0,one=6); [basan(q,s,*F[s],DISA,ic=1) for s in "LR"]; return q
    hed=A[1]-.050; y=coz1(lambda y:agirlik_merkezi(kur_(y),[(D_KG,omuz(kur_(y),"L")*[0,1,1]+[0,-.19,-.16])])[1]-hed,-.1,.45,16); d=kur_(y); T=kur(d)
    gR=T["gogus"][0]; c=T["gogus"][0]@np.array([0,-.212,1.300])+T["gogus"][1]; up=gR@ex([rd(4),0,0])@np.array([0,0,1.])      # dambıl göğsün önünde, dik
    M=M4(np.stack([up,np.array([1.,0,0]),np.cross(up,[1.,0,0])],1),c); ust=c+up*.060
    for s in "LR":
        k=k_[s]; c_,D,f,p,n=el_ekseni(s); x=gR@np.array([k,0,0.]); a_=rd(ACI); h=un(up*np.cos(a_)+x*np.sin(a_)+gR@np.array([0,-.10,0])); m=-x*np.cos(a_)+up*np.sin(a_); q_=don2(f,n,h,m); m=q_@n; kose=c+up*.055+x*.062; W=kose-m*.030-h*.072      # avuç dibi üst başın altında, parmaklar yandan yukarı sarar
        kol(d,s,W,gR@un([.15*k,-.1,-1.]),q_); T=kur(d); r=lg(T["on"+s][0].T@T["el"+s][0]); fo=un(WR[s]-EL[s]); d["bilek_"+s]=float(np.degrees(no(r-(r@fo)*fo)))
    return d,{"d":M}
