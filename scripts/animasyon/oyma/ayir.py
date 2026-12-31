"""ayir.py girdi.npz cikti.npz [YUM=30] [PAY_mm=1.0] : dizler yukarıda, karın altı ile uyluk içini yalnız iç içe geçtikleri yerde ayırır, sonra kat ağzını yumuşatır. Bölge dışı aynı."""
import numpy as np,sys,os; from scipy.spatial import cKDTree
import siklastir as SK; from uygula import yay
YUM=int(sys.argv[3]) if len(sys.argv)>3 else 30; PAY=(float(sys.argv[4]) if len(sys.argv)>4 else 1.)/1000; RI,RO=float(os.environ.get("RI",.022)),float(os.environ.get("RO",.055))
no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
D=np.load("D_0_B.npz")["P"].astype(float); K=np.load(sys.argv[1]); P=K["P"].astype(float); mi=np.load("ayna.npy"); Q=SK.Q
f4=SK.four(SK.grid[:,::4,::4]); ids,g=np.unique(f4,return_inverse=True); g=g.reshape(-1,4); V=D[ids]; X0=P[ids]; n=len(ids)
kom=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,3]],g[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; der=np.bincount(kom[:,0],minlength=n)
def nor(X): a=np.cross(X[g[:,2]]-X[g[:,0]],X[g[:,3]]-X[g[:,1]]); N=np.stack([np.bincount(g.ravel(),np.repeat(a[:,k],4),n) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)
isr=np.sign((nor(X0)*K["N"][ids]).sum()); ort=lambda Y:np.stack([np.bincount(kom[:,0],c,n) for c in Y[kom[:,1]].T],1)/der[:,None]
B=np.flatnonzero((V[:,2]>.74)&(V[:,2]<1.12)&(abs(V[:,0])<.2)&(X0[:,2]>.05)&(X0[:,2]<.30)&(X0[:,1]<-.02)&(abs(X0[:,0])<.14))
def temas(X,pay,R=.045):
    N=nor(X)*isr; d,k=cKDTree(X[B]).query(X[B],k=40,distance_upper_bound=R,workers=6); ok=k<len(B); j=B[np.where(ok,k,0)]; rd=no(V[j]-V[B][:,None]); uz=ok&(rd>.03)&(rd>2.*d)&((N[j]*N[B][:,None]).sum(2)<-.1); va=uz.any(1); jj=j[np.arange(len(B)),np.argmax(uz,1)]; dv=X[B]-X[jj]; ge=(dv*N[jj]).sum(1); va&=no(dv-ge[:,None]*N[jj])<.7*abs(ge)+.005; va&=ge<pay
    return B[va],jj[va],ge[va],N
i,j,ge,_=temas(X0,-.001); print("başta iç içe",len(i),"en derin mm",round(-1000*ge.min(),1),"yerleri x,y,z cm",np.round(100*X0[i].mean(0),1),"yayılım",np.round(100*X0[i].std(0),1))
d,_=cKDTree(X0[i]).query(X0); w=sm(RO,RI,d)*(V[:,2]>.72)*(V[:,2]<1.14)*(X0[:,2]>.045); w[~np.isin(np.arange(n),B)]*=(d<RO)[~np.isin(np.arange(n),B)]; w*=(abs(V[:,0])<.2); X=X0.copy()
es=lambda U:U   # (figür dizler yukarıda simetrik; sonunda aynayla ortalanır)
for t in range(160):   # 1) ayır: itme alanını yüzeye yay
    i,j,ge,N=temas(X,PAY)
    if len(i)==0: break
    F=np.zeros((n,3)); c=np.zeros(n); it=(PAY-ge)[:,None]*N[j]*.5; np.add.at(F,i,it); np.add.at(c,i,1); np.add.at(F,j,-it); np.add.at(c,j,1); F/=np.maximum(c,1)[:,None]; m=(c>0).astype(float); G,M=F.copy(),m.copy()
    for _ in range(6): G=.3*G+.7*ort(G); M=.3*M+.7*np.bincount(kom[:,0],M[kom[:,1]],n)/der
    X+=.5*w[:,None]*(G/np.maximum(M,.25)[:,None])
print("ayırma turu",t+1,"kalan",len(i),"en derin mm",round(1000*-(ge.min() if len(i) else 0),1),"en çok kayma mm",round(1000*no(X-X0).max(),1))
for t in range(YUM):   # 2) yumuşat (kat ağzı), teması koru
    X+=.5*w[:,None]*(ort(X)-X)
    i,j,ge,N=temas(X,PAY*.5)
    if len(i): F=np.zeros((n,3)); c=np.zeros(n); it=(PAY*.5-ge)[:,None]*N[j]*.5; np.add.at(F,i,it); np.add.at(c,i,1); np.add.at(F,j,-it); np.add.at(c,j,1); X+=.7*w[:,None]*F/np.maximum(c,1)[:,None]
U=X-X0; tam=yay(U.astype("f4"),ids); tam=.5*(tam+tam[mi]*[-1,1,1]); m=no(tam)>1e-6; O=P+tam*m[:,None]
a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),len(O)) for k in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); ay=np.zeros(len(O),bool); ay[Q[m[Q].any(1)].ravel()]=1; N=np.where(ay[:,None],N,K["N"]); np.savez(sys.argv[2],P=O.astype("f4"),N=N.astype("f4"))
i,j,ge,_=temas(O[ids],-.001); print("sonda iç içe",len(i),"en derin mm",round(1000*-(ge.min() if len(i) else 0),1),"değişen köşe",m.sum(),"en çok mm",round(1000*no(tam).max(),1))
