"""(2. sürüm: kaydırma denetim ağında hesaplanıp yumuşatılır, sonra Catmull-Clark ile sıklaştırılır; omuzdaki çizikler böyle yok oldu)
python irilik2.py HARF kat [duruş.npz çıktı.npz] : figürün irilik seçeneği. kat=1 hafif iri (B), 2 belirgin iri (C). -> D_0_HARF.npz (ayakta), v_otur_HARF.npz (90/90)
Bel, baş, eller, ayaklar, eklemler ve boy aynı; büyüme kas gövdelerinde. Çizgi/doku köşeye bağlı olduğu için değişmez."""
import numpy as np,sys
YT=8
from scipy.spatial import cKDTree
ad,kt=sys.argv[1],float(sys.argv[2]); G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; bi={b:i for i,b in enumerate(B)}; hd=G["head"].astype(float); W=G["W"]/G["W"].sum(1,keepdims=True); F=G["faces"]; n=len(W)
D=np.load("D_0.npz"); O=np.load("v_otur.npz"); Q=np.load("B_din.npz")["Q"]; P0=D["P"].astype(float); C=P0[:n]; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); tep=lambda a,b,c,d,x:sm(a,b,x)*sm(d,c,x)
pay=lambda *k:W[:,[i for i,b in enumerate(B) if any(q in b for q in k)]].sum(1)
E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); kom=np.r_[E,E[:,::-1]]; der=np.bincount(kom[:,0],minlength=n)
import siklastir as SK
def yum(v,k):   # denetim ağında yumuşatma
    v=np.array(v,float)
    for _ in range(k): v=.5*v+.5*(np.stack([np.bincount(kom[:,0],c,n) for c in v[kom[:,1]].reshape(len(kom),-1).T],1)/der[:,None]).reshape(v.shape)
    return v
sik=lambda v:SK.subdiv(v.astype("f4")).astype(float) if v.ndim==2 else SK.subdiv(np.c_[v,v,v].astype("f4"))[:,0].astype(float)
kol=pay("upperarm","lowerarm","wrist","finger","metac");
kol=yum(kol,6); kol=sm(.12,.88,kol); x,y,z=C.T; sg=np.sign(x); ax=abs(x)
# 1) gövde: göğüs eksenine göre öteleme. Bel (z 1.17) sıfır, koltuk altına doğru V
enk=.062*kt; en=tep(1.185,1.40,1.47,1.575,z); T=np.zeros((n,3)); govde=1-kol
T[:,0]+=sg*ax*enk*en*govde*sm(.02,.10,ax)
kanat=tep(1.21,1.35,1.39,1.47,z)*sm(.085,.145,ax)*sm(-.075,.0,y); T[:,0]+=sg*.006*kt*kanat*govde; T[:,1]+=.004*kt*kanat*govde   # kanat kası
on=tep(1.29,1.39,1.46,1.53,z)*sm(.02,-.06,y); ar=tep(1.24,1.38,1.47,1.56,z)*sm(.02,.07,y); yo=.018; T[:,1]+=(y-yo)*.055*kt*(on*sm(.012,.045,ax)+.7*ar*sm(.012,.04,ax))*govde
oms=hd[bi["upperarm01.L"]]; dir_=hd[bi["lowerarm01.L"]]; bil=hd[bi["wrist.L"]]; Lz=lambda a,b,p:((p-a)@(b-a))/((b-a)@(b-a)); pa=np.c_[ax,y,z]; tk=np.where(Lz(oms,dir_,pa)<1,Lz(oms,dir_,pa)*.5,.5+Lz(dir_,bil,pa)*.5)
kay=oms[0]*enk*1.0+.004*kt; T[:,0]+=sg*kay*kol*sm(.97,.12,tk)   # omuz dışarı; el yerinde kalır
# 2) kol ve baldır: kemik eksenine göre kalınlaşma, eklemde sıfıra iner
L=np.zeros((n,3))
def kalin(a,b,p0,oran,agr):
    q=pa-a; t=q@(b-a)/((b-a)@(b-a)); r=q-t[:,None]*(b-a); g=(np.interp(t,*p0)*oran*kt*agr)[:,None]*r; g[:,0]*=sg; L[:]=L+g
kalin(oms,dir_,([-.35,-.1,.15,.5,.72,.92,1.02],[.25,.8,1.,1.,.8,.1,0]),.10,kol)
kalin(dir_,bil,([-.05,.08,.28,.5,.75,.95],[0,.45,1.,.8,.3,0]),.10,kol*(tk>.48))
diz=hd[bi["lowerleg01.L"]]; ayk=hd[bi["foot.L"]]; kalin(diz,ayk,([.02,.14,.28,.45,.65,.85],[0,.5,1.,.9,.35,0]),.06,(z<.63)*(z>.05)*(ax<.33))
T=yum(T,YT); L=yum(L,YT); kolk,tkk=kol,tk; T,L=sik(T),sik(L); kol=np.clip(sik(kol),0,1); tk=sik(tk); x,y,z=P0.T; sg=np.sign(x); ax=abs(x)
# 3) duruşa taşı: her köşenin yerel dönüşü (denetim ağından)
def yerel(Y,tur=3):
    H=np.zeros((n,3,3)); np.add.at(H,kom[:,0],np.einsum("ij,ik->ijk",C[kom[:,1]]-C[kom[:,0]],Y[kom[:,1]]-Y[kom[:,0]])/np.maximum(((C[kom[:,1]]-C[kom[:,0]])**2).sum(1),1e-9)[:,None,None])
    for _ in range(tur): K=H.copy(); np.add.at(K,kom[:,0],H[kom[:,1]]*.5); H=K
    U,_,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(np.einsum("ijk,ikl->ijl",U,Vt))); Vt[:,2]*=d[:,None]; return np.einsum("iji->ij",np.zeros((n,3,3))) if False else np.transpose(U@Vt,(0,2,1))
