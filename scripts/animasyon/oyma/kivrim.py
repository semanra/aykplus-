"""python kivrim.py durus.npz cikti.npz cikti_onek yuzey_onek : diz arkası, kasık, karın-uyluk ve koltuk altında iç içe geçmeyi açar, sıkışan yeri gevşetir (denetim ağında, yani geniş ve yumuşak), orada oymayı ve çizgiyi hafifletir, zemine oturtur. Çıktı: durus + onek_h.npy + onek_katman.npz"""
import numpy as np,sys
from scipy.spatial import cKDTree
import siklastir as SK
D=np.load("D_0_B.npz")["P"].astype(float); Q=np.load("B_din.npz")["Q"]; F=np.load("govde2.npz",allow_pickle=True)["faces"]; K=np.load(sys.argv[1]); P=K["P"].astype(float); n=len(P); m=F.max()+1; C=D[:m]
no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); x,y,z=D.T; cx,cy,cz=C.T
kom=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; der=np.bincount(kom[:,0],minlength=m)
def lap(v): v2=v.reshape(m,-1); return (np.stack([np.bincount(kom[:,0],c,m) for c in v2[kom[:,1]].T],1)/der[:,None]).reshape(v.shape)
def yum(v,k):
    for _ in range(k): v=.5*v+.5*lap(v)
    return v
def sik(v): return SK.subdiv(v.astype("f4")).astype(float) if v.ndim==2 else SK.subdiv(np.c_[v,v,v].astype("f4"))[:,0].astype(float)
def normal(X): a=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),n) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)
sgn=np.sign((normal(P)*K["N"]).sum()); bol=((cz>.40)&(cz<1.30)&(abs(cx)<.27))|((cz>1.20)&(cz<1.50)&(abs(cx)>.10)&(abs(cx)<.34)); bol=yum(bol.astype(float),3)
alt=np.flatnonzero((z>.10)&(z<1.5)&(abs(x)<.36))[::6]; tc=cKDTree(C)
for tur in range(12):
    N=normal(P)*sgn; d_,k_=cKDTree(P[alt]).query(P[alt],k=24,distance_upper_bound=.03,workers=-1); ok=k_<len(alt); kk=np.where(ok,k_,0); uz=ok&(no(D[alt][kk]-D[alt][:,None])>.07)&((N[alt][kk]*N[alt][:,None]).sum(2)<0); va=uz.any(1); il=np.argmax(uz,1); jj=alt[kk[np.arange(len(alt)),il]]; g=((P[alt]-P[jj])*N[jj]).sum(1); b=va&(g<.001)
    print("tur",tur,"iç içe",int((va&(g<-.002)).sum()*6),"derin mm",round(-1000*g[b].min(),1) if b.any() else 0)
    if (va&(g<-.002)).sum()<15: break
    it=N[jj[b]]*(.0015-g[b])[:,None]*.95; dd,ii=tc.query(D[alt[b]],k=8,distance_upper_bound=.045); w=np.where(np.isfinite(dd),np.exp(-(np.where(np.isfinite(dd),dd,1)/.016)**2),0); ii=np.where(ii<m,ii,0)
    top=np.zeros((m,3)); ag=np.zeros(m); [np.add.at(top[:,k],ii.ravel(),(w*it[:,k:k+1]).ravel()) for k in range(3)]; np.add.at(ag,ii.ravel(),w.ravel()); u=top/np.maximum(ag,1e-6)[:,None]*np.clip(ag,0,1)[:,None]; P+=sik(yum(u,2)*bol[:,None])
# sıkışan yer: denetim ağında gevşet
top_=lambda X,Y_,Z_,c,r_:np.exp(-(((np.abs(X)-c[0])**2+(Y_-c[1])**2+(Z_-c[2])**2)/r_**2))
ORTA="orta" in sys.argv[1]; ONK=(.092,-.125,1.06); DIS=(.165,-.04,1.02)   # oturunca kıvrılan yerler: ön kasık, kalçanın dış yanı
kl=no(P[:m][kom[:,0]]-P[:m][kom[:,1]])/np.maximum(no(C[kom[:,0]]-C[kom[:,1]]),1e-6); r=np.full(m,9.); np.minimum.at(r,kom[:,0],kl); w=yum(sm(.78,.40,r)*bol,3); w=np.clip(w*1.4+.7*top_(cx,cy,cz,ONK,.045)+(1.1*top_(cx,cy,cz,DIS,.05) if ORTA else 0),0,1); X=P[:m].copy(); L0=lap(C)-C
for _ in range(int(sys.argv[5]) if len(sys.argv)>5 else 24): X+=.5*w[:,None]*(lap(X)-X)
u=X-P[:m]; P+=sik(u); print("gevşetme mm",round(1000*no(u).max(),1),"köşe",int((no(u)>.003).sum()))
for sg in(1,-1):   # gevşetme kaba eti yukarı çektiyse yeniden otursun
    for ya,yb,ta,tb in((.045,.080,-.02,.05),(.080,.105,.03,.095)):
        al=(y>ya)&(y<yb)&(z>.86)&(z<1.0)&(x*sg>.015)&(np.abs(x)<.16); gg=np.clip(P[al,2].min()-.0175,0,.045); P[:,2]-=1.1*gg*sm(1.08,.94,z)*sm(.80,.88,z)*sm(ta,tb,y)*sm(-.01,.03,x*sg)*sm(.22,.13,x*sg); print("oturma",sg,round(1000*gg))
t=.018+.007; q=P[:,2]; b=q<t; P[b,2]=t-.007*(1-np.exp((q[b]-t)/.007)); N=normal(P)*sgn; np.savez(sys.argv[2],P=P.astype("f4"),N=N.astype("f4"))
kl=no(P[:m][kom[:,0]]-P[:m][kom[:,1]])/np.maximum(no(C[kom[:,0]]-C[kom[:,1]]),1e-6); r=np.full(m,9.); np.minimum.at(r,kom[:,0],kl); s=np.clip(sik(np.clip(yum(sm(.92,.50,r)*bol,3)*1.25,0,1))+.9*top_(x,y,z,ONK,.050)+(.7*top_(x,y,z,DIS,.05) if ORTA else 0),0,1)
h=np.load(sys.argv[4]+"_h.npy"); np.save(sys.argv[3]+"_h.npy",(h*(1-.80*s)).astype("f4")); k=dict(np.load(sys.argv[4]+"_katman.npz")); k["YS"]=np.maximum(k["YS"],(.75*s).astype("f4"))
for a in("YG0","YG1","YG2"): k[a]=(k[a]*(1-.5*s)).astype("f4")
np.savez(sys.argv[3]+"_katman.npz",**k)
