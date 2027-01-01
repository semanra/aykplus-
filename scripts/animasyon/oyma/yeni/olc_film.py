"""olc_film.py : video karelerinde el/ayak kayması, yüzey sıçraması, lif gerilmesi adımı, kemik boyu, zemin altı. y/<k>/is.json sırasıyla"""
import json,numpy as np,pickle,sys; from kemikler import *; from aciciz import eklemler
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); P0=np.load("A_ayakta.npz")["P"]; L=np.load("lif.npz"); rs=np.random.default_rng(0)
g={}
for s in "LR":
    i=np.flatnonzero(w[:,ad.index("el"+s)]>.9); g["el"+s]=i[::40]; j=np.flatnonzero((w[:,ad.index("ay"+s)]>.9)&(P0[:,2]<.02)); g["ayak"+s]=j[::20]; h=np.flatnonzero((w[:,ad.index("ay"+s)]>.9)&(P0[:,2]<.03)&(P0[:,1]>np.percentile(P0[j,1],88))); g["topuk"+s]=h[::10]
ge=np.arange(0,len(P0),23)
for k in sys.argv[1:]:
    J=json.load(open(f"y/{k}/is.json"))["kareler"]; X=[];S=[];B=[];mn=[];G={a:[] for a in g}; kb=[]
    for q in J:
        f=np.load(q["npz"]); P=f["P"]; X.append(P[ge]); S.append(f["s"][ge]); B.append(f["bar"]); mn.append(P[:,2].min()); [G[a].append(P[i]) for a,i in g.items()]
        n=q["npz"].split("/")[-1][:-4]; d=pickle.load(open({"fs":"y/s3/","gs":"y/s3/","f7n":"y/o7n/","f7p":"y/o7p/","fn":"y/o6n/","fp":"y/o6p/","gn":"y/o6n/"}.get(q["npz"].split("/")[1],("y/o7n/" if "o_-" in q["npz"] or "0.00" in q["npz"] else "y/o7p/") if "/g7/" in q["npz"] else "y/o6n/" if "o_-" in q["npz"] or "0.00" in q["npz"] else "y/o6p/")+n+".pkl","rb")); e=eklemler(d); kb.append([no(e[s][a]-e[s][b]) for s in "LR" for a,b in(("kalca","diz"),("diz","bilek"),("omuz","dirsek"),("dirsek","el"))])
    X=np.array(X); S=np.array(S); B=np.array(B); v=no(np.diff(X,axis=0))*1000; a=no(np.diff(X,2,axis=0))*1000; kb=np.array(kb)*1000; print(f"== {k} {len(J)} kare; en alçak {min(mn)*1000:.1f} mm; kemik boyu değişimi en çok {np.ptp(kb,axis=0).max():.3f} mm")
    for q,V in G.items():
        V=np.array(V); 
        if k=="vs" and q[:2]=="el": V=V-B[:,None]
        c=V.mean(1); print(f"   {q}: orta nokta gezinmesi {no(c-c[0]).max()*1000:.1f} mm, kareler arası en çok {no(np.diff(c,axis=0)).max()*1000:.1f} mm")
    print("   adım (mm, %99):",np.percentile(v,99,axis=1).round(0).astype(int).tolist()); print("   sıçrama (ikinci fark, mm, %99):",np.percentile(a,99,axis=1).round(1).tolist()); m=(L["ag"][ge]>.3); ds=abs(np.diff(np.log(S[:,m]),axis=0)); print("   lif gerilmesi adımı %99:",np.percentile(ds,99,axis=1).round(2).tolist())
