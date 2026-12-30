"""B_din'in 16 x 16 dörtgen bloklarından Catmull-Clark ara düzeylerini oku."""
import numpy as np
from pathlib import Path
Q=np.load('B_din.npz')['Q']
n=Q.max()+1
F=np.load('kontrol/iskelet.npz')['faces']
q=Q.reshape(-1,256,4)
grid=np.zeros((len(F),17,17),'i4')
grid[:,1:-1,1:-1]=np.arange(n-225*len(F),n).reshape(-1,15,15)
for k in range(4):
    # Kenar boyunca içteki hücre numarasından dıştaki köşeyi bul.
    a=np.roll(q[:,196:],-k,axis=2)
    u=a[:,:,3]-(n-225*len(F))-225*np.arange(len(F))[:,None]
    v=a[:,:,2]-(n-225*len(F))-225*np.arange(len(F))[:,None]
    valid=(u>=0)&(u<225)&(v>=0)&(v<225)
    assert np.all(valid.sum(1)==14)
    b=a[valid].reshape(-1,14,4)
    order=np.argsort(b[:,:,3],axis=1)
    if k>=2:order=order[:,::-1]
    v=np.take_along_axis(b,order[:,:,None],axis=1)
    grid[:,0,0]=F[:,k];grid[:,0,1:15]=v[:,:,0];grid[:,0,15]=v[:,-1,1]
    grid=np.rot90(grid,1,axes=(1,2))
assert np.array_equal(grid[:,::16,::16][:,0,0],F[:,0])
def four(g):
    return np.stack([g[:,:-1,:-1],g[:,:-1,1:],g[:,1:,1:],g[:,1:,:-1]],-1).reshape(-1,4)
def update(X,f,mid,center,limit=False):
    # Aynı köşenin bir yüz çevresindeki iki komşusunu birlikte say.
    p=X[f]
    s=p.sum(1)
    if not limit:X[center]=s*.25
    u=f.ravel()
    ids,ind,cnt=np.unique(u,return_inverse=True,return_counts=True)
    ind=ind.ravel(); c=cnt[:,None]
    e=np.roll(f,-1,axis=1).ravel()
    def accum(K,x):
        return np.stack([np.bincount(K,v) for v in x.T],1)
    ends=accum(ind,X[e])+accum(ind,X[np.roll(f,1,axis=1).ravel()])
    faces=accum(ind,np.repeat(s,4,axis=0))
    if not limit:
        ei,mi,ct=np.unique(mid.ravel(),return_inverse=True,return_counts=True)
        mi=mi.ravel()
        X[ei]=(accum(mi,X[u]+X[e])/ct[:,None]+accum(mi,np.repeat(s*.25,4,axis=0)))/4
        X[ei[ct==1]]=accum(mi,X[u]+X[e])[ct==1]*.5
        new=((c-2)*X[ids]+(.5*ends+.25*faces)/c)/c
    else:
        new=((c*c-c)*X[ids]+ends+faces)/(c*(c+5))
    # Açık boyun çevresi.
    un=np.setdiff1d(u,e)
    if not limit:
        a,b=u[ct[mi]==1],e[ct[mi]==1]
    else:
        a,b=last_boundary
    fact=1/6 if limit else .125
    new[np.searchsorted(ids,a)]=(1-2*fact)*X[a]+fact*(X[b]+X[a[np.argsort(b)[np.searchsorted(np.sort(b),a)]]])
    X[ids]=new
    if not limit and len(center)==len(Q)//4:
        edge=mid.ravel()[ct[mi]==1]
        return np.r_[a,edge],np.r_[edge,b]
def subdiv(V):
    global last_boundary
    X=np.empty((n,3),'f4')
    X[:len(V)]=V
    for step in [8,4,2,1]:
        g=grid[:,::step,::step]
        f=four(g[:,::2,::2])
        center=g[:,1::2,1::2].ravel()
        mid=np.stack([g[:,:-1:2,1::2],g[:,1::2,2::2],g[:,2::2,1::2],g[:,1::2,:-1:2]],-1).reshape(-1,4)
        last_boundary=update(X,f,mid,center)
    update(X,Q,None,None,True)
    return X
if __name__=='__main__':
    data=np.load('kontrol/deri.npz')
    ref=np.load('D_0.npz')
    q1=four(grid)
    assert np.all(np.sort(q1.reshape(-1,1024),1)==np.sort(q.reshape(-1,1024),1))
    D=subdiv(data['V0'])
    error=np.linalg.norm(D-ref['P'],axis=1)
    print('D_0 mm',np.percentile(error,[50,95,99,99.99,100])*1000,flush=True)
    assert np.percentile(error,99)<.0001
    for k,V in enumerate(data['V'],1):
        P=subdiv(V)
        np.savez(f'kontrol/cc{k}.npz',P=P,N=ref['N'])
        print(k,P.min(0),P.max(0),flush=True)
