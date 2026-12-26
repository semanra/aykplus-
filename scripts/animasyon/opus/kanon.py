# boyama duruşu: kollar yana açık ve düz, bacaklar düz -> kanon.npz (V, kol, F)
import numpy as np
D=np.load("gv4.npz",allow_pickle=True); V=D["co"].astype(float).copy(); b=[str(x) for x in D["bones"]]; W=D["W"]/D["W"].sum(1,keepdims=True); hd=D["head"]; h=np.c_[V,np.ones(len(V))]; M=np.tile(np.eye(4),(len(b),1,1))
def R(u,v):
    u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=np.cross(u,v); K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+u@v)
for s,sg in(("L",1),("R",-1)):
    om,di,bi=[hd[b.index(x+"."+s)] for x in("upperarm01","lowerarm01","wrist")]; R1=R(di-om,np.array([sg*.60,.0,-.80])); d1=om+R1@(di-om); R2=R(R1@(bi-di),np.array([sg*.52,-.17,-.84]))@R1
    kal=hd[b.index("upperleg01."+s)]; a=np.radians(3.)*sg; RL=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    for i,n in enumerate(b):
        if not n.endswith("."+s): continue
        if n.startswith("upperarm"): M[i,:3,:3]=R1; M[i,:3,3]=om-R1@om
        elif n.startswith(("lowerarm","wrist","finger","metac")): M[i,:3,:3]=R2; M[i,:3,3]=d1-R2@di
        elif n.startswith(("upperleg","lowerleg","foot","toe")): M[i,:3,:3]=RL; M[i,:3,3]=kal-RL@kal
V=np.einsum('ij,jab,ib->ia',W,M[:,:3],h); V[:,2]-=V[:,2].min(); kol=W[:,[i for i,n in enumerate(b) if n.startswith(("upperarm","lowerarm","wrist","finger","metac"))]].sum(1); bac=W[:,[i for i,n in enumerate(b) if n.startswith(("upperleg","lowerleg","foot","toe"))]].sum(1)
np.savez("kanon.npz",V=V,kol=kol,bac=bac,F=D["faces"]); print(V.min(0).round(3),V.max(0).round(3))
