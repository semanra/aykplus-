"""katuc.py girdi.npz cikti.npz R_mm [y z (cm)] : kasık kıvrımının alt ucunu ince levha (biharmonik) yüzeyle söndürür; çevresi sabit, dışı aynı"""
import numpy as np,sys; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.sparse.csgraph import connected_components
import siklastir as SK; from uygula import yay
R=float(sys.argv[3])/1000; cy,cz=[float(a)/100 for a in sys.argv[4:6]] if len(sys.argv)>5 else (-.154,.117); no=lambda a:np.linalg.norm(a,axis=-1)
D=np.load("D_0_B.npz")["P"].astype(float); K=np.load(sys.argv[1]); P=K["P"].astype(float); mi=np.load("ayna.npy"); Q=SK.Q
f4=SK.four(SK.grid[:,::4,::4]); ids,g=np.unique(f4,return_inverse=True); g=g.reshape(-1,4); V=D[ids]; X=P[ids].copy(); n=len(ids)
k=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,3]],g[:,[3,0]]]; k=np.unique(np.sort(k,1),axis=0); k=np.r_[k,k[:,::-1]]; A=sp.csr_matrix((np.ones(len(k)),(k[:,0],k[:,1])),(n,n)); L=sp.diags(np.asarray(A.sum(1)).ravel())-A; B=(L.T@L).tocsr()
X0=X.copy(); BOY=float(sys.argv[6]) if len(sys.argv)>6 else 5.   # BOY mm: bundan küçük sivrilikler erir (eğrilik akışı, posun gerçek uzunluğuyla)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); T3=np.r_[g[:,[0,1,2]],g[:,[0,2,3]]]
def lap(X):   # kotanjant ağırlıklar + köşe alanı
    I=[];J=[];W=[];M=np.zeros(n)
    for a in range(3):
        i,j,k=T3[:,a],T3[:,(a+1)%3],T3[:,(a+2)%3]; u,v=X[i]-X[k],X[j]-X[k]; c=no(np.cross(u,v)); w=np.clip((u*v).sum(1)/np.maximum(c,1e-9),0.02,8)/2; I+=[i,j];J+=[j,i];W+=[w,w]; np.add.at(M,i,c/6)
    A=sp.csr_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),(n,n)); return sp.diags(np.asarray(A.sum(1)).ravel())-A,np.maximum(M,1e-8)
for s in(1,-1):
    C=np.array([s*.035,cy,cz]); r=no(X-C); u=np.flatnonzero((r<R)&(V[:,2]>.72)&(V[:,2]<1.12)&(abs(V[:,0])<.2)); _,e=connected_components(A[u][:,u]); a=e[np.argmin(r[u])]; u=u[e==a]; d=np.setdiff1d(np.arange(n),u); w=sm(R,R*.55,r[u]); Y=X.copy()
    for _ in range(8): L_,M=lap(Y); t=w*(BOY/1000)**2/8; S=sp.diags(M[u])+sp.diags(t)@L_[u][:,u]; Y[u]=spsolve(S.tocsc(),M[u][:,None]*Y[u]-sp.diags(t)@(L_[u][:,d]@Y[d]))
    print("sol" if s>0 else "sağ","köşe",len(u),"en çok mm",round(1000*no(Y-X)[u].max(),1)); X=Y
tam=yay((X-X0).astype("f4"),ids); tam=.5*(tam+tam[mi]*[-1,1,1]); m=no(tam)>1e-6; O=P+tam*m[:,None]
a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),len(O)) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); ay=np.zeros(len(O),bool); ay[Q[m[Q].any(1)].ravel()]=1; np.savez(sys.argv[2],P=O.astype("f4"),N=np.where(ay[:,None],N,K["N"]).astype("f4"))
