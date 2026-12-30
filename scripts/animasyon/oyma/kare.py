"""python kare.py durus_ince.npz p.npz h_din.npy cikti_h.npy cikti_agirlik.npy : kasları 6 numaranın BU karesinden okur (kameranın gördüğü yer), kalanını ayaktaki haritadan alır.
Yükseklik köşeye yazılır: aynı kabartma başka duruşta da kullanılabilir."""
import numpy as np,cv2,sys
from scipy import ndimage as nd
K=np.load(sys.argv[1]); P=K["P"].astype(float); N=K["N"].astype(float); H=np.load(sys.argv[3]).astype(float); H[0]=np.where(H[0]<0,H[0]*.55,H[0]); H[1]*=.5; f,el,d,hz=np.load(sys.argv[2])["kam"]
c=np.array([0,-d*np.cos(el),hz+d*np.sin(el)]); fw=np.array([0,0,hz])-c; fw/=np.linalg.norm(fw); r=np.array([1.,0,0]); u=np.cross(r,fw); q=P-c; z=q@fw; O=1.5; W_,H_=1920,1080
x=(640+f*(q@r)/z)*O; y=(360-f*(q@u)/z)*O; bak=-(N*q).sum(1)/np.linalg.norm(q,axis=1)
sm=lambda a,b,t:(lambda s:s*s*(3-2*s))(np.clip((t-a)/(b-a),0,1))
# derinlik haritası (köşeler ~0,8 piksel arayla)
xi,yi=np.clip(np.round(x).astype(int),0,W_-1),np.clip(np.round(y).astype(int),0,H_-1); zb=np.full(W_*H_,1e9); np.minimum.at(zb,yi*W_+xi,z); zb=zb.reshape(H_,W_); zb=np.minimum(zb,nd.minimum_filter(zb,3)+.004); bizim=zb<1e8
bm=nd.binary_closing(bizim,iterations=2); cv2.imwrite("biz_mas.png",(bm*255).astype("uint8"))
if len(sys.argv)<5: sys.exit()
gor=z<zb[yi,xi]+.012
# kare: aynı ölçek (yaklaşık 800 piksel/m)
g=cv2.cvtColor(cv2.imread("v6_0.png"),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g=cv2.resize(g,(W_,H_),interpolation=cv2.INTER_LANCZOS4)
m=(cv2.GaussianBlur(g,(0,0),1.5)>.17).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); l,k=nd.label(m); m=(l==1+np.argmax(np.bincount(l.ravel())[1:])); dl,dk=nd.label(~m); b_=np.bincount(dl.ravel()); m=m|((b_[dl]<900)&(~m)); m=m.astype(np.float32); cv2.imwrite("kare_mas.png",(m*255).astype("uint8"))
def ort(a,w,s): A=cv2.GaussianBlur((a*w).astype(np.float32),(0,0),s); return A/np.maximum(cv2.GaussianBlur(w.astype(np.float32),(0,0),s),1e-3)
import os; G,GE,IN,OL,BG=[float(q) for q in os.environ.get('OYMA','6.8,1.5,.45,.75,.35').split(',')]
g0=cv2.bilateralFilter(g,5,.05,2); n=(g0-ort(g0,m,45))*m; n/=np.maximum(np.sqrt(ort(n*n,m,60)),.03)
bh=lambda k:cv2.morphologyEx(cv2.GaussianBlur(g0,(0,0),.8),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); L=np.maximum(ort(g0,m,25),.18)
b=np.maximum(bh(9),bh(17)*.9)*m*(.42/L); ic=nd.distance_transform_edt(m>0); gen=np.clip((cv2.GaussianBlur(b,(0,0),1.)-.07)/.10,0,1)*np.clip(ic/3,0,1)
# lif yönü: pürüz lif boyunca ortalanır, çizgi uzar ve keskin kalır
gx=cv2.Sobel(cv2.GaussianBlur(g,(0,0),1.2),cv2.CV_32F,1,0); gy=cv2.Sobel(cv2.GaussianBlur(g,(0,0),1.2),cv2.CV_32F,0,1); J=[ort(q,m,2.8) for q in(gx*gx,gx*gy,gy*gy)]; ac=.5*np.arctan2(2*J[1],J[0]-J[2])+np.pi/2; coh=np.sqrt((J[0]-J[2])**2+4*J[1]**2)/np.maximum(J[0]+J[2],1e-6); C2,S2=np.cos(2*ac).astype(np.float32),np.sin(2*ac).astype(np.float32)
YY,XX=np.mgrid[:H_,:W_].astype(np.float32); D8=cv2.dilate(m,np.ones((3,3)))
def boyunca(a,L):
    a=a.astype(np.float32); top=a.copy(); say=np.ones_like(a)
    for sg in(1,-1):
        px,py=XX.copy(),YY.copy(); ox,oy=np.cos(ac).astype(np.float32)*sg,np.sin(ac).astype(np.float32)*sg
        for i in range(L):
            px+=ox; py+=oy; v=cv2.remap(m,px,py,cv2.INTER_LINEAR); ag=np.exp(-((i+1)/(.6*L))**2)*v; top+=ag*cv2.remap(a,px,py,cv2.INTER_LINEAR); say+=ag
            c2,s2=cv2.remap(C2,px,py,cv2.INTER_LINEAR),cv2.remap(S2,px,py,cv2.INTER_LINEAR); t2=.5*np.arctan2(s2,c2); nx,ny=np.cos(t2),np.sin(t2); y_=np.sign(nx*ox+ny*oy); y_[y_==0]=1; ox,oy=nx*y_,ny*y_
    k_=np.clip((coh-.15)/.35,0,1); return k_*top/say+(1-k_)*cv2.GaussianBlur(a,(0,0),1.3)
