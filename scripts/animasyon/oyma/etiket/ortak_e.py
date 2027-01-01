"""ortak_e.py : etiket işinin ortak araçları. Dinlenme ağı, köşe başına çizgi koyuluğu, köşe serpme ile düz (ortografik) bakış."""
import numpy as np,cv2,os
K111="../oyma111/"; D=np.load(K111+"D_0_B.npz")["P"].astype("f4"); _a=np.load(K111+"N_ayakta.npz"); P,N=_a["P"],_a["N"]; Q=np.load(K111+"B_din.npz")["Q"]; mi=np.load(K111+"ayna.npy")
W=np.load(K111+"agirlik.npz"); ad=[str(a) for a in W["ad"]]
def agirlik(*a): w=W["W"]; return w[:,[ad.index(x) for x in a]].sum(1)/w.sum(1)
def cizgi():
    if os.path.exists("cizgi.npy"): return np.load("cizgi.npy")
    K=np.load(K111+"w5_s_katman.npz"); o=np.zeros(len(P),"f4")
    for i,a in enumerate(K["ad"]):
        im=cv2.imread(K111+str(a),cv2.IMREAD_UNCHANGED); im=im[...,:3][...,::-1].astype("f4")/(65535 if im.dtype==np.uint16 else 255); h,w=im.shape[:2]; uv=K[f"uv{i}"]; x=(uv[:,0]*w-.5).astype("f4"); y=((1-uv[:,1])*h-.5).astype("f4"); r=im[...,0]; n=len(x); pad=int(np.ceil(n/8192)); X=np.zeros(pad*8192,"f4"); Y=X.copy(); X[:n]=x; Y[:n]=y; o+=cv2.remap(r,X.reshape(pad,8192),Y.reshape(pad,8192),cv2.INTER_LINEAR).ravel()[:n]*K[f"w{i}"]
    if "YS" in K:
        y=None
        for i in range(sum(k[:2]=="YD" for k in K.files)): q=K[f"YG{i}"]*np.exp(-K[f"YD{i}"]**2); y=q if y is None else np.maximum(y,q)
        o=o*(1-K["YS"])+.95*y
    np.save("cizgi.npy",o); return o
def bak(az,mer,en,boy,olcek=1100,sec=None,renk=None,yuk=0,c=None,isik=True):
    """mer = bakış ortası (x,y,z); en,boy = metre. Döner: resim (BGR), köşe no haritası (-1 boş)"""
    a,e=np.radians(az),np.radians(yuk); geri=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); sag=np.array([np.cos(a),np.sin(a),0]); yu=np.cross(geri,sag); i=np.arange(len(P)) if sec is None else np.flatnonzero(sec); i=i[(N[i]@geri)>.02]; q=P[i]-np.asarray(mer); w,h=int(en*olcek),int(boy*olcek)
    x=np.round((q@sag)*olcek+w/2).astype(int); y=np.round(h/2-(q@yu)*olcek).astype(int); m=(x>=1)&(x<w-1)&(y>=1)&(y<h-1); i,x,y=i[m],x[m],y[m]; z=(P[i]@geri); s=np.argsort(z); i,x,y=i[s],x[s],y[s]; M=np.full((h,w),-1); Z=np.full((h,w),-9.,"f4")
    r=max(1,int(np.ceil(olcek/1000))); k=[(dx,dy) for dx in range(-r,r+1) for dy in range(-r,r+1)]; k.sort(key=lambda a:-abs(a[0])-abs(a[1])); m=(x>=r)&(x<w-r)&(y>=r)&(y<h-r); i,x,y=i[m],x[m],y[m]
    for dx,dy in k: # boşlukları komşuyla doldur, önde olan kazanır
        t=np.full((h,w),-1); t[y+dy,x+dx]=i; zz=np.where(t>=0,P[t]@geri,-9.); u=(zz>Z+.004)|((zz>Z-.004)&(t>=0)); M[u]=t[u]; Z[u]=zz[u]
    L=geri*.75+sag*-.35+np.array([0,0,.55]); L/=np.linalg.norm(L); g=np.clip(N[M]@L,0,1)*.75+.2 if isik else np.full(M.shape,.8); c=cizgi() if c is None else c; g=g*(1-.85*np.clip(c[M],0,1)); im=np.repeat(g[...,None],3,2)
    if renk is not None: r=renk[M]; v=r.sum(2)>0; im=np.where(v[...,None],im*(.25+1.1*r[...,::-1]),im*.9)
    im[M<0]=.05; return (np.clip(im,0,1)*255).astype("u1"),M
