"""python duzle.py durus.npz p.npz cikti.npz : ekranda işaretlenen yerde (1280x720 noktası) yüzeyi yumuşatır veya dışa doldurur. Kıvrım, kabarıklık ve eksik kütle için."""
import numpy as np,sys,scipy.sparse as sp
K=np.load(sys.argv[1]); P=K["P"].astype(float); N=K["N"].astype(float); Q=np.load("B_din.npz")["Q"]; f,el,d,hz=np.load(sys.argv[2])["kam"]
c=np.array([0,-d*np.cos(el),hz+d*np.sin(el)]); fw=np.array([0,0,hz])-c; fw/=np.linalg.norm(fw); r=np.array([1.,0,0]); u=np.cross(r,fw)
def ekran(P): q=P-c; z=q@fw; return 640+f*(q@r)/z,360-f*(q@u)/z,z
# (x,y, yarıçap mm, mm dışa, yön piksel (yoksa normal))
DOL=[(655,575,75,15,(-1,.25)),(600,560,60,14,(1,.3))]
YUM=[(715,513,20,120),(733,506,22,200),(745,506,22,200),(552,300,16,150),(742,300,16,150)]
# derinlik onarımı: çizgi (x,y noktaları), yarı genişlik piksel, mm geri (0 = iki yanı pürüzsüz birleştir)
DER=[]
for x0,y0,R,mm,yn in DOL:
    x,y,z=ekran(P); a=np.hypot(x-x0,y-y0); y_=(a<7)&((N*(P-c)).sum(1)<0); y_=np.flatnonzero(y_); 
    if not len(y_): print("nokta yok",x0,y0); continue
    m=y_[np.argmin(z[y_]+a[y_]*.004)]; g=np.exp(-(((P-P[m])**2).sum(1))/(2*(R/1000/1.6)**2)); v=yn[0]*r-yn[1]*u; v/=np.linalg.norm(v); P+=(g*np.clip((N@v)*1.2+.25,0,1)*mm/1000)[:,None]*v
E=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); n=len(P); A=sp.coo_matrix((np.ones(2*len(E),"f4"),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1
for x0,y0,R,k in YUM:
    x,y,z=ekran(P); a=np.hypot(x-x0,y-y0); y_=np.flatnonzero((a<5)&((N*(P-c)).sum(1)<0)); 
    if not len(y_): print("nokta yok",x0,y0); continue
    m=y_[np.argmin(z[y_]+a[y_]*.004)]; w=np.exp(-(((P-P[m])**2).sum(1))/(2*(R/1000/1.7)**2)); s=np.flatnonzero(w>.02); B=A[s]; dg=np.maximum(np.asarray(B.sum(1)).ravel(),1); X=P.copy(); ic=B[:,s]; dis=(B@P)-(ic@P[s]); 
    for _ in range(k): X_=(ic@X[s]+dis)/dg[:,None]; X[s]+=.65*w[s,None]*(X_-X[s])
    P=X
import cv2
from scipy import ndimage as nd
O=1.5
for pts,gn,geri in DER:
    x,y,z=ekran(P); W_,H_=1920,1080; xi,yi=np.clip(np.round(x*O).astype(int),0,W_-1),np.clip(np.round(y*O).astype(int),0,H_-1); zb=np.full(W_*H_,1e9); np.minimum.at(zb,yi*W_+xi,z); zb=zb.reshape(H_,W_); dol=zb<1e8; zb=np.where(dol,zb,nd.grey_erosion(zb,3)); dol=zb<1e8
    L=np.zeros((H_,W_),np.uint8); cv2.polylines(L,[np.round(np.array(pts)*O).astype(np.int32)],False,1); u_=nd.distance_transform_edt(L==0)/O; ic=(u_<gn)&dol; yy,xx=np.where(u_<gn+6); s_=np.s_[yy.min():yy.max()+1,xx.min():xx.max()+1]
    T=zb[s_].copy(); d_=dol[s_]; k_=ic[s_]; T[~d_]=0; a_=d_.astype(float)
    if geri==0:
        T[k_]=T[d_&~k_].mean()
        for _ in range(4000): b_=nd.uniform_filter(T*a_,3)/np.maximum(nd.uniform_filter(a_,3),1e-6); T[k_]=b_[k_]
    TT=zb.copy(); TT[s_]=np.where(d_,T,TT[s_]); say=lambda a:nd.map_coordinates(a,[y*O,x*O],order=1,mode="nearest"); us=say(u_); m=np.flatnonzero((us<gn+2)&(z<zb[yi,xi]+(.05 if geri==0 else .03))); t=np.clip((gn+1.5-us[m])/(4. if geri==0 else 5.),0,1); t=t*t*(3-2*t)
    if geri==0: g_=TT[np.clip(yi[m],0,H_-1),xi[m]]; g_=np.where(g_<1e8,g_,z[m]); arka=np.clip(z[m]-zb[yi[m],xi[m]]-.004,0,None); y2=z[m]+(np.clip(g_-z[m],-.05,.05)+arka*.3)*t
    else: y2=z[m]+geri/1000*t
    P[m]=c+(P[m]-c)*(y2/z[m])[:,None]; print("derinlik",len(m),"köşe, en çok mm",round(1000*abs(y2-z[m]).max(),1))
v=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]); I=Q.ravel(); J=np.repeat(np.arange(len(Q)),4); M=np.stack([np.bincount(I,v[J,i],n) for i in range(3)],1); M/=np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-12); M*=np.sign((M*N).sum(1).mean()); np.savez(sys.argv[3],P=P.astype("f4"),N=M.astype("f4"))
