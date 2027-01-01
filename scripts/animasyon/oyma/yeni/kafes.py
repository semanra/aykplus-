"""kafes.py A.npz cikti.npz [H=.012] : dinlenme figürünün içine bütün bedeni kaplayan dolgu kafesi (küp -> 5 dörtyüzlü), deri gömmesi ve hızlı çarpan sırası. Bir kez kurulur.
İki komşu küp, merkezleri arasında deri geçmiyorsa bağlıdır; bacak arası, kaba et yarığı, koltuk altı kendiliğinden ayrılır."""
import numpy as np,sys,time,scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree; import siklastir as SK
t0=time.time(); A_,cik=sys.argv[1:3]; H=float(sys.argv[3]) if len(sys.argv)>3 else .012; AD=8; no=lambda a:np.linalg.norm(a,axis=-1)
P=np.load(A_)["P"].astype(float); D=np.load("D_0_B.npz")["P"].astype(float); K=np.load("kemik.npz"); B=[str(b) for b in K["ad"]]; J=lambda a:K["yer"][B.index(a)]
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"].astype(float); w/=w.sum(1,keepdims=True); el=w[:,ad.index("elL")]+w[:,ad.index("elR")]; kolw=el+w[:,ad.index("klL")]+w[:,ad.index("klR")]
ids,f4=np.unique(SK.four(SK.grid[:,::AD,::AD]),return_inverse=True); f4=f4.reshape(-1,4); V=P[ids]; n=len(V); T=np.vstack([f4[:,[0,1,2]],f4[:,[0,2,3]]])
def normal(Y): a=np.cross(Y[f4[:,2]]-Y[f4[:,0]],Y[f4[:,3]]-Y[f4[:,1]]); N=np.stack([np.bincount(f4.ravel(),np.repeat(a[:,k],4),n) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)
NV=normal(V); sgn=np.sign((NV*np.load(A_)["N"][ids]).sum()); NV*=sgn
lo=V.min(0)-H*1.5; lo[0]=-np.ceil((-V[:,0].min()+H)/H)*H; dim=np.ceil((V.max(0)+H*1.5-lo)/H).astype(int); dim[0]=int(round(-2*lo[0]/H)); eps=np.array([1.3e-5,2.7e-5,3.9e-5]); cx=[lo[k]+(np.arange(dim[k])+.5)*H+eps[k] for k in range(3)]
def isin(a):   # a ekseni boyunca küp merkez çizgilerinin deriyi kestiği yerler
    b,c=[k for k in range(3) if k!=a]; t=V[T]; i0=np.searchsorted(cx[b],t[:,:,b].min(1)); i1=np.searchsorted(cx[b],t[:,:,b].max(1)); j0=np.searchsorted(cx[c],t[:,:,c].min(1)); j1=np.searchsorted(cx[c],t[:,:,c].max(1)); m=(i1-i0)*(j1-j0); r=np.repeat(np.arange(len(T)),m); o=np.arange(len(r))-np.repeat(np.cumsum(m)-m,m); nj=(j1-j0)[r]; i=i0[r]+o//np.maximum(nj,1); j=j0[r]+o%np.maximum(nj,1)
    p=t[r]; x,y=cx[b][i],cx[c][j]; d=(p[:,1,c]-p[:,2,c])*(p[:,0,b]-p[:,2,b])+(p[:,2,b]-p[:,1,b])*(p[:,0,c]-p[:,2,c]); d=np.where(abs(d)<1e-16,1e-16,d); u=((p[:,1,c]-p[:,2,c])*(x-p[:,2,b])+(p[:,2,b]-p[:,1,b])*(y-p[:,2,c]))/d; v=((p[:,2,c]-p[:,0,c])*(x-p[:,2,b])+(p[:,0,b]-p[:,2,b])*(y-p[:,2,c]))/d; q=(u>=0)&(v>=0)&(u+v<=1); h=u*p[:,0,a]+v*p[:,1,a]+(1-u-v)*p[:,2,a]; C=np.zeros((dim[b],dim[c],dim[a]+1),int); np.add.at(C,(i[q],j[q],np.searchsorted(cx[a],h[q])),1); return C  # C[...,k]: merkez k-1 ile k arasındaki kesişme sayısı
Cz=isin(2); ic=(np.cumsum(Cz,2)[:,:,:-1]%2).astype(bool); Cx=isin(0).transpose(2,0,1); Cy=isin(1).transpose(0,2,1); ic2=(np.cumsum(Cx,0)[:-1]%2).astype(bool); ic3=(np.cumsum(Cy,1)[:,:-1]%2).astype(bool); ic=(ic.astype(int)+ic2+ic3)>=2
# el kafesten çıkar (el katıdır)
idx=np.argwhere(ic); mer=lo+(idx+.5)*H; at=np.zeros(len(idx),bool)
for s in "LR": wr,lc=J("wrist."+s),J("lowerarm01."+s); a=(wr-lc)/no(wr-lc); hd_=no(mer-wr)<.25; at|=hd_&((mer-wr)@a>.012)&(mer[:,2]<wr[2]+.05)&(abs(mer[:,0])>.30)
idx=idx[~at]; num=np.full(dim,-1); num[tuple(idx.T)]=np.arange(len(idx)); nh=len(idx)
Kk=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); esi,esj=[],[]
for a,C in((0,Cx),(1,Cy),(2,Cz)):
    e=np.eye(3,dtype=int)[a]; j=idx+e; ok=(j[:,a]<dim[a]); k=np.where(ok,num[tuple(np.minimum(j,dim-1).T)],-1); ok&=(k>=0); ok&=C[tuple(np.minimum(j,np.array(C.shape)-1).T)]==0; i=np.flatnonzero(ok); k=k[i]
    for c in np.flatnonzero(Kk[:,a]==1): c2=np.flatnonzero((Kk==Kk[c]-e).all(1))[0]; esi.append(i*8+c); esj.append(k*8+c2)
