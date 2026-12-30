"""D_0'ın kontrol ağı, p12 yerel dönüşleri ve iki ayak için temas çözümü."""
import numpy as np,json
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
from pathlib import Path
out=Path('kontrol')
out.mkdir(exist_ok=True)
G=dict(np.load('../oyma/govde2.npz',allow_pickle=True))
G['co']=np.load('../oyma/rest2.npz')['co']
B=list(G['bones']); idx=B.index
h=G['head'].astype(float)
par=json.loads(Path('../oyma/ebe.json').read_text())
p=np.load('p12.npz')
rot=lambda v:R.from_rotvec(v).as_matrix()
vec=lambda a:R.from_matrix(a).as_rotvec()
apply=lambda A,x:A[:3,:3]@x+A[:3,3]
def at(A,x,y):
    m=np.eye(4);m[:3,:3]=A;m[:3,3]=y-A@x
    return m
def solve(t,k):
    ref=CubicSpline(p['P'],p['M'])(t)
    U,_,V=np.linalg.svd(ref[:,:3,:3])
    r=U@V
    M={}
    def chain(b):
        if b in M:return M[b]
        i=idx(b); j=par[b]
        q=apply(chain(j),h[i]) if j else apply(ref[i],h[i])
        M[b]=at(r[i],h[i],q)
        return M[b]
    for b in B:chain(b)
    dz=[.855,.567][k]-np.mean([apply(M['pelvis.'+s],h[idx('upperleg01.'+s)])[2] for s in 'LR'])
    for m in M.values():m[2,3]+=dz
    for s,g in [('L',1),('R',-1)]:
        def name(n):return n+'.'+s
        def head(n):return h[idx(name(n))]
        def mat(n):return M[name(n)][:3,:3]
        H,K,A=[head(n) for n in ['upperleg01','lowerleg01','foot']]
        hip=apply(M[name('pelvis')],H)
        f=G['co']; f=f[(f[:,0]*g>0)&(f[:,2]<.082)]-A
        u=mat('upperleg02'); v=mat('lowerleg01'); w=mat('foot')
        target=([(.155,-.123),(.024,-.433)] if g>0 else [(-.326,.046),(-.497,.074)])[k]
        kn=([(.19,-.238),(.305,-.351)] if g>0 else [(-.216,-.209),(-.296,-.324)])[k]
        def pose(x):
            a=rot(x[:3])@u
            b=a@u.T@v@rot([x[3],0,0])
            c=b@v.T@w@rot(x[4:])
            knee=hip+a@(K-H);ank=knee+b@(A-K)
            return a,b,c,knee,ank
        def err(x):
            a,b,c,knee,ank=pose(x)
            z=f@c[2]+ank[2]
            return np.r_[x/np.array([.38,.38,.4,.38,.33,.23,.24]),(ank[:2]-target)/.047,(knee[:2]-kn)/.072,
                         (z.min()-.001)/.0005,(c[2,:2]-w[2,:2]*[.25,.72][k])/[.125,.20][k]]
        opt=least_squares(err,np.zeros(7),max_nfev=350)
        a,b,c,knee,ank=pose(opt.x)
        print(k+1,s,'hip/knee/ankle',np.round([hip,knee,ank],3),'foot',c[2].round(2),'adj',np.degrees(opt.x).round(1),'min',(f@c[2]+ank[2]).min())
        M[name('upperleg01')]=at(a@u.T@mat('upperleg01'),H,hip)
        M[name('upperleg02')]=at(a,H,hip)
        for n in ['lowerleg01','lowerleg02']:M[name(n)]=at(b,K,knee)
        for n in B:
            if n.endswith('.'+s) and n.startswith(('foot','toe')):M[n]=at(c,A,ank)
    return np.stack([M[b] for b in B])
ts=[1/3,2/3]
M=np.stack([solve(t,k) for k,t in enumerate(ts)])
np.savez(out/'iskelet.npz',**G)
np.savez(out/'donus.npz',M=M,P=ts)
