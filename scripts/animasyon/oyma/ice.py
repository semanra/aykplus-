"""python ice.py durus.npz ... : iç içe geçme yerleri (dinlenme koordinatıyla) ve kaba et boşluğu"""
import numpy as np,sys
from scipy.spatial import cKDTree
D=np.load("D_0_B.npz")["P"].astype(float); x,y,z=D.T; alt=np.flatnonzero((z>.10)&(z<1.5)&(abs(x)<.36))[::6]
def ad(p): x_,y_,z_=p; s="sol" if x_<0 else "sağ"; return ("baldır" if z_<.55 else "diz" if z_<.69 else "uyluk" if z_<.90 else "kasık/kalça" if z_<1.12 else "gövde/kol")+" "+s
for f in sys.argv[1:]:
    K=np.load(f); P=K["P"].astype(float); N=K["N"]; d,k=cKDTree(P[alt]).query(P[alt],k=24,distance_upper_bound=.03,workers=-1); ok=k<len(alt); kk=np.where(ok,k,0); uz=ok&(np.linalg.norm(D[alt][kk]-D[alt][:,None],axis=2)>.07)&((N[alt][kk]*N[alt][:,None]).sum(2)<0); va=uz.any(1); il=np.argmax(uz,1); j=alt[kk[np.arange(len(alt)),il]]; g=((P[alt]-P[j])*N[j]).sum(1); b=va&(g<-.002)
    r={}
    for a,q,gg in zip(alt[b],j[b],g[b]): t=" x ".join(sorted((ad(D[a]),ad(D[q])))); r.setdefault(t,[]).append((gg,D[a]))
    print(f,"toplam",int(b.sum()*6)); [print("   ",t,len(v)*6,"derin mm",round(-1000*min(q[0] for q in v),1),"yer",np.median([q[1] for q in v],0).round(3)) for t,v in sorted(r.items(),key=lambda q:-len(q[1]))[:6]]
    for sg in(1,-1):
        o=[]
        for a,c in((.02,.05),(.05,.08),(.08,.105),(.105,.14)): m=(y>a)&(y<c)&(z>.84)&(z<1.05)&(x*sg>.01)&(abs(x)<.17); o.append(round(1000*(P[m,2].min()-.018)))
        print("    kaba et boşluğu (dinlenme y 2-5, 5-8, 8-10,5, 10,5-14 cm):",sg,o)
