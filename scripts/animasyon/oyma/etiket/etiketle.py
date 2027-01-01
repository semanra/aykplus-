"""etiketle.py : tohumlardan, kas çizgilerini pahalı geçit sayan yüzey uzaklığıyla her köşeye tek kas. Çıktı etiket.npz: no (0-32, sol = +x, sağ aynı no), yan, agir (kenara yumuşak geçiş 0-1)"""
from ortak_e import *; from tohum import T,KAS
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; import time
KK=float(os.environ.get("KK",30)); n=len(P); c=np.clip(cizgi(),0,1); sol=P[:,0]>-.004
e=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e=np.sort(e,1); e=np.unique(e[:,0].astype("i8")*n+e[:,1]); a,b=e//n,e%n; u=np.linalg.norm(D[a]-D[b],axis=1)+1e-7
m=sol[a]&sol[b]; f=(u*(1+KK*np.maximum(c[a],c[b])**1.5))[m]; G=coo_matrix((f,(a[m],b[m])),(n,n)).tocsr()
to,la=[],[]; kay=0
for k,g,*pt in T:
    for p,q in zip(pt[:-1],pt[1:]):
        L=max(2,int(np.hypot(p[0]-q[0],p[1]-q[1])/3))
        for s in np.linspace(0,1,L):
            i=nokta(g,p[0]+(q[0]-p[0])*s,p[1]+(q[1]-p[1])*s); 
            if i>=0: to.append(i); la.append(k)
            else: kay+=1
to,la=np.array(to),np.array(la); to,ix=np.unique(to,return_index=True); la=la[ix]; t=time.time(); d,_,src=dijkstra(G,directed=False,indices=to,min_only=True,return_predecessors=True); L=np.zeros(n,"i1"); h=np.zeros(n,"i8"); h[to]=la; ok=src>=0; L[ok]=h[src[ok]]; print("tohum",len(to),"düşen",kay,"süre",round(time.time()-t))
# el, ayak
import sys; sys.path.insert(0,K111); 
G2=np.load(K111+"govde2.npz",allow_pickle=True); B=[str(x) for x in G2["bones"]]; hd=G2["head"]; H,E=hd[B.index("wrist.L")],hd[B.index("lowerarm01.L")]; bx=(H-E)/np.linalg.norm(H-E); el=agirlik("elL","klL")>.5; L[el&(((D-H)@bx)>-.004)]=0; L[D[:,2]<.19]=0
# kenar düzeltme: çoğunluk (yalnız tırtık), sonra ayna
ss=np.flatnonzero(sol); yer=np.full(n,-1); yer[ss]=np.arange(len(ss)); q=m; gec=np.exp(-4*np.maximum(c[a],c[b])[q]); A_=yer[a[q]]; B_=yer[b[q]]; M_=coo_matrix((np.r_[gec,gec],(np.r_[A_,B_],np.r_[B_,A_])),(len(ss),len(ss))).tocsr(); M_=M_+coo_matrix((np.full(len(ss),1.),(np.arange(len(ss)),)*2),M_.shape).tocsr()
top=np.asarray(M_.sum(1)).ravel(); M_=coo_matrix((1/top,(np.arange(len(ss)),)*2),M_.shape).tocsr()@M_; H_=np.zeros((len(ss),34),"f4"); ls=L[ss].copy(); M_=M_.astype("f4"); pin=np.zeros(len(ss),bool); j=yer[to]; pin[j[j>=0]]=True; oz=np.r_[0]
for tur in range(int(os.environ.get("TUR",5))):   # bulanıklaştır, en çok olanı seç: çizgi olmayan yerde sınır yumuşak bir eğri olur
    H_[:]=0; H_[np.arange(len(ss)),ls]=1
    for _ in range(25): H_=M_@H_
    y_=H_.argmax(1).astype("i1"); ls=np.where(pin,ls,y_)
L[ss]=ls; L[el&(((D-H)@bx)>-.004)]=0; L[D[:,2]<.19]=0
sag=~sol|(P[:,0]<0); L[sag]=L[mi][sag]; yan=np.where(P[:,0]>=0,1,-1).astype("i1")
ust=(L==10)&(D[:,2]>1.556+.10*np.abs(D[:,0])*(D[:,1]>-.05)); L[ust]=33   # üst trapez: boyundan köprücük ve omuz ucuna inen lifler (kürek dikeni / C7 hizasının üstü; çizimde sınırı yok, yaklaşık)
np.savez_compressed("etiket.npz",no=L,yan=yan); print({k[1]:int((L==k[0]).sum()) for k in KAS},"etiketsiz",int((L==0).sum()))
