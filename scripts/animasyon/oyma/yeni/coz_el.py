import numpy as np,kukla as KK; from kemikler import k_
def taban(P,E_,d):      # dinlenme gövdesi: kapalı el + bükük parmaklar
    O=P.copy()
    if E_ is not None:
        for a in "LR": O[E_["i"+a]]=E_["X"+a]
    for a in "LR":
        fi=float(d.get("parmak"+a,0))
        if abs(fi)>1e-4: w=KK.parmak_pay(P); i=np.flatnonzero((w>0)&(P[:,0]*k_[a]>0)); c=KK.BOG[a]; O[i]=c+KK.rodr(np.array([1.,0,0]),-fi*w[i],P[i]-c)
    return O
