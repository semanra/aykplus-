"""python panel.py : yüz maskesinin yan paneli 6'daki gibi şakağa ve çene kenarına kadar sürer, arkaya doğru yumuşak kaybolur -> bas_*3.npz"""
import numpy as np; from scipy.spatial import cKDTree
A=np.load("bas_ayak2.npz"); V=A["V"]; F=A["F"]; mal=A["MAL"]>0; pn=np.unique(F[mal]); d,i=cKDTree(V[pn]).query(V); yk=V[pn][i]
arka=(V[:,1]-yk[:,1]>-.0004).astype("f4")   # yalnız panelin arkasındaki deri (maske değil)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); ton=A["TON"].copy(); koyu=.52; k=1-sm(.012,.040,d); disi=np.ones(len(V),bool); disi[pn]=False
ton[disi]*=1-(1-koyu)*(k*arka)[disi]
for f in F[~mal]:   # panelle ortak kenar: arkadaki yüzlerin panel köşeleri de koyu, yoksa açık halka kalır
    q=f[disi[f]]
    if len(q)<4 and len(q) and arka[q].all(): ton[f[~disi[f]]]=koyu
z=np.sort(V[pn,2]); j=np.diff(z).argmax(); a_,b_=z[j],z[j+1]; u=pn[(V[pn,2]<b_+.004)&(V[pn,2]>a_-.004)]; on=V[u,1].min(); ara=(V[:,2]>a_-.001)&(V[:,2]<b_+.001)&(V[:,1]>on-.0002)&(V[:,1]<on+.03); ton[ara]=koyu; print('ara',(b_-a_).round(4),ara.sum())   # iki panel arasındaki ince şerit
panel=np.minimum(A["PANEL"],.96)
for ad in("ayak","poz"): B=dict(np.load(f"bas_{ad}2.npz")); B["TON"]=ton.astype("f4"); B["PANEL"]=panel.astype("f4"); np.savez(f"bas_{ad}3.npz",**B)
print("panel",len(pn),"koyulaşan",(k*arka>.1).sum())
