"""Hacim koruyan et çözücü: iskelet sert, doku yumuşak (projective dynamics, 5'li dörtyüzlü kafes)."""
import os
for _k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ[_k]='1'
from concurrent.futures import ThreadPoolExecutor
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, sys, time
from scipy.spatial import cKDTree
D=np.load(sys.argv[1],allow_pickle=True); poz=np.load(sys.argv[2]); cikti=sys.argv[3]
H=float(sys.argv[4]) if len(sys.argv)>4 else .016
IT=int(sys.argv[5]) if len(sys.argv)>5 else 60
V=D["co"].astype(float); F=D["faces"]; bones=list(D["bones"]); bi={b:i for i,b in enumerate(bones)}; hd=D["head"]; tl=D["tail"]
W=D["W"]/D["W"].sum(1,keepdims=True); n=len(V)
T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
t0=time.time()
# ---- iç/dış: z boyunca kesişim sayımı
lo=V.min(0)-H*1.5; lo[0]=-np.ceil(-lo[0]/H)*H; dim=np.ceil((V.max(0)+H*1.5-lo)/H).astype(int)
cx=lo[0]+(np.arange(dim[0])+.5)*H+1e-5; cy=lo[1]+(np.arange(dim[1])+.5)*H+1.3e-5
hits=[[[] for _ in range(dim[1])] for _ in range(dim[0])]
for a,b,c in V[T]:
    x0,x1=min(a[0],b[0],c[0]),max(a[0],b[0],c[0]); y0,y1=min(a[1],b[1],c[1]),max(a[1],b[1],c[1])
    for i in range(int(np.searchsorted(cx,x0)),int(np.searchsorted(cx,x1))):
        for j in range(int(np.searchsorted(cy,y0)),int(np.searchsorted(cy,y1))):
            d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(d)<1e-14: continue
            u=((b[1]-c[1])*(cx[i]-c[0])+(c[0]-b[0])*(cy[j]-c[1]))/d; v=((c[1]-a[1])*(cx[i]-c[0])+(a[0]-c[0])*(cy[j]-c[1]))/d
            if u>=0 and v>=0 and u+v<=1: hits[i][j].append(u*a[2]+v*b[2]+(1-u-v)*c[2])
cz=lo[2]+(np.arange(dim[2])+.5)*H
ic=np.zeros(dim,bool)
for i in range(dim[0]):
    for j in range(dim[1]):
        h=sorted(hits[i][j])
        for a,b in zip(h[::2],h[1::2]): ic[i,j]|=(cz>a)&(cz<b)
