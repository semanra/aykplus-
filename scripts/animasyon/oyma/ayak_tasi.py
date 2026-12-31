"""ayak_tasi.py ayak.npz durus.npz cikti.npz : ayakta kurulan yeni ayağı oturuşa taşır, sonra yere oturtur.
Ayak kendi içinde katı taşınır, bilekte eski bükülmeye yumuşak bağlanır; temas için ayak bilekten en az miktarda döner, kaval dizden çok az eğilir."""
import numpy as np,sys,os
PAR=float(os.environ.get('PAR',0))/1000; PARG=float(os.environ.get('PARG',3))/1000   # PAR=30: öndeki (sol) ayağın parmakları en çok bu kadar mm yukarıda
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from iskel import rij,hd,B,eklem
no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); Z=.018
D=np.load("D_0_B.npz")["P"].astype(float); F=np.load(sys.argv[1])["P"].astype(float)
if len(sys.argv)>4 and sys.argv[4]!="-":   # yük taşımayan topuk: yassı taban yerine ilk turun yuvarlak topuğu
    F1=np.load(sys.argv[4])["P"].astype(float); F=F+(.75*sm(-.035,.01,D[:,1])*sm(.055,.03,D[:,2]))[:,None]*(F1-F)
YUM=int(sys.argv[5]) if len(sys.argv)>5 else 0
K=np.load(sys.argv[2]); P=K["P"].astype(float); Q=np.load("B_din.npz")["Q"]; x,y,z=D.T; O=P.copy(); n=len(P)
for s,k in(("L",1),("R",-1)):
    b=np.flatnonzero((x*k>0)&(z<.66)&(abs(x)<.45)); d=D[b]; p=P[b]; f=F[b]; dz=d[:,2]
    c=np.flatnonzero((dz<.05)); R,t=rij(d[c][::7],p[c][::7])
    # yerel dönüş: bilek çevresinde yama yama, komşu yamalardan yumuşak ortalama
    j=np.flatnonzero(dz<.27); a=j[::700]; T=cKDTree(d[j]); q=[]
    for i in a: m=j[T.query_ball_point(d[i],.03)][::5]; q.append(Ro.from_matrix(rij(d[m],p[m])[0]).as_quat())
    q=np.array(q); q*=np.sign(q@q[0])[:,None]; dd,ii=cKDTree(d[a]).query(d,k=10); w=np.exp(-(dd/.02)**2)+1e-9; qq=(w[:,:,None]*q[ii]).sum(1); u=f-d; ur=np.einsum('ijk,ik->ij',Ro.from_quat(qq).as_matrix(),u)
    cek=1-sm(.045,.105,dz); X=(p+ur)*(1-cek)[:,None]+(f@R.T+t)*cek[:,None]
    # yere oturtma
    A0=R@hd[B.index("foot."+s)]+t; Kn,_=eklem(P,"lowerleg01."+s); bol=[(d[:,1]>.0)&(dz<.09),(d[:,1]<-.10)&(d[:,1]>-.175)&(dz<.09),(d[:,1]<-.175)&(dz<.09),(dz>.085)&(dz<.17)]; X0=[X[m][::3] for m in bol]; esk=[1000*(p[m][:,2].min()-Z) for m in bol]
    ym=lambda a:-np.log(np.exp(-(a-a.min())/.0015).mean())*.0015+a.min()
    parmak=PAR and k==1
    def hed(v):
        G=Ro.from_rotvec(v[:3]); e=0
        for i,Y in enumerate(X0):
            al=(G.apply(Y-A0)+A0)[:,2].min()+v[3]*.02-Z
            if i==3: al=Y[:,2].min()+v[3]*.02-Z
            e+=(max(al-PAR,0)/PARG)**2 if parmak and i==2 else ((al-.001)/.001)**2 if i<2 else (min(al-.001,0)/.001)**2
        return e+(no(v[:3])/np.radians(4))**2+(v[3]*.02/.012)**2
    r=min((minimize(hed,v0,method="Nelder-Mead",options=dict(maxiter=4000,xatol=1e-5,fatol=1e-5)) for v0 in(np.zeros(4),np.r_[R@[0,.1,0],0],np.r_[R@[0,-.1,0],0])),key=lambda r:r.fun); v=r.x; G=Ro.from_rotvec(v[:3]); lif=v[3]*.02
    ag=1-sm(.05,.17,dz); don=(Ro.from_rotvec(v[:3]*1.0).apply(X-A0)+A0-X); L=no(A0-Kn); tk=np.clip(((X-Kn)@(A0-Kn))/L**2,0,1); tk=tk*sm(.64,.50,dz); X=X+don*ag[:,None]; X[:,2]+=lif*tk
    t_=Z+.004; al=X[:,2]<t_; X[al,2]=t_-.004*(1-np.exp((X[al,2]-t_)/.004)); O[b]=X
    print(s,"ayak dönüşü derece",np.degrees(no(v[:3])).round(1),"(ayak ekseninde",np.degrees(R.T@v[:3]).round(1),") bilek kalkması mm",round(1000*lif,1),"kaval eğimi",np.degrees(lif/L).round(2)); print("   en alçak mm (topuk, ön yastık, parmak, bilek) eski",np.round(esk,1),"yeni",np.round([1000*(X[m][:,2].min()-Z) for m in bol],1),"değen köşe (<2,5 mm) eski",int((p[dz<.12][:,2]<Z+.0025).sum()),"yeni",int((X[dz<.12][:,2]<Z+.0025).sum()))
if YUM:   # aşilin dibindeki sert çentik: geniş ağda gevşet, yoğun ağa yay
    import siklastir as SK; from uygula import yay
    f4=SK.four(SK.grid[:,::4,::4]); ids,g=np.unique(f4,return_inverse=True); g=g.reshape(-1,4); kom=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,3]],g[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; m_=len(ids); der=np.bincount(kom[:,0],minlength=m_); V=D[ids]; w=sm(.045,.075,V[:,2])*sm(.150,.115,V[:,2])*sm(.012,.035,V[:,1])*(abs(V[:,0])<.45); Y=O[ids]; Y1=Y.copy()
    for _ in range(YUM): Y1+=.6*w[:,None]*(np.stack([np.bincount(kom[:,0],c,m_) for c in Y1[kom[:,1]].T],1)/der[:,None]-Y1)
    O=O+yay((Y1-Y).astype("f4"),ids)*(z<.2)[:,None]; print("çentik gevşetme mm",round(1000*no(Y1-Y).max(),1))
a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),n) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); m=no(O-P)>1e-7; N=np.where(m[:,None],N,K["N"]); np.savez(sys.argv[3],P=O.astype("f4"),N=N.astype("f4")); print("değişen köşe",int(m.sum()),"z>.66'da fark",1000*no(O-P)[z>.66].max())
