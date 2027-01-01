"""kayma.py : yere değen derinin gerçek kayması (y/vo). İki ardışık karede de yere <4 mm olan köşelerin yatay adımı, toplamı; değme yerinin gezinmesi ayrı"""
import json,numpy as np,sys
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); P0=np.load("A_ayakta.npz")["P"]
k=sys.argv[1] if len(sys.argv)>1 else "vo"; J=json.load(open(f"y/{k}/is.json"))["kareler"]; F=np.array([np.load(q["npz"])["P"] for q in J[::1]],dtype=np.float32) if 0 else None
g={s:np.flatnonzero(w[:,ad.index("ay"+s)]>.8)[::4] for s in "LR"}
T={s:np.flatnonzero(P0[g[s],1]>np.percentile(P0[g[s],1],75)) for s in "LR"}
X={s:[] for s in "LR"}
for q in J:
    P=np.load(q["npz"])["P"]; [X[s].append(P[g[s]]) for s in "LR"]
for s in "LR":
    x=np.array(X[s]); 
    for ad_,i in(("topuk",T[s]),("bütün ayak",np.arange(x.shape[1]))):
        y=x[:,i]; A=[];C=[]
        for n in range(len(y)):
            m=y[n,:,2]<.004; C.append(y[n,m,:2].mean(0) if m.any() else [np.nan]*2)
            if n: b=m&(y[n-1,:,2]<.004); A.append(np.median(np.linalg.norm(y[n,b,:2]-y[n-1,b,:2],axis=1))*1000 if b.any() else np.nan)
        C=np.array(C); print(s,ad_,"değen derinin adımı mm",np.round(A,1).tolist(),"toplam",round(float(np.nansum(A)),1)); print("   değme yeri (cm)",(C[::4]*100).round(1).tolist())