ic&=cz[None,None]<1.66
idx=np.argwhere(ic); print("hücre",len(idx),"hacim L",len(idx)*H**3*1000)
# ---- düğümler, 5'li dörtyüzlü
K=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
cor=idx[:,None]+K[None]; ZK=V[(np.abs(V[:,0])<.004)&(V[:,2]>.7),2].min()+.004; yan_=np.where((lo[2]+cor[...,2]*H)<ZK,np.sign(cx[idx[:,0]])[:,None],0).astype(np.int64); key=(yan_+1)*10**12+cor[...,0]*10**8+cor[...,1]*10**4+cor[...,2]
u,inv=np.unique(key,return_inverse=True); hexn=inv.reshape(-1,8); N=len(u)
u_=u%10**12; X=lo+np.stack([u_//10**8,(u_//10**4)%10**4,u_%10**4],1)*H
A5=np.array([[0,1,2,5],[0,2,3,7],[0,5,7,4],[2,7,5,6],[0,2,7,5]]); B5=np.array([[1,0,4,3],[1,2,3,6],[1,6,4,5],[3,4,6,7],[1,3,4,6]])
par=idx.sum(1)%2
tets=np.vstack([hexn[par==0][:,A5].reshape(-1,4),hexn[par==1][:,B5].reshape(-1,4)])
E_=np.stack([X[tets[:,k]]-X[tets[:,0]] for k in(1,2,3)],2); det=np.linalg.det(E_); sw=det<0
tets[sw]=tets[sw][:,[0,2,1,3]]; E_=np.stack([X[tets[:,k]]-X[tets[:,0]] for k in(1,2,3)],2); vol=np.linalg.det(E_)/6; Di=np.linalg.inv(E_); m=len(tets)
print("düğüm",N,"dörtyüzlü",m,round(time.time()-t0,1),"sn")
# G: F = G x  (m*3 satır)
g=np.zeros((m,3,4)); g[:,:,1:]=np.transpose(Di,(0,2,1)); g[:,:,0]=-g[:,:,1:].sum(2)
G=sp.csr_matrix((g.reshape(-1),(np.repeat(np.arange(m*3),4),np.repeat(tets,3,axis=0).reshape(-1))),shape=(m*3,N))
# ---- kemik bağları
def seg(p,a,b):
    d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-(a+t[:,None]*d),axis=1),t
w=np.zeros(N); hedef=np.zeros((N,len(bones)))
def bag(mask_w,bone=None,WW=None):
    global w
    al=mask_w>w; w[al]=mask_w[al]
    if bone is not None: hedef[al]=0; hedef[al,bi[bone]]=1
    else: hedef[al]=WW[al]
# derinin ağırlıkları düğüme (yakın komşu)
tr=cKDTree(V); dd,ii=tr.query(X,k=8); q=1/(dd+.004)**2; q/=q.sum(1,keepdims=True); WN=np.einsum('ij,ijk->ik',q,W[ii]); derin=dd[:,0]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
kap=lambda d,r:np.where(d<r,1.,np.exp(-((d-r)/(.5*H))**2))
KEM=30.
for s,sg in(("L",1),("R",-1)):
    hip=hd[bi["upperleg01."+s]]; diz=hd[bi["lowerleg01."+s]]; bil=hd[bi["foot."+s]]
    # uyluk kemiği (kalça merkezinden dizin üstüne), büyük trokanter, kondiller
    d,t=seg(X,hip+(diz-hip)*.10,diz-(diz-hip)*.03); bag(KEM*kap(d,.015),"upperleg02."+s)
    d,_=seg(X,hip+np.array([sg*.035,.008,-.02]),hip+np.array([sg*.03,.005,-.06])); bag(KEM*kap(d,.014),"upperleg02."+s)
    d,_=seg(X,diz+np.array([-.022,-.004,.022]),diz+np.array([.022,-.004,.022])); bag(KEM*kap(d,.019),"upperleg02."+s)
    # kaval: öne yakın
    d,_=seg(X,diz+np.array([0,-.004,-.035]),bil+np.array([0,0,.03])); bag(KEM*kap(d,.015),"lowerleg01."+s)
    kav=(X[:,2]<diz[2]-.07)&(X[:,2]>bil[2])&(X[:,0]*sg>0)&(WN[:,[bi["lowerleg01."+s],bi["lowerleg02."+s]]].sum(1)>.6)
    on=X[:,1]<(diz[1]+(bil[1]-diz[1])*np.clip((diz[2]-X[:,2])/(diz[2]-bil[2]),0,1))-.028
    bag(np.where(kav&on,KEM*.5,0),"lowerleg01."+s)
    # kol kemikleri
    om=hd[bi["upperarm01."+s]]; dr=hd[bi["lowerarm01."+s]]; bl=hd[bi["wrist."+s]]
    d,_=seg(X,om+(dr-om)*.1,dr-(dr-om)*.05); bag(KEM*kap(d,.012),"upperarm01."+s)
    d,t=seg(X,dr+(bl-dr)*.10,bl); al=KEM*kap(d,.013); WB=np.zeros((N,len(bones))); tb=.75*sm(.25,1.,t); WB[:,bi["lowerarm01."+s]]=1-tb; WB[:,bi["wrist."+s]]=tb; bag(al,None,WB)
    d,_=seg(X,dr+np.array([0,.012,0])-(bl-dr)*.02,dr+(bl-dr)*.12); bag(KEM*kap(d,.012),"lowerarm01."+s)
    bag(KEM*sm(.35,.75,WN[:,[k for k,b in enumerate(bones) if b.endswith("."+s) and b.startswith(("wrist","finger","metac"))]].sum(1)),None,WN)
    bag(KEM*sm(bil[2]+.05,bil[2]+.01,X[:,2])*(X[:,0]*sg>0),None,WN)
# leğen: sakrum + kanatlar + oturma kemikleri
YK=np.array([0,0,.033]); leg=lambda a,b,r:bag(KEM*kap(seg(X,np.array(a)+YK,np.array(b)+YK)[0],r),"root")
for sg in(1,-1):
    leg((sg*.03,.045,1.03),(sg*.105,.005,1.085),.022); leg((sg*.05,.045,1.0),(sg*.05,.05,.955),.016); leg((0,.05,1.0),(0,.055,1.08),.02); leg((sg*.02,-.06,.985),(sg*.075,-.045,1.04),.012)
d,_=seg(X,np.array([0,-.055,.975])+YK,np.array([0,.045,.955])+YK); bag(KEM*.5*kap(d,.024),'root')
# göğüs kafesi ve omurga: gövde yukarı çıktıkça iskelet karışımına bağlı
kolpay=WN[:,[k for k,b in enumerate(bones) if any(x in b for x in('arm','wrist','finger','metac','shoulder'))]].sum(1)
bacpay=WN[:,[k for k,b in enumerate(bones) if any(x in b for x in('leg','foot','toe'))]].sum(1)
Wg=WN.copy(); Wg[:,[k for k,b in enumerate(bones) if any(x in b for x in('leg','foot','toe'))]]=0; Wg/=Wg.sum(1,keepdims=True)+1e-9
bag(KEM*.6*sm(1.16,1.30,X[:,2])*sm(.010,.030,derin)*sm(.35,.05,kolpay),None,Wg)
bag(KEM*.25*sm(1.09,1.16,X[:,2])*sm(.03,.06,derin)*sm(.3,.05,kolpay),None,Wg)
bag(KEM*sm(1.55,1.60,X[:,2]),None,Wg)
print("bağlı düğüm",(w>1).sum())
# ---- deri gömme (yalnız kendi bölgesindeki hücre)
hc=X[hexn].mean(1); ht=cKDTree(hc); dh,ih=ht.query(V,k=6)
NV=np.zeros((n,3)); 
def normal(P):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; fn=np.cross(b-a,c-a); nn=np.zeros((n,3)); [np.add.at(nn,T[:,k],fn) for k in range(3)]; return nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-12)
NV=normal(V); 
if ((V-V.mean(0))*NV).sum()<0: print("normal ters!")
ic_n=V-NV*H*.5; _,ih=ht.query(ic_n)
alt_=(V[:,2]<ZK+.05)&(np.abs(V[:,0])>.002)&(V[:,2]>.5)
for sg in(1,-1):
    al=alt_&(V[:,0]*sg>0); hs=np.where(hc[:,0]*sg>0)[0]; ih[al]=hs[cKDTree(hc[hs]).query(ic_n[al])[1]]
