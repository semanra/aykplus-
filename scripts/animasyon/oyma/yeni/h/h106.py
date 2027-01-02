"""106 Front Raise: dirsek hafif bükük ve sabit, kol önde omuz hizasında durur, geriye yaslanma yok."""
from poz import *
NO,AD=106,"09 Front Raise"; KAM=[58,5,5.3,.90]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=8; KAS={2:1.,3:.45,1:.30,33:.25}; YAVAS="geri"
def MASKE(a,S): return np.where(S.no==1,a*S.sm(1.30,1.40,S.z),a)      # göğsün yalnız üst lifleri
def poz(u):
    d=yeni(); dik(d,kal=-.014+.012*u); kusak(d,yukari=8*gec(.3,1,u)-1,geri=3-5*u); A={}
    for s in "LR": k=k_[s]; f=14+74*u; q=rd(70); ile=np.array([0,-np.cos(rd(f)),np.sin(rd(f))]); w=gec(0,.45,u); kolla(d,s,sagital(f,.14*k*(1-u)+.02*k),13,ile*(1-w)+w*(ile*.06+np.array([-.94*k,0,0])),[.55*k,.5*(1-u)+.1,-.8*u]); A["d"+s]=tutamak(d,s)
    return d,A
