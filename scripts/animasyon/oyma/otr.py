"""python otr.py durus.npz cikti.npz : zemine değen eti yumuşakça yassıltır, normali yeniler"""
import numpy as np,sys
K=np.load(sys.argv[1]); P=K["P"].astype(float); Q=np.load("B_din.npz")["Q"]; t=.018+.007; q=P[:,2]; b=q<t; P[b,2]=t-.007*(1-np.exp((q[b]-t)/.007))
a=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),len(P)) for k in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
if (N*K["N"]).sum()<0: N=-N
np.savez(sys.argv[2],P=P.astype("f4"),N=N.astype("f4"))
