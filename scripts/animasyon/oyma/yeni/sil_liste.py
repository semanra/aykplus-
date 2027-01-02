"""sil_liste.py : yalnız OKUR; silinecek dosyaların tam yol listelerini yazar (../SILINENLER_1.txt, _2.txt). Silme ayrı betikte ve onaydan sonra."""
import os,hashlib,collections
A=__import__("os").path.expanduser("~/Desktop/AYK-animasyon-deneme").replace("\\","/"); Y=A+"/yeni/y/"
D1=[Y+a for a in "fn fp go f5 fo asama_eski k1 k2 kd o1 o2 o3 o4 o5 s1 s2 va".split()]+["C:/g","C:/y"]
D2=[A+"/oyma-astra"+a for a in ["","2","3","4","5","6","76","84","93","101","111"]]+[A+"/squat-astra",A+"/etiket-astra"]
def gez(k,uz=None):
    assert os.path.isdir(k) and os.path.normcase(os.path.realpath(k))==os.path.normcase(os.path.abspath(k)),k
    for d,ds,fs in os.walk(k):
        for x in ds: assert not os.path.islink(d+"/"+x) and not os.path.isjunction(os.path.join(d,x)),x
        for f in fs:
            p=os.path.join(d,f).replace("\\","/")
            if uz is None or f.lower().endswith(uz): yield p,os.path.getsize(p)
L1=[q for k in D1 for q in gez(k)]; L2=[q for k in D2 for q in gez(k,(".npz",".npy"))]
def oz(p):
    n=os.path.getsize(p); h=hashlib.md5()
    with open(p,"rb") as d:
        for o in(0,n//2,max(0,n-262144)): d.seek(o); h.update(d.read(262144))
    return n,h.hexdigest()
sil={p for p,_ in L1+L2}; B={n for _,n in L2}; kal={}
for d,_,fs in os.walk(A):
    for f in fs:
        p=os.path.join(d,f).replace("\\","/")
        if p in sil or not f.endswith((".npz",".npy")): continue
        if os.path.getsize(p) in B: kal.setdefault(oz(p),p)
tek=[(p,n) for p,n in L2 if oz(p) not in kal]
for i,L in((1,L1),(2,L2)):
    open(f"{A}/SILINENLER_{i}.txt","w",encoding="utf8").write(f"SİLİNECEKLER LİSTESİ, Adım {i} (henüz silinmedi, onay bekliyor)\n{len(L)} dosya, {sum(n for _,n in L)/1e9:.2f} GB\n\n"+"\n".join(f"{n}\t{p}" for p,n in L)+"\n"); print(i,len(L),round(sum(n for _,n in L)/1e9,2))
print("Adım 2'de kalan klasörlerde eşi olmayan:",len(tek),round(sum(n for _,n in tek)/1e9,2)); c=collections.Counter(); [c.update({p.split("/")[6]:n/1e9}) for p,n in tek]; print({k:round(v,2) for k,v in c.items()})
open("g/_tek.txt","w",encoding="utf8").write("\n".join(f"{n/1e6:.1f} {p[len(A)+1:]}" for p,n in sorted(tek,key=lambda q:-q[1]))); print({p.rsplit(".",1)[-1] for p,_ in L1})
T={p for p,_ in tek}; L2=[q for q in L2 if q[0] not in T]
from concurrent.futures import ThreadPoolExecutor as TP; import functools,time
def tam(p):
    h=hashlib.sha256()
    with open(p,"rb") as d:
        while b:=d.read(1<<22): h.update(b)
    return h.hexdigest()
es={p:kal[oz(p)] for p,_ in L2}; hep=sorted(set(es)|set(es.values())); t0=time.time()
with TP(6) as h: H=dict(zip(hep,h.map(tam,hep)))
kotu=[p for p in es if H[p]!=H[es[p]]]; print("tam karşılaştırma",len(es),"dosya, farklı çıkan",len(kotu),round(time.time()-t0),"sn"); K=set(kotu); L2=[q for q in L2 if q[0] not in K]
open(f"{A}/SILINENLER_2.txt","w",encoding="utf8").write(f"SİLİNECEKLER LİSTESİ, Adım 2 (henüz silinmedi, onay bekliyor)\nHer satır: boyut, silinecek dosya, kalan eşi (baştan sona aynı olduğu karşılaştırıldı)\n{len(L2)} dosya, {sum(n for _,n in L2)/1e9:.2f} GB\n\n"+"\n".join(f"{n}\t{p}\t{es[p]}" for p,n in L2)+"\n"); print("Adım 2 son:",len(L2),round(sum(n for _,n in L2)/1e9,2),"GB; bırakılan",len(T|K))
import json; json.dump({"1":L1,"2":L2},open("g/_sil.json","w"))