r=(V-X[hexn[ih,0]])/H
wt=np.stack([np.prod(np.where(K[k],r,1-r),1) for k in range(8)],1)
S=sp.csr_matrix((wt.reshape(-1),(np.repeat(np.arange(n),8),hexn[ih].reshape(-1))),shape=(n,N))
alan=np.zeros(n); fa=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/6; [np.add.at(alan,T[:,k],fa) for k in range(3)]
# ---- sistem
vn=vol/vol.mean(); wS=1.; wV=3.; wC=float(os.environ.get('WC','1.2'))
Gw=sp.diags(np.repeat(vn*(wS+wV),3))@G*H*H; L=G.T@Gw
cS=wC*alan/alan.mean()
A=(L+sp.diags(w)+S.T@sp.diags(cS)@S).tocsc()
lu=sla.splu(A,permc_spec="MMD_AT_PLUS_A",diag_pivot_thresh=0,options=dict(SymmetricMode=True)); print("çarpanlara ayırma",round(time.time()-t0,1),"sn")
def kutupsal(Fm):
    U,s,Vt=np.linalg.svd(Fm); d=np.sign(np.linalg.det(U)*np.linalg.det(Vt)); s[:,2]*=d; U[:,:,2]*=d[:,None]
    R=U@Vt
    # hacim: s -> det 1 (birkaç adım)
    y=np.maximum(s,.15).copy()
    for _ in range(4):
        c=y.prod(1)-1; gr=np.stack([y[:,1]*y[:,2],y[:,0]*y[:,2],y[:,0]*y[:,1]],1)
        lam=((gr*(y-s)).sum(1)-c)/((gr**2).sum(1)+1e-9); y=np.maximum(s+gr*lam[:,None],.12)
    return R,(U*y[:,None,:])@Vt
HAVUZ=ThreadPoolExecutor(5)
def kutup_par(Fm):
    r=list(HAVUZ.map(kutupsal,np.array_split(Fm,24))); return np.concatenate([a for a,_ in r]),np.concatenate([b for _,b in r])
