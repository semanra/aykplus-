"""el_yer.py : yere basan açık el -> y/el_duz.npz. Başparmak avuç düzlemine kaldırılıp yana açılır; avuç dibi, serçe yanı ve parmak uçları birlikte yere değsin diye gereken küçük eğim Rd olarak saklanır."""
import numpy as np,eller,sys; from kemikler import *; import kemikler as KM; from scipy.optimize import minimize
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]; w=w/w.sum(1,keepdims=True); P=np.load("A_ayakta.npz")["P"].astype(float); o={}
for s in "LR":
    i=np.flatnonzero(w[:,ad.index("el"+s)]>.5); T=eller.duz(s,1.); f,p,n=eller.eksen(s); R,t=T["wrist."+s]; B_=[J(f"finger1-{j}."+s) for j in "123"]; d=[B_[1]-B_[0],B_[2]-B_[1],B_[2]-B_[1]]; HE=[.80*f-.58*p-.10*n,.88*f-.46*p-.06*n,.92*f-.38*p+.10*n]
    for j in range(3): Rj=0; v=un(d[j]); h=un(HE[j]); x=np.cross(v,h); Rj=KM.ex(un(x)*np.arctan2(no(x),v@h)); q=B_[j]; t2=R@q+t-Rj@q; R,t=Rj,t2; T[f"finger1-{j+1}."+s]=(R,t)
    ad_,G=eller.agir(s,i); X=np.zeros((len(i),3))
    for a,g in zip(ad_,G.T): Ra,ta=T[a]; X+=g[:,None]*(P[i]@Ra.T+ta)
    F=np.stack([f,p,n],1); q=(X-WR[s])@F; B=[(0,45,-50,-15),(0,45,5,40)]+[(135,200,-45,-15),(135,200,-15,5),(135,200,5,25),(120,200,25,60)]; M=[(q[:,0]>a/1e3)&(q[:,0]<b/1e3)&(q[:,1]>c/1e3)&(q[:,1]<e/1e3) for a,b,c,e in B]; ag=[2,2,1,1,1,1]
    def bosluk(v): z=(q@KM.ex([v[0],v[1],0]).T)[:,2]; return np.array([z[m].max() for m in M])
    hata=lambda v:(lambda b:(np.array(ag)*(b.max()-b)**2).sum()*1e6+3*(np.degrees(np.abs(v)).max()/4)**2)(bosluk(v)); r=minimize(hata,[0,0],method="Nelder-Mead").x; z=(q@KM.ex([r[0],r[1],0]).T)[:,2]; Rl=F@KM.ex([r[0],r[1],0])@F.T
    print(s,"eğim derece",np.degrees(r).round(1),"temas noktalarının yerden mm",((z.max()-bosluk(r))*1000).round(1),"başparmak ucu",round(1000*(z.max()-z[(q[:,1]<-.055)].max()),1)); o["i"+s]=i; o["X"+s]=X.astype("f4"); o["Rd"+s]=Rl
np.savez("y/el_duz_yeni.npz",**o)
