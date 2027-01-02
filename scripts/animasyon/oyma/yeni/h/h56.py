"""56 Plank: önkol yerde, dirsek omuz altında. Dizler yerdeyken (çizimdeki gibi) önce sol, sonra sağ ayak geriye atılır; baştan topuğa düz duruş ve hafif nefes (u>1)."""
from poz import *
NO,AD=56,"26 Plank"; KAM=[72,7,5.0,.30,.16]; YAN=[90,2,5.0,.30,.16]; ON=[0,10,4.6,.3]; AYK=[130,12,2.0,.14,1.0]; BOY=(480,330); ALET=[]; KAS={14:1.,15:.8,18:.5,16:.4}; GEN,TY=.060,1.127; EY=-.345; YAVAS="ileri"; DUR=(8,4); NEFES=24; HIZ="ayni"
KY=.235      # başlangıçta dizin yeri
_b={}
def yer(e,nef=0.):
    q=yeni(); govde(q,[0,0,1.],egim=e,bel=1+nef*.8,boyun=-5); kusak(q,yukari=0,one=7+nef*1.5); S=omuz(q,"L"); q["pt"]=np.array([0,EY-S[1],1.+.047+LA*.997-S[2]]); return q
def kalca(q,s="L"): T=kur(q); return T["pelvis"][0]@HC[s]+T["pelvis"][1]
def kur_baz():
    if _b: return _b
    F1=ayak("L",GEN,TY,3,71); P_=lambda e:(lambda q:(basan(q,"L",*F1,3,ust=-2),aci(q)["L"])[1])(yer(e))
    def sap(e): r=P_(e); S,H,A=r["omuz"],r["kalca"],r["bilek"]; w=(A-S)[1:]; v=(H-S)[1:]; return (w[0]*v[1]-w[1]*v[0])/no(w)
    Z=np.arange(74,94,.25); _b["e1"]=float(min(Z,key=lambda e:abs(sap(e)-.004)))
    _b["e0"]=coz1(lambda e:(lambda H:H[2]-(.056+np.sqrt(LU*LU-(KY-H[1])**2)))(kalca(yer(e))),80,118,22)
    # dizler yerdeyken ayağın yeri: kaval dizden geriye, parmak kökü yerde
    H=kalca(yer(_b["e0"])); K=np.array([H[1]+0,0]); kn=np.array([KY,.056]); to=68.
    def ty(y): F=ayak("L",GEN,y,3,to); return no(F[0][1:]-kn)-LK
    _b["ty0"]=coz1(ty,KY+.25,KY+.75,24); _b["to0"]=to; return _b
def bacagi(d,s,t,z):      # t: 0 diz yerde, 1 ayak geride ve bacak dümdüz. Diz açısı düzgün açılır, ayağın yeri ondan çözülür
    b=_b; H=kalca(d,s); Lk=lambda k:np.sqrt(LU*LU+LK*LK+2*LU*LK*np.cos(rd(k))); F_=lambda y,to:ayak(s,GEN,y,3,to,z=z); kF=5.
    toF=coz1(lambda o:no(ayak(s,GEN,TY,3,o)[0]-H)-Lk(kF),40,112,22)
    if t>=1: F=F_(TY,toF)
    else:
        a=gec(0,1,t); D0=no(ayak(s,GEN,b["ty0"],3,b["to0"])[0]-H); k0=np.degrees(np.arccos((D0*D0-LU*LU-LK*LK)/(2*LU*LK))); k=k0+(kF-k0)*a; to=b["to0"]+(toF-b["to0"])*a; y=coz1(lambda y:no(F_(y,to)[0]-H)-Lk(k),b["ty0"]-.15,TY+.35,26); F=F_(y,to)
    basan(d,s,*F,3,ust=-2); return toF
def poz(u):
    b=kur_baz(); nef=max(0,u-1.); u=min(u,1.); tL=np.clip(u/.46,0,1); tR=np.clip((u-.50)/.46,0,1); g=gec(.50,1,u); e=b["e0"]+(b["e1"]-b["e0"])*g; d=yer(e,nef*10)
    ka=lambda t:.055*np.sin(np.pi*t)**2
    bacagi(d,"L",tL,ka(tL)); bacagi(d,"R",tR,ka(tR))
    for s in "LR":
        k=k_[s]; S=omuz(d,s); f,p,n=eller.eksen(s); R=don2(f,n,[-.12*k,-1,0.02],[-k,0,0]); W=np.array([S[0]-.02*k,EY-LO*.992,.050]); kol(d,s,W,[.05*k,.3,-1.],R)
    d["_bilgi"]=dict(e=round(float(e),1)); return d,{}
