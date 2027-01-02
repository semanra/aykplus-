"""129 Glute Bridge: uygulama metnindeki gibi kısa aralık (üstten ~6 cm iniş, kalça yere değmez); üstte omuz-kalça-diz düz, kaval dik."""
from poz import *
NO,AD=129,"27 Glute Bridge"; KAM=[74,9,4.8,.30,-.18]; YAN=[90,2,4.8,.30,-.18]; ON=[0,12,4.6,.3]; AYK=[55,12,2.0,.14,-.62]; BOY=(480,330); ALET=[]; TUTUS="duz"; KAS={18:1.,19:.75,26:.55,27:.55}; YAVAS="geri"; DUR=(5,12)
def poz(u):
    d=yeni(); e=-(108+12.5*u); govde(d,[0,0,1],egim=e,bel=9+1*u,boyun=13+5*u); kusak(d,yukari=-2,geri=2); T=kur(d); pv=T["gogus"][0]@np.array([0,.092,1.335])+T["gogus"][1]; d["pt"]=np.array([0,.30,.012])+np.array([0,0,1.])-pv
    for s in "LR": F=ayak(s,.100,-.600,5); basan(d,s,*F,5,ic=2,ust=1)
    for s in "LR": k=k_[s]; S=omuz(d,s); el_bas(d,s,.335,S[1]-.515,[.10*k,-1,0],[1.*k,.1,.15])
    return d,{}