def normal(P):
    a=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,k],4),len(P)) for k in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
def yaz(K,f,otur):
    P=K["P"].astype(float); R=yerel(P[:n]); R=yum(R,4); q=np.stack([sik(R[:,k]) for k in range(3)],1)
    g=(C[:,2]>1.3)&(C[:,2]<1.45)&(abs(C[:,0])<.12); h=(C[g]-C[g].mean(0)).T@(P[:n][g]-P[:n][g].mean(0)); U,_,Vt=np.linalg.svd(h); Rg=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt).T
    Y=P+T@Rg.T+np.einsum("ijk,ik->ij",q,L)
    # kol gövdeye girmesin: kol boyunca yumuşak dışa itme (el ve omuz yerinde)
    ko=np.flatnonzero((kol>.6)&(tk<.95)&(np.arange(len(P))%5==0)); gv=np.flatnonzero((kol<.1)&(z>1.08)&(z<1.44)&(np.arange(len(P))%3==0)); bas=np.linspace(0,1,41)
    for _ in range(5):
        N=normal(Y); N*=np.sign((N*K["N"]).sum()); d_,i=cKDTree(Y[gv]).query(Y[ko],workers=-1); s_=((Y[ko]-Y[gv][i])*N[gv][i]).sum(1); k_=(s_<.0015)&(d_<.035)&(kol[ko]>.9)
        if not k_.any(): break
        for y_ in(1,-1):
            q_=k_&(sg[ko]==y_)
            if not q_.any(): continue
            v_=N[gv][i][q_].mean(0); v_/=np.linalg.norm(v_); de=.002-s_[q_]; pr=np.max(de[:,None]*np.exp(-((tk[ko][q_][:,None]-bas)/.16)**2),0); al_=(sg==y_)&(kol>0)
            Y[al_]+=(np.interp(tk[al_],bas,pr)*kol[al_]*sm(.98,.80,tk[al_]))[:,None]*v_
    if otur: t=.024; u=Y[:,2]; Y[:,2]=np.where(u<t,t-.006*(1-np.exp(np.minimum(u-t,0)/.006)),u); Y[:,2]=np.where(P[:,2]<t,np.minimum(Y[:,2],np.maximum(P[:,2],.018)),Y[:,2])
    N=normal(Y); N0=K["N"]; N*=np.sign((N*N0).sum()); ref=normal(P)*np.sign((normal(P)*N0).sum()) if False else None; np.savez(f,P=Y.astype("f4"),N=N.astype("f4"))
    # kol gövdeye girdi mi: kolun iç yüzü ile gövde arası en küçük işaretli uzaklık
    ko=np.flatnonzero((kol>.9)&(np.arange(len(P))%7==0)); gv=np.flatnonzero((kol<.1)&(z>1.1)&(z<1.42)&(np.arange(len(P))%5==0))
    for e_,X,NN in(("A",P,N0),(ad,Y,N)): d,i=cKDTree(X[gv]).query(X[ko],workers=-1); s=((X[ko]-X[gv][i])*NN[gv][i]).sum(1); print(f,e_,"kol-gövde: iç içe köşe",int(((s<-.001)&(d<.03)).sum()),"en derin mm",(max(0,-s[d<.03].min())*1000 if (d<.03).any() else 0).__round__(1),"en yakın mm",(d.min()*1000).round(1))
    return Y
if len(sys.argv)>3: yaz(np.load(sys.argv[3]),sys.argv[4],1); sys.exit()
Y=yaz(D,f"D_0_{ad}.npz",0); Yo=yaz(O,f"v_otur_{ad}.npz",1)
for s_,zz in(("koltuk altı/kanat",1.38),("göğüs",1.44),("bel",1.17)): m=(abs(z-zz)<.004)&(kol<.05); print(s_,"yarı en cm",(100*ax[m].max()).round(1),"->",(100*abs(Y[m,0]).max()).round(1))
m=(z>1.40)&(z<1.52); print("omuz genişliği cm",(200*ax[m].max()).round(1),"->",(200*abs(Y[m,0]).max()).round(1),"| el/ayak/baş kayma mm",(1000*np.linalg.norm(Y-P0,axis=1)[(kol>.9)&(tk>1.0)|(z<.06)|(z>1.6)].max()).round(1))