BAK={ # ad: (açı, orta, en, boy, seçim)
 "on":(0,(.20,0,.50),.42,1.06,"b"),"ocap":(45,(.14,0,.50),.42,1.06,"b"),"dis":(90,(.15,0,.50),.42,1.06,"b"),"acap":(135,(.14,0,.50),.42,1.06,"b"),"arka":(180,(.14,0,.50),.42,1.06,"b"),"ic":(-90,(.10,0,.48),.42,1.02,"b"),
 "gon":(0,(.13,0,1.32),.36,.62,"g"),"gocap":(50,(.13,0,1.32),.42,.62,"g"),"gdis":(90,(.13,0,1.30),.40,.66,"g"),"gacap":(130,(.13,0,1.32),.42,.62,"g"),"garka":(180,(.13,0,1.30),.36,.66,"g"),
 "kon":(0,(.31,0,1.26),.34,.60,"k"),"kdis":(90,(.31,0,1.26),.34,.60,"k"),"karka":(180,(.31,0,1.26),.34,.60,"k"),"kic":(-90,(.31,0,1.26),.34,.60,"k"),"kocap":(45,(.31,0,1.26),.34,.60,"k"),"kacap":(135,(.31,0,1.26),.34,.60,"k")}
def secim(k): kol=agirlik("klL","elL"); return {"b":(P[:,0]>-.0)&(P[:,2]<1.12)&(kol<.3),"g":(P[:,0]>-.05)&(P[:,2]>.95)&(kol<.75),"k":(kol>.15)}[k]
def gorunus(a,renk=None,olcek=1100): az,m,e,b,s=BAK[a]; return bak(az,m,e,b,olcek,secim(s),renk)
def izg_mm(a,renk=None,olcek=2000,z=None,h=None,adim=20):
    """milimetre ızgaralı bakış: yatay = sağ eksen boyunca mm (mer'e göre değil, dünya), düşey = z mm"""
    az,m,e,b,s=BAK[a]; m=np.array(m,float); t=np.radians(az); sag=np.array([np.cos(t),np.sin(t),0]); 
    if z: m[2]=(z[0]+z[1])/2000; b=(z[1]-z[0])/1000
    c0=m@sag
    if h: m=m+sag*((h[0]+h[1])/2000-c0); e=(h[1]-h[0])/1000; c0=m@sag
    im,M=bak(az,m,e,b,olcek,secim(s),renk); H,W_=im.shape[:2]; x0,z1=c0*1000-W_/2/olcek*1000,m[2]*1000+H/2/olcek*1000; f=olcek/1000
    for v in range(int(np.ceil(x0/adim))*adim,int(x0+W_/f)+1,adim): x=int((v-x0)*f); q=v%100==0; im[:,x:x+1]=im[:,x:x+1]//2+(np.array([150,110,0] if q else [70,60,0])//(1)).astype("u1"); cv2.putText(im,str(v),(x+2,11),0,.38,(0,255,255),1)
    for v in range(int(np.ceil((z1-H/f)/adim))*adim,int(z1)+1,adim): y=int((z1-v)*f); q=v%100==0; im[y:y+1]=im[y:y+1]//2+np.array([150,110,0] if q else [70,60,0]).astype("u1"); cv2.putText(im,str(v),(1,y-2),0,.38,(0,255,255),1)
    cv2.putText(im,a,(W_-90,H-8),0,.7,(0,200,255),2); return im
def nokta(a,h,z):  # bakıştaki (mm,mm) -> görünen en yakın köşe
    az,m,e,b,s=BAK[a]; t=np.radians(az); sag=np.array([np.cos(t),np.sin(t),0]); geri=np.array([np.sin(t),-np.cos(t),0]); i=_gor(s,az); d=(P[i]@sag*1000-h)**2+(P[i][:,2]*1000-z)**2; j=i[d<9]; return -1 if not len(j) else int(j[np.argmax(P[j]@geri)])
_on={}
def _gor(s,az):
    if (s,az) not in _on: t=np.radians(az); _on[s,az]=np.flatnonzero(secim(s)&(N@np.array([np.sin(t),-np.cos(t),0])>.05))
    return _on[s,az]
