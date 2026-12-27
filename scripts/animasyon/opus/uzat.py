# kol ve el oranı: duruş dosyasındaki kemik dönüşümlerini uzatır.  python uzat.py pz.npz çıktı.npz [kol 1.14] [el 1.05]
import numpy as np,sys
D=np.load("govde.npz",allow_pickle=True); B=[str(b) for b in D["bones"]]; ix={b:i for i,b in enumerate(B)}; hd=D["head"].astype(float)
def uzat(M,KU=1.14,EL=1.05):
    M=M.copy(); n1=lambda v:v/np.linalg.norm(v)
    for s in "LR":
        o0,e0,w0=[hd[ix[k+"."+s]] for k in("upperarm01","lowerarm01","wrist")]; uy=lambda A,p:A[:3,:3]@p+A[:3,3]
        o=uy(M[ix["upperarm01."+s]],o0); w=uy(M[ix["wrist."+s]],w0); a=n1(e0-o0); f=n1(w0-e0); Ru=M[ix["upperarm01."+s]][:3,:3]; Rf=M[ix["lowerarm01."+s]][:3,:3]
        Au=Ru@(np.eye(3)+(KU-1)*np.outer(a,a)); e2=o+Au@(e0-o0); Af=Rf@(np.eye(3)+(KU-1)*np.outer(f,f)); w2=e2+Af@(w0-e0)
        for b,A,p0,p1 in(("upperarm01",Au,o0,o),("upperarm02",Au,o0,o),("lowerarm01",Af,e0,e2),("lowerarm02",Af,e0,e2)): X=np.eye(4); X[:3,:3]=A; X[:3,3]=p1-A@p0; M[ix[b+"."+s]]=X
        for b in B:
            if b.endswith("."+s) and b.startswith(("wrist","finger","metacarpal")): X=M[ix[b]].copy(); X[:3,:3]*=EL; X[:3,3]=EL*(X[:3,3]-w)+w2; M[ix[b]]=X
    return M
def donek(M,b0,alt,ek,deg):   # b0 ekleminden aşağısını dünya ekseninde döndür
    p=M[ix[b0]][:3,:3]@hd[ix[b0]]+M[ix[b0]][:3,3]; a=np.radians(deg); x,y,z=ek/np.linalg.norm(ek); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; T=np.eye(4); T[:3,:3]=R; T[:3,3]=p-R@p
    for b in alt: M[ix[b]]=T@M[ix[b]]
def yumusat(M,dirsek,kivrim):
    for s,sg in(("L",1),("R",-1)):
        q=lambda b:M[ix[b+"."+s]][:3,:3]@hd[ix[b+"."+s]]+M[ix[b+"."+s]][:3,3]; el=[b for b in B if b.endswith("."+s) and b.startswith(("wrist","finger","metacarpal"))]; on_=["lowerarm01."+s,"lowerarm02."+s]+el
        o,e,w=q("upperarm01"),q("lowerarm01"),q("wrist"); k=(w-o)/np.linalg.norm(w-o); asag=np.array([sg*.45,0,-1.]); asag-=k*(asag@k); ek=np.cross(k,asag)
        donek(M,"upperarm01."+s,["upperarm01."+s,"upperarm02."+s]+on_,ek,dirsek*.5); donek(M,"lowerarm01."+s,on_,ek,-dirsek)
        # bilek düz: el, önkol doğrultusuna yaklaşır
        fo=q("wrist")-q("lowerarm01"); fo/=np.linalg.norm(fo); dh=q("finger3-1")-q("wrist"); dh/=np.linalg.norm(dh); ek2=np.cross(dh,fo); ac2=np.degrees(np.arcsin(np.clip(np.linalg.norm(ek2),0,1)))
        if ac2>.5: donek(M,"wrist."+s,el,ek2,ac2*(.35+.45*dirsek/9.))
        d=q("finger3-1")-q("wrist"); cr=q("finger2-1")-q("finger5-1"); n=np.cross(d,cr)*sg; pe=np.cross(d,n)   # parmak kıvırma ekseni (avuca doğru)
        for i in range(2,6):
            for j,c in((1,.7),(2,1.),(3,.6)): donek(M,f"finger{i}-{j}.{s}",[f"finger{i}-{m}.{s}" for m in range(j,4)],pe,kivrim*c*(1+.12*(i-2)))
        for i,a in((2,-3.5),(4,3),(5,7)): donek(M,f"finger{i}-1.{s}",[f"finger{i}-{m}.{s}" for m in(1,2,3)],n,a*(1 if s=="L" else -1)*(1-dirsek/9.)*YELP)
    return M
YELP=1.
if __name__=="__main__":
    d=dict(np.load(sys.argv[1])); d["M"]=np.stack([yumusat(uzat(m),9.*k/(len(d["M"])-1),14-18*k/(len(d["M"])-1)) for k,m in enumerate(d["M"])]); np.savez(sys.argv[2],**d); print("tamam",d["M"].shape)
