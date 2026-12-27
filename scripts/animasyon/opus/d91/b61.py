# 90/90 tam döngü: gidiş çözülmüş kareler, dönüş onun aynası (önce leğen, sonra göğüs ve baş).  python b61.py et.npz poz.npz çıktı.npz KARE(tek yön)
import numpy as np,sys
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
a=np.load(sys.argv[1]); p=np.load(sys.argv[2]); on=int(p["on"]); N=int(sys.argv[4]); V=a["V"][on:].astype(float); M=p["M"][on:]; t=np.linspace(0,1,len(V)); u=np.linspace(0,1,N)
g=np.load("gv4.npz",allow_pickle=True); B=[str(b) for b in g["bones"]]; S=np.array([-1.,1,1]); es=cKDTree(g["co"]).query(g["co"]*S)[1]; be=[B.index(b[:-2]+(".R" if b[-1]=="L" else ".L")) if b[-2:] in(".L",".R") else i for i,b in enumerate(B)]; S4=np.diag([-1.,1,1,1])
ay=lambda v:v[...,es,:]*S; aM=lambda m:S4@m[...,be,:,:]@S4
Vi=CubicSpline(t,V,bc_type="clamped")(u); Mi=CubicSpline(t,M,bc_type="clamped")(u); print("uçların ayna farkı mm",np.abs(ay(Vi[-1])-Vi[0]).max()*1000)
fv=(ay(Vi[-1])-Vi[0])/2; fm=(aM(Mi[-1])-Mi[0])/2; k=u[:,None,None]; Vi=Vi+(1-k)*fv-k*ay(fv); Mi=Mi+(1-k[...,None])*fm-k[...,None]*aM(fm); print("düzeltince",np.abs(ay(Vi[-1])-Vi[0]).max()*1000)
Vi=np.concatenate([Vi,ay(Vi)[1:-1]]); Mi=np.concatenate([Mi,aM(Mi)[1:-1]])
z=Vi[...,2]; e=.010; print("en alt mm",z.min()*1000); z=np.where(z<e,e*np.exp(np.clip((z-e)/e,-9,0)),z); Vi[...,2]=z
np.savez(sys.argv[3],V=Vi.astype('f'),M=Mi,P=np.linspace(0,1,len(Vi)),V0=a["V0"]); print(Vi.shape,"kare hareketi en çok mm",(np.abs(np.diff(np.concatenate([Vi,Vi[:1]]),axis=0)).max((1,2))*1000).round())
