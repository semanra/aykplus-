"""python yuzey.py ONEK YENI : ana kas sınırlarını resme değil ağın yüzeyine işler (her duruşta aynı yerde kalır); iki bacak aynı.
Bölgede resimden gelen çizgi ve oyma silinir, ton/lif silikleşir. Katmana YC (çizgi), YS (silme), YT (ton) ekler."""
import numpy as np,sys,os,runpy
from scipy.spatial import cKDTree; from scipy.interpolate import CubicSpline; import scipy.sparse as sp
on,ye=sys.argv[1:3]; e=lambda k,v:float(os.environ.get(k,v)); T=runpy.run_path("yuzey_egri.py"); D=np.load("B_din.npz"); P,N,Q=D["P"],D["N"],D["Q"]; n=len(P); mi=np.load("ayna.npy"); C=np.load("bacak.npz"); CP,CN=C["P"],C["N"]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); sol=np.flatnonzero((P[:,0]<.004)&(P[:,2]<1.06)&(P[:,0]>-.27)); gor={}
def sec(a,x,y):   # görünüşte bu piksele düşen, öne bakan en yakın köşe
    if a not in gor:
        A=np.radians(a); R=np.array([np.cos(A),np.sin(A),0]); B=np.array([np.sin(A),-np.cos(A),0]); q=CP[sol]-np.array([0,0,.47])-B*2.9; z=-(q@B); s=85/36*2000; on_=(CN[sol]@B)>.02; gor[a]=(np.c_[500+s*(q@R)/z,1000-s*q[:,2]/z],z,on_)
    p,z,o=gor[a]; d=np.hypot(p[:,0]-x,p[:,1]-y); k=np.flatnonzero((d<4)&o)
    if not len(k): k=np.flatnonzero(o)[[d[o].argmin()]]; print("uzak",a,x,y,d[k].round(1))
    zn=z[k].min(); k=k[z[k]<zn+.012]; return sol[k[d[k].argmin()]]
