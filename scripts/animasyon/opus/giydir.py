# boyanmış görünüşü dokuya işler: giydir.py ANA.npz ad:açı:kısım:cx:cz:boy resim.png [...]  (ANA: renk toplamı + ağırlık)
import numpy as np,cv2,os,sys
from scipy import ndimage as ndi
U=np.load("uvmap2.npz"); K=np.load("ince.npz"); V=K["V"].astype(float); F=K["q"]; T=int(U["T"]); FT=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
N=np.zeros_like(V); fn=np.cross(V[FT[:,1]]-V[FT[:,0]],V[FT[:,2]]-V[FT[:,0]]); [np.add.at(N,FT[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)
if ((V-V.mean(0))*N).sum()<0: N=-N
l=U["l"][...,None]; P=(V[U["v"]]*l).sum(1).astype('f'); n=(N[U["v"]]*l).sum(1).astype('f'); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; kol=(K["kol"][U["v"]]*U["l"]).sum(1); bac=(K["bac"][U["v"]]*U["l"]).sum(1)
GUC=dict(c45=.5,c135=.5,yo=4.,yc=3.,ya=4.,yb=4.,ys=4.,el=5.)
def goruntu(p):
    if not isinstance(p,str): return p
    a=cv2.imread(p).astype('f').mean(2); return a
def isle(tarif,resim,uss=14.,ayna=False):
    ad,ac,k,cx,cz,boy=tarif.split(":"); ac,cx,cz,boy=map(float,(ac,cx,cz,boy)); r=np.radians(ac); yon=np.array([np.sin(r),-np.cos(r),0]); sag=np.array([np.cos(r),np.sin(r),0]); a=goruntu(resim); H,W=a.shape; s=H/boy
    X=P.copy(); Nn=n
    if ayna: X=X*np.array([-1,1,1],'f'); Nn=n*np.array([-1,1,1],'f')
    h=sag*cx+np.array([0,-.02,cz]); q=X-h; x=W/2+(q@sag)*s; y=H/2-q[:,2]*s; z=q@yon; c=Nn@yon
    ic={"h":np.ones(len(P),bool),"g":kol<.55,"l":(kol>.30)&(X[:,0]>0)&(X[:,2]<1.375),"b":(bac>.0)&(X[:,2]<.91)&(X[:,0]>.004)}[k]&(x>2)&(x<W-3)&(y>2)&(y<H-3)
    xi=(x/3).astype(int).clip(0,W//3); yi=(y/3).astype(int).clip(0,H//3); Zb=np.full((H//3+1,W//3+1),-9.,'f'); o=ic&(c>0); np.maximum.at(Zb,(yi[o],xi[o]),z[o]); Zb=ndi.grey_dilation(Zb,3); gor=z>Zb[yi,xi]-.012
    mk=cv2.resize((Zb>-8).astype('u1'),(W,H),interpolation=cv2.INTER_NEAREST)>0; mk=ndi.binary_closing(mk,iterations=4); ka=ndi.distance_transform_edt(mk)/s; ke=np.zeros(len(P),'f'); ke[ic]=ndi.map_coordinates(ka.astype('f'),[y[ic],x[ic]],order=1)
    # iç derinlik basamaklarında (kol gövde önünde) kenar çizgisini alma
    st=ndi.grey_dilation(Zb,5)-ndi.grey_erosion(np.where(Zb<-8,9,Zb),5); bs=ndi.distance_transform_edt(~((st>.05)&(Zb>-8)))*3/s
    kz={'l':1.375,'b':.91}.get(k,9.); tz=np.clip((kz-X[:,2])/.05,0,1)
    if k=='h' and boy<1.9: tz=tz*np.clip((np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/W-.004)/.05,0,1)
    w=tz*np.clip((c-.05)/.95,0,1)**uss*gor*ic*np.clip((ke-.0030)/.004,0,1)*np.clip((bs[yi,xi]-.004)/.006,0,1); v=np.zeros(len(P),'f'); j=w>1e-9; v[j]=ndi.map_coordinates(a,[y[j],x[j]],order=1)/255.; return v,w.astype('f')
def maske(O,ana=(0,1),yar=(3,4)):
    K=np.load("kas.npy").astype('f'); K=np.stack([cv2.resize(K[...,i],(O.shape[1],O.shape[0]),interpolation=1) for i in range(7)],-1); sm=lambda x:np.clip((x-.35)/.3,0,1); O[...,1]=sm(K[...,list(ana)].sum(-1)); O[...,2]=sm(K[...,list(yar)].sum(-1))*(1-O[...,1]); O[...,3]=K[...,6]
if __name__=="__main__":
    A=sys.argv[1]; S=np.zeros(len(P),'f'); G=np.zeros(len(P),'f')
    for i in range(2,len(sys.argv),2):
        t,rs=sys.argv[i],sys.argv[i+1]; g=GUC.get(t.split(':')[0],1.)
        for ay in((False,True) if t.split(":")[0] not in("on","arka","yo","ys") else (False,)):
            v,w=isle(t,rs,ayna=ay); w*=g; S+=v*w; G+=w; print(t,"ayna" if ay else "","kaplama",(w>.05).mean().round(3))
    np.savez(A,S=S,G=G); print("toplam kaplama",(G>1e-5).mean().round(3))
    # eski çizim altta: boyanmayan yer
    E=np.load("tc4.npy")[...,0]; t0=len(E); e=cv2.resize(E,(T,T),interpolation=cv2.INTER_LINEAR)[U["y"],U["x"]]; e=np.interp(e,[.0,.10,.34,.58,.76,.95],[.03,.113,.40,.66,.80,.93]).astype('f'); g=np.clip(G/1e-4,0,1); R=np.zeros((T,T),'f'); R[U["y"],U["x"]]=np.where(G>1e-9,S/np.maximum(G,1e-9),0)*g+e*(1-g)
    d=np.zeros((T,T),bool); d[U["y"],U["x"]]=1; q=ndi.distance_transform_edt(~d,return_distances=False,return_indices=True); O=np.zeros((T,T,4),"f"); O[...,0]=R[q[0],q[1]]; maske(O); np.save("td.npy",O)