esi,esj=np.concatenate(esi),np.concatenate(esj); ns,lb=connected_components(sp.coo_matrix((np.ones(len(esi)),(esi,esj)),shape=(nh*8,nh*8)),directed=False); hexn=lb.reshape(nh,8)
# en büyük parçayı tut
g=sp.coo_matrix((np.ones(nh*8),(np.repeat(np.arange(nh),8),hexn.ravel())),shape=(nh,ns)).tocsr(); k,cl=connected_components(g@g.T,directed=False); bb=np.bincount(cl); print("parça",k,"büyükler",np.sort(bb)[-4:]); tut=cl==bb.argmax(); idx=idx[tut]; hexn=hexn[tut]; u,inv=np.unique(hexn,return_inverse=True); hexn=inv.reshape(-1,8); N=len(u); X=np.zeros((N,3)); X[hexn.ravel()]=(lo+(idx[:,None]+Kk[None])*H).reshape(-1,3)
A5=np.array([[0,1,2,5],[0,2,3,7],[0,5,7,4],[2,7,5,6],[0,2,7,5]]); B5=np.array([[1,0,4,3],[1,2,3,6],[1,6,4,5],[3,4,6,7],[1,3,4,6]]); par=idx.sum(1)%2; tets=np.vstack([hexn[par==0][:,A5].reshape(-1,4),hexn[par==1][:,B5].reshape(-1,4)]); Ed=lambda P:np.stack([P[tets[:,k]]-P[tets[:,0]] for k in(1,2,3)],2); sw=np.linalg.det(Ed(X))<0; tets[sw]=tets[sw][:,[0,2,1,3]]
hc=X[hexn].mean(1); print("küp",len(idx),"düğüm",N,"dörtyüzlü",len(tets),"litre",round(len(idx)*H**3*1000,1),round(time.time()-t0),"sn")
# deri gömme: derinin iç yanındaki en yakın küp
d,k=cKDTree(hc).query(V-NV*H*.6,k=12); yon=((hc[k]-V[:,None])*NV[:,None]).sum(2); kot=d+np.where(yon>0,.05,0); ih=k[np.arange(n),kot.argmin(1)]; r=(V-X[hexn[ih,0]])/H; gom=np.maximum(abs(r-.5).max(1)-.5,0)*H; wt=np.stack([np.prod(np.where(Kk[c],r,1-r),1) for c in range(8)],1)
elde=el[ids]>.5; print("gömme uzaklığı mm (el hariç)",np.percentile(1000*gom[~elde],[50,99,100]).round(1))
S=sp.csr_matrix((wt.ravel(),(np.repeat(np.arange(n),8),hexn[ih].ravel())),shape=(n,N))
# iç içe bölme sırası
e=np.vstack([hexn[:,[a,b]] for a in range(8) for b in range(a)]); G=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(N,N)); G=((G+G.T)>0).astype(float).tocsr(); kom=np.r_[f4[:,[0,1]],f4[:,[1,2]],f4[:,[2,3]],f4[:,[3,0]]]; kom=np.unique(np.sort(kom,1),axis=0); kom=np.r_[kom,kom[:,::-1]]; L=sp.csr_matrix((np.ones(len(kom)),(kom[:,0],kom[:,1])),shape=(n,n))+sp.eye(n); Sb=(S!=0).astype(float); M=(L@Sb).tocsr(); G=((G+M.T@M)>0).astype(np.int8).tocsr()
def bol(s):
    if len(s)<160: return [s]
    x=X[s]; a=np.ptp(x,0).argmax(); o=np.argsort(x[:,a],kind="stable"); m=len(s)//2; A,Bq=s[o[:m]],s[o[m:]]; isr=np.zeros(N,np.int8); isr[Bq]=1; sep=(G[A]@isr)>0; return bol(A[~sep])+bol(Bq)+[A[sep]]
sira=np.concatenate(bol(np.arange(N))); assert len(np.unique(sira))==N; print("sıra",round(time.time()-t0),"sn, matris dolu",G.nnz)
np.savez(cik,ids=ids,f4=f4,V=V,NV=NV,sgn=sgn,X=X,hexn=hexn,tets=tets,ih=ih,wt=wt,kom=kom,sira=sira,H=H,gom=gom); print("yazıldı",round(time.time()-t0),"sn")