Mh=np.concatenate([X,np.ones((N,1))],1); Vh=np.concatenate([V,np.ones((n,1))],1)
def lbs(Ph,WW,M): return np.einsum('ij,jab,ib->ia',WW,M[:,:3],Ph)
# yüzey komşulukları için dinlenme uzaklığı
uc=W[:,[k for k,b in enumerate(bones) if any(z in b for z in('finger','metac','wrist','toe','foot'))]].sum(1)
kol=W[:,[k for k,b in enumerate(bones) if any(z in b for z in('arm','wrist','finger','metac'))]].sum(1)
def carpisma(P):
    nn=normal(P); t=cKDTree(P); d,i=t.query(P,k=24,distance_upper_bound=.06); hed=P.copy(); say=0
    i2=np.where(i>=n,0,i); uzak=(np.linalg.norm(V[i2]-V[:,None],axis=2)>.075)&(i<n)&((nn[i2]*nn[:,None]).sum(2)<0.15)
    var=uzak.any(1)&(uc<.3); ilk=np.argmax(uzak,1); j=i2[np.arange(n),ilk]
    g_=((P-P[j])*nn[j]).sum(1); bas=var&(g_<.0015)&(g_>-.028)
    hed[bas]+=nn[j[bas]]*((.0015-g_[bas])*.5)[:,None]; 
    if ZEMIN: zz=ZTAB; alt=(P[:,2]<zz)&(uc<.35); hed[alt,2]=P[alt,2]+(zz-P[alt,2])*1.0
    return hed,bas.sum(),(-g_[bas]).max() if bas.any() else 0
ZEMIN=len(sys.argv)>6; ZTAB=.0192; SON=int(os.environ.get('SON','40'))   # zemin z=0,018; oturan et yassılaşıp yana yayılır (hacim korunur)
Ke=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); K0=np.linalg.norm(V[Ke[:,0]]-V[Ke[:,1]],axis=1)
Ko=sp.csr_matrix((np.ones(2*len(Ke)),(np.r_[Ke[:,0],Ke[:,1]],np.r_[Ke[:,1],Ke[:,0]])),shape=(n,n)); Ko=sp.diags(1/np.asarray(Ko.sum(1)).ravel())@Ko
def temizle(P):
    r=np.linalg.norm(P[Ke[:,0]]-P[Ke[:,1]],axis=1)/K0; b=(r>2.0); m=np.zeros(n); m[Ke[b].ravel()]=1; m[uc>.3]=0
    for _ in range(3): m=np.maximum(m,(Ko@m)*1.0)
    m=np.clip(m*1.5,0,1)[:,None]
    for _ in range(12): P=P*(1-m*.6)+(Ko@P)*m*.6
    return P,int(b.sum())
x=X.copy(); sonuc=[]; Fkay=None
for k,M in enumerate(poz["M"]):
    b=np.zeros((N,3)); ak=w>1e-3; b[ak]=lbs(Mh[ak],hedef[ak],M)
    if k==0: x=lbs(Mh,WN,M)
    else: # sıcak başlangıç: önceki çözüm + iskelet farkı
        x=x+lbs(Mh,WN,M)-lbs(Mh,WN,poz["M"][k-1])
    for it in range(IT if k<len(poz['M'])-1 else SON):
        Fm=(G@x).reshape(m,3,3).transpose(0,2,1); R,Q=kutup_par(Fm)
        P=((wS*R+wV*Q)/(wS+wV)).transpose(0,2,1).reshape(m*3,3)
        Sx=S@x
        if it%2==0: hed,say,der=carpisma(Sx); it_fark=hed-Sx
        rhs=Gw.T@P+w[:,None]*b+S.T@(cS[:,None]*(Sx+it_fark*2.5))
        yeni=lu.solve(rhs); fark=np.abs(yeni-x).max(); x=yeni
    J=np.linalg.det((G@x).reshape(m,3,3)); deri=S@x
    # eller, ayaklar, boyun: doğrudan iskelet
    L_=lbs(Vh,W,M); a=np.clip(uc*1.6-.15,0,1); a=np.maximum(a,sm(1.56,1.62,V[:,2])); a=a*a*(3-2*a); deri=deri*(1-a[:,None])+L_*a[:,None]
    deri,kt=temizle(deri); sonuc.append(deri); print(kt,f"{k:2d} p={poz['P'][k]:.2f} fark={fark*1000:.2f}mm hacim ort={J.mean():.3f} %1={np.percentile(J,1):.2f} ters={(J<0).sum()} temas={say} derin={der*1000:.1f}mm {time.time()-t0:.0f}sn",flush=True)
np.savez(cikti,P=poz['P'],V=np.array(sonuc[-1:]),V0=V)
z_=sonuc[-1][:,2]; print('zemine batan en çok mm',round(1000*(.018-z_[uc<.35].min()),1),'temas köşesi',int((z_<.022).sum()))
