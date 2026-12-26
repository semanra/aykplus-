# al2.py AD girdi_öneki [dosya] : boyanmış resmi girdiye esnek oturt -> gem/AD.png
import cv2,numpy as np,sys,os
from scipy import ndimage as ndi,optimize as op
ad,on=sys.argv[1:3]; f=sys.argv[3] if len(sys.argv)>3 else f"gem/{ad}_ham.png"; a=cv2.imread(f); cv2.imwrite(f"gem/{ad}_ham.png",a)
al=cv2.imread(on+".png",-1)[...,3]>128; G=cv2.imread(on+"_g.png").astype('f').mean(2); H,W=al.shape; b=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype('f').mean(2)
def mask(b):
    g=cv2.GaussianBlur(b,(0,0),1.); bg=np.median(np.r_[g[:50,:50].ravel(),g[-50:,:50].ravel()]); m=cv2.blur(b,(7,7)); sd=np.sqrt(np.clip(cv2.blur(b*b,(7,7))-m*m,0,None)); d=(abs(g-bg)<7)&(sd<4); l,n=ndi.label(ndi.binary_erosion(d,iterations=2)); al_=ndi.sum(d,l,range(1,n+1)); z=np.isin(l,1+np.where(al_>900)[0]); z=ndi.binary_dilation(z,iterations=5,mask=abs(g-bg)<12); k=ndi.binary_opening(~z,iterations=2); l,n=ndi.label(k); return l==1+np.argmax(ndi.sum(k,l,range(1,n+1)))
k=mask(b); io=lambda x:round(float((x&al).sum()/(x|al).sum()),4)
ks=cv2.resize(k.astype('f'),(W//4,H//4),interpolation=cv2.INTER_AREA); als=cv2.resize(al.astype('f'),(W//4,H//4),interpolation=cv2.INTER_AREA)
def M(p,s=1.): return np.array([[1+p[0],0,p[2]*s-p[0]*W*s/2],[0,1+p[1],p[3]*s-p[1]*H*s/2]])
B=np.array([.01,.01,1,1]); r=op.minimize(lambda p:abs(cv2.warpAffine(ks,M(p*B,.25),(W//4,H//4))-als).sum(),np.zeros(4),method="Nelder-Mead",options=dict(maxiter=400,initial_simplex=np.vstack([np.zeros(4),np.eye(4)*3]))); m=M(r.x*B)
b1=cv2.warpAffine(b,m,(W,H),borderMode=cv2.BORDER_REPLICATE); k1=cv2.warpAffine(k.astype('f'),m,(W,H))>.5; o1=io(k1)
gy,gx=np.mgrid[:H,:W].astype('f'); T=np.zeros((H,W,2),'f'); ki=k1; kc=lambda k:k&~ndi.binary_erosion(k)
for s in(70,45,30,20,14):   # yalnız dış çizgiye göre: sınır farkı içeri yumuşak yayılır
    A=kc(al); q=ndi.distance_transform_edt(~kc(ki),return_distances=False,return_indices=True); ya,xa=np.where(A); dy=q[0][ya,xa]-ya; dx=q[1][ya,xa]-xa; iy=(np.hypot(dx,dy)<22)&(ya>3)&(ya<H-4)&(xa>3)&(xa<W-4); w=np.zeros((H,W),'f'); u=w.copy(); v=w.copy(); w[ya[iy],xa[iy]]=1; u[ya[iy],xa[iy]]=dx[iy]; v[ya[iy],xa[iy]]=dy[iy]
    bl=lambda x:cv2.GaussianBlur(x,(0,0),s); wb=bl(w)+2e-4; fl=np.dstack([bl(u)/wb,bl(v)/wb]); T=fl+np.dstack([cv2.remap(T[...,i],gx+fl[...,0],gy+fl[...,1],1,borderMode=1) for i in(0,1)]); ki=cv2.remap(k1.astype('f'),gx+T[...,0],gy+T[...,1],1)>.5
hh,ww=a.shape[:2]; s=hh/H; mi=cv2.invertAffineTransform(m); X=cv2.resize(gx+T[...,0],(ww,hh)); Y=cv2.resize(gy+T[...,1],(ww,hh)); xx=(mi[0,0]*X+mi[0,2])*s; yy=(mi[1,1]*Y+mi[1,2])*s
cv2.imwrite(f"gem/{ad}.png",cv2.remap(a,xx.astype('f'),yy.astype('f'),cv2.INTER_CUBIC,borderMode=1)); print(ad,"ham",io(k),"kaba",o1,"ince",io(ki),"kayma",abs(T).max().round(1))
