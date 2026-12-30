"""python doku.py [olcek=4] : 6 numaranın karesinden ince ayrıntı katmanı (5120x2880).
doku.png: R = ince siyah çizgi (0-1), G = lif (0,5 ortası), B = yumuşak ton (0,5 ortası). Yüzeye kare konumuyla (uK_uv.npy) yapışır; ağ sıklığından bağımsız keskin kalır."""
import numpy as np,cv2,sys
from scipy import ndimage as nd
S=int(sys.argv[1]) if len(sys.argv)>1 else 4
im=cv2.cvtColor(cv2.imread("v6_0.png"),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; h,w=im.shape; W,H=w*S,h*S
m=(cv2.resize(cv2.imread("kare_mas.png",0),(W,H),interpolation=cv2.INTER_CUBIC)>127).astype(np.float32)
B=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def ort(a,s): return B(a*m,s)/np.maximum(B(m,s),1e-3)
g=cv2.resize(cv2.bilateralFilter(im,5,.035,1.5),(W,H),interpolation=cv2.INTER_CUBIC)
# lif yönü: önce küçük, belirsiz yerde komşudan taşınır
gs=B(g,1.1*S); gx,gy=cv2.Sobel(gs,cv2.CV_32F,1,0),cv2.Sobel(gs,cv2.CV_32F,0,1); en=np.sqrt(ort(gx*gx+gy*gy,6*S))+1e-5; gx/=en; gy/=en; ic=nd.distance_transform_edt(m>0).astype(np.float32); kw=np.clip(ic/(3*S)-.6,0,1)
def yon(s): J=[B(q*kw,s) for q in(gx*gx,gx*gy,gy*gy)]; return J[0]-J[2],2*J[1],J[0]+J[2]
a1,b1,c1=yon(1.8*S); a2,b2,c2=yon(6*S); k1=np.sqrt(a1*a1+b1*b1)/np.maximum(c1,1e-6); q=np.clip((k1-.25)/.4,0,1); n1=np.hypot(a1,b1)+1e-6; n2=np.hypot(a2,b2)+1e-6
C,D=q*a1/n1+(1-q)*a2/n2,q*b1/n1+(1-q)*b2/n2; C,D=B(C,S),B(D,S); n=np.hypot(C,D)+1e-6; C/=-n; D/=-n # çizgi boyunca yön (2 kat açı)
X0,Y0=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); RL=lambda a,x,y:cv2.remap(a,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def boyunca(A,L,ad=1.5,C=C,D=D):
    A=[a.astype(np.float32) for a in A]; T=[a.copy() for a in A]; s=np.ones_like(g); th=.5*np.arctan2(D,C)
    for sg in(1,-1):
        x,y=X0.copy(),Y0.copy(); ox,oy=np.cos(th)*sg,np.sin(th)*sg
        for i in range(L):
            x+=ox*ad; y+=oy*ad; v=RL(m,x,y)*np.exp(-((i+1)/(.6*L))**2)
            for j,a in enumerate(A): T[j]+=v*RL(a,x,y)
            s+=v; t=.5*np.arctan2(RL(D,x,y),RL(C,x,y)); nx,ny=np.cos(t),np.sin(t); f=np.where(nx*ox+ny*oy<0,-1,1); ox,oy=(nx*f).astype(np.float32),(ny*f).astype(np.float32)
    return [t/s for t in T]
# lif yönü: geniş gölge çıkarılmış ince dokudan (gölge çevresini izlemesin); karın bloklarında elle dikey
im_=im*(cv2.resize(m,(w,h))>.5); m1=(cv2.resize(m,(w,h))>.5).astype(np.float32); er=cv2.erode(m1,np.ones((9,9))); bp=B(im_,.8)-B(im_,2.); ux,uy=cv2.Sobel(bp,cv2.CV_32F,1,0)*er,cv2.Sobel(bp,cv2.CV_32F,0,1)*er; un=np.sqrt(B(ux*ux+uy*uy,8))+1e-4; ux/=un; uy/=un; J=[B(q,4.5) for q in(ux*ux,ux*uy,uy*uy)]; LC,LD=J[2]-J[0],-2*J[1]; un=np.hypot(LC,LD)+1e-4; LC/=un; LD/=un
kr=np.zeros((h,w),np.float32); [cv2.rectangle(kr,a,b,1.,-1) for a,b in(((608,326),(641,416)),((652,326),(688,416)))]; kr=B(kr,2.5); LC=LC*(1-kr)-kr; LD=LD*(1-kr); LC,LD=[cv2.resize(B(q,1.),(W,H),interpolation=cv2.INTER_CUBIC) for q in(LC,LD)]
th=.5*np.arctan2(D,C); px,py=(-np.sin(th)).astype(np.float32),np.cos(th).astype(np.float32)
g1,=boyunca([g],3*S)
# çizgi gücü: iki yanından ne kadar koyu (dik kesit)
def koyu(r): a,b=RL(g1,X0+px*r,Y0+py*r),RL(g1,X0-px*r,Y0-py*r); return np.minimum(a,b)-g1
L_=np.maximum(ort(g,18*S),.16); guc=np.maximum.reduce([koyu(1.4*S),koyu(2.4*S),koyu(3.6*S)*.9])/L_; guc=np.clip(guc,0,None)*m
# tepe: çizginin yalnız ortası kalır, sonra 1 pikselden biraz kalın çizilir
gg=B(g1,.7*S); d=1.; t1,t2=RL(gg,X0+px*d*S*.55,Y0+py*d*S*.55),RL(gg,X0-px*d*S*.55,Y0-py*d*S*.55); eg=np.maximum(t1+t2-2*gg,0); kay=(t1-t2)/np.maximum(2*eg,2e-4)*.55*S # orta çizgiye uzaklık (piksel)
gn=np.clip((guc-.035)/.22,0,1)**.8; kal=(.27+.27*gn)*S # yarı kalınlık
ciz=np.exp(-(kay/kal)**2)*gn*(eg>1e-5); ciz,=boyunca([ciz],3*S,1.2)
ciz=np.clip(ciz*1.35,0,1)*np.clip(ic/(1.2*S),0,1)
# lif: gürültü yön boyunca uzatılır, iki kalınlık
R=np.random.default_rng(6); z1=B(R.standard_normal((H,W)),1.05); z2=B(R.standard_normal((H,W)),2.)
l1,l2,gl=boyunca([z1,z2,g],7*S,1.3,LC,LD); l1/=l1[m>0].std(); l2/=l2[m>0].std(); ger=(gl-ort(gl,2.2*S))/L_; ger/=ger[m>0].std()
lif=.7*l1+.22*l2+.6*np.clip(ger,-2.2,2.2)
duz=np.clip((ort(g,2*S)/np.maximum(ort(g,20*S),1e-3)-1.12)/.15,0,1); pur=np.sqrt(ort(ger*ger,5*S)); yer=np.clip((pur-.25)/.45,0,1)*(1-.75*duz); lif*=.25+.75*B(yer,2*S) # kemik ve kiriş düz kalır
ton=np.clip((ort(g,3*S)-ort(g,26*S))/L_,-.5,.5)
o=np.stack([.5+ton,np.clip(.5+lif*.16,0,1),ciz],2)*m[...,None]+np.array([.5,.5,0])*(1-m[...,None]); cv2.imwrite("doku.png",(np.clip(o,0,1)*65535).astype(np.uint16)); print("çizgi oranı",(ciz[m>0]>.3).mean().round(3),"lif",lif[m>0].std().round(2))
v=np.clip(.72*(1+.13*lif)*(1-.8*ciz),0,1)*m; cv2.imwrite("t2.png",(v[180*S:430*S,490*S:800*S]*255).astype("uint8")); cv2.imwrite("t3.png",(v[470*S:690*S,440*S:880*S]*255).astype("uint8"))
