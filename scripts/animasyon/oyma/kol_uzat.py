"""python kol_uzat.py oran cikti.npz : kolu omuz-dirsek ve dirsek-bilek boyunca uzatır (yalnız duruş ve et hesabı için; kabartma eski ağda kalır)"""
import sys,numpy as np
k=float(sys.argv[1]); G=dict(np.load("govde2.npz",allow_pickle=True)); B=[str(b) for b in G["bones"]]; i=B.index; h=G["head"].astype(float); t=G["tail"].astype(float); V=G["co"].astype(float); W=G["W"]/G["W"].sum(1,keepdims=True)
for s in "LR":
    a,b,c=(h[i(q+"."+s)].copy() for q in("upperarm01","lowerarm01","wrist")); kol=[j for j,q in enumerate(B) if q.endswith("."+s) and any(x in q for x in("upperarm","lowerarm","wrist","finger","metac"))]
    def d(P):
        o=np.zeros_like(P)
        for p,q in((a,b),(b,c)): L=q-p; o+=np.clip((P-p)@L/(L@L),0,1)[:,None]*L*(k-1)
        return o
    V+=d(V)*W[:,kol].sum(1)[:,None]; h[kol]+=d(h[kol]); t[kol]+=d(t[kol])
G["co"]=V.astype("f4"); G["head"]=h; G["tail"]=t; np.savez(sys.argv[2],**G)
