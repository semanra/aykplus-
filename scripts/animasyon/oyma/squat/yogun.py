"""yogun.py bas|orta cikti.npz [H=.010] [IT=250] : kalça ve kasığı yoğun kafeste yeniden çözer.
Bölge dışı 63-68 yerinde çivili kalır; leğen ve uyluk kemiği katı; et hacmini korur; zemin ve deri-deri teması derinlik sınırı olmadan çözümün içindedir.
Ortam: BAG=kasık/kalça sertliği..., bkz. E()"""
import os
for _k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ[_k]='1'
import numpy as np,sys,time,scipy.sparse as sp,scipy.sparse.linalg as sla
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from scipy.ndimage import label
import siklastir as SK
from iskel import h3,B3,rij,agir as W_
E=lambda k,v:float(os.environ.get(k,v)); poz,cik=sys.argv[1:3]; H=float(sys.argv[3]) if len(sys.argv)>3 else .010; IT=int(sys.argv[4]) if len(sys.argv)>4 else 250
t0=time.time(); no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
D=np.load("D_0_B.npz")["P"].astype(float); ESK=np.load(f"temel63/B_{poz}.npz")["P"].astype(float); hh=np.load(f"temel63/p_{poz}_h.npy")[0]/1000.
g4=SK.grid[:,::4,::4]; ids,f4=np.unique(SK.four(g4),return_inverse=True); f4=f4.reshape(-1,4); V=D[ids]; Y0=ESK[ids]; n=len(V); T=np.vstack([f4[:,[0,1,2]],f4[:,[0,2,3]]]); hv=np.clip(hh[ids],0,.009)
kolw=W_["klL"]+W_["klR"]+W_["elL"]+W_["elR"]; kolw=kolw[ids]
def normal(P): a=np.cross(P[f4[:,2]]-P[f4[:,0]],P[f4[:,3]]-P[f4[:,1]]); N=np.stack([np.bincount(f4.ravel(),np.repeat(a[:,k],4),n) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)
NV=normal(V); sgn=np.sign(((V-V.mean(0))*NV).sum()); NV*=sgn; Nd=np.load("D_0_B.npz")["N"][ids]; assert (NV*Nd).sum()/n>.8,((NV*Nd).sum()/n)
# serbestlik: 1 = çözülür, 0 = 63-68 yerinde kalır
UST=(E("U0",1.115),E("U1",1.175)); ALT=(E("A0",.735),E("A1",.82))
def serb(p): return sm(ALT[0],ALT[1],p[:,2])*sm(UST[1],UST[0],p[:,2])
R=serb(V)*(kolw<.02)*(np.abs(V[:,0])<.25)
# ---- hücreler
lo=np.array([-np.ceil(.25/H)*H,-.22,ALT[0]-.03]); dim=np.ceil((np.array([.25,.22,UST[1]+.03])-lo)/H).astype(int); cx=[lo[k]+(np.arange(dim[k])+.5)*H+1.3e-5*(k+1) for k in range(3)]
nc=SK.F.max()+1; TT=np.vstack([SK.F[:,[0,1,2]],SK.F[:,[0,2,3]]]); TT=TT[(np.abs(D[TT][:,:,0]).max(1)<.27)&(W_["klL"]+W_["klR"]+W_["elL"]+W_["elR"])[TT].max(1).__lt__(.5)] if 0 else None
Tk=T[(np.abs(V[T][:,:,0]).max(1)<.27)&(kolw[T].max(1)<.5)]; hits=[[[] for _ in range(dim[1])] for _ in range(dim[0])]
for a,b,c in V[Tk]:
    i0,i1=np.searchsorted(cx[0],(min(a[0],b[0],c[0]),max(a[0],b[0],c[0]))); j0,j1=np.searchsorted(cx[1],(min(a[1],b[1],c[1]),max(a[1],b[1],c[1])))
    if i0==i1 or j0==j1: continue
    d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(d)<1e-15: continue
    for i in range(i0,i1):
        for j in range(j0,j1):
            u=((b[1]-c[1])*(cx[0][i]-c[0])+(c[0]-b[0])*(cx[1][j]-c[1]))/d; v=((c[1]-a[1])*(cx[0][i]-c[0])+(a[0]-c[0])*(cx[1][j]-c[1]))/d
            if u>=0 and v>=0 and u+v<=1: hits[i][j].append(u*a[2]+v*b[2]+(1-u-v)*c[2])
ic=np.zeros(dim,bool)
for i in range(dim[0]):
    for j in range(dim[1]):
        s=sorted(hits[i][j])
        for a,b in zip(s[::2],s[1::2]): ic[i,j]|=(cx[2]>a)&(cx[2]<b)
lb,k=label(ic); 
if k>1: sz=np.bincount(lb.ravel()); sz[0]=0; ic=lb==sz.argmax()
idx=np.argwhere(ic); print("hücre",len(idx),"litre",round(len(idx)*H**3*1000,1),round(time.time()-t0,1),"sn")
Kk=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); cor=idx[:,None]+Kk[None]
# iki bacak ve iki kaba et arası: orta düzlemin iki yanı, yalnız arada deri varsa ayrı düğüm
ax=np.abs(V[:,0]); ZK=V[(ax<.004)&(V[:,2]>.7)&(V[:,2]<1.0),2].min()+.004; z_=lo[2]+cor[...,2]*H; y_=lo[1]+cor[...,1]*H; q=(ax<.02)&(V[:,1]>.03)&(V[:,2]>.80)&(V[:,2]<1.12); yar=cKDTree(V[q][:,1:]*[1,1]); cl=V[(ax<.003)&(V[:,1]>.0)&(V[:,2]>ZK-.01)&(V[:,2]<1.10)]
o=np.argsort(cl[:,2]); ycl=np.interp(z_,cl[o,2],cl[o,1]) # yarığın dibi (y)
yan_=np.where((z_<ZK-.004-.5*H)|((z_<1.05)&(y_>ycl-.002)),np.sign(cx[0][idx[:,0]])[:,None],0).astype(np.int64); key=(yan_+1)*10**12+cor[...,0]*10**8+cor[...,1]*10**4+cor[...,2]
u,inv=np.unique(key,return_inverse=True); hexn=inv.reshape(-1,8); N=len(u); u_=u%10**12; X=lo+np.stack([u_//10**8,(u_//10**4)%10**4,u_%10**4],1)*H
A5=np.array([[0,1,2,5],[0,2,3,7],[0,5,7,4],[2,7,5,6],[0,2,7,5]]); B5=np.array([[1,0,4,3],[1,2,3,6],[1,6,4,5],[3,4,6,7],[1,3,4,6]]); par=idx.sum(1)%2
tets=np.vstack([hexn[par==0][:,A5].reshape(-1,4),hexn[par==1][:,B5].reshape(-1,4)]); Ed=lambda P:np.stack([P[tets[:,k]]-P[tets[:,0]] for k in(1,2,3)],2)
sw=np.linalg.det(Ed(X))<0; tets[sw]=tets[sw][:,[0,2,1,3]]; Di=np.linalg.inv(Ed(X)); vol=np.linalg.det(Ed(X))/6; m=len(tets)
g=np.zeros((m,3,4)); g[:,:,1:]=np.transpose(Di,(0,2,1)); g[:,:,0]=-g[:,:,1:].sum(2); G=sp.csr_matrix((g.reshape(-1),(np.repeat(np.arange(m*3),4),np.repeat(tets,3,axis=0).reshape(-1))),shape=(m*3,N))
# ---- deri gömme
al=np.flatnonzero((V[:,2]>lo[2]+.012)&(V[:,2]<UST[1]+.018)&(np.abs(V[:,0])<.25)&(kolw<.3)); hc=X[hexn].mean(1); icn=V[al]-NV[al]*H*.5; ih=np.zeros(len(al),int); yan=np.where((V[al,2]<1.05)&((V[al,2]<ZK)|(V[al,1]>.03))&(np.abs(V[al,0])>.0008),np.sign(V[al,0]),0)
for s in(-1,0,1): h_=np.flatnonzero(hc[:,0]*s>=0) if s else np.arange(len(hc)); q=yan==s; ih[q]=h_[cKDTree(hc[h_]).query(icn[q])[1]]
r=(V[al]-X[hexn[ih,0]])/H; wt=np.stack([np.prod(np.where(Kk[k],r,1-r),1) for k in range(8)],1); S=sp.csr_matrix((wt.reshape(-1),(np.repeat(np.arange(len(al)),8),hexn[ih].reshape(-1))),shape=(len(al),N)); Ra=R[al]
print("düğüm",N,"dörtyüzlü",m,"deri",len(al),"en uzak gömme",abs(r-.5).max().round(2))
# ---- kemikler
M=np.load({"bas":"p12.npz","orta":"p_orta.npz"}.get(poz,f"p_{poz}.npz"))["M"][-1]; ind={"bas":.053,"orta":.048}.get(poz,0)+E("IN",0); ap=lambda b,v:v@M[B3.index(b)][:3,:3].T+M[B3.index(b)][:3,3]; bagw=np.zeros(N); hed=np.zeros((N,3)); kmk=np.zeros(N,int)
def seg(p,a,b): d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return no(p-(a+t[:,None]*d))
def bag(ww,P_,kk=0): q=ww>bagw; kmk[q]=kk; bagw[q]=ww[q]; hed[q]=P_[q]
kap=lambda d,r:np.where(d<r,1.,np.exp(-((d-r)/(.5*H))**2)); KEM=E("KEM",30.); Pl=ap("root",X)-[0,0,ind]; YK=np.array([0,0,.033]); bil={}
from scipy.spatial.transform import Rotation as Ro
kay={"bas":{"L":(.063-.063,0),"R":(0,0)},"orta":{"L":(0,0),"R":(0,0)}}
log=open(f"c/z_{poz}.log",encoding="utf8").read()
for s,k in(("L",1),("R",-1)):
    hc_,kc=h3[B3.index("upperleg01."+s)],h3[B3.index("lowerleg01."+s)]; ky=sum((np.array([float(q) for q in l.split("[")[1].split("]")[0].split()]) for l in log.splitlines() if l.startswith(s+" diz/el")),np.zeros(3))/1000
    Hh=ap("root",hc_[None])[0]-[0,0,ind]; Kn=ap("lowerleg01."+s,kc[None])[0]+ky; q=np.flatnonzero((D[:,2]<.76)&(D[:,2]>.66)&(D[:,0]*k>0)&(np.abs(D[:,0])<.25))[::7]; Ru,_=rij(D[q],ESK[q])
    a=Ru@(kc-hc_); a/=no(a); b=(Kn-Hh)/no(Kn-Hh); v=np.cross(a,b); Rf=Ro.from_rotvec(v/max(no(v),1e-9)*np.arcsin(min(no(v),1))).as_matrix()@Ru; Pf=(X-hc_)@Rf.T+Hh
    bag(KEM*kap(seg(X,hc_,hc_+(kc-hc_)*E('SAF',.55)),.013),Pf,k); bag(KEM*kap(seg(X,hc_+np.array([k*.030,.008,-.01]),hc_+np.array([k*.03,.005,-.055])),.014),Pf,k); bag(KEM*kap(no(X-hc_),.018),Pf,k); bil[s]=(Hh,Kn,Rf)
    print(s,"kalça yerden",round(1000*(Hh[2]-.018)),"uyluk eğikliği derece",np.degrees(np.arcsin(min(no(v),1))).round())
leg=lambda a,b,r,c=1:bag(c*KEM*kap(seg(X,np.array(a)+YK,np.array(b)+YK),r),Pl)
for k in(1,-1): leg((k*.03,.045,1.03),(k*.105,.005,1.085),.018); leg((k*.05,.045,1.0),(k*.05,.045,.958),.013); leg((0,.05,1.0),(0,.055,1.08),.016); E('PUB',1) and leg((k*.02,-.055,.985),(k*.075,-.045,1.04),.010)
E('TAB',0) and leg((0,-.055,.975),(0,.045,.955),E('TAB',0),.5)   # leğen tabanı
# ---- başlangıç: eski derinin içe yayılmış yer değiştirmesi (harmonik)
wS=E("WS",.2); wV=E("WV",3.); wC=E("WC",.35); vn=vol/vol.mean(); B1=G.T@sp.diags(np.repeat(vn,3))@G*H*H
cv=np.where(Ra<.999,40*(1-Ra)**2,0)
# kasık içi rehberi: REH="ağırlık,xiç,yarka,zalt,züst" ; hedef = 63-68 (REHF dosyası varsa o)
Yh=np.load(os.environ["REHF"])["Y"] if os.environ.get("REHF") else Y0
if os.environ.get("REH"):
    g0,gx,gy,g1_,g2_=[float(q) for q in os.environ["REH"].split(",")]; VA=V[al]; gw_=sm(gx+.05,gx,np.abs(VA[:,0]))*sm(gy+.05,gy,VA[:,1])*sm(g1_-.05,g1_,VA[:,2])*sm(g2_+.03,g2_,VA[:,2]); cv=np.maximum(cv,g0*gw_); print("rehberli deri",int((gw_>.5).sum()))
bk=sm(.90,.99,V[al,2])
# yol: leğen baştan son yerinde, uyluk ayaktaki duruştan kalça merkezi etrafında adım adım döner; bölge sınırı kendi kemiğiyle gider
Rp=M[B3.index("root")][:3,:3]; tp=M[B3.index("root")][:3,3]-[0,0,ind]; kv_=np.where(V[al,2]<.99,np.sign(V[al,0]),0).astype(int)
def donme(Rf,k,t):   # önce bacağı kaldır (salınım), sonra kendi ekseninde çevir: doğrudan ara dönüş uyluğu öbür bacağın içinden geçiriyordu
    if not E("SAL",1): return Ro.from_rotvec(t*Ro.from_matrix(Rf@Rp.T).as_rotvec()).as_matrix()@Rp
    hc_=h3[B3.index("upperleg01."+("L" if k>0 else "R"))]; kc=h3[B3.index("lowerleg01."+("L" if k>0 else "R"))]; d0=(kc-hc_)/no(kc-hc_); Q=Rp.T@Rf; d1=Q@d0; c=np.cross(d0,d1); sw_=c/no(c)*np.arctan2(no(c),d0@d1); Sw=Ro.from_rotvec(sw_).as_matrix(); tw_=Ro.from_matrix(Sw.T@Q).as_rotvec()
    if t==1. and 0: print("   salınım",np.degrees(no(sw_)).round(),"burulma",np.degrees(tw_@d0).round())
    return Rp@Ro.from_rotvec(sw_*min(1,t*1.25)).as_matrix()@Ro.from_rotvec(tw_*t).as_matrix()
def yol(t):
    he=X@Rp.T+tp; Yt=np.zeros((len(al),3)); q0=V[al]; q1=(Yh[al]-tp)@Rp; Yt=(q0+(q1-q0)*t)@Rp.T+tp
    for s,k in(("L",1),("R",-1)):
        Hh,Kn,Rf=bil[s]; hc_=h3[B3.index("upperleg01."+s)]; Rt=donme(Rf,k,t); m_=kmk==k; he[m_]=(X[m_]-hc_)@Rt.T+Hh; m_=kv_==k; a0=V[al[m_]]-hc_; a1=(Yh[al[m_]]-Hh)@Rf; Yt[m_]=bk[m_][:,None]*Yt[m_]+(1-bk[m_])[:,None]*((a0+(a1-a0)*t)@Rt.T+Hh)
    return he,Yt
x=X@Rp.T+tp; he,Yt=yol(1.); print("yol sonu denetimi mm",(1000*no(he-hed)[bagw>1].max()).round(3),(1000*no(Yt-Y0[al])[R[al]<.01].max()).round(3))
alan=np.zeros(n); fa=no(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]))/6; [np.add.at(alan,T[:,k],fa) for k in range(3)]; aa=alan[al]/alan[al].mean()
KB=E("KB",60.); BET=E("BET",.8); WT=E("WT",12.)   # deri eğilme sertliği, dinlenme eğriliğinin payı, temas ağırlığı
kom=np.r_[f4[:,[0,1]],f4[:,[1,2]],f4[:,[2,3]],f4[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; der=np.bincount(kom[:,0],minlength=n); LP=sp.csr_matrix((1/der[kom[:,0]],(kom[:,0],kom[:,1])),shape=(n,n))-sp.eye(n,format="csr")
yer=np.full(n,-1); yer[al]=np.arange(len(al)); tamk=np.ones(n,bool); tamk[kom[yer[kom[:,1]]<0,0]]=0; bi_=np.flatnonzero(tamk[al]); LS=(LP.tocsr()[al[bi_]][:,al]@S).tocsr(); VD=np.load(os.environ['REHF'])['VD'] if os.environ.get('REHF') else V; LV=(LP@VD)[al[bi_]]; ek=kom[(yer[kom[:,0]]>=0)&(yer[kom[:,1]]>=0)]; ek=np.c_[yer[ek[:,0]],yer[ek[:,1]]]; eV=V[al][ek[:,1]]-V[al][ek[:,0]]; kbv=KB*np.ones(len(bi_)); LSt=(LS.T@sp.diags(kbv)).tocsr()
# uyluk üstünde (yön: YUV="sol|sağ|iki") dinlenme eğriliği az tutulur: burulma bandı yuvarlanır
VB=V[al[bi_]]; yy_=os.environ.get("YUV",""); mb=sm(.76,.80,VB[:,2])*sm(1.0,.95,VB[:,2])*({"sol":VB[:,0]>0,"iki":np.ones(len(VB),bool)}.get(yy_,np.zeros(len(VB),bool))); BTV=BET*(1-mb*(1-E("YB",.35))); kbv=kbv*(1+mb*E("YK",2.)); mk=sm(E("KX",.075)+.03,E("KX",.075),np.abs(VB[:,0]))*sm(.07,.03,VB[:,1])*sm(.82,.87,VB[:,2])*sm(1.03,.99,VB[:,2]); BTV=BTV*(1-mk*(1-E("KBT",1.))); kbv=kbv*(1+mk*E("KK",0.)); LSt=(LS.T@sp.diags(kbv)).tocsr()
def donus(s):
    e_=s[ek[:,1]]-s[ek[:,0]]; C=np.stack([np.bincount(ek[:,0],eV[:,i]*e_[:,j],len(al)) for i in range(3) for j in range(3)],1).reshape(-1,3,3); NR=NV[al]; Nn_=normal(tam(x))[al]*sgn; C+=np.einsum('i,ij,ik->ijk',1e-5*np.ones(len(al)),NR,Nn_)
    U,_,Vt=np.linalg.svd(C); dd=np.sign(np.linalg.det(U)*np.linalg.det(Vt)); Vt[:,2]*=dd[:,None]; return np.transpose(U@Vt,(0,2,1))
AS=G.T@sp.diags(np.repeat(vn*(wS+wV),3))@G*H*H+sp.diags(bagw)+LS.T@sp.diags(kbv)@LS; tem=np.zeros(len(al))
def carp():
    global lu,cS; cS=(wC+WT*tem)*aa; lu=sla.splu((AS+S.T@sp.diags(cS+cv)@S).tocsc(),permc_spec="MMD_AT_PLUS_A",diag_pivot_thresh=0,options=dict(SymmetricMode=True))
carp(); print("çarpan",round(time.time()-t0,1),"sn")
Gt=G.T.tocsr()
# büyüme alanı: "x,y,z,r,J;..." (dinlenme yeri, iki yana aynalı): J>1 dolgun, J<1 azalır
JH=np.ones(m); mc=X[tets].mean(1)
for p_ in os.environ.get("BUY","").split(";"):
    if p_: v_=[float(q) for q in p_.split(",")]; dd_=np.sqrt((np.abs(mc[:,0])-v_[0])**2+(mc[:,1]-v_[1])**2+(mc[:,2]-v_[2])**2); JH*=v_[4]**np.exp(-(dd_/v_[3])**2)
print("büyüme",JH.min().round(2),JH.max().round(2))
def kutupsal(a_):
    Fm,J_=a_
    U,s,Vt=np.linalg.svd(Fm); d=np.sign(np.linalg.det(U)*np.linalg.det(Vt)); s[:,2]*=d; U[:,:,2]*=d[:,None]; y=np.maximum(s,.15).copy()
    for _ in range(4): c=y.prod(1)-J_; gr=np.stack([y[:,1]*y[:,2],y[:,0]*y[:,2],y[:,0]*y[:,1]],1); lam=((gr*(y-s)).sum(1)-c)/((gr**2).sum(1)+1e-9); y=np.maximum(s+gr*lam[:,None],.12)
    return wS*(U@Vt)*np.cbrt(J_)[:,None,None]+wV*((U*y[:,None,:])@Vt)
HV=ThreadPoolExecutor(10); kut=lambda F_:np.concatenate(list(HV.map(kutupsal,zip(np.array_split(F_,40),JP))))
JP=np.array_split(JH,40)
# ---- temas: yalnız deri; iki yan da hareketliyse yarı yarıya
ZEM=.0182; hr=np.flatnonzero((V[:,2]>.10)&(V[:,2]<1.35)); YAK=E("YAK",.05); yer=np.full(n,-1); yer[al]=np.arange(len(al))
ub=np.where(V[:,2]<E('UB',.93),np.sign(V[:,0]),0)
def temas(Y,Nn):
    d,k=cKDTree(Y[hr]).query(Y[al],k=40,distance_upper_bound=YAK,workers=10); ok=k<len(hr); j=hr[np.where(ok,k,0)]; rd=no(V[j]-V[al][:,None]); uz=ok&~((ub[j]==ub[al][:,None])&(ub[j]!=0)&(V[j][:,:,2]>.55))&(rd>.028)&(rd>2.2*d)&((Nn[j]*Nn[al][:,None]).sum(2)<-.1); va=uz.any(1); il=np.argmax(uz,1); jj=j[np.arange(len(al)),il]; dv=Y[al]-Y[jj]; g_=(dv*Nn[jj]).sum(1); va&=no(dv-g_[:,None]*Nn[jj])<.7*np.abs(g_)+.005; return va,jj,g_
def tam(x): Y=Y0.copy(); s=S@x; Y[al]=Y0[al]+(s-Y0[al])*(R[al]>0)[:,None]; return Y
hz=hv[al]; AD=int(E("AD",24)); IC=int(E("IC",10)); top_=AD*IC+IT; xo=x.copy(); w_=1.; it=-1; hepsi=hr; sabit=np.setdiff1d(hr,al)
for adim in range(AD+1):
    t=min(1.,(adim+1)/AD); he,Yt=yol(t); son=adim==AD; hr=hepsi if son else al; ksay=0
    # yeni adıma: bölge hedefiyle birlikte taşı (uyluk düğümleri dönüşle)
    if adim>0 and not son: x=x+(lu.solve(bagw[:,None]*(he-heo)+S.T@(cv[:,None]*(Yt-Yto))))
    heo,Yto=he,Yt
    for ii_ in range(IT if son else IC):
        it+=1; F_=(G@x).reshape(m,3,3); P_=kut(F_); rhs=Gt@(np.repeat(vn,3)[:,None]*P_.reshape(-1,3))*H*H+bagw[:,None]*he
        s=S@x
        if son: Y=tam(x); s=Y[al]
        else: Y=Y0.copy(); Y[al]=s
        Nn=normal(Y)*sgn; hf=s.copy()
        if it%2==0: va,jj,g_=temas(Y,Nn)
        else: g_=((Y[al]-Y[jj])*Nn[jj]).sum(1)
        b_=va&(g_<.0008); pay=np.where(R[jj]>.3,.5,1.); hf[b_]+=Nn[jj[b_]]*((.0008-g_[b_])*pay[b_]*1.2)[:,None]
        # zemin: yolun sonunda yükselir
        yz=ZEM-.10*np.clip((1-t)/.35,0,1) if t>.65 else -9.; t_=yz+hz*np.clip(-Nn[al][:,2],0,1); q=(hf[:,2]<t_)&(Ra>0); hf[q,2]=t_[q]+.15*(t_[q]-hf[q,2])
        RV=np.einsum('ijk,ik->ij',donus(s)[bi_],LV); rhs+=LSt@(BTV[:,None]*RV)
        if it%IC==IC//2 and (not son or ii_<IT-20): tem=(b_|q).astype(float); carp(); ksay=0
        rhs+=S.T@(cS[:,None]*hf+cv[:,None]*Yt); y=lu.solve(rhs); ksay+=1
        rho=E("RHO",.9); w_=1. if ksay<4 or not son else (2/(2-rho**2) if ksay==4 else 4/(4-rho**2*w_)); xn=xo+w_*(y-xo) if (ksay>=4 and son) else y; xo=x; dx=no(xn-x); x=xn
    if adim%4==3 or son or 1000*dx.max()>30: J=np.linalg.det((G@x).reshape(m,3,3)); print("adım",adim,"t %.2f"%t,"son hareket mm %.3f / %.2f"%(1000*np.median(dx),1000*dx.max()),"ters",int((J<=0).sum()),"hacim",round((J*vol).sum()/vol.sum(),3),"zemin altı mm",round(1000*(yz-s[Ra>0,2].min()),1),"değen",int(q.sum()),"iç içe",int((va&(g_<-.002)&(Ra>.3)).sum()),"derin",round(-1000*g_[va&(Ra>.3)].min(),1) if va.any() else 0,round(time.time()-t0),"sn",flush=True)
Y=tam(x)
if os.environ.get('REH'): gt=np.clip(gw_*1.3,0,1)[:,None]; print('rehbere uzaklık mm',np.percentile(1000*no(Y[al]-Yh[al])[gw_>.5],[50,90,99]).round(1)); Y[al]=Y[al]+gt*(Yh[al]-Y[al])*(R[al]>0)[:,None]
np.savez(cik,ids=ids,u=(Y-Y0)*(R>0)[:,None],Y=Y,R=R,x=x,f4=f4); J=np.linalg.det((G@x).reshape(m,3,3)); q=J<=0; mq=mc[q]; mq[:,0]=np.abs(mq[:,0]); hs,ed=np.histogramdd(mq,bins=[np.arange(0,.26,.04),np.arange(-.2,.21,.05),np.arange(.7,1.2,.05)]); o=np.argsort(-hs.ravel())[:6]; print("ters yer",[(int(hs.ravel()[i]),*[ed[k][q_].round(2) for k,q_ in enumerate(np.unravel_index(i,hs.shape))]) for i in o]); q=va&(g_<-.004)&(Ra>.3); mq=V[al[q]]; mq[:,0]=np.abs(mq[:,0]); hs,ed=np.histogramdd(mq,bins=ed); o=np.argsort(-hs.ravel())[:6]; print("iç içe yer",[(int(hs.ravel()[i]),*[ed[k][q_].round(2) for k,q_ in enumerate(np.unravel_index(i,hs.shape))]) for i in o]); print("bitti; en çok kayma mm",(1000*no(Y-Y0).max()).round(1),"kemik hatası mm",np.percentile(1000*no(x-hed)[bagw>.8*KEM],[50,99]).round(1))
