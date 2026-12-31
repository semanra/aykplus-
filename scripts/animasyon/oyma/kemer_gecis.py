"""kemer_gecis.py ay4_kemer.npz cikti.npz [ALT_mm] : kemerin altındaki basamağı, iç duvarı z=ALT..947 arasında tek eğriyle daraltarak siler. Tepe (z>.955) ve |x|>.05 aynı"""
import numpy as np,sys; from scipy.ndimage import gaussian_filter; from scipy.interpolate import PchipInterpolator,RegularGridInterpolator
ALT=float(sys.argv[3]) if len(sys.argv)>3 else 850.; K=np.load(sys.argv[1]); P=K["P"].astype(float); mi=np.load("ayna.npy"); Q=np.load("B_din.npz")["Q"]
no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
x,y,z=(abs(P[:,0])*1000,P[:,1]*1000,P[:,2]*1000); m=(x<60)&(y>-115)&(y<60)&(z>ALT-20)&(z<962)&(abs(P[:,0])>0)
ys=np.arange(-114,60,3.); zs=np.arange(ALT-18,961,3.); G=np.full((len(ys),len(zs)),np.nan)
i=np.round((y[m]-ys[0])/3).astype(int).clip(0,len(ys)-1); j=np.round((z[m]-zs[0])/3).astype(int).clip(0,len(zs)-1); G[:]=1e3; np.minimum.at(G,(i,j),x[m])   # iç duvarın yarı aralığı (y, z)
dolu=G<999; ag=gaussian_filter(dolu.astype(float),1.); G=np.where(ag>.05,gaussian_filter(np.where(dolu,G,0),1.)/np.maximum(ag,1e-6),60)
a=np.argmin(abs(zs-ALT)); b=np.argmin(abs(zs-947)); H=G.copy()
for k in range(len(ys)):
    g=G[k]; ea=(g[a+1]-g[a-1])/6; eb=(g[b+1]-g[b-1])/6; h=zs[b]-zs[a]; s=(zs[a:b+1]-zs[a])/h; H[k,a:b+1]=(2*s**3-3*s**2+1)*g[a]+(s**3-2*s**2+s)*h*np.clip(ea,-.2,.2)+(-2*s**3+3*s**2)*g[b]+(s**3-s**2)*h*np.clip(eb,-.35,.05)
D=gaussian_filter(np.clip(H-G,-7,3),(2.,.7)); f=RegularGridInterpolator((ys,zs),np.stack([D,G],-1),bounds_error=False,fill_value=0.)
r=f(np.c_[y[m],z[m]]); w=sm(26,6,x[m]-r[:,1])*sm(-100,-70,y[m])*sm(42,12,y[m])*sm(956,947,z[m])*sm(ALT-8,ALT+12,z[m]); d=np.zeros(len(P)); d[m]=np.maximum(w*r[:,0],2.-x[m]); d=.5*(d+d[mi]); O=P.copy(); O[:,0]+=np.sign(P[:,0])*d*.001
print("en çok içeri / dışarı mm",round(d.min(),1),round(d.max(),1)); k=abs(d)>1e-6; c=lambda A:np.cross(A[Q[:,2]]-A[Q[:,0]],A[Q[:,3]]-A[Q[:,1]])
ç=c(O); N=np.stack([np.bincount(Q.ravel(),np.repeat(ç[:,q],4),len(O)) for q in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); e=np.zeros(len(O),bool); e[Q[k[Q].any(1)].ravel()]=1
np.savez(sys.argv[2],P=np.where(k[:,None],O,K["P"]).astype("f4"),N=np.where(e[:,None],N,K["N"]).astype("f4"))
