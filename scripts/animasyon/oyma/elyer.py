"""python elyer.py : ellerin, iki pozda da kolları rahat (yaklaşık 22 derece bükük) bırakan ortak yeri; duz3.py OLC=1 çıktısından"""
import re,numpy as np
S=[]
for p in("bas","orta"):
    for l in open(f"c/olc_{p}.log",encoding="utf8"):
        if l.startswith("OMUZ"):
            v=[float(q) for q in re.findall(r"-?\d+\.\d+",l)]; k=1 if l.split()[2]=="L" else -1; S.append((p+l.split()[2],np.array([v[0]*k,v[1],v[2]]),v[3],v[4]))
en=[]
for X in np.arange(.34,.50,.01):
    for Y in np.arange(.10,.40,.01):
        b=[]
        for a,o,u,l in S: r=np.linalg.norm(np.array([X,Y,.134])-o); c=(u*u+l*l-r*r)/(2*u*l); b.append(180-np.degrees(np.arccos(np.clip(c,-1,1))) if r<u+l else -30)
        en.append((sum((q-22)**2 for q in b)+(600 if min(b)<8 else 0)+((X-.42)/.02)**2*20,round(X,2),round(Y,2),np.round(b)))
en.sort(key=lambda e:e[0]); print(en[0][1],en[0][2],en[0][3]); [print(a,o) for a,o,_,_ in S]
