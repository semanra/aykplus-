"""koltuk.py poz.npz ... : kolun gövde/bacak içine, el ve ön kolun kendi içine girmesi (kaba ağ, işaretli uzaklık)"""
import numpy as np,sys; import siklastir as SK; from scipy.spatial import cKDTree
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); kol=w[:,[ad.index(a) for a in("klL","klR","elL","elR")]].sum(1); f=np.unique(SK.four(SK.grid[:,::4,::4])); D=np.load("D_0_B.npz")["P"]
for a in sys.argv[1:]:
    k=np.load(a); P,N=k["P"][f].astype(float),k["N"][f].astype(float); d=D[f]; r=[]
    for A,B in((kol[f]>.95,kol[f]<.05),(kol[f]<.05,kol[f]>.95)):
        t=cKDTree(P[B]); q,i=t.query(P[A],k=1); v=P[A]-P[B][i]; s=(v*N[B][i]).sum(1); m=(s<-.0015)&(q<.04)&(np.linalg.norm(d[A]-d[B][i],axis=1)>.05); r.append((int(m.sum()),round(float(-1000*s[m].min()),1) if m.any() else 0, P[A][m].mean(0).round(2).tolist() if m.any() else ""))
    A=kol[f]>.6; p,nn,dd=P[A],N[A],d[A]; t=cKDTree(p); q,i=t.query(p,k=24); far=np.linalg.norm(dd[i]-dd[:,None],axis=2)>.02; s=((p[:,None]-p[i])*nn[i]).sum(2); m=(far&(s<-.0015)&(q<.012)).any(1); print(a,"kol gövdeye giren",r[0],"gövde kola giren",r[1],"| elin/kolun kendi içi",int(m.sum()),p[m].mean(0).round(2) if m.any() else "")
