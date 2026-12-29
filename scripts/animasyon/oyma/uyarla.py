"""python uyarla.py din.npz durus.npz h.npy cikti_durus.npz cikti_h.npy
Duruşta deri nerede sıkışıyorsa oyma orada alçalır (kıvrımda çizgiler üst üste binmesin), yüzey hafifçe yumuşar."""
import numpy as np,sys,scipy.sparse as sp
D=np.load(sys.argv[1]); K=np.load(sys.argv[2]); H=np.load(sys.argv[3]).astype(float); Q=D["Q"]; P0,P=D["P"].astype(float),K["P"].astype(float); n=len(P)
def T(X): 
    a=X[Q]; return (a[:,1]-a[:,0]+a[:,2]-a[:,3])/2,(a[:,3]-a[:,0]+a[:,2]-a[:,1])/2
a,b=T(P0); c,d=T(P); s=lambda x,y:(x*y).sum(1)
# en küçük esneme oranı (2x2 şekil değişimi)
G0=np.stack([np.stack([s(a,a),s(a,b)],1),np.stack([s(a,b),s(b,b)],1)],1); G1=np.stack([np.stack([s(c,c),s(c,d)],1),np.stack([s(c,d),s(d,d)],1)],1)
M=np.linalg.solve(G0+np.eye(2)*1e-12,G1); tr=M[:,0,0]+M[:,1,1]; de=M[:,0,0]*M[:,1,1]-M[:,0,1]*M[:,1,0]; kk=np.sqrt(np.clip(tr/2-np.sqrt(np.clip(tr*tr/4-de,0,None)),0,None))
I=Q.ravel(); J=np.repeat(np.arange(len(Q)),4); say=np.bincount(I,minlength=n); e=np.bincount(I,kk[J],n)/np.maximum(say,1)
E=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def yum(x,k): 
    for _ in range(k): x=.5*x+.5*(A@x)
    return x
e=yum(e,60); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
g=.18+.82*sm(.35,.85,e); m=sm(.70,.35,e)[:,None]
X=P.copy()
for _ in range(120): X=X+m*.6*(A@X-X)
v=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]]); N=np.stack([np.bincount(I,v[J,i],n) for i in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); N*=np.sign((N*K["N"]).sum(1).mean())
hb=yum(H[0],60); np.save(sys.argv[5],np.stack([hb*(.5+.5*g)+(H[0]-hb)*g,H[1]*g]).astype("f4")); np.savez(sys.argv[4],P=X.astype("f4"),N=N.astype("f4"))
print("esneme %1/%5/%50",np.percentile(e,[1,5,50]).round(2),"kayma mm",(np.linalg.norm(X-P,axis=1)*1000).max().round(1))
