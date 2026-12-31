"""uygula.py y.npz bas|orta cikti_durus.npz : yoğun çözümün yer değiştirmesini 2,4 milyon köşeye taşır; bölge dışı bit bit aynı"""
import numpy as np,sys
import siklastir as SK
def yay(u4,ids):
    n=SK.n; X=np.zeros((n,3),'f4'); X[ids]=u4
    for step in [2,1]:
        g=SK.grid[:,::step,::step]; f=SK.four(g[:,::2,::2]); center=g[:,1::2,1::2].ravel(); mid=np.stack([g[:,:-1:2,1::2],g[:,1::2,2::2],g[:,2::2,1::2],g[:,1::2,:-1:2]],-1).reshape(-1,4); SK.last_boundary=SK.update(X,f,mid,center)
    SK.update(X,SK.Q,None,None,True); return X.astype(float)
def nor(P,Q,n): a=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),n) for k in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-15)
if __name__=="__main__":
    K=np.load(sys.argv[1]); e=np.load(f"temel63/B_{sys.argv[2]}.npz"); P0=e["P"].astype(float); u=yay(K["u"],K["ids"]); D=np.load("D_0_B.npz")["P"].astype(float); A=np.load("agirlik.npz"); ad=[str(a) for a in A["ad"]]; kol=A["W"][:,[ad.index(a) for a in("klL","klR","elL","elR")]].sum(1)/A["W"].sum(1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); u*=(sm(.735,.747,D[:,2])*sm(1.175,1.163,D[:,2])*(abs(D[:,0])<.25)*(kol<=.05))[:,None]; m=np.linalg.norm(u,axis=1)>1e-6; P=P0.copy(); P[m]+=u[m]; Q=SK.Q; N=nor(P,Q,len(P)); s=np.sign((N*e["N"]).sum()); N=N*s; ay=np.zeros(len(P),bool); ay[Q[m[Q].any(1)].ravel()]=1; No=e["N"].copy(); No[ay]=N[ay]; Po=e["P"].copy(); Po[m]=P[m].astype("f4"); np.savez(sys.argv[3],P=Po,N=No.astype("f4")); print("değişen köşe",int(m.sum()),"aynı kalan",int((~m).sum()))
