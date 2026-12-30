"""python topuk_duz.py : ayaktaki gövdede topuk çevresini hacmi koruyarak yumuşatır. D_0_B.npz -> D_0_T.npz"""
import sys,numpy as np
s=open("kivrim.py",encoding="utf8").read(); sys.argv=["x","D_0_B.npz","x","x","w_s"]; exec(s[:s.index("sgn=np.sign")]); sg=np.sign((normal(P)*K["N"]).sum()); X=P[:m].copy()
tpk=yum(((cz<.13)&(cy>.0)).astype(float),2)
for _ in range(14): X+=.5*tpk[:,None]*(lap(X)-X); X-=.52*tpk[:,None]*(lap(X)-X)
P+=sik(X-P[:m]); np.savez("D_0_T.npz",P=P.astype("f4"),N=(normal(P)*sg).astype("f4")); print("en çok mm",1000*no(X-C).max().round(4))
