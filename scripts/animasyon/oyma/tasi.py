"""python tasi.py eski_gv.npz fit.npz poz.npz yeni_poz.npz [yer|otur] : duruşu yeni eklem yerlerine taşır; govde.npz de yazar"""
import numpy as np,json,sys
G=np.load(sys.argv[1],allow_pickle=True); X=np.load(sys.argv[2]); Z=np.load(sys.argv[3]); B=[str(b) for b in G["bones"]]; bi={b:i for i,b in enumerate(B)}; E=json.load(open("ebe.json"))
h0,h1=G["head"].astype(float),X["head"].astype(float); M=Z["M"]; np.savez("govde.npz",co=X["V"].astype("f4"),W=G["W"],faces=G["faces"],bones=G["bones"],head=X["head"].astype("f4"),tail=X["tail"].astype("f4"))
def cev(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
A={}
for s in "LR":
    p=[bi[k+s] for k in("upperleg01.","lowerleg01.","foot.")]
    a=cev(h1[p[1]]-h1[p[0]],h0[p[1]]-h0[p[0]]); b=cev(h1[p[2]]-h1[p[1]],h0[p[2]]-h0[p[1]])
    for k in("upperleg01.","upperleg02."): A[k+s]=a
    for k in("lowerleg01.","lowerleg02."): A[k+s]=b
sira=[]; 
def ekle(b):
    if b in sira: return
    if E[b]: ekle(E[b])
    sira.append(b)
[ekle(b) for b in B]; out=np.zeros_like(M)
for f in range(len(M)):
    T={}
    for b in sira:
        i=bi[b]; Rr=M[f,i,:3,:3]@A.get(b,np.eye(3)); e=E[b]
        j=(M[f,i,:3,:3]@h0[i]+M[f,i,:3,3]) if e is None else T[e][:3,:3]@h1[i]+T[e][:3,3]+(M[f,i,:3,:3]@h0[i]+M[f,i,:3,3]-M[f,bi[e],:3,:3]@h0[i]-M[f,bi[e],:3,3])
        m=np.eye(4); m[:3,:3]=Rr; m[:3,3]=j-Rr@h1[i]; T[b]=m
    d=0
    if sys.argv[5]=="yer": d=np.mean([(M[f,bi["foot."+s]]@np.r_[h0[bi["foot."+s]],1])[2]-(T["foot."+s]@np.r_[h1[bi["foot."+s]],1])[2] for s in "LR"])
    for b in B: out[f,bi[b]]=T[b]; out[f,bi[b],2,3]+=d
    if f%4==0: print(f,"diz",[(out[f,bi["lowerleg01."+s]]@np.r_[h1[bi["lowerleg01."+s]],1])[:3].round(3).tolist() for s in "LR"],"ayak",[(out[f,bi["foot."+s]]@np.r_[h1[bi["foot."+s]],1])[:3].round(3).tolist() for s in "LR"],"kök",(out[f,0]@np.r_[h1[0],1])[:3].round(3))
np.savez(sys.argv[4],M=out,P=Z["P"])
