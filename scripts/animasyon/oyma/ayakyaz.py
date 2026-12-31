"""ayakyaz.py : from ayakyaz import *
  D = ayaktaki duran figür (2,4 M köşe, metre, x>0 figürün SOLU, önü y<0, en alt z=.006); sol = değiştirilebilir köşe numaraları (sol ayak ve bilek, z<.24)
  kaydet(P,"a1")  : P'nin yalnız sol ayağını alır, sağa aynalar, bölge dışını bit bit korur -> y/a1.npz (P,N)"""
import numpy as np
D=np.load("T0_ayakta.npz")["P"].astype(float); _N0=np.load("T0_ayakta.npz")["N"]; _Q=np.load("B_din.npz")["Q"]; _mi=np.load("ayna.npy"); S=np.array([-1,1,1.])
sol=np.flatnonzero((D[:,2]<.24)&(D[:,0]>0)&(D[:,0]<.45))
def sm(a,b,t): q=np.clip((t-a)/(b-a),0,1); return q*q*(3-2*q)
def normal(P): a=np.cross(P[_Q[:,2]]-P[_Q[:,0]],P[_Q[:,3]]-P[_Q[:,1]]); N=np.stack([np.bincount(_Q.ravel(),np.repeat(a[:,k],4),len(P)) for k in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-15)
def kaydet(P,ad):
    u=np.zeros_like(D); u[sol]=P[sol]-D[sol]; k=np.linalg.norm(u[D[:,2]>.23],axis=1).max(); assert k<2e-4,f"üst sınırda kayma var: {1000*k:.2f} mm (z=.24'te sıfıra inmeli)"
    u[_mi[sol]]=u[sol]*S; X=D+u; N=normal(X); N*=np.sign((N*_N0).sum()); m=np.linalg.norm(u,axis=1)>1e-7; ay=np.zeros(len(D),bool); ay[_Q[m[_Q].any(1)].ravel()]=1; No=_N0.copy(); No[ay]=N[ay].astype("f4"); Po=D.astype("f4"); Po[m]=X[m].astype("f4"); np.savez(f"y/{ad}.npz",P=Po,N=No); print(ad,"en çok kayma mm",round(1000*np.linalg.norm(u,axis=1).max(),1),"değişen köşe",int(m.sum()))
