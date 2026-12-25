import numpy as np,sys,scipy.sparse as sp
from scipy.interpolate import CubicSpline
a,b=np.load("et_d+.npz"),np.load("et_d-.npz"); pa,pb=np.load("poz_d+.npz"),np.load("poz_d-.npz"); on=int(pa["on"]); N=int(sys.argv[1]); TIP=sys.argv[2]; CIK=sys.argv[3]
S=np.r_[-pb["P"][on+1:][::-1]*-1,0,pa["P"][on+1:]]; S=np.r_[pb["P"][on+1:][::-1],0.,pa["P"][on+1:]]
mid=(a["V"][on]+b["V"][on])/2; V=np.concatenate([b["V"][on+1:][::-1],mid[None],a["V"][on+1:]]); M=np.concatenate([pb["M"][on+1:][::-1],pa["M"][on][None],pa["M"][on+1:]])
t=np.linspace(0,1,N); u=t*t*(3-2*t)*.6+(t**3*(10-15*t+6*t*t))*.4; s=-1+2*u
V=CubicSpline(S,V)(s); M=CubicSpline(S,M)(s); U,_,W=np.linalg.svd(M[:,:,:3,:3]); M[:,:,:3,:3]=U@W
V0=a["V0"].astype(float); F=np.load("govde.npz")["faces"]; n=len(V0); E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0)
K=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)); K=sp.diags(1/np.asarray(K.sum(1)).ravel())@K
r=np.sqrt((V0[:,0]/.07)**2+((V0[:,1]+.05)/.085)**2+((V0[:,2]-.94)/.062)**2); m=np.clip((1.75-r)/.9,0,1); m=(m*m*(3-2*m))[:,None]*.9
for k in range(N):
    P=V[k]
    if TIP=='t':
        for _ in range(60): P=P+.5*m*(K@P-P); P=P-.52*m*(K@P-P)
    elif TIP=='a':
        for _ in range(20): P=P*(1-m*.6)+(K@P)*m*.6
    V[k]=P
V[:,:,2]=np.maximum(V[:,:,2],.0004)
np.savez(CIK,V=V.astype('f'),V0=V0,P=s,M=M); r=np.linalg.norm(V[:,E[:,0]]-V[:,E[:,1]],axis=2)/np.linalg.norm(V0[E[:,0]]-V0[E[:,1]],axis=1); print("uzama en çok",r.max(1).round(1)[::6],"alt z",V[:,:,2].min()*1000)
