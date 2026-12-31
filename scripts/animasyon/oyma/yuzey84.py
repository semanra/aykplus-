import numpy as np
mi=np.load("ayna.npy"); y=lambda k:(np.load(k+"_h.npy"),dict(np.load(k+"_katman.npz")))
wh,w=y("w_s"); w2h,w2=y("w2_s"); bh,b=y("t_bas"); b2h,b2=y("t2_bas"); oh,o=y("t_orta"); th,t=y("t_bit")
sek=th.shape; wh,w2h,bh,b2h,oh,th=[a.T for a in (wh,w2h,bh,b2h,oh,th)]
n=len(mi); pv=[k for k in w if w[k].shape[:1]==(n,)]; print({k:w[k].shape for k in w})
print("t_bit = ayna(t_bas)?",{k:float(abs(t[k].astype(float)-b[k][mi]).max()) for k in b if b[k].shape[:1]==(n,)}, float(abs(th.astype(float)-bh[mi]).max()))
def ek(A,A2,C): d=A!=A2; d=d if d.ndim==1 else d.any(1); C=C.copy(); print("  değişen",d.sum(),"hedefte aynı mı",bool((C[d]==A[d]).all())); C[d]=A2[d]; return C
O2={k:(ek(w[k],w2[k],o[k]) if k in pv else o[k]) for k in o}; np.save("t2_orta_h.npy",ek(wh,w2h,oh).T); np.savez("t2_orta_katman.npz",**O2)
T2={}
for k in t:
    if k in pv: d=(b[k]!=b2[k])[mi]; C=t[k].copy(); C[d]=b2[k][mi][d]; T2[k]=C; print(k,"bit değişen",d.sum())
    else: T2[k]=t[k]
d=(bh!=b2h)[mi]; C=th.copy(); C[d]=b2h[mi][d]; np.save("t2_bit_h.npy",C.T); np.savez("t2_bit_katman.npz",**T2)
print(b["ad"],t["ad"])
D=np.load("D_0_B.npz")["P"]
for k in ["w4","YS","YT"]:
    d=(b[k]!=b2[k])[mi]; f=abs(t[k].astype(float)-b[k][mi])[d]; print(k,d.sum(),"bölgede t_bit farkı en çok",f.max(),"köşe>.02:",(f>.02).sum(),"z",D[d][:,2].min(),D[d][:,2].max(),"x",D[d][:,0].min(),D[d][:,0].max())
d=(bh!=b2h).any(1)[mi]; print("h",d.sum(),abs(th-bh[mi])[d].max(),D[d].min(0),D[d].max(0))
for k in ("uv4","w4","w5","uv5"): print(k,[float(abs(t[k].astype(float)-b[j][mi]).max()) for j in (("uv4","uv5") if "uv" in k else ("w4","w5"))])