agac=cKDTree(P[sol])
def egri(nk,yum=23):
    p=np.array([P[sec(*q)] for q in nk],float); p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-4]]; t=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(p,axis=0),axis=1)))]; L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); s=CubicSpline(t,p)(np.linspace(0,t[-1],int(L/.0004)+2)); _,i=agac.query(s); s=P[sol[i]].astype(float)
    k=np.hanning(yum); k/=k.sum(); g=np.pad(s,((yum//2,yum//2),(0,0)),"edge"); return np.stack([np.convolve(g[:,j],k,"valid") for j in range(3)],1)
def uzak(s,m): d,i=cKDTree(s).query(P[sol],distance_upper_bound=m,workers=-1); return d*1000,np.minimum(i,len(s)-1)
TG=e("GRUP",5); GR=[]; G=np.zeros(len(sol)); S=G.copy(); KB=G.copy(); dm=np.full(len(sol),99.); NS=N[sol]; PS=P[sol]
def koy(sd,u,du):   # işaretli mesafe + güç; başka çizginin alanına girmeyen ilk gruba
    m=u>.001
    for q in GR:
        if not (q[1][m]>.001).any(): break
    else: q=[np.full(len(sol),9.),np.zeros(len(sol)),np.full(len(sol),99.)]; GR.append(q)
    y=(du<q[2])&(q[1]<=.001)|m; q[0][y]=sd[y]; q[2][y]=du[y]; q[1][m]=u[m]   # güç bitse de mesafe sürsün: komşu köşede işaret atlayıp sahte çizik çıkmasın
B_=[]
for hw,yk,nk in T["BANT"]:
    s=egri(nk,101); d,i=uzak(s,.03); i_=i; tg=np.gradient(s,axis=0)[i]; yy=np.cross(tg,NS); yy/=np.maximum(np.linalg.norm(yy,axis=1),1e-9)[:,None]; d=np.where(d<28,abs(((PS-s[i])*yy).sum(1))*1000,d); uc=np.clip(np.minimum(i,len(s)-1-i)*.4/16,0,1) if np.linalg.norm(s[0]-s[-1])>.02 else np.ones(len(i)); B_.append((hw,yk,d,uc))
def bandici(j=-1): return np.maximum.reduce([np.zeros(len(sol))]+[sm(hw+.6,hw-.6,d)*sm(.1,.5,uc) for k,(hw,yk,d,uc) in enumerate(B_) if k>j])
bi=bandici()
for g,nk in T["CIZ"]:
    s=egri(nk,61); d,i=uzak(s,.03); tg=np.gradient(s,axis=0)[i]; yy=np.cross(NS,tg); yy/=np.maximum(np.linalg.norm(yy,axis=1),1e-9)[:,None]; q_=((PS-s[i])*yy).sum(1)*1000; yon=np.sign(q_); d=np.where(d<25,np.maximum(abs(q_),d-3),d); u=np.clip(np.minimum(i,len(s)-1-i)*.4/18,0,1)*g*(1-bi); koy(np.minimum(d,20)*yon,u*sm(7,5,d),d)
    G=np.maximum(G,u*np.exp(-(d/3.)**2)); S=np.maximum(S,u*np.exp(-(d/6.5)**2)); dm=np.minimum(dm,d/np.maximum(u,.01)**.5)
for j,(hw,yk,d,uc) in enumerate(B_):
    ic=sm(hw+1.6,hw-2.,d)*uc; ust=1-bandici(j); u=.85*uc*ust; koy(d-hw,u*sm(hw+5,hw+4,d)*sm(hw-6,hw-4,d),abs(d-hw)); G=np.maximum(G*(1-ic),.3*u*np.exp(-((d-hw-.8)/2.2)**2)); S=np.maximum(S*(1-ic),.95*u*np.exp(-((d-hw-1)/4)**2)*(d>hw-1)); KB=np.maximum(KB*(1-ic),ic*yk*1.6); i2=sm(hw+5,hw,d)*uc; dm=dm*(1-i2)+7*i2
print("grup",len(GR))
z=P[sol,2]; nx,ny,nz=N[sol].T; M=np.load(on+"_katman.npz"); alti=M["w0"][sol]+M["w1"][sol]
# bölge: baldır + bilek + ayak yanı tümü; uylukta yalnız ön ve dış (iç yüz 6 dan, arka iyi)
bald=sm(.545,.515,z)*(1-sm(.085,.065,z)*sm(.25,.5,nz)*sm(-.02,-.05,P[sol,1])*sm(.001,.004,z))
uy=sm(1.01,.94,z)*sm(.50,.53,z)*sm(.30,-.02,ny)*sm(.45,.18,nx)
ust=.045*sm(.3,.6,alti); bald=sm(.545-ust,.515-ust,z)*sm(.012,.028,z)
dz=P[sec(0,603,785)]; R=np.maximum(np.maximum(bald,uy*e('UYLUK',1)),sm(.05,.03,np.linalg.norm(P[sol]-dz,axis=1))); H=np.load(on+"_h.npy"); E_=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); G_=sp.coo_matrix((np.ones(2*len(E_),"f4"),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(n,n)).tocsr(); G_.data[:]=1; G_=sp.diags((1/np.maximum(np.asarray(G_.sum(1)).ravel(),1)).astype("f4"))@G_
def yay(v):
    o=np.zeros((n,)+v.shape[1:],"f4"); o[sol]=v; r=np.flatnonzero(P[:,0]>0); o[r]=o[mi[r]]; return o
R,G,S,KB=[yay(v) for v in(R,G,S,KB)]; GR=[(yay(np.clip(a,-15,15)),yay(u)) for a,u,_ in GR]; kas=yay(1-np.exp(-(dm/9)**2)); duz=H[0].copy()
for _ in range(200): duz=.3*duz+.7*(G_@duz)
for _ in range(8): R=.3*R+.7*(G_@R)
yeni=duz-e("OYUK",1.5)*G+e("KAS",1.8)*(kas-.55)+KB; H[0]=H[0]*(1-R)+yeni*R; H[1]*=1-R; np.save(ye+"_h.npy",H.astype("f4"))
s=dict(M); s.update(YS=R.astype("f4"),YT=((-e("GOLGE",.33)*S+.03)*R).astype("f4")); [s.update({f"YD{i}":a.astype("f4"),f"YG{i}":(u*R).astype("f4")}) for i,(a,u) in enumerate(GR)]; np.savez(ye+"_katman.npz",**s); print("bölge",(R>.5).sum(),"h",H[0].min().round(1),H[0].max().round(1))
