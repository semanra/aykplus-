"""Tam çözünürlükte yalnız aşırı sıkışan komşulukları gevşet ve normalleri hesapla."""
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
import sys
from bas_uretim import ramp
from pathlib import Path
D=np.load('D_0.npz')['P']
Q=np.load('B_din.npz')['Q']
G=np.load('kontrol/iskelet.npz',allow_pickle=True)
B=list(G['bones'])
H=G['head'].astype(float)
M=np.load('kontrol/donus.npz')['M']
h=np.load('v_t_h.npy')[0]*.001
trial='--kontrol' in sys.argv
N=len(D)
norm=lambda a:np.linalg.norm(a,axis=-1)
def area(X):
    return np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
a0=norm(area(D))
def fix(k):
    A=np.load(f'kontrol/yogun{k}.npz')
    P=A['P']; old=A['N']
    ar=norm(area(P))/np.maximum(a0,1e-14)
    print(k,'alan önce',np.percentile(ar,[0,.01,.1,1,50,99,100]),flush=True)
    # Alan kaybı olan yüzlerde yerel komşuluk, parmaklar ve gövde sabit.
    z=D[Q[:,0],2]; x=abs(D[Q[:,0],0])
    mask=(z>.18)&(z<1.12)&(x<.255)
    w=ramp((.68-ar)/.40)*mask
    raw=np.zeros(len(P),np.float32)
    np.maximum.at(raw,Q.ravel(),w.repeat(4))
    sel=Q[(raw[Q].max(1)>0)]
    ids=np.unique(sel)
    if len(ids):
        for _ in range(2):
            m=np.zeros(N,bool);m[ids]=1
            ids=np.unique(Q[m[Q].any(1)])
        m=np.zeros(N,bool);m[ids]=1
        q=Q[m[Q].any(1)]
        v=np.roll(q,1,axis=1)
        i,j=q.ravel(),v.ravel()
        L=sp.csr_matrix((np.ones(len(i),'f4'),(i,j)),shape=(N,N))[ids]
        L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
        u=L[:,ids];t=L@P-u@P[ids]; a0w=raw[ids]
        for _ in range(10):a0w=.5*(a0w+u@a0w)
        a0w=(.56*a0w)[:,None]
        X=P[ids]
        for _ in range(100): X+=a0w*(u@X+t-X)
        print('gevşetme mm',norm(X-P[ids]).max()*1000)
        P[ids]=X
    if trial or '--yerel' in sys.argv:
        # Yakın komşuluktaki sağlam dokunun yerel rijit hareketini kestir.
        # Kıvrımın tam ortasındaki yüzler bu dönüşe bir miktar yaklaştırılır.
        seed=np.unique(Q[(ar<.31)&mask])
        region=np.flatnonzero((D[:,2]>.47)&(D[:,2]<1.17)&(abs(D[:,0])<.26))
        tree=cKDTree(D[region])
        samples=np.unique(np.rint(D[seed]/.013),axis=0)*.013
        den=np.zeros(N)
        off=np.zeros(P.shape)
        for pos in samples:
            ii=region[tree.query_ball_point(pos,.046)]
            if len(ii)<30:continue
            x=D[ii].astype(float);y=P[ii].astype(float)
            wt=np.exp(-(norm(x-pos)/.023)**2)
            cx=np.average(x,axis=0,weights=wt);cy=np.average(y,axis=0,weights=wt)
            U,s,V=np.linalg.svd(((x-cx)*wt[:,None]).T@(y-cy))
            if np.linalg.det(U@V)<0:U[:,-1]*=-1
            v=ramp((.046-norm(x-pos))/.04)
            den[ii]+=v
            off[ii]+=v[:,None]*((x-cx)@U@V+cy-y)
        off*=(.54 if k==1 else .80)/(den[:,None]+1.15)
        print('yerel mm',norm(off).max()*1000)
        P+=off
    n=area(P)
    ar=norm(n)/a0
    print('alan sonra',np.percentile(ar,[0,.01,.1,1,50,99,100]),'alan < .25',np.sum(ar<.25))
    nn=np.stack([np.bincount(Q.ravel(),v.repeat(4),N) for v in n.T],1)
    nn/=np.maximum(norm(nn)[:,None],1.e-15)
    if np.sum(nn*old)<0:nn*=-1
    nn=nn.astype('f4')
    print('uyumsuz normal',np.sum(np.sum(n*nn[Q[:,0]],1)<0))
    if trial:return
    assert np.isfinite(P).all() and abs(norm(nn)-1).max()<.001
    # Tabana bir bütün olarak oturt. İki ayak arasındaki milimetrik farkı ölç.
    low=P[:,2]+h*nn[:,2]
    dz=.001-low.min()
    print('ayaklar mm',[(low[(D[:,2]<.15)&(D[:,0]*s>0)].min()+dz)*1000 for s in [1,-1]])
    P[:,2]+=dz
    np.savez(f'ara{k}.npz',P=P,N=nn)
    m=M[k-1]
    m[:,2,3]+=dz
    head=dict(np.load('bas_ayak4.npz'))
    mat=m[B.index('head')]
    head['V']=(head['V']@mat[:3,:3].T+mat[:3,3]).astype('f4')
    np.savez(f'bas_ara{k}.npz',**head)
    print('baş',head['V'].mean(0),'min max',P.min(0),P.max(0),flush=True)
for k in (1,2):fix(k)
if trial:sys.exit(0)
np.savez('kontrol/eklem.npz',M=M)
r=['Eklem merkezleri arası uzunluklar (mm)  |  D_0   Ara 1   Ara 2   En büyük mutlak fark (%)']
for s,ad in [('L','Sol'),('R','Sağ')]:
    for names,titles in [(['upperleg01','lowerleg01','foot'],['Uyluk','Baldır']),(['upperarm01','lowerarm01','wrist'],['Üst kol','Ön kol'])]:
        j=[B.index(n+'.'+s) for n in names]
        p=(M[:,j]@np.c_[H[j],np.ones(len(j))][None,:,:,None])[:,:,:3,0]
        L=norm(np.diff(np.concatenate([H[j][None],p]),axis=1))*1000
        for a,title in enumerate(titles):
            err=abs(L[:,a]/L[0,a]-1).max()*100
            assert err<2
            r.append(f'{ad} {title:8s}  '+ '  '.join(f'{v:.2f}' for v in L[:,a])+f'    {err:.5f}')
r+=['','D_0 için rest2 kontrol ağı ve govde2 eklem merkezleri kullanıldı.','Ölçüler iskelet üzerindedir. Derideki çizgilerin veya dış konturun yay uzunluğu değildir.']
print(*r,sep='\n')
Path('son/olcu.txt').write_text('\n'.join(r)+'\n',encoding='utf-8')
