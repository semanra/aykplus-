"""bosluk.py NO [aletler] : barın/dambılın her fazda gövdeye (el hariç) en yakın uzaklığı, mm (kukla, et farkı yok)"""
import sys,importlib; sys.path[:0]=["h","."]; import numpy as np; from poz import *; import kukla as KK
K=KK.Kukla(np.arange(0,2397665,25)); el=(K.W[:,12]+K.W[:,13])>.05; BA=np.load("BA_ayakta.npz")["V"].astype(float)
for n in sys.argv[1].split(","):
    H=importlib.import_module("h"+n); print(n,end=" ")
    for u in np.linspace(0,1,9):
        d,A=H.poz(u); O=np.r_[K.bas(KK.poz_veri(d))[0],gov(kur(d)["_d"],BA,1.75+dz)]; e2=np.r_[el,np.zeros(len(BA),bool)]; r=[]
        for a,t,p in H.ALET:
            if t not in("bar","dambil"): continue
            M=A[a]; q=(O-M[:3,3])@M[:3,:3]; rr=np.hypot(q[:,1],q[:,2]); ax=abs(q[:,0])
            if t=="bar": m=(ax<p.get("px",.60)-.03)&~e2; r.append((rr[m].min()-.0135)*1000)
            else: m=(ax>.05)&(ax<.066+.062)&~e2; r.append((rr[m].min()-.052)*1000 if m.any() else 99)
        print("%.2f:"%u+"/".join("%.0f"%x for x in r),end="  ")
    print(flush=True)