gen=np.clip(.35*gen+.72*boyunca(gen,4),0,1)
cek=gen>.45; l,k=nd.label(cek,np.ones((3,3))); sl=nd.find_objects(l); boy=np.array([0]+[np.hypot(s[0].stop-s[0].start,s[1].stop-s[1].start) for s in sl]); cek=boy[l]>38; zay=cv2.GaussianBlur((gen>.45).astype(np.float32)*(~cek),(0,0),2)
dd=np.minimum(nd.distance_transform_edt(~cek),ic+6); gob=ort((1-np.exp(-(dd+2.)/13.)).astype(np.float32),m,3.4); gs=g; genis=ort(n,m,6)-ort(n,m,26); nn=(gs-ort(gs,m,45))*m/np.maximum(np.sqrt(ort(((gs-ort(gs,m,45))*m)**2,m,60)),.03); ince=ort(nn,m,.55)-ort(nn,m,3.2); ince=.55*ince+.95*boyunca(ince,6); kes=cv2.GaussianBlur(gen*np.clip(1-zay*3,0,1),(0,0),1.2)
h=G*gob+GE*np.clip(genis,-2,2)+IN*np.clip(ince,-1.8,1.2)-OL*kes-3.4; kb=1-np.exp(-np.minimum(nd.distance_transform_edt(~cek),ic+3)/7.); t=BG*(1.35*np.clip(ince,-2,1.5)-1.3*kes)-.55*(1-cv2.GaussianBlur(kb.astype(np.float32),(0,0),1.5)); cv2.imwrite("kare_h.png",np.clip((h+5)*18,0,255).astype("uint8"))
# ağırlık: kameraya bakan, kenardan ve örtülme sınırından uzak, iki siluetin de içinde
kd=nd.maximum_filter(np.where(bizim,zb,0),5)-nd.minimum_filter(np.where(bizim,zb,99),5)>.035; uz=nd.distance_transform_edt(~kd&bizim&(m>0)); wi=sm(1.5,6,nd.distance_transform_edt(~kd))*sm(.5,3.5,nd.distance_transform_edt(bizim&(m>0)))
s=lambda a:nd.map_coordinates(a,[y,x],order=1,mode="nearest"); wv=gor*sm(.08,.28,bak)*s(cv2.GaussianBlur((bizim&(m>0)).astype(np.float32),(0,0),2)); wk=s(wi); w=wv.copy(); P0=np.load("B_din.npz")["P"]; w*=1-sm(-.135,-.150,P0[:,1])*sm(.07,.05,P0[:,2])
sh=s(h)*wk+(-.6)*(1-wk);
_x=P0.copy(); _x[:,0]=abs(_x[:,0]); boy=(_x-np.array([0.3961, -0.0676, 1.0632]))@np.array([0.2098, -0.2863, -0.9349]); el_=(_x[:,0]>.36)*(P0[:,2]<1.05); w*=1-.8*el_*sm(0.105,0.129,boy)  # parmaklarda kare çok küçük: Astra'nın kabartması kalsın
ay_=sm(.13,.09,P0[:,2])*(_x[:,0]<.33); sh=sh*(1-.35*ay_)*(1-.25*el_*sm(-.03,.02,boy)); st=s(t)*wk-.5*(1-wk); import scipy.sparse as sp; Q=np.load("B_din.npz")["Q"]; E=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); A=sp.coo_matrix((np.ones(2*len(E),"f4"),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(P),len(P))).tocsr(); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
sh=np.where(w>.02,sh,H[0]); st=np.where(w>.02,st,H[1])
for _ in range(14): w=.5*w+.5*(A@w)

# ayrıntı katmanının ağırlığı: kenara daha yakın gelir; ŞERİT'te iki parçanın üstünden kesintisiz geçer; GÖLGE'de renk koyulaşır (koltuk altı)
def cizgi(pts,gn,yum): L=np.zeros((H_,W_),np.uint8); cv2.polylines(L,[np.round(np.array(pts)*O).astype(np.int32)],False,1); return sm(gn+yum,gn,nd.distance_transform_edt(L==0)/O)
kenar=sm(0,2.5,nd.distance_transform_edt(~kd))*sm(0,2.5,nd.distance_transform_edt(m>0)); wd=gor*sm(.03,.18,bak)*s(kenar.astype(np.float32)); wd*=1-sm(-.135,-.150,P0[:,1])*sm(.07,.05,P0[:,2]); wd*=1-.8*el_*sm(0.105,0.129,boy)
yakin=z<zb[yi,xi]+.05
for pts in([(686,526),(705,519),(733,508)],[(690,580),(740,572),(800,577)]): wd=np.maximum(wd,s(cizgi(pts,8,4).astype(np.float32))*yakin)
for _ in range(4): wd=.5*wd+.5*(A@wd)
np.save("uK_wd.npy",wd.astype("f4"))
golge=.86*sum(cizgi(p_,.5,8) for p_ in([(550,293),(554,312),(551,336)],[(744,293),(740,312),(743,336)])); np.save("uK_golge.npy",(s(golge.astype(np.float32))*yakin).astype("f4"))
np.save('uK_uv.npy',np.stack([x/W_,1-y/H_],1).astype('f4')); np.save(sys.argv[5],w.astype("f4")); np.save(sys.argv[4],np.stack([H[0]*(1-w)+sh*w,H[1]*(1-w)+st*w]).astype("f4")); print("görülen",gor.mean().round(2),"ağırlık>0,5",(w>.5).mean().round(3),"h",h[m>0].min().round(1),h[m>0].max().round(1))
