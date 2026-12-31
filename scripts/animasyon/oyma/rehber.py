"""rehber.py bas|orta cikti.npz [tutma] : kasık içinin buruşmuş 63-68 derisini iki kat (bükülme) yumuşatmayla gerer -> çözümün rehberi; dinlenme yüzeyi de (VD) aynı yerde yumuşatılır"""
import numpy as np,sys,os,scipy.sparse as sp,scipy.sparse.linalg as sla
import siklastir as SK
poz=sys.argv[1]; tut=float(sys.argv[3]) if len(sys.argv)>3 else .004
g4=SK.grid[:,::4,::4]; ids,f4=np.unique(SK.four(g4),return_inverse=True); f4=f4.reshape(-1,4); n=len(ids); V=np.load("D_0_B.npz")["P"].astype(float)[ids]; Y=np.load(f"temel63/B_{poz}.npz")["P"].astype(float)[ids]; x,y,z=V.T
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); kom=np.r_[f4[:,[0,1]],f4[:,[1,2]],f4[:,[2,3]],f4[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; der=np.bincount(kom[:,0],minlength=n); L=sp.csr_matrix((1/der[kom[:,0]],(kom[:,0],kom[:,1])),shape=(n,n))-sp.eye(n,format="csr"); L2=(L.T@L).tocsr()
def ger(P,w,t):   # w: 1 = tamamen gerilsin
    fr=np.flatnonzero(w>.01); fi=np.flatnonzero(w<=.01); g=t+ (1-w[fr])**2*.5; A=L2[fr][:,fr]+sp.diags(g); b=g[:,None]*P[fr]-L2[fr][:,fi]@P[fi]; o=P.copy(); o[fr]=sla.splu(A.tocsc()).solve(b); return o
G=lambda k,v:float(os.environ.get(k,v)); xo_=G('GX',.075); w=sm(xo_+.025,xo_,abs(x))*sm(.07,.03,y)*sm(-.17,-.13,y)*sm(G('GA',.84)-.03,G('GA',.84),z)*sm(G('GU',1.03)+.04,G('GU',1.03),z)
w1=sm(.05,.035,abs(x))*sm(.03,.0,y)*sm(.90,.93,z)*sm(1.04,1.00,z)
Yg=ger(Y,w,tut); VD=ger(V,w1,.0005); r=lambda P:np.linalg.norm(P[kom[:,0]]-P[kom[:,1]],axis=1)/np.maximum(np.linalg.norm(V[kom[:,0]]-V[kom[:,1]],axis=1),1e-6); q=w[kom[:,0]]>.5
print(poz,"gerilen",int((w>.5).sum()),"kayma mm",(1000*np.linalg.norm(Yg-Y,axis=1)).max().round(1),"kenar oranı önce",np.percentile(r(Y)[q],[1,10,50]).round(2),"sonra",np.percentile(r(Yg)[q],[1,10,50]).round(2),"dinlenme kayması",(1000*np.linalg.norm(VD-V,axis=1)).max().round(1)); np.savez(sys.argv[2],Y=Yg,VD=VD)
