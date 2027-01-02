"""coz.py NO "u değerleri" [ADIM=24] : hareketin kilit pozlarında eti çözer (beden.py), 2,4 milyon köşeye yayar ve kuklaya göre yerel farkı yazar: y/h/NO/d_<i>.npz (D, Nl, s). Aradaki kareler bu farkların karışımıdır."""
import sys,os,importlib,time,pickle; sys.path[:0]=["h"]; t00=time.time()
from beden import *; from poz import *; import kukla as KK
no_=sys.argv[1]; US=[float(x) for x in sys.argv[2].split(",")]; N=int(sys.argv[3]) if len(sys.argv)>3 else 24; SON=int(E("SON",45)); ARA=int(E("ARA",5)); M=int(E("GIR",14)); H=importlib.import_module("h"+no_); cik=f"y/h/{no_}"; os.makedirs(cik,exist_ok=True); EL_=np.load(f"y/el_{getattr(H,'TUTUS','kapali')}.npz") if getattr(H,"TUTUS","kapali")!="acik" else None
def donuk(V,s,fi):   # parmak kökünden yukarı bükülen parmaklar (dinlenme yerinde)
    k=k_[s]; i=np.flatnonzero((KK.parmak_pay(V)>0)&(V[:,0]*k>0)); O=V.copy(); c=KK.BOG[s]; O[i]=c+KK.rodr(np.array([1.,0,0]),-fi*KK.parmak_pay(V)[i],V[i]-c); return O
class B2(Beden):
    def el(s,t):
        s.elV=s.V.copy()
        if EL_ is None: return
        for a in "LR": m=np.full(2397665,-1); m[EL_["i"+a]]=np.arange(len(EL_["i"+a])); q=m[s.ids]; i=np.flatnonzero(q>=0); s.elV[i]=s.V[i]+t*(EL_["X"+a][q[i]]-P_RAW[EL_["i"+a][q[i]]])
    def hedef(s,T):
        he,Yt=Beden.hedef(s,T)
        for a in "LR":
            fi=float(s.d_.get("parmak"+a,0))
            if abs(fi)>1e-4: R,t=T["ayak"+a]; V=donuk(s.V,a,fi); X=donuk(s.X,a,fi); i=dict(s.pay)["ayak"+a]; Yt[i]=V[i]@R.T+t; i=s.ix["ayak"+a]; he[i]=X[i]@R.T+t
        return he,Yt
P_RAW=np.load("A_ayakta.npz")["P"].astype(float); B=B2("kafes.npz"); B.zem=-9; B.d_={}
def barla(A):
    L=[]
    for n,t,p in H.ALET:
        if n in A and t=="bar" and not p.get("sert")==0: M_=A[n]; c=M_[:3,3]; x=M_[:3,0]; L.append((c-1.1*x,c+1.1*x,.0138))
    L+=getattr(H,"CARP",lambda A:[])(A); B.barlar=L
def git(d,n,son=False): B.d_=d; return B.git(kur(d),n,son)
def zemin(u): z=getattr(H,"zemin",None); B.zem=0. if z is None else z(u,B)
d0,A0=H.poz(US[0]); 
for i in range(1,M+1): t=i/M; B.el(t); d=ara(DIN,d0,t); [d.__setitem__("parmak"+s,t*d0.get("parmak"+s,0)) for s in "LR"]; git(d,4)
zemin(US[0]); barla(A0); R_=[]
def yaz(i,u,d): np.savez(f"{cik}/c_{i}.npz",Y=B.deri(),x=B.x); pickle.dump(d,open(f"{cik}/c_{i}.pkl","wb"))
print("u %.2f"%US[0],git(d0,SON,True),flush=True); yaz(0,US[0],d0); k=1
for j in range(1,N+1):
    u=US[0]+(US[-1]-US[0])*j/N; 
    if k<len(US) and u>=US[k]-.5*(US[-1]-US[0])/N: u=US[k]; d,A=H.poz(u); zemin(u); barla(A); git(d,ARA); print("u %.2f"%u,git(d,SON,True),flush=True); yaz(k,u,d); k+=1
    else: d,A=H.poz(u); zemin(u); barla(A); git(d,ARA)
print("çözüm",round(time.time()-t00),"sn",flush=True)
