"""yay.py NO "u değerleri" : kaba çözümler (c_i) -> yoğun gövde -> kuklaya göre yerel fark d_i.npz (D, Nl: f2'lik yerel normal, s: lif gerilmesi)"""
import sys,os,pickle,time,numpy as np; from kemikler import *; from coz_el import taban; import yogunla as YG,kukla as KK,lif_poz
no_=sys.argv[1]; US=[float(x) for x in sys.argv[2].split(",")]; cik=f"y/h/{no_}"; import importlib; sys.path[:0]=["h"]; H=importlib.import_module("h"+no_); t0=time.time(); tu=getattr(H,"TUTUS","kapali"); K=KK.Kukla(); E_=np.load(f"y/el_{tu}.npz") if tu!="acik" else None
if E_ is not None: [K.el_ver(E_["i"+s],E_["X"+s]) for s in "LR"]
ham=np.load("A_ayakta.npz")["P"].astype(float); h=np.load("w5_s_h.npy")[0]
for i,u in enumerate(US):
    d=pickle.load(open(f"{cik}/c_{i}.pkl","rb")); Yk=np.load(f"{cik}/c_{i}.npz")["Y"]
    if i==0: YG.yogun("kafes.npz","A_ayakta.npz",Yk,d)
    YG._c["P"]=taban(ham,E_,d); O,N=YG.yogun("kafes.npz","A_ayakta.npz",Yk,d); v=KK.poz_veri(d); P0,Q=K.bas(v); D=KK.qters(Q,O.astype("f4")-P0); Nl=KK.qters(Q,N.astype("f4")); np.savez(f"{cik}/g.npz",P=O.astype("f4"),N=N.astype("f4")); sys.stdout=open(os.devnull,"w"); lif_poz.hesapla(f"{cik}/g.npz",f"{cik}/s.npz"); sys.stdout=sys.__stdout__; s=np.load(f"{cik}/s.npz")["s"]
    np.savez(f"{cik}/d_{i}.npz",D=D,Nl=Nl.astype("f2"),s=s,u=u); e=np.linalg.norm(D,axis=1)*1000; print(i,u,"fark mm ort %.1f %%95 %.1f en çok %.0f"%(e.mean(),np.percentile(e,95),e.max()),"en alçak mm",round(1000*float(O[:,2].min()),1),"sn",round(time.time()-t0),flush=True)
