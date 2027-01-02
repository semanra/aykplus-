"""112 Front Squat: bar ön omuzda durur, dirsek yukarıda (üst kol yere yakın paralel), çizimdeki gibi parmaklar barın altında; gövde arka squat'tan dik."""
from poz import *
NO,AD=112,"14 Front Squat"; GEN,DISA=.190,18.; KAM=[-40,8,5.7,.86]; YAN=[-90,2,5.7,.86]; ALET=[("bar","bar",{})]; BAR_KG=60; TUTUS="kanca"; KAS={21:1.,22:1.,23:1.,18:1.,19:.6,25:.45,10:.45,11:.35}
BY=np.array([0,-.112,1.436]); EX=.33; PX,PZ=.74,-.36
def poz(u):
    d=yeni(); F={s:ayak(s,GEN,0,DISA) for s in "LR"}; A=F["L"][0]; z=HC["L"][2]-.008-.455*u; eg=1+27*gec(0,.9,u); hed=A[1]-.052
    def kur_(y): q=yeni(); govde(q,[0,y,z],egim=eg,bel=1-5*u,boyun=-.55*eg); kusak(q,yukari=18,one=20); [basan(q,s,*F[s],DISA,ic=1) for s in "LR"]; return q
    bar=lambda q:(lambda T:T["gogus"][0]@BY+T["gogus"][1])(kur(q)); y=coz1(lambda y:agirlik_merkezi(kur_(y),[(BAR_KG,bar(kur_(y)))])[1]-hed,-.15,.45,16); d=kur_(y); b=bar(d); R=kur(d)["gogus"][0]
    for s in "LR":
        k=k_[s]; S=omuz(d,s); B=b+[EX*k,0,0]; c,D,f,p,n=el_ekseni(s); h=R@un([.25*k,.94,.34]); q_=don2(f,n,h,un(R@np.array([0,0,1.])-(R@np.array([0,0,1.])@h)*h)); W=B-q_@(f*.090+n*.030); kol(d,s,W,R@un([PX*k,-1,PZ]),q_); T=kur(d); r=lg(T["on"+s][0].T@T["el"+s][0]); fo=un(WR[s]-EL[s]); d["bilek_"+s]=float(np.degrees(no(r-(r@fo)*fo)))
    return d,{"bar":M4(t=b)}
