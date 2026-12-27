# doku parçalarının birleştiği yerlerde iki yanın tonunu eşitler.  python dikis.py kaynak.npy hedef.npy...  (aynı L hepsine yazılır)
import numpy as np,cv2,sys,os
from scipy.spatial import cKDTree
U=np.load("uvmap2.npz"); V=np.load("ince.npz")["V"]; T=4096
if not os.path.exists("dikis6.npz"):
    y,x=U["y"],U["x"]; s=(y%5==0)&(x%5==0); P=(V[U["v"][s]]*U["l"][s][...,None]).sum(1); uv=np.c_[y[s],x[s]].astype(float)
    t=cKDTree(P); d,i=t.query(P,24,workers=8); ayr=(np.linalg.norm(uv[i]-uv[:,None],axis=2)>60+d*4000)&(d<.0075); dk=ayr.any(1)   # .5 mm/doku noktası
    print("örnek",len(P),"dikiş",dk.sum()); ds,_=cKDTree(P[dk]).query(P,distance_upper_bound=.022,workers=6); m=np.isfinite(ds); print("etkilenen",m.sum()); np.savez("dikis6.npz",P=P.astype('f'),uv=uv.astype(int),m=m,ds=ds.astype('f'),dk=dk)
q=np.load("dikis6.npz"); P,uv,m,ds=q["P"],q["uv"],q["m"],q["ds"]; D=np.load(sys.argv[1]); L=D[...,0]; Lb=cv2.GaussianBlur(L,(0,0),3); c=Lb[uv[:,0],uv[:,1]]
t=cKDTree(P); idx=np.flatnonzero(m); d,i=t.query(P[idx],220,workers=8); w=np.exp(-(d/(.0085+.45*ds[idx][:,None]))**2); hed=(w*c[i]).sum(1)/w.sum(1); ag=.96*np.exp(-(ds[idx]/.0125)**2)
A=np.zeros((T,T),'f'); B=np.zeros((T,T),'f'); C=np.zeros((T,T),'f'); yy,xx=uv[idx].T; A[yy,xx]=ag; B[yy,xx]=hed; C[yy,xx]=1; g=lambda z:cv2.GaussianBlur(z,(0,0),5); n=g(C)+1e-5; A=g(A)/n*np.clip(g(C)*60,0,1); B=g(B)/n
ko=np.zeros((T,T),"f"); ko[U["y"],U["x"]]=1; dik=np.zeros((T,T),"f"); ds2=np.where(q["dk"],1,0); dik[uv[:,0],uv[:,1]]=ds2; dik=1-np.clip(cv2.GaussianBlur(cv2.dilate(dik,np.ones((7,7))),(0,0),3),0,1)*.999; gm=lambda z:cv2.GaussianBlur(z*ko*dik,(0,0),6)/(cv2.GaussianBlur(ko*dik,(0,0),6)+1e-4); det=np.clip(L-gm(L),-.12,.12)*np.clip(dik+.15,0,1); L2=L*(1-A)+(B+.8*det)*A
for f in sys.argv[2:]: E=np.load(f); E[...,0]=L2; np.save(f,E)
print("bitti",round(float(A.max()),2),(A>.3).sum())
