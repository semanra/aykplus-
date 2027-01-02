"""sicrama.py NO,NO.. : yalnız kuklayla (et farkı olmadan) kareler arası sıçramayı ölçer"""
import sys,importlib; sys.path[:0]=["h","."]; import numpy as np; from poz import *; import kukla as KK
K=KK.Kukla(np.arange(0,2397665,900))
for n in sys.argv[1].split(","):
    H=importlib.import_module("h"+n); U=[.5-.5*np.cos(np.pi*i/44) for i in range(45)]; P=np.stack([K.bas(KK.poz_veri((H.poz2(u,0.) if getattr(H,"IKI",False) else H.poz(u))[0]))[0] for u in U])*1000; h=np.linalg.norm(P[2:]-2*P[1:-1]+P[:-2],axis=2); v=np.linalg.norm(np.diff(P,axis=0),axis=2); j=np.unravel_index(h.argmax(),h.shape); print(n,"hız",v.max().round(1),"sıçrama",h.max().round(1),"u=%.3f"%U[j[0]+1],"yer",K.P[j[1]].round(2),"|",h.max(1).round().astype(int).tolist(),flush=True)
