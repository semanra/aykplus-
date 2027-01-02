"""el_bicim.py : tutuş dışındaki el biçimleri -> y/el_<ad>.npz. kase: dambıl başını alttan kavrayan el · kanca: front squat'ta barın altına giren parmaklar · rahat: gevşek açık el"""
import numpy as np,eller; W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]; w=w/w.sum(1,keepdims=True); P=np.load("A_ayakta.npz")["P"].astype(float)
for n,f in dict(kase=lambda s,i:eller.uygula(s,i,P[i],1.,aci=(30,52,34),bas=(0,0,0)),kanca=lambda s,i:eller.uygula(s,i,P[i],1.,aci=(14,58,40),bas=(0,0,0)),rahat=lambda s,i:eller.uygula(s,i,P[i],.22)).items():
    o={}
    for s in "LR": i=np.flatnonzero(w[:,ad.index("el"+s)]>.5); o["i"+s]=i; o["X"+s]=f(s,i).astype("f4")
    np.savez(f"y/el_{n}.npz",**o)
