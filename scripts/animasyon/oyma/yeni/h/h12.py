"""12 Barbell Hip Thrust: kürek altı sehpa kenarında, bar pedle kalça kıvrımında; üstte kaval dik, gövde yere paralel, bel kavislenmez."""
from poz import *
NO,AD=12,"24 Barbell Hip Thrust"; SZ=.40; KAM=[76,7,5.5,.42,-.34]; YAN=[90,2,5.5,.42,-.34]; ON=[0,8,5.5,.42,-.3]; AYK=[60,12,2.0,.15,-.80]; ALET=[("bar","bar",dict(pr=.185)),("ped","ped",dict(en=.19,r=.042)),("sehpa","sehpa",dict(en=.15,sirt=.60,otur=.60,yuk=SZ))]; BAR_KG=80; KAS={18:1.,19:.8,26:.55,27:.55}; EX=.435; YAVAS="geri"; KN=np.array([0,-.150,.945]); SEHPA=M4(ex([0,0,np.pi/2]),[0,.150,SZ]); DUZ=sehpa_yuz(SEHPA,0,.60,.60,.15)
def CARP(A): M=A["bar"]; c,x=M[:3,3],M[:3,0]; return [(c-.19*x,c+.19*x,.041)]
def poz(u):
    d=yeni(); e=-(46+43.5*u); govde(d,[0,0,1],egim=e,bel=3-1*u,boyun=16+10*u); kusak(d,yukari=-2,geri=3); T=kur(d); pv=T["gogus"][0]@np.array([0,.088,1.245])+T["gogus"][1]; d["pt"]=np.array([0,.012,SZ])+np.array([0,0,1.])-pv; H_=None
    for s in "LR": F=ayak(s,.145,-.690,9); basan(d,s,*F,9,ic=3,ust=1)
    T=kur(d); b=T["pelvis"][0]@KN+T["pelvis"][1]
    for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[-k,0,0],un(b+[EX*k,0,0]-omuz(d,s)),[.8*k,.3,-.6])
    return d,{"bar":M4(t=b),"ped":M4(t=b),"sehpa":SEHPA}
