# İki pozlu çizimden animasyon: katman + eşlenmiş noktalar + ağ (ARAP ara duruş) + iki resmin karışımı. Kredi yok, tarz birebir.
import numpy as np, cv2
from scipy.spatial import Delaunay
from scipy.interpolate import RBFInterpolator
import scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.ndimage import distance_transform_edt as edt

def egri(P, n=8):   # kapalı Catmull-Rom
    P=np.asarray(P,float); N=len(P); o=[]
    for i in range(N):
        a,b,c,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def maske(P,hw,yum=True):
    m=np.zeros(hw,np.uint8); cv2.fillPoly(m,[np.round((egri(P) if yum else np.asarray(P,float))*16).astype(np.int32)],255,cv2.LINE_AA,4); return m
def dis_temizle(rgba, esik=105):   # dış çizginin dışında kalan parlama / beyaz saçak silinir
    g=cv2.cvtColor(rgba[...,:3],cv2.COLOR_RGB2GRAY).astype(float); a=rgba[...,3].astype(float)
    gec=((g*a/255+255*(1-a/255))>esik).astype(np.uint8); h,w=gec.shape
    p=np.ones((h+2,w+2),np.uint8); p[1:-1,1:-1]=gec; n,lab=cv2.connectedComponents(p,connectivity=4); return (lab[1:-1,1:-1]==lab[0,0])
