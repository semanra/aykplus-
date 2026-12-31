"""denetim.py bas|orta|bit durus.npz ... : gerilme, sıkışma, iç içe geçme (derinlik sınırı 60 mm), zemine batma, kaba et teması, bölge dışı fark (63-68'e göre)"""
import numpy as np,sys
from scipy.spatial import cKDTree
import siklastir as SK
poz=sys.argv[1]; D=np.load("D_0_B.npz")["P"].astype(float); Q=SK.Q; g4=SK.grid[:,::4,::4]; ids,f4=np.unique(SK.four(g4),return_inverse=True); f4=f4.reshape(-1,4); V=D[ids]; x,y,z=V.T; ax=abs(x); no=lambda a:np.linalg.norm(a,axis=-1); n=len(ids)
E0=np.load(f"temel63/B_{poz}.npz")["P"].astype(float); hh=np.clip(np.load(f"temel63/p_{poz}_h.npy")[0]/1000,0,None); A=np.load("agirlik.npz"); ad=[str(a) for a in A["ad"]]; kol=A["W"][:,[ad.index(a) for a in("klL","klR","elL","elR")]].sum(1)/A["W"].sum(1); X,Yd,Z=D.T
dis=(Z<.735)|(Z>1.175)|(abs(X)>=.25)|(kol>.05)
c=V[f4].mean(1); ac=abs(c[:,0]); ka=(ac>.02)&(ac<.16)&(c[:,1]>.03)&(c[:,2]>.87)&(c[:,2]<1.02); ks=(ac<.14)&(c[:,1]<-.03)&(c[:,2]>.92)&(c[:,2]<1.08)
def sv(P):
    a=lambda q:(q[f4[:,1]]+q[f4[:,2]]-q[f4[:,0]]-q[f4[:,3]])/2; b=lambda q:(q[f4[:,3]]+q[f4[:,2]]-q[f4[:,0]]-q[f4[:,1]])/2
    def cer(u,v): e=u/no(u)[:,None]; w=v-(v*e).sum(1)[:,None]*e; f=w/no(w)[:,None]; return np.stack([np.stack([(u*e).sum(1),(v*e).sum(1)],1),np.stack([0*no(u),(v*f).sum(1)],1)],1)
    F=cer(a(P),b(P))@np.linalg.inv(cer(a(V),b(V))); return np.linalg.svd(F,compute_uv=False)
for f in sys.argv[2:]:
    K=np.load(f); T=K["P"].astype(float); P=T[ids]; s=sv(P); s=s; al=s.prod(1); N=K["N"][ids]; hr=np.flatnonzero((z>.1)&(z<1.4)); bl=np.flatnonzero((z>.74)&(z<1.17)&(ax<.25)&(kol[ids]<.1)); d,k=cKDTree(P[hr]).query(P[bl],k=60,distance_upper_bound=.06,workers=10); ok=k<len(hr); j=hr[np.where(ok,k,0)]; rd=no(V[j]-V[bl][:,None]); uz=ok&(rd>.045)&(rd>2.2*d)&((N[j]*N[bl][:,None]).sum(2)<-.1); va=uz.any(1); il=np.argmax(uz,1); jj=j[np.arange(len(bl)),il]; dv=P[bl]-P[jj]; g=(dv*N[jj]).sum(1); va&=no(dv-g[:,None]*N[jj])<.7*abs(g)+.005; b=va&(g<-.002)
    zz=T[:,2]-hh*np.clip(-K["N"][:,2],0,1); m=(Yd>-.02)&(abs(X)<.18)&(Z>.80)&(Z<1.06)&(kol<.05); q=m&(zz<.0205); o=T[q]; alan=len(np.unique((o[:,:2]/.005).round(),axis=0))*.25
    print(f"{f:28s} kaba et: ort. yüzey gerilmesi %{100*(np.average(al[ka])-1):+.0f}, en gergin %5 x{np.percentile(s[ka,0],95):.2f} | kasık: en sıkışık %1 x{np.percentile(s[ks,1],1):.2f}, %10 x{np.percentile(s[ks,1],10):.2f} | iç içe {int(b.sum())} nokta, derin {-1000*g[b].min() if b.any() else 0:.0f} mm | zemine batan {int((zz[~dis]<.0165).sum())} | yere değen {alan:.0f} cm2 | bölge dışı fark {1000*no(T-E0)[dis].max():.3f} mm, değişen köşe {int((no(T-E0)>1e-6).sum())}")
