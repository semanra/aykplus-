"""yogunla.py kafes.npz A_ayakta.npz BA.npz cozum.npz(Y) cozum.pkl cikti.npz bas_cikti.npz [c=el kapalılığı] : kaba çözümü 2,4 milyon köşeye yayar; ince biçim dinlenmeden yerel dönüşle taşınır. El ve ayak katıdır."""
import numpy as np,sys,pickle; import siklastir as SK; from kemikler import *; import eller
def yay(u4,ids):
    n=SK.n; X=np.zeros((n,3),'f4'); X[ids]=u4
    for step in [4,2,1]:
        g=SK.grid[:,::step,::step]; f=SK.four(g[:,::2,::2]); center=g[:,1::2,1::2].ravel(); mid=np.stack([g[:,:-1:2,1::2],g[:,1::2,2::2],g[:,2::2,1::2],g[:,1::2,:-1:2]],-1).reshape(-1,4); SK.last_boundary=SK.update(X,f,mid,center)
    SK.update(X,SK.Q,None,None,True); return X.astype(float)
Q=SK.Q; _c={}
def cer(P): e=P[Q[:,2]]-P[Q[:,0]]; f=P[Q[:,3]]-P[Q[:,1]]; nn=np.cross(e,f); nn/=np.maximum(no(nn),1e-15)[:,None]; e=e/np.maximum(no(e),1e-15)[:,None]; return np.stack([e,np.cross(nn,e),nn],2)
def nor(P,sg=None): a=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),len(P)) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)*(sg or 1)
def yogun(KF,A,Y,d,c=0.,BA=None,yer=False):
    if "ids" not in _c: _c.update(ids=np.load(KF)["ids"],V=np.load(KF)["V"],P=np.load(A)["P"].astype(float),N=np.load(A)["N"]); W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); _c["w"]={a:w[:,i] for i,a in enumerate(ad)}; _c["Df"]=yay(_c["V"].astype("f4"),_c["ids"]); _c["fD"]=cer(_c["Df"]); _c["sg"]=np.sign((nor(_c["P"])[::7]*_c["N"][::7]).sum())
    ids,P0,w=_c["ids"],_c["P"],_c["w"]; n=len(P0); Yf=yay(Y.astype("f4"),ids); fY=cer(Yf); Rq=np.einsum("nij,nkj->nik",fY,_c["fD"]); C=np.stack([np.bincount(Q.ravel(),np.repeat(Rq[:,i,j],4),n) for i in range(3) for j in range(3)],1).reshape(-1,3,3); U,_,V=np.linalg.svd(C); R=U@V; k=np.linalg.det(R)<0; R[k]=(U[k]*[1,1,-1])@V[k]; O=Yf+np.einsum("nij,nj->ni",R,P0-_c["Df"]); T=kur(d)
    for a in "LR":
        f=un(WR[a]-EL[a]); r=sm(-.022,.004,(P0-WR[a])@f)*(w["el"+a]+w["kl"+a]>.5); i=np.flatnonzero(r>0); X=eller.uygula(a,i,P0[i],c,yer=yer) if c>0 else P0[i]; R_,t=T["el"+a]; O[i]=O[i]*(1-r[i,None])+r[i,None]*(X@R_.T+t)
        r=sm(.062,.046,P0[:,2])*(P0[:,0]*k_[a]>0); i=np.flatnonzero(r>0); R_,t=T["ayak"+a]; O[i]=O[i]*(1-r[i,None])+r[i,None]*(P0[i]@R_.T+t)
    b=sm(1.65,1.675,P0[:,2]-dz); i=np.flatnonzero(b>0); O[i]=O[i]*(1-b[i,None])+b[i,None]*gov(T["_d"],P0[i]); N=nor(O,_c["sg"])
    if BA is not None: H=dict(np.load(BA)); V=H["V"].astype(float); H["V"]=gov(T["_d"],V,1.75+dz).astype("f4"); return O,N,H
    return O,N
if __name__=="__main__":
    KF,A,BA,y,pk,ck,bc=sys.argv[1:8]; c=float(sys.argv[8]) if len(sys.argv)>8 else 0.; O,N,H=yogun(KF,A,np.load(y)["Y"],pickle.load(open(pk,"rb")),c,BA,len(sys.argv)>9); np.savez(ck,P=O.astype("f4"),N=N.astype("f4")); np.savez(bc,**H); print("yazıldı",ck,"en alçak",O[:,2].min().round(4))