class Katman:
    def __init__(s,ad,A,B,hedefB,texA,texB,dar=False,adim=9,pay=7,ek=None,ust=([],[]),obur=(None,None)):
        s.dar=dar; s.ad=ad; s.A=np.array(A,float); s.B=np.array(B,float); s.T=np.array(hedefB,float)
        h,w=texA.shape[:2]; mA=maske(s.A,(h,w)); dA=edt(mA<128)
        gx,gy=np.meshgrid(np.arange(0,w,adim),np.arange(0,h,adim)); g=np.c_[gx.ravel(),gy.ravel()].astype(float); g[(g[:,1]//adim)%2==1,0]+=adim/2
        k=dA[np.clip(g[:,1],0,h-1).astype(int),np.clip(g[:,0],0,w-1).astype(int)]<pay+adim*.6; g=g[k]
        t=Delaunay(g); c=g[t.simplices].mean(1); ok=dA[np.clip(c[:,1],0,h-1).astype(int),np.clip(c[:,0],0,w-1).astype(int)]<pay
        e=np.linalg.norm(g[t.simplices]-g[np.roll(t.simplices,1,1)],axis=2).max(1)<adim*1.7
        T=t.simplices[ok&e]; u=np.unique(T); r=-np.ones(len(g),int); r[u]=np.arange(len(u)); s.V=g[u]; s.F=r[T]
        eA=np.r_[s.A,ek[0]] if ek else s.A; eB=np.r_[s.B,ek[1]] if ek else s.B; eT=np.r_[s.T,ek[2]] if ek else s.T
        f=lambda D: RBFInterpolator(eA,D,kernel='thin_plate_spline',smoothing=.5)(s.V)
        s.VB=f(eB); s.VT=f(eT); s.obur=obur[0]; s.tA=s.doku(texA,s.A,ust[0]); s.obur=obur[1]; s.tB=s.doku(texB,s.B,ust[1])
    def doku(s,rgba,P,ust):   # siluette resmin kendi kenarı; başka katmanla ortak sınırda yumuşak kesim; üst katmanın altına uzatılmış renk
        h,w=rgba.shape[:2]; mf=cv2.GaussianBlur(maske(P,(h,w)).astype(np.float32)/255,(0,0),.8); m=mf>.5; dis=dis_temizle(rgba)&(edt(m)<4) if getattr(s,'dar',False) else dis_temizle(rgba)
        dm=edt(~m); ic=(m|((dm<5)&~s.kom(rgba,P,m)))&~dis      # siluet tarafında çokgen 5 px dar kaldıysa çizgi yine alınır
        d,idx=edt(~(ic&(edt(ic)>1)),return_indices=True); o=rgba[idx[0],idx[1],:3].astype(np.float32)
        bl=cv2.GaussianBlur(o,(0,0),2.5); g=np.clip((d-1)/3,0,1)[...,None]; o=o*(1-g)+bl*g
        al=cv2.GaussianBlur(ic.astype(np.float32),(0,0),.8)
        if getattr(s,'dar',False): al=np.clip((cv2.GaussianBlur(ic.astype(np.float32),(0,0),2.2)-.5)*2.2+.5,0,1)   # tırtıksız kenar
        U_=4 if getattr(s,'dar',False) else 16
        for u in ust: um=maske(u,(h,w))>127; al[um&(d<U_)&~ic]=1; al[um&(d<U_)]=np.maximum(al[um&(d<U_)],.999)
        return np.dstack([np.clip(o,0,255),al*255]).astype(np.uint8)
    def kom(s,rgba,P,m): # başka katmana ait bölge
        return s.obur
def arap(Ks,bag,sabit):
    """Ks katmanlar; bag: (k1,nokta,k2,nokta) kaynaklar; sabit: k -> nokta sıraları (yere basan)."""
    off=np.cumsum([0]+[len(k.V) for k in Ks]); N=off[-1]
    pre=[]
    for k in Ks:
        a=k.V[k.F]; b=k.VT[k.F]; Da=np.stack([a[:,1]-a[:,0],a[:,2]-a[:,0]],2); Db=np.stack([b[:,1]-b[:,0],b[:,2]-b[:,0]],2)
        iD=np.linalg.inv(Da); M=Db@iD; U,S,Vt=np.linalg.svd(M); d=np.sign(np.linalg.det(U@Vt)); U[:,:,1]*=d[:,None]; S[:,1]*=d; R=U@Vt; Sy=np.swapaxes(Vt,1,2)@(S[:,:,None]*Vt)
        th=np.arctan2(R[:,1,0],R[:,0,0]); ar=np.abs(np.linalg.det(Da))/2; pre.append((iD,th,Sy,ar))
        k.katla=int((np.linalg.det(M)<=0).sum())
    rows=[];cols=[];vals=[];w_=[];r=0; yer=[]
    for q,(k,(iD,th,Sy,ar)) in enumerate(zip(Ks,pre)):
        n=len(k.F); s=np.sqrt(ar)
        for j in range(2):
            c0=-(iD[:,0,j]+iD[:,1,j]); 
            for c,v in ((0,c0),(1,iD[:,0,j]),(2,iD[:,1,j])): rows.append(r+np.arange(n)); cols.append(off[q]+k.F[:,c]); vals.append(v*s)
            yer.append((q,j,r,s)); r+=n
    def bar(k,p):
        T=k.V[k.F]; best=None
        v0=T[:,1]-T[:,0]; v1=T[:,2]-T[:,0]; v2=p-T[:,0]; de=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]
        a=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/de; b=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/de; c=1-a-b; i=np.argmax(np.minimum(np.minimum(a,b),c)); return k.F[i],np.array([c[i],a[i],b[i]])
    kay=[]
    for a,i,b,j in bag:
        fa,wa=bar(Ks[a],Ks[a].A[i]); fb,wb=bar(Ks[b],Ks[b].A[j]); W=25.
        rows.append([r]*6); cols.append(np.r_[off[a]+fa,off[b]+fb]); vals.append(np.r_[wa,-wb]*W); r+=1
    for a,L in sabit.items():
        for i in L: fa,wa=bar(Ks[a],Ks[a].A[i]); W=25.; rows.append([r]*3); cols.append(off[a]+fa); vals.append(wa*W); kay.append((r,a,i,W)); r+=1
    M=sp.csr_matrix((np.concatenate(vals),(np.concatenate([np.asarray(x) for x in rows]),np.concatenate(cols))),(r,N)); L=spl.factorized((M.T@M+1e-9*sp.eye(N)).tocsc())
    def coz(t):
        b=np.zeros((r,2))
        for q,j,r0,s in yer:
            iD,th,Sy,ar=pre[q]; c,sn=np.cos(th*t),np.sin(th*t); R=np.stack([np.stack([c,-sn],1),np.stack([sn,c],1)],1); H=R@((1-t)*np.eye(2)+t*Sy); b[r0:r0+len(th)]=H[:,:,j]*s[:,None]
        for r0,a,i,W in kay: b[r0]=((1-t)*Ks[a].A[i]+t*Ks[a].T[i])*W
        y=M.T@b; X=np.c_[L(y[:,0]),L(y[:,1])]; return [X[off[q]:off[q+1]] for q in range(len(Ks))]
    return coz
def haritala(X,F,S,hw):   # hedef piksel -> kaynak konumu
    h,w=hw; mx=np.full(hw,-1,np.float32); my=mx.copy()
    for f in F:
        d=X[f]; s=S[f]; x0,y0=np.maximum(np.floor(d.min(0)).astype(int),0); x1=min(int(np.ceil(d[:,0].max())),w-1); y1=min(int(np.ceil(d[:,1].max())),h-1)
        if x1<x0 or y1<y0: continue
        D=np.c_[d[1]-d[0],d[2]-d[0]]; de=np.linalg.det(D)
        if abs(de)<1e-6: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); q=np.linalg.inv(D)@np.stack([gx.ravel()-d[0,0],gy.ravel()-d[0,1]]); ok=(q[0]>=-.02)&(q[1]>=-.02)&(q.sum(0)<=1.02)
        if not ok.any(): continue
        p=s[0][:,None]+np.c_[s[1]-s[0],s[2]-s[0]]@q[:,ok]; xi=gx.ravel()[ok]; yi=gy.ravel()[ok]; mx[yi,xi]=p[0]; my[yi,xi]=p[1]
    return mx,my
def ornek(t,mx,my):
    a=t[...,3:].astype(np.float32)/255; pm=np.dstack([t[...,:3].astype(np.float32)*a,a*255]); return cv2.remap(pm,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def ustune(alt,ust): a=np.clip(ust[...,3:],0,255)/255; return ust*1+alt*(1-a)
