# pozlar arası kübik ara değer: ara.py et.npz poz.npz çıktı N
import numpy as np,sys
from scipy.interpolate import CubicSpline
d=np.load(sys.argv[1]); p=np.load(sys.argv[2]); N=int(sys.argv[4]); t=np.linspace(0,1,N); u=t**3*(10-15*t+6*t*t)*.35+t*t*(3-2*t)*.65
V=CubicSpline(d["P"],d["V"])(u); M=CubicSpline(p["P"],p["M"])(u)
U,_,W=np.linalg.svd(M[:,:,:3,:3]); M[:,:,:3,:3]=U@W
import scipy.sparse as sp
V0=d["V0"].astype(float); F=np.load("govde.npz")["faces"]; n=len(V0); E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0)
K=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)); K=sp.diags(1/np.asarray(K.sum(1)).ravel())@K
r=np.sqrt((V0[:,0]/.07)**2+((V0[:,1]+.05)/.085)**2+((V0[:,2]-.94)/.062)**2); m=np.clip((1.75-r)/.9,0,1); m=(m*m*(3-2*m))[:,None]*.9
for k in range(N):
    P=V[k]
    for _ in range(140): P=P*(1-m)+(K@P)*m
    V[k]=P
np.savez(sys.argv[3],V=V.astype('f'),V0=d["V0"],P=u,M=M)
print(V.shape,"kare başına en büyük hareket mm",np.abs(np.diff(V,axis=0)).max()*1000)
