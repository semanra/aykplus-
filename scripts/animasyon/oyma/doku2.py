"""python doku2.py resim maske cikti.png buyut oran : ince ayrıntı katmanı (doku.py'nin üç sınıflı, her görünüş için olanı).
R = çizgi: ana kas sınırı koyu ve ince, kas içi ayrım daha ince ve gri. G = lif (0,5 ortası), B = ton (0,5 ortası).
oran: resmin 6 numaranın karesine göre ölçeği (kare 1, ayakta görünüşler 1.5)."""
import numpy as np,cv2,sys
from scipy import ndimage as nd
MESIK=0 if len(sys.argv)>6 else 127; RS,MS,CK=sys.argv[1:4]; U,OR=int(sys.argv[4]),float(sys.argv[5]); S=U*OR
im=cv2.cvtColor(cv2.imread(RS),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; h,w=im.shape; W,H=w*U,h*U
m=(cv2.resize(cv2.imread(MS,0),(W,H),interpolation=cv2.INTER_CUBIC)>MESIK).astype(np.float32)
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
    L=int(round(L))
    A=[a.astype(np.float32) for a in A]; T=[a.copy() for a in A]; s=np.ones_like(g); th=.5*np.arctan2(D,C)
    for sg in(1,-1):
        x,y=X0.copy(),Y0.copy(); ox,oy=np.cos(th)*sg,np.sin(th)*sg
        for i in range(L):
            x+=ox*ad; y+=oy*ad; v=RL(m,x,y)*np.exp(-((i+1)/(.6*L))**2)
            for j,a in enumerate(A): T[j]+=v*RL(a,x,y)
            s+=v; t=.5*np.arctan2(RL(D,x,y),RL(C,x,y)); nx,ny=np.cos(t),np.sin(t); f=np.where(nx*ox+ny*oy<0,-1,1); ox,oy=(nx*f).astype(np.float32),(ny*f).astype(np.float32)
    return [t/s for t in T]
# lif yönü: geniş gölge çıkarılmış ince dokudan (gölge çevresini izlemesin); karın bloklarında elle dikey
im_=im*(cv2.resize(m,(w,h))>.5); m1=(cv2.resize(m,(w,h))>.5).astype(np.float32); er=cv2.erode(m1,np.ones((9,9))); bp=B(im_,.8*OR)-B(im_,2.*OR); ux,uy=cv2.Sobel(bp,cv2.CV_32F,1,0)*er,cv2.Sobel(bp,cv2.CV_32F,0,1)*er; un=np.sqrt(B(ux*ux+uy*uy,8*OR))+1e-4; ux/=un; uy/=un; J=[B(q,4.5*OR) for q in(ux*ux,ux*uy,uy*uy)]; LC,LD=J[2]-J[0],-2*J[1]; un=np.hypot(LC,LD)+1e-4; LC/=un; LD/=un
kr=np.zeros((h,w),np.float32); [cv2.rectangle(kr,a,b,1.,-1) for a,b in() if 0] if OR!=1 else [cv2.rectangle(kr,a,b,1.,-1) for a,b in(((608,326),(641,416)),((652,326),(688,416)))]; kr=B(kr,2.5); LC=LC*(1-kr)-kr; LD=LD*(1-kr); LC,LD=[cv2.resize(B(q,1.),(W,H),interpolation=cv2.INTER_CUBIC) for q in(LC,LD)]
th=.5*np.arctan2(D,C); px,py=(-np.sin(th)).astype(np.float32),np.cos(th).astype(np.float32)
g1,=boyunca([g],3*S)
# çizgi gücü: iki yanından ne kadar koyu (dik kesit)
def koyu(r): a,b=RL(g1,X0+px*r,Y0+py*r),RL(g1,X0-px*r,Y0-py*r); return np.minimum(a,b)-g1
L_=np.maximum(ort(g,18*S),.16); guc=np.maximum.reduce([koyu(1.4*S),koyu(2.4*S),koyu(3.6*S)*.9])/L_; guc=np.clip(guc,0,None)*m
# tepe: çizginin yalnız ortası kalır, sonra 1 pikselden biraz kalın çizilir
gg=B(g1,.7*S); d=1.; t1,t2=RL(gg,X0+px*d*S*.55,Y0+py*d*S*.55),RL(gg,X0-px*d*S*.55,Y0-py*d*S*.55); eg=np.maximum(t1+t2-2*gg,0); kay=(t1-t2)/np.maximum(2*eg,2e-4)*.55*S # orta çizgiye uzaklık (piksel)
# iki sınıf: ana sınır (geniş, uzun, çok koyu) ve kas içi ayrım
gen=np.clip(np.minimum(koyu(3.4*S),koyu(5.*S)*1.15),0,None)/L_*m; gen,=boyunca([np.clip((gen-.10)/.16,0,1)],6*S,1.5); ana=np.clip((gen-.22)/.3,0,1); ana=ana*ana*(3-2*ana)
gn=np.clip((guc-.04)/.22,0,1); kal=(.27+.20*ana)*S; siy=ana*(.6+.4*gn)+(1-ana)*.62*gn**.8
ciz=np.exp(-(kay/kal)**2)*siy*(eg>1e-5)*np.clip(gn*4,0,1); ciz,=boyunca([ciz],3*S,1.2); ciz=np.clip(ciz*1.3,0,1)*np.clip(ic/(1.2*S),0,1)
# lif: gürültü yön boyunca uzatılır, iki kalınlık
R=np.random.default_rng(6); z1=B(R.standard_normal((H,W)),1.05); z2=B(R.standard_normal((H,W)),2.)
l1,l2,gl=boyunca([z1,z2,g],7*S,1.3,LC,LD); l1/=l1[m>0].std(); l2/=l2[m>0].std(); ger=(gl-ort(gl,2.2*S))/L_; ger/=ger[m>0].std()
lif=.7*l1+.22*l2+.6*np.clip(ger,-2.2,2.2)
duz=np.clip((ort(g,2*S)/np.maximum(ort(g,20*S),1e-3)-1.12)/.15,0,1); pur=np.sqrt(ort(ger*ger,5*S)); yer=np.clip((pur-.25)/.45,0,1)*(1-.75*duz); lif*=.25+.75*B(yer,2*S) # kemik ve kiriş düz kalır
ton=np.clip((ort(g,3*S)-ort(g,26*S))/L_,-.5,.5)
o=np.stack([.5+ton,np.clip(.5+lif*.16,0,1),ciz],2)*m[...,None]+np.array([.5,.5,0])*(1-m[...,None]); cv2.imwrite(CK,(np.clip(o,0,1)*65535).astype(np.uint16)); print("çizgi oranı",(ciz[m>0]>.3).mean().round(3),"lif",lif[m>0].std().round(2))
cv2.imwrite(CK[:-4]+"_bak.jpg",cv2.resize((np.clip(.72*(1+.10*lif)*(1-.85*ciz),0,1)*m*255).astype("uint8"),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)); print("ana",(ana[m>0]>.5).mean().round(3))
