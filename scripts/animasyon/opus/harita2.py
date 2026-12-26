import numpy as np
D=np.load("ince.npz"); T=4096; uv=D["uv"]*T; q=D["q"]; I=np.full((T,T),-1,np.int32); en=np.maximum(np.abs(uv[:,1]-uv[:,0]),np.abs(uv[:,2]-uv[:,3])).max(1); bo=np.maximum(np.abs(uv[:,3]-uv[:,0]),np.abs(uv[:,2]-uv[:,1])).max(1); m=np.ceil(np.maximum(en,bo)*1.6+1).astype(int); print("en büyük",m.max(),np.median(m)); m=np.minimum(m,400)
S=np.array([4,6,9,14,22,40,80,160,400]); g=S[np.searchsorted(S,m)]
for s in S[::-1]:
    ix=np.where(g==s)[0]
    for p in np.array_split(ix,max(1,len(ix)*s*s//20_000_000)):
        if not len(p): continue
        a=(np.arange(s)/(s-1)).astype('f'); u,v=np.meshgrid(a,a); u=u.ravel()[None,:,None]; v=v.ravel()[None,:,None]; c=uv[p][:,:,None,:]; X=(c[:,0]*(1-u)*(1-v)+c[:,1]*u*(1-v)+c[:,2]*u*v+c[:,3]*(1-u)*v); x=X[...,0].astype(int).clip(0,T-1); y=X[...,1].astype(int).clip(0,T-1); I[y,x]=p[:,None]
y,x=np.where(I>=0); f=I[y,x]; c=uv[f]; px=np.stack([x+.5,y+.5],1).astype('f')
def bar(A,B,C):
    d=(B[:,1]-C[:,1])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,1]-C[:,1]); d=np.where(abs(d)<1e-9,1e-9,d); a=((B[:,1]-C[:,1])*(px[:,0]-C[:,0])+(C[:,0]-B[:,0])*(px[:,1]-C[:,1]))/d; b=((C[:,1]-A[:,1])*(px[:,0]-C[:,0])+(A[:,0]-C[:,0])*(px[:,1]-C[:,1]))/d; return np.stack([a,b,1-a-b],1)
b1=bar(c[:,0],c[:,1],c[:,2]); b2=bar(c[:,0],c[:,2],c[:,3]); k=b1.min(1)>=b2.min(1); l=np.where(k[:,None],b1,b2).clip(0,1); l/=l.sum(1,keepdims=True); v=np.where(k[:,None],q[f][:,[0,1,2]],q[f][:,[0,2,3]])
np.savez("uvmap2.npz",y=y.astype('i2'),x=x.astype('i2'),v=v.astype('i4'),l=l.astype('f'),T=T); print(len(y))
