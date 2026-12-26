# boyanmış görünüşü dokuya işler: giydir.py ANA.npz ad:açı:kısım:cx:cz:boy resim.png [...]  (ANA: renk toplamı + ağırlık)
import numpy as np,cv2,os,sys
from scipy import ndimage as ndi
U=np.load("uvmap2.npz"); K=np.load("ince.npz"); V=K["V"].astype(float); F=K["q"]; T=int(U["T"]); FT=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
N=np.zeros_like(V); fn=np.cross(V[FT[:,1]]-V[FT[:,0]],V[FT[:,2]]-V[FT[:,0]]); [np.add.at(N,FT[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)
if ((V-V.mean(0))*N).sum()<0: N=-N
l=U["l"][...,None]; P=(V[U["v"]]*l).sum(1).astype('f'); n=(N[U["v"]]*l).sum(1).astype('f'); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; kol=(K["kol"][U["v"]]*U["l"]).sum(1); bac=(K["bac"][U["v"]]*U["l"]).sum(1)
sm_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
BY=sm_(1.515,1.535,P[:,2])*sm_(.085,.070,abs(P[:,0]))   # boyun: yalnız yakın çekim boyamaları
def bukulu(f):
    Vp=np.load(f)["V"].astype(float); Np=np.zeros_like(Vp); fp=np.cross(Vp[FT[:,1]]-Vp[FT[:,0]],Vp[FT[:,2]]-Vp[FT[:,0]]); [np.add.at(Np,FT[:,k],fp) for k in range(3)]; Np/=np.linalg.norm(Np,axis=1,keepdims=True)
    if ((V-V.mean(0))*N).sum()*((Np*N).sum())<0: Np=-Np
    import scipy.sparse as sp
    e_=np.vstack([FT[:,[0,1]],FT[:,[1,2]],FT[:,[2,0]]]); K_=sp.csr_matrix((np.ones(2*len(e_),'f'),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(len(Vp),)*2); K_=sp.diags(1/np.maximum(np.asarray(K_.sum(1)).ravel(),1))@K_; Ny=Np.copy()
    for _ in range(260): Ny=.3*Ny+.7*(K_@Ny)
    Ny/=np.linalg.norm(Ny,axis=1,keepdims=True)+1e-9; global YUM; my=(Ny[U["v"]]*l).sum(1).astype('f'); YUM=my/(np.linalg.norm(my,axis=1,keepdims=True)+1e-9)
    p=(Vp[U["v"]]*l).sum(1).astype('f'); m=(Np[U["v"]]*l).sum(1).astype('f'); return p,m/(np.linalg.norm(m,axis=1,keepdims=True)+1e-9),YUM
BUK={}
def buk(ad):
    f={"dz":"ince_p16.npz","ek":"ince_p14.npz","ha":"ince_p16.npz"}.get(ad[:2],"ince_p15.npz")
    if f not in BUK: BUK[f]=bukulu(f)
    return BUK[f]
ss_=lambda a,b,x:(lambda t:t*t*(3-2*t))(sm_(a,b,x))
ax_=np.array([.111,-.159,-.107]); ax_/=np.linalg.norm(ax_); tk=(P*np.array([0,1,1],'f')+np.stack([abs(P[:,0]),0*P[:,0],0*P[:,0]],1)-np.array([.381,-.019,1.307]))@ax_
DIR=ss_(-.150,-.075,tk)*ss_(.205,.165,tk)*sm_(.35,.65,kol)   # dirsek ve ön kol
KAL=ss_(.885,.925,P[:,2])*ss_(1.055,1.030,P[:,2])*ss_(.085,.115,abs(P[:,0]))*ss_(.075,.035,P[:,1])*sm_(.5,.2,kol)
ark=ss_(-.030,.005,P[:,1]); DIZ=np.where(1,ss_(.165,.215,P[:,2]),0)*ss_(.655,.545,P[:,2])   # diz çevresi
GUC=dict(c45=.5,c135=.5,yo=4.,yc=3.,ya=4.,yb=4.,ys=9.,yo2=3.,yarka=3.,nyan=60.,ncap=60.,non=60.,el=5.,d135=30.,d180=60.,d90=90.,dz90=1.,dz50=1.,dz140=1.,dz130=.002,ek90=1.,ek140=.06,kd90=1.,kd140=1.,fa30=1.,fa90=1.,fa155=1.,fa25=1.,fa300=1.,fa250=1.,ha90=1.,ha50=1.,ha310=1.)
BK=np.load('bas_kanon.npz')['P'] if os.path.exists('bas_kanon.npz') else None
USS=dict(ys=5.,nyan=6.,ncap=6.,non=6.,dz90=34.,dz50=34.,dz140=34.,dz130=34.,ek90=14.,ek140=14.,kd90=10.,kd140=10.,fa30=9.,fa90=12.,fa155=12.,fa25=12.,fa300=12.,fa250=12.,ha90=10.,ha50=10.,ha310=10.)
def goruntu(p):
    if not isinstance(p,str): return p
    a=cv2.imread(p).astype('f').mean(2); return a
def isle(tarif,resim,uss=14.,ayna=False):
    ad,ac,k,cx,cz,boy=tarif.split(":"); ac,cx,cz,boy=map(float,(ac,cx,cz,boy)); r=np.radians(ac); yon=np.array([np.sin(r),-np.cos(r),0]); sag=np.array([np.cos(r),np.sin(r),0]); a=goruntu(resim); H,W=a.shape; s=H/boy
    bk=ad[:2] in('dz','ek','kd','ha'); P2,n2,n3=buk(ad) if bk else (P,n,n); X=P2.copy(); Nn=n2
    if ayna: X=X*np.array([-1,1,1],'f'); Nn=Nn*np.array([-1,1,1],'f')
    h=sag*cx+np.array([0,-.02,cz]); q=X-h; x=W/2+(q@sag)*s; y=H/2-q[:,2]*s; z=q@yon; c=Nn@yon; cy=(n3*np.array([-1 if ayna else 1,1,1],'f'))@yon if ad[:2]=='dz' else None
    ic={"h":np.ones(len(P),bool),"g":kol<.55,"e":(kol>.30)&(P[:,0]*(-1 if ayna else 1)>0),"l":(kol>.30)&(X[:,0]>0)&(X[:,2]<1.375),"b":(bac>.0)&(X[:,2]<.91)&(X[:,0]>.004),"d":(bac>.0)&(X[:,0]>.004)&(P[:,2]<1.02)}[k]&(x>2)&(x<W-3)&(y>2)&(y<H-3)
    B_=3 if boy>.8 else 7
    xi=(x/B_).astype(int).clip(0,W//B_); yi=(y/B_).astype(int).clip(0,H//B_); Zb=np.full((H//B_+1,W//B_+1),-9.,'f'); o=ic&(c>0); np.maximum.at(Zb,(yi[o],xi[o]),z[o]); Zb=ndi.grey_dilation(Zb,3); gor=z>Zb[yi,xi]-.012
    if k=='h' and BK is not None: B=BK*np.array([-1 if ayna else 1,1,1]) if 0 else BK; qb=B-h; bx=((W/2+(qb@sag)*s)/B_).astype(int); by=((H/2-qb[:,2]*s)/B_).astype(int); bz=qb@yon; m_=(bx>=0)&(bx<=W//B_)&(by>=0)&(by<=H//B_); Zk=np.full_like(Zb,-9.); np.maximum.at(Zk,(by[m_],bx[m_]),bz[m_]); Zk=ndi.grey_dilation(Zk,5); gor&=z>Zk[yi,xi]-.002
    mk=cv2.resize((Zb>-8).astype('u1'),(W,H),interpolation=cv2.INTER_NEAREST)>0; mk=ndi.binary_closing(mk,iterations=4); ka=ndi.distance_transform_edt(mk)/s; ke=np.zeros(len(P),'f'); ke[ic]=ndi.map_coordinates(ka.astype('f'),[y[ic],x[ic]],order=1)
    # iç derinlik basamaklarında (kol gövde önünde) kenar çizgisini alma
    st=ndi.grey_dilation(Zb,5)-ndi.grey_erosion(np.where(Zb<-8,9,Zb),5); bs=ndi.distance_transform_edt(~((st>.05)&(Zb>-8)))*B_/s
    kz={'l':1.375,'b':.91}.get(k,9.); tz=np.clip((kz-X[:,2])/.05,0,1)
    if k in 'he' and boy<1.9: tz=tz*np.clip((np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/W-.004)/.05,0,1)
    if ad in('on','yan','kol','c45','yo','yc','ys','yo2'): tz=tz*(1-BY)
    if ad in('d135','d180','d90'): tz=tz*np.clip((kol-.35)/.3,0,1)
    if ad in('fa90','fa155','fa250'): tz=tz*(.0002+ss_(-.128,-.095,P[:,1]))
    if ad in('nyan','ncap','non'): tz=tz*np.clip((X[:,2]-1.475)/.03,0,1)
    if ad=='yarka': tz=tz*np.clip((1.652-X[:,2])/.012,0,1)
    if ad=='yo2': tz=tz*np.clip((1.645-X[:,2])/.012,0,1)
    ca=np.clip((c-.05)/.95,0,1)**uss if cy is None else np.clip(cy,.02,1)**uss*np.clip((c-.03)/.12,0,1)
    w=tz*ca*gor*ic*np.clip((ke-.0030)/.004,0,1)*np.clip((bs[yi,xi]-.004)/.006,0,1); v=np.zeros(len(P),'f'); j=w>1e-22; v[j]=ndi.map_coordinates(a,[y[j],x[j]],order=1)/255.; return v,w.astype('f')
def maske(O,ana=(0,1),yar=(3,4)):
    K=np.load("kas.npy").astype('f'); K[:,int(.785*K.shape[1]):]=0; K=np.stack([cv2.resize(K[...,i],(O.shape[1],O.shape[0]),interpolation=1) for i in range(7)],-1); sm=lambda x:np.clip((x-.35)/.3,0,1); O[...,1]=sm(K[...,list(ana)].sum(-1)); O[...,2]=sm(K[...,list(yar)].sum(-1))*(1-O[...,1]); O[...,3]=K[...,6]
if __name__=="__main__":
    A=sys.argv[1]; S=np.zeros(len(P),'f'); G=np.zeros(len(P),'f'); Sd=S.copy(); Gd=S.copy(); Se=S.copy(); Ge=S.copy(); Sk=S.copy(); Gk=S.copy(); Sf=S.copy(); Gf=S.copy(); Sh=S.copy(); Gh=S.copy(); TB_='taban.npz'
    if os.environ.get('TABAN'): q_=np.load(TB_); S,G,Sd,Gd=[q_[x] for x in('S','G','Sd','Gd')]; Sd=Sd*0; Gd=Gd*0
    for i in range(2,len(sys.argv),2):
        t,rs=sys.argv[i],sys.argv[i+1]; g=GUC.get(t.split(':')[0],1.)
        for ay in((False,True) if t.split(":")[0] not in("on","arka","yo","yo2","yarka","non") else (False,)):
            v,w=isle(t,rs,uss=USS.get(t.split(':')[0],14.),ayna=ay); w*=g; tu=t[:2]; dict(dz=Sd,ek=Se,kd=Sk,fa=Sf,ha=Sh).get(tu,S).__iadd__(v*w); dict(dz=Gd,ek=Ge,kd=Gk,fa=Gf,ha=Gh).get(tu,G).__iadd__(w); print(t,"ayna" if ay else "","kaplama",(w>.05).mean().round(3))
    # gölgeler: sert kenarsız karışım (val, ağırlık)
    def kar(m,val):
        global S,G
        S=np.where(G>1e-9,S/np.maximum(G,1e-9),.5); G=np.maximum(G,m); S=(S*(1-m)+val*m)*G
    kar(ss_(1.650,1.668,P[:,2])*ss_(.060,.035,abs(P[:,0]))*ss_(-.050,-.075,P[:,1]),.40)                      # çene altı
    kar(ss_(.875,.955,P[:,2])*ss_(1.00,.975,P[:,2])*ss_(.050,.010,abs(P[:,0]))*ss_(.05,.01,P[:,1]),.44)   # bacak arası
    kar(ss_(1.045,.985,P[:,2])*ss_(.880,.930,P[:,2])*ss_(.018,.003,abs(P[:,0]))*ss_(.01,.04,P[:,1]),.34)  # kalça arası
    if not os.environ.get('TABAN'): np.savez(TB_,S=S,G=G,Sd=Sd,Gd=Gd)
    from scipy.spatial import cKDTree
    D_=np.load("govde.npz",allow_pickle=True); w_=D_["W"]/D_["W"].sum(1,keepdims=True); ph=w_[:,[k for k,b in enumerate(D_["bones"]) if any(x in str(b) for x in("finger","metac","wrist"))]].sum(1); dd,ii=cKDTree(np.load("kanon.npz")["V"]).query(V,k=4); q_=1/(dd+1e-4)**2; HND=ss_(.88,.998,(((ph[ii]*q_).sum(1)/q_.sum(1))[U["v"]]*U["l"]).sum(1)); HK=HND*np.clip(Gh/1e-3,0,1)
    m_=DIR*np.clip(Ge*3,0,1)**.4; ve=Se/np.maximum(Ge,1e-12); vo=S/np.maximum(G,1e-9); G=np.maximum(G,m_); S=(vo*(1-m_)+ve*m_)*G
    m_=ss_(.135,.105,P[:,2])*np.clip(Gf/1e-6,0,1); ve=Sf/np.maximum(Gf,1e-20); tz_=ss_(-.095,-.125,P[:,1])*ss_(.095,.075,P[:,2]); kf=ss_(-5.5,-2.2,np.log10(np.maximum(Gf,1e-20))); ve=np.where(tz_>0,ve*(1-tz_*(1-kf))+.68*tz_*(1-kf),ve); m_=np.maximum(m_,tz_); vo=S/np.maximum(G,1e-9); G=np.maximum(G,m_); S=(vo*(1-m_)+ve*m_)*G
    m_=KAL*np.clip(Gk*3,0,1)**.4; ve=Sk/np.maximum(Gk,1e-12); vo=S/np.maximum(G,1e-9); G=np.maximum(G,m_); S=(vo*(1-m_)+ve*m_)*G
    m_=DIZ*ss_(-13.,-5.,np.log10(np.maximum(Gd,1e-20))); vd=Sd/np.maximum(Gd,1e-25); vd=np.where(vd<.60,.60-(.60-vd)*.62,vd); vo=S/np.maximum(G,1e-9); G=np.maximum(G,m_); S=(vo*(1-m_)+vd*m_)*G   # diz: yumuşak geçiş
    ve=.93*Sh/np.maximum(Gh,1e-12); vo=S/np.maximum(G,1e-9); G=np.maximum(G,HK); S=(vo*(1-HK)+ve*HK)*G
    np.savez(A,S=S,G=G); print("toplam kaplama",(G>1e-5).mean().round(3))
    from scipy.spatial import cKDTree
    D_=np.load("govde.npz",allow_pickle=True); w_=D_["W"]/D_["W"].sum(1,keepdims=True); pr=w_[:,[k for k,b in enumerate(D_["bones"]) if "finger" in str(b)]].sum(1); dd,ii=cKDTree(np.load("kanon.npz")["V"]).query(V,k=4); q_=1/(dd+1e-4)**2; pa=w_[:,[k for k,b in enumerate(D_["bones"]) if "toe" in str(b)]].sum(1); AYP=np.maximum(ss_(.30,.70,(((pa[ii]*q_).sum(1)/q_.sum(1))[U["v"]]*U["l"]).sum(1)),ss_(-.098,-.135,P[:,1])*ss_(.085,.062,P[:,2])).astype("f"); ev=(pr[ii]*q_).sum(1)/q_.sum(1); EL=sm_(.25,.8,(ev[U["v"]]*U["l"]).sum(1))*(1-HK)
    # eski çizim altta: boyanmayan yer
    E=np.load("tc4.npy")[...,0]; t0=len(E); e=cv2.resize(E,(T,T),interpolation=cv2.INTER_LINEAR)[U["y"],U["x"]]; e=np.interp(e,[.0,.10,.34,.58,.76,.95],[.03,.113,.40,.66,.80,.93]).astype('f'); g=np.clip(G/1e-4,0,1); R=np.zeros((T,T),'f'); e=np.where(BY>.5,.42,e); R[U["y"],U["x"]]=np.where(G>1e-9,S/np.maximum(G,1e-9),0)*g+e*(1-g)
    d=np.zeros((T,T),bool); d[U["y"],U["x"]]=1; q=ndi.distance_transform_edt(~d,return_distances=False,return_indices=True); O=np.zeros((T,T,4),"f"); O[...,0]=R[q[0],q[1]]; L_=O[...,0]; g_=lambda q:cv2.GaussianBlur(L_,(0,0),q); ka=cv2.morphologyEx(L_,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); L_=L_*.66+cv2.GaussianBlur(ka,(0,0),.7)*.34; L_=np.clip(L_+.75*(g_(1.4)-g_(8)),0.02,1); L_=np.where(L_>.80,.80+.45*(L_-.80),L_); L_=np.where(L_<.62,.62*(L_/.62)**1.22,L_); H_=np.zeros((T,T),'f'); H_[U['y'],U['x']]=EL; H_=cv2.GaussianBlur(H_[q[0],q[1]],(0,0),4); np.save('elm.npy',H_[::2,::2]); y_=g_(5); L_=L_*(1-H_)+H_*np.clip(.70+.35*(y_-y_[H_>.5].mean())+.65*(L_-y_),.20,.85); SA=np.maximum.reduce([.42*sm_(.55,.8,kol)*sm_(1.26,1.18,P[:,2])*(1-.8*HK),.22*sm_(.12,.08,P[:,2]),.25*sm_(.40,.30,P[:,2]),.55*BY]); Hs=np.zeros((T,T),'f'); Hs[U['y'],U['x']]=SA; Hs=cv2.GaussianBlur(Hs[q[0],q[1]],(0,0),6); L_=L_+Hs*(cv2.GaussianBlur(np.clip(L_,.30,.80),(0,0),4)-L_); Ht=np.zeros((T,T),'f'); Ht[U['y'],U['x']]=AYP; Ht=cv2.GaussianBlur(Ht[q[0],q[1]],(0,0),5); L_=L_*(1-Ht)+Ht*np.clip(.68+.80*(L_-.68),.30,.74); Hd=np.zeros((T,T),'f'); Hd[U['y'],U['x']]=DIZ*1; Hd=cv2.GaussianBlur(Hd[q[0],q[1]],(0,0),6); L_=np.where(L_>.56,.56+(L_-.56)*(1-.45*Hd),L_); L_=np.clip(L_+.15*Hd*np.minimum(g_(1.3)-g_(14),0),.05,1); ens=ss_(1.672,1.690,P[:,2])*ss_(-.035,-.010,P[:,1]); He=np.zeros((T,T),'f'); He[U['y'],U['x']]=ens; He=cv2.GaussianBlur(He[q[0],q[1]],(0,0),3); L_=L_*(1-He)+He*np.clip(cv2.GaussianBlur(L_,(0,0),26)*.86,.35,.62); O[...,0]=L_; maske(O); Hk=np.zeros((T,T),'f'); Hk[U['y'],U['x']]=np.maximum(sm_(.585,.55,P[:,2]),sm_(.65,.585,P[:,2])*sm_(-.050,-.022,P[:,1]))*sm_(.40,.44,P[:,2]); Hk=cv2.GaussianBlur(Hk[q[0],q[1]],(0,0),5); O[...,1:]*=1-Hk[...,None]; np.save("td.npy",O)
