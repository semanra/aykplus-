"""ayaksim.py : 90/90'da ayağın yere değen derisinin kayması, yalnız iskeletle (çözüm yok)"""
import numpy as np,sys; from kemikler import *; import otur_d as O
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); P0=np.load("A_ayakta.npz")["P"].astype(float)
G={s:P0[np.flatnonzero((w[:,ad.index("ay"+s)]>.8)&(P0[:,2]<.075))[::6]] for s in "LR"}
def yol(n=33,otur=O.otur):
    fs=np.linspace(-1,1,n); X={s:[] for s in "LR"}; A=[]
    for f in fs:
        d=otur(f); T=kur(d); A.append([float(aci(d)[s]["diz_ic"]) for s in "LR"]); [X[s].append(G[s]@T["ayak"+s][0].T+T["ayak"+s][1]) for s in "LR"]
    return fs,{s:np.array(X[s]) for s in "LR"},np.array(A)
def kay(x,h=.004):
    o=[]
    for n in range(1,len(x)):
        b=(x[n,:,2]-x[n,:,2].min()<h)&(x[n-1,:,2]-x[n-1,:,2].min()<h); v=(x[n,b,:2]-x[n-1,b,:2]) if b.any() else (x[n,x[n,:,2].argmin()][None,:2]-x[n-1,x[n,:,2].argmin()][None,:2]); o.append(np.median(np.linalg.norm(v,axis=1))*1000)
    return np.array(o)
if __name__=="__main__":
    fs,X,A=yol(); 
    for s in "LR": k=kay(X[s]); print(s,k.round(1).tolist(),"toplam",k.sum().round(1),"en alçak",X[s][...,2].min().round(4))
    print("diz",A[[0,8,16,24,32]].round(1).tolist())
    x=X["L"]
    for i in range(0,33,4): c=x[i,x[i,:,2]-x[i,:,2].min()<.004,:2]; print(round(fs[i],2),"değme yeri cm",(c.mean(0)*100).round(1).tolist(),"yayılım",(np.ptp(c,axis=0)*100).round(1).tolist())
