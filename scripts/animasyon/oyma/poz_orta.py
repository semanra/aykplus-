"""python poz_orta.py govde3.npz p_orta.npz : 90/90'ın orta anı (iki diz yukarıda). Üst gövde başlangıç duruşunun simetriği; leğen ve bacaklar 6 numaranın 35. karesinden."""
import sys,re,numpy as np
kay=open("poz6.py",encoding="utf8").read(); exec(kay[:kay.index("KP=dict(")]); cik=sys.argv[2]
Z=np.load("p12.npz"); xs=Z["x"]; k=kam(xs[5:9]); S=np.diag([-1,1,1.])
def orta(m): # bir dönüşün aynasıyla ortalaması
    a=m[:3,:3]; b=S@a@S; U,_,Vt=np.linalg.svd(a+b); q=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt; return q
Ms=Z["M"][-1]; h1=h0; i1=bi["spine01"]; Rg=orta(Ms[i1]); yer=Ms[i1][:3,:3]@h1[i1]+Ms[i1][:3,3]; yer[0]=0
alt=V[(V[:,2]<.12)&(V[:,0]>.05)]; ayak=np.array([alt[alt[:,1]<np.percentile(alt[:,1],12)].mean(0)*[1,1,0],alt[alt[:,1]>np.percentile(alt[:,1],88)].mean(0)*[1,1,0]]); ayak[:,2]=[alt[alt[:,1]<np.percentile(alt[:,1],15),2].min(),alt[alt[:,1]>np.percentile(alt[:,1],85),2].min()]
def kur2(x):  # x: leğen eğimi, omurga eğimi, kök y z, kalça(3), diz, diz burulma, ayak(3)   (simetrik)
    R={"root":rv([x[0],0,0])}; [R.__setitem__(b,rv([x[1]/5,0,0])) for b in SP]
    for s,g in(("L",1),("R",-1)): n_=np.array([1,g,g]); R["upperleg01."+s]=rv(x[4:7]*n_); R["lowerleg01."+s]=rv([x[7],0,x[8]*g]); R["foot."+s]=rv(x[9:12]*n_)
    return fk(R,np.array([0,x[2],x[3]]))
HD=dict(dizL=(743,372),bilL=(743,600),ucL=(738,668),ktL=(782,672),dizR=(540,372),bilR=(580,600),ucR=(594,662),ktR=(553,672)); ZT=.018
def nok2(x):
    T=kur2(x); n={}
    for s,m in(("L",yar),("R",ayn)): n["diz"+s]=ap(T,"lowerleg01."+s,h0[bi["lowerleg01."+s]]); n["bil"+s]=ap(T,"foot."+s,h0[bi["foot."+s]]); n["uc"+s]=ap(T,"foot."+s,uc*m); n["kt"+s]=ap(T,"foot."+s,kt*m)
    return n,T
def ris(x):
    n,T=nok2(x); r=[]
    for a in("diz","bil","uc","kt"):   # iki yanın hedefi, ortadan uzaklık olarak ortalanır
        pL=izd(n[a+"L"],k)[0]; hL,hR=np.array(HD[a+"L"]),np.array(HD[a+"R"]); h=np.array([(hL[0]-hR[0])/2+645,(hL[1]+hR[1])/2]); r+=list((pL-h)/(14 if a in("diz","bil") else 20))
    q=T["spine01"]; r+=list(Ro.from_matrix(q[:3,:3]@Rg.T).as_rotvec()/np.radians(1.5)); r+=list((ap(T,"spine01",h0[i1])-yer)/.015)
    r+=[(ap(T,"upperleg01.L",h0[bi["upperleg01.L"]])[2]-.125)/.006]; z=np.array([ap(T,"foot.L",p)[2] for p in ayak]); r+=list((z-ZT-.001)/.003); r+=[(x[0]+.36)/.05,(x[1]-.34)/.10,(x[4]+2.15)/.05,x[5]/.3,x[6]/.3]; r+=[x[8]/.25]+list(x[9:12]/np.array([.8,.35,.35]))
    return np.array(r,float)
en=None
for a in(-1.9,-2.2,-1.6):
    for d in(1.6,2.1):
        q=least_squares(ris,np.r_[-.3,.25,0,.19,a,.2,.2,d,0,-.2,0,0],x_scale=.2,max_nfev=300)
        if en is None or q.cost<en.cost: en=q
x=en.x; n,T=nok2(x); print("maliyet",en.cost.round(1),"leğen %.0f omurga %.0f"%tuple(np.degrees(x[:2])),"kalça",np.degrees(x[4:7]).round(0),"diz",np.degrees(x[7:9]).round(0),"ayak",np.degrees(x[9:12]).round(0))
for a in n: print(a,n[a].round(3),(izd(n[a],k)[0]-HD[a]).round(1))
print("göğüs kayma mm",(1000*(ap(T,"spine01",h0[i1])-yer)).round(1),"taban z mm",[(ap(T,"foot.L",p)[2]*1000).round(1) for p in ayak])
# kollar: başlangıçtaki dönüşlerin simetriği (göğse göre)
kol=[b for b in B if any(q in b for q in("clav","shoulder","arm","wrist","finger","metac"))]
ust=lambda b:Ms[bi[b],:3,:3]
def poz(t):
    xx=x*t; xx[2:4]=h0[0][1:]*(1-t)+x[2:4]*t; T=kur2(xx); Rl={}
    for b in sira:
        if b in kol:
            e=E[b]; yR=ust(e).T@ust(b); q=b.replace(".L",".#").replace(".R",".L").replace(".#",".R"); yQ=S@(ust(E[q]).T@ust(q))@S; U,_,Vt=np.linalg.svd(yR+yQ); m_=U@Vt; m_=rv(Ro.from_matrix(m_).as_rotvec()*t); m=np.eye(4); m[:3,:3]=T[e][:3,:3]@m_; m[:3,3]=T[e][:3,:3]@h0[bi[b]]+T[e][:3,3]-m[:3,:3]@h0[bi[b]]; T[b]=m
    return np.stack([T[b] for b in B])
N=14; np.savez(cik,M=np.array([poz(t) for t in np.linspace(0,1,N)]),P=np.linspace(0,1,N),kam=xs[5:9])
import cv2
im=cv2.imread("k35.png"); M=np.load(cik)["M"][-1]; X=(np.einsum('vb,bij->vij',WW,M)@np.c_[V,np.ones(len(V))][:,:,None])[:,:3,0]; q=izd(X,k)
for f_ in G["faces"]: cv2.polylines(im,[np.round(q[f_]*8).astype(int)],True,(0,220,255),1,cv2.LINE_AA,3)
cv2.imwrite("c/orta_poz.png",im[20:710,300:990])
