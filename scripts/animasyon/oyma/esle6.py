"""python esle6.py e7.npz p7.npz cikti.npz noktalar.json [n x: tur] : yüzey noktalarını 6 numaradaki yerlerine çeker (yumuşak, kameraya paralel), zemine bastırır"""
import sys,json,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
G=np.load("govde2.npz",allow_pickle=True); F=G["faces"]; V0=G["co"].astype(float); Z=np.load(sys.argv[1]); V=Z["V"][-1].astype(float); f,el,d,hz=np.load(sys.argv[2])["kam"]; N=json.load(open(sys.argv[4]))
T=np.array([0,0,hz]); c=T+d*np.array([0,-np.cos(el),np.sin(el)]); fw=(T-c)/d; r=np.array([1.,0,0]); u=np.cross(r,fw); q=V-c; z=q@fw; X=np.stack([640+f*(q@r)/z,360-f*(q@u)/z],1); n=len(V)
tri=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); A,B_,C=X[tri[:,0]],X[tri[:,1]],X[tri[:,2]]; den=(B_[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B_[:,1]-A[:,1]); den=np.where(abs(den)<1e-9,1e-9,den)
sat,hed,ag=[],[],[]
def ekle(i,w,h,k): sat.append((i,w)); hed.append(h); ag.append(k)
for a,b,k in N["piksel"]:
    a=np.array(a,float); v=((a[0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(a[1]-A[:,1]))/den; w=((B_[:,0]-A[:,0])*(a[1]-A[:,1])-(a[0]-A[:,0])*(B_[:,1]-A[:,1]))/den; ic=(v>=0)&(w>=0)&(v+w<=1)
    if ic.any(): j=np.where(ic)[0]; zz=(1-v[j]-w[j])*z[tri[j,0]]+v[j]*z[tri[j,1]]+w[j]*z[tri[j,2]]; j=j[np.argmin(zz)]; ekle(tri[j],np.array([1-v[j]-w[j],v[j],w[j]]),np.array(b,float),k)
    else:
        e=np.linalg.norm(X-a,axis=1); j=np.argmin(e+(z-z.min())*4); print("dış",a,e[j].round(1)); ekle(np.array([j]),np.array([1.]),X[j]+np.array(b,float)-a,k)
for a,b,k in N["dinlenme"]: j=np.argmin(np.linalg.norm(V0-np.array(a),axis=1)); ekle(np.array([j]),np.array([1.]),np.array(b,float),k); print("iç nokta",a,X[j].round(0),"->",b)
E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); L0=np.linalg.norm(V0[E[:,0]]-V0[E[:,1]],axis=1); W=sp.coo_matrix((np.r_[1/L0,1/L0],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); W.data=np.minimum(W.data,1e4)
D=np.asarray(W.sum(1)).ravel(); L=sp.identity(n)-sp.diags(1/D)@W; ol=np.zeros(n); np.add.at(ol,E.ravel(),np.r_[L0,L0].reshape(2,-1).T.ravel()); ol/=np.bincount(E.ravel(),minlength=n); Lb=sp.diags(.02/ol)@L   # ağ sıklığından bağımsız
S=sp.coo_matrix((np.concatenate([w for _,w in sat]),(np.repeat(np.arange(len(sat)),[len(i) for i,_ in sat]),np.concatenate([i for i,_ in sat]))),(len(sat),n)).tocsr(); K=np.array(ag,float)
fark=np.array(hed)-S@X; dz=S@z; b=np.stack([fark[:,0]/f*dz,-fark[:,1]/f*dz],1)
kap=float(sys.argv[5]) if len(sys.argv)>5 else 3.; M=(kap*(Lb.T@Lb)+.002*(L.T@L)+1e-5*sp.identity(n)+S.T@sp.diags(K**2*.02)@S).tocsc(); s=sl.splu(M); dd=s.solve(np.asarray(S.T@(K[:,None]**2*.02*b)))
print("nokta",len(K),"önce %.1f px, sonra %.1f px"%(np.linalg.norm(fark,axis=1).mean(),np.linalg.norm((S@dd-b)/dz[:,None]*f,axis=1).mean()),"en çok kayma %.0f mm"%(np.linalg.norm(dd,axis=1).max()*1000)); h=np.linalg.norm((S@dd-b)/dz[:,None]*f,axis=1); print("kötü",[(N["piksel"]+N["dinlenme"])[i][0] for i in np.argsort(-h)[:6]],np.sort(-h)[:6].round(1))
Y=V+dd[:,:1]*r+dd[:,1:]*u
# kıvrımda ezilen yeri gevşet
Lk=lambda X:np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)/L0; Wu=sp.diags(1/np.asarray((W>0).sum(1)).ravel())@(W>0).astype(float)
for _ in range(25): e=Lk(Y); s_=np.ones(n)*9; np.minimum.at(s_,E[:,0],e); np.minimum.at(s_,E[:,1],e); g=np.clip((.5-s_)/.25,0,1)*(V0[:,2]>.55)*(V0[:,2]<1.05); g=Wu@g; Y=Y+(.5*g)[:,None]*(Wu@Y-Y)
# zemine oturtma en sonda: kaldir.py
np.savez(sys.argv[3],V=Y[None].astype("f4"))
