# boyanmış görünüşü dokuya işler: giydir.py ANA.npz ad:açı:kısım:cx:cz:boy resim.png [...]  (ANA: renk toplamı + ağırlık)
import numpy as np,cv2,os,sys
from scipy import ndimage as ndi
U=np.load("uvmap2.npz"); K=np.load("ince.npz"); V=K["V"].astype(float); F=K["q"]; T=int(U["T"]); FT=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
N=np.zeros_like(V); fn=np.cross(V[FT[:,1]]-V[FT[:,0]],V[FT[:,2]]-V[FT[:,0]]); [np.add.at(N,FT[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)
if ((V-V.mean(0))*N).sum()<0: N=-N
l=U["l"][...,None]; P=(V[U["v"]]*l).sum(1).astype('f'); n=(N[U["v"]]*l).sum(1).astype('f'); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; kol=(K["kol"][U["v"]]*U["l"]).sum(1); bac=(K["bac"][U["v"]]*U["l"]).sum(1)
sm_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
BY=sm_(1.515,1.535,P[:,2])*sm_(.085,.070,abs(P[:,0]))   # boyun: yalnız yakın çekim boyamaları
GUC=dict(c45=.5,c135=.5,yo=4.,yc=3.,ya=4.,yb=4.,ys=9.,yo2=3.,yarka=3.,nyan=60.,ncap=60.,non=60.,el=5.)
BK=np.load('bas_kanon.npz')['P'] if os.path.exists('bas_kanon.npz') else None
USS=dict(ys=5.,nyan=6.,ncap=6.,non=6.)
def goruntu(p):
    if not isinstance(p,str): return p
    a=cv2.imread(p).astype('f').mean(2); return a
def isle(tarif,resim,uss=14.,ayna=False):
    ad,ac,k,cx,cz,boy=tarif.split(":"); ac,cx,cz,boy=map(float,(ac,cx,cz,boy)); r=np.radians(ac); yon=np.array([np.sin(r),-np.cos(r),0]); sag=np.array([np.cos(r),np.sin(r),0]); a=goruntu(resim); H,W=a.shape; s=H/boy
    X=P.copy(); Nn=n
    if ayna: X=X*np.array([-1,1,1],'f'); Nn=n*np.array([-1,1,1],'f')
    h=sag*cx+np.array([0,-.02,cz]); q=X-h; x=W/2+(q@sag)*s; y=H/2-q[:,2]*s; z=q@yon; c=Nn@yon
    ic={"h":np.ones(len(P),bool),"g":kol<.55,"l":(kol>.30)&(X[:,0]>0)&(X[:,2]<1.375),"b":(bac>.0)&(X[:,2]<.91)&(X[:,0]>.004)}[k]&(x>2)&(x<W-3)&(y>2)&(y<H-3)
    B_=3 if boy>.8 else 7
    xi=(x/B_).astype(int).clip(0,W//B_); yi=(y/B_).astype(int).clip(0,H//B_); Zb=np.full((H//B_+1,W//B_+1),-9.,'f'); o=ic&(c>0); np.maximum.at(Zb,(yi[o],xi[o]),z[o]); Zb=ndi.grey_dilation(Zb,3); gor=z>Zb[yi,xi]-.012
    if k=='h' and BK is not None: B=BK*np.array([-1 if ayna else 1,1,1]) if 0 else BK; qb=B-h; bx=((W/2+(qb@sag)*s)/B_).astype(int); by=((H/2-qb[:,2]*s)/B_).astype(int); bz=qb@yon; m_=(bx>=0)&(bx<=W//B_)&(by>=0)&(by<=H//B_); Zk=np.full_like(Zb,-9.); np.maximum.at(Zk,(by[m_],bx[m_]),bz[m_]); Zk=ndi.grey_dilation(Zk,5); gor&=z>Zk[yi,xi]-.002
    mk=cv2.resize((Zb>-8).astype('u1'),(W,H),interpolation=cv2.INTER_NEAREST)>0; mk=ndi.binary_closing(mk,iterations=4); ka=ndi.distance_transform_edt(mk)/s; ke=np.zeros(len(P),'f'); ke[ic]=ndi.map_coordinates(ka.astype('f'),[y[ic],x[ic]],order=1)
    # iç derinlik basamaklarında (kol gövde önünde) kenar çizgisini alma
    st=ndi.grey_dilation(Zb,5)-ndi.grey_erosion(np.where(Zb<-8,9,Zb),5); bs=ndi.distance_transform_edt(~((st>.05)&(Zb>-8)))*B_/s
    kz={'l':1.375,'b':.91}.get(k,9.); tz=np.clip((kz-X[:,2])/.05,0,1)
    if k=='h' and boy<1.9: tz=tz*np.clip((np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/W-.004)/.05,0,1)
    if ad in('on','yan','kol','c45','yo','yc','ys','yo2'): tz=tz*(1-BY)
    if ad in('nyan','ncap','non'): tz=tz*np.clip((X[:,2]-1.475)/.03,0,1)
    if ad=='yarka': tz=tz*np.clip((1.652-X[:,2])/.012,0,1)
    if ad=='yo2': tz=tz*np.clip((1.645-X[:,2])/.012,0,1)
    w=tz*np.clip((c-.05)/.95,0,1)**uss*gor*ic*np.clip((ke-.0030)/.004,0,1)*np.clip((bs[yi,xi]-.004)/.006,0,1); v=np.zeros(len(P),'f'); j=w>1e-9; v[j]=ndi.map_coordinates(a,[y[j],x[j]],order=1)/255.; return v,w.astype('f')
def maske(O,ana=(0,1),yar=(3,4)):
    K=np.load("kas.npy").astype('f'); K[:,int(.785*K.shape[1]):]=0; K=np.stack([cv2.resize(K[...,i],(O.shape[1],O.shape[0]),interpolation=1) for i in range(7)],-1); sm=lambda x:np.clip((x-.35)/.3,0,1); O[...,1]=sm(K[...,list(ana)].sum(-1)); O[...,2]=sm(K[...,list(yar)].sum(-1))*(1-O[...,1]); O[...,3]=K[...,6]
if __name__=="__main__":
    A=sys.argv[1]; S=np.zeros(len(P),'f'); G=np.zeros(len(P),'f')
    for i in range(2,len(sys.argv),2):
        t,rs=sys.argv[i],sys.argv[i+1]; g=GUC.get(t.split(':')[0],1.)
        for ay in((False,True) if t.split(":")[0] not in("on","arka","yo","yo2","yarka","non") else (False,)):
            v,w=isle(t,rs,uss=USS.get(t.split(':')[0],14.),ayna=ay); w*=g; S+=v*w; G+=w; print(t,"ayna" if ay else "","kaplama",(w>.05).mean().round(3))
    ca=np.clip((P[:,2]-1.656)/.008,0,1)*np.clip((.058-abs(P[:,0]))/.02,0,1)*np.clip((-.052-P[:,1])/.02,0,1)*50; S+=ca*.36; G+=ca
    ca=np.clip((.977-P[:,2])/.005,0,1)*np.clip((P[:,2]-.915)/.02,0,1)*np.clip((.026-abs(P[:,0]))/.010,0,1)*50; S+=ca*.34; G+=ca   # bacak arası: sade gölge
    np.savez(A,S=S,G=G); print("toplam kaplama",(G>1e-5).mean().round(3))
    from scipy.spatial import cKDTree
    D_=np.load("govde.npz",allow_pickle=True); w_=D_["W"]/D_["W"].sum(1,keepdims=True); pr=w_[:,[k for k,b in enumerate(D_["bones"]) if "finger" in str(b)]].sum(1); dd,ii=cKDTree(np.load("kanon.npz")["V"]).query(V,k=4); q_=1/(dd+1e-4)**2; ev=(pr[ii]*q_).sum(1)/q_.sum(1); EL=sm_(.25,.8,(ev[U["v"]]*U["l"]).sum(1))
    # eski çizim altta: boyanmayan yer
    E=np.load("tc4.npy")[...,0]; t0=len(E); e=cv2.resize(E,(T,T),interpolation=cv2.INTER_LINEAR)[U["y"],U["x"]]; e=np.interp(e,[.0,.10,.34,.58,.76,.95],[.03,.113,.40,.66,.80,.93]).astype('f'); g=np.clip(G/1e-4,0,1); R=np.zeros((T,T),'f'); e=np.where(BY>.5,.42,e); R[U["y"],U["x"]]=np.where(G>1e-9,S/np.maximum(G,1e-9),0)*g+e*(1-g)
    d=np.zeros((T,T),bool); d[U["y"],U["x"]]=1; q=ndi.distance_transform_edt(~d,return_distances=False,return_indices=True); O=np.zeros((T,T,4),"f"); O[...,0]=R[q[0],q[1]]; L_=O[...,0]; g_=lambda q:cv2.GaussianBlur(L_,(0,0),q); ka=cv2.morphologyEx(L_,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); L_=L_*.66+cv2.GaussianBlur(ka,(0,0),.7)*.34; L_=np.clip(L_+.75*(g_(1.4)-g_(8)),0.02,1); L_=np.where(L_>.80,.80+.45*(L_-.80),L_); L_=np.where(L_<.62,.62*(L_/.62)**1.22,L_); H_=np.zeros((T,T),'f'); H_[U['y'],U['x']]=EL; H_=cv2.GaussianBlur(H_[q[0],q[1]],(0,0),4); np.save('elm.npy',H_[::2,::2]); y_=g_(5); L_=L_*(1-H_)+H_*np.clip(.74+.45*(y_-y_[H_>.5].mean())+.45*(L_-y_),.25,.9); O[...,0]=L_; maske(O); np.save("td.npy",O)
