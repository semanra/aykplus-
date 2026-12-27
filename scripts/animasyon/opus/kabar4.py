# kabartma: yeni kas sınırlarından (lif_ara.npz), dikişlerde 3B'de eşitlenir.  python kabar4.py -> kabar.npy
import numpy as np,cv2
from scipy.spatial import cKDTree
A=np.load("lif_ara.npz"); an,dn,kas=[A[k].astype('f') for k in("an","dn","kas")]; h_=an.shape[0]; b=lambda x,s:cv2.GaussianBlur(x,(0,0),s); ss=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
oluk=np.clip(b(np.clip(an,0,1),1.6)*1.1+b(np.clip(an,0,1),5)*.9,0,1); h=.72*b(dn*kas+(1-kas)*.8,4)+.28*(1-oluk)
eski=np.load("kabar_e19.npy"); koru=cv2.resize(np.load("koru.npy"),(h_,h_),interpolation=cv2.INTER_AREA)
U=np.load("uvmap2.npz"); P=(np.load("ince.npz")["V"][U["v"]]*U["l"][...,None]).sum(1).astype('f')
def har(a,s=4): z=np.zeros((4096,4096),'f'); z[U["y"],U["x"]]=a; return b(cv2.resize(cv2.dilate(z,np.ones((7,7))),(h_,h_),interpolation=cv2.INTER_AREA),s)
el=np.linalg.norm(np.c_[abs(P[:,0]),P[:,1:]]-np.array([.5,-.05,1.09]),axis=1); duz=np.clip(har(ss(.20,.12,P[:,2]))+har((abs(P[:,0])>.40).astype('f')*ss(1.20,1.14,P[:,2])),0,1); h=h*(1-koru)+(.5*eski+.4)*koru; h=h*(1-duz)+.8*duz
q=np.load("dikis6.npz"); S,uv,m,ds=q["P"],q["uv"]//2,q["m"],q["ds"]; idx=np.flatnonzero(m); d,i=cKDTree(S).query(S[idx],160,workers=8); w=np.exp(-(d/(.0085+.45*ds[idx][:,None]))**2); c=b(h,2)[uv[:,0],uv[:,1]]; hed=(w*c[i]).sum(1)/w.sum(1); ag=.97*np.exp(-(ds[idx]/.013)**2)
Z=[np.zeros((h_,h_),'f') for _ in range(3)]
for z,v in zip(Z,(ag,hed,np.ones(len(idx)))): z[uv[idx,0],uv[idx,1]]=v
n=b(Z[2],3)+1e-5; a=b(Z[0],3)/n*np.clip(b(Z[2],3)*60,0,1); h=h*(1-a)+(b(Z[1],3)/n)*a; np.save("kabar.npy",np.clip(h,0,1).astype('f')); print("kabartma",h.mean(),duz.max())
