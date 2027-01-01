"""beden.py : bütün bedeni tek seferde çözen yumuşak doku çözücüsü. Kemikler katı, et hacmini korur, deri eğilmeye direnir; deri-deri, zemin ve bar teması çözümün içindedir.
B=Beden("kafes.npz"); B.git(T, tekrar) ile iskelet adım adım yürütülür; B.deri() kaba deri. Duruşlar hareketin kendi yolundan geçerek bulunur."""
import os
for _k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ[_k]='1'
import numpy as np,time,scipy.sparse as sp,scipy.sparse.linalg as sla; from concurrent.futures import ThreadPoolExecutor; from scipy.spatial import cKDTree
import kemikler as KM; from kemikler import no,sm,un,J,dz,HC,KC,AN,SH,EL,WR,SC
E=lambda k,v:float(os.environ.get(k,v)); HV=ThreadPoolExecutor(10)
def seg(p,a,b): d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return no(p-(a+t[:,None]*d))
class Beden:
    def __init__(s,f="kafes.npz"):
        K=np.load(f); s.ids,s.f4,s.V,s.NV,s.sgn,s.X,s.hexn,s.tets,s.kom,s.sira,s.H=[K[k] for k in("ids","f4","V","NV","sgn","X","hexn","tets","kom","sira","H")]; H=s.H=float(s.H); X,V=s.X,s.V; N,n,m=len(X),len(V),len(s.tets); s.N,s.n,s.m=N,n,m
        Di=np.linalg.inv(s.Ed(X)); s.vol=np.linalg.det(s.Ed(X))/6; g=np.zeros((m,3,4)); g[:,:,1:]=np.transpose(Di,(0,2,1)); g[:,:,0]=-g[:,:,1:].sum(2); s.G=sp.csr_matrix((g.reshape(-1),(np.repeat(np.arange(m*3),4),np.repeat(s.tets,3,axis=0).reshape(-1))),shape=(m*3,N)); s.Gt=s.G.T.tocsr()
        s.S=sp.csr_matrix((K["wt"].ravel(),(np.repeat(np.arange(n),8),s.hexn[K["ih"]].ravel())),shape=(n,N)); s.St=s.S.T.tocsr()
        W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"][s.ids].astype(float); w/=w.sum(1,keepdims=True); s.w={a:w[:,i] for i,a in enumerate(ad)}; s.D=np.load("D_0_B.npz")["P"][s.ids].astype(float); s.hv=np.clip(np.load("w5_s_h.npy")[0][s.ids]/1000,0,.008)
        s.kemik(); s.deri_kat(); s.bl=s.bolum()
        T=np.vstack([s.f4[:,[0,1,2]],s.f4[:,[0,2,3]]]); fa=no(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]))/6; al=sum(np.bincount(T[:,k],fa,n) for k in range(3)); s.aa=al/al.mean()
        s.vn=s.vol/s.vol.mean(); s.wS,s.wV,s.wC,s.WT=E("WS",.45),E("WV",3.),E("WC",.05),E("WT",12.); s.KB,s.BET=E("KB",45.),E("BET",1.)
        der=np.bincount(s.kom[:,0],minlength=n); LP=sp.csr_matrix((1/der[s.kom[:,0]],(s.kom[:,0],s.kom[:,1])),shape=(n,n))-sp.eye(n,format="csr"); ser=s.kat<.999; bi=np.flatnonzero(ser); s.bi=bi; X0,Y0,Z0=abs(V[bi,0]),V[bi,1],V[bi,2]-dz; yk=sm(.085,.115,X0)*sm(.80,.87,Z0)*sm(1.10,1.05,Z0)*sm(-.13,-.08,Y0)*sm(.085,.055,Y0)*(s.w["klL"]+s.w["klR"]+s.w["elL"]+s.w["elR"]<.1)[bi]; s.yk=yk; s.kbv=s.KB*(1+yk*E("YKAT",7)); s.LS=(LP[bi]@s.S).tocsr(); s.LSt=(s.LS.T@sp.diags(s.kbv)).tocsr(); s.LV=(LP@V)[bi]*(1-yk*E('YEGR',.6))[:,None]; s.ek=s.kom; s.eV=V[s.kom[:,1]]-V[s.kom[:,0]]
        s.AS=(s.Gt@sp.diags(np.repeat(s.vn*(s.wS+s.wV),3))@s.G*H*H+sp.diags(s.bw)+s.LSt@s.LS).tocsr(); s.cv=np.where(s.kat>0,60*s.kat**2,0)
        s.x=X.copy(); s.xo=X.copy(); s.tem=np.zeros(n); s.lu=None; s.it=0; s.va=np.zeros(n,bool); s.jj=np.zeros(n,int); s.t0=time.time(); s.zem=.0; s.barlar=[]
    def Ed(s,P): t=s.tets; return np.stack([P[t[:,k]]-P[t[:,0]] for k in(1,2,3)],2)
    # ---- hangi düğüm hangi kemikle gider
    def kemik(s):
        X,H,N=s.X,s.H,s.N; s.bw=np.zeros(N); s.kad=np.full(N,-1); s.adlar=[]; KEM=E("KEM",30.); kap=lambda d,r:np.where(d<r,1.,np.exp(-((d-r)/(.5*H))**2)); O=np.array([0,0,dz]); der,_=cKDTree(s.V).query(X)
        def bag(ad,d,r,c=1.,sart=None):
            if ad not in s.adlar: s.adlar.append(ad)
            w=KEM*c*kap(d,r); w=np.where(w>KEM*c*.02,w,0); 
            if sart is not None: w=w*sart
            q=w>s.bw; s.bw[q]=w[q]; s.kad[q]=s.adlar.index(ad)
        for a,k in(("L",1),("R",-1)):
            y=X[:,0]*k>-.002; h,kn,an=HC[a],KC[a],AN[a]; M=np.array([k,1,1])
            bag("uyluk"+a,seg(X,h,h+(kn-h)*.93),.013,1,y); bag("uyluk"+a,seg(X,h+M*[.030,.008,-.01],h+M*[.03,.005,-.055]),.014,1,y); bag("uyluk"+a,no(X-h),.018,1,y); bag("uyluk"+a,no(X-kn-[0,.0,.004]),.024,1,y)
            bag("kaval"+a,seg(X,kn+(an-kn)*.10,an),.011,1,y); bag("kaval"+a,no(X-kn-(an-kn)*.085),.022,1,y); bag("kapak"+a,no(X-kn-[0,-.058,.022]),.012,.6,y)
            bag("ayak"+a,np.where((X[:,2]<.050)&y,0,9),.01)
            bag("ust"+a,seg(X,SH[a],SH[a]+(EL[a]-SH[a])*.93),.012); bag("ust"+a,no(X-SH[a]),.022); f=WR[a]-EL[a]; bag("on"+a,seg(X,EL[a]+f*.04,EL[a]+f*.45),.011); bag("onuc"+a,seg(X,EL[a]+f*.45,WR[a]),.012); bag("on"+a,no(X-EL[a]-un(f)*.006-[0,.010,0]),.013)
            P_=lambda *q:np.array(q)*M+O
            for p,q,r in((P_(.03,.045,1.03),P_(.105,.005,1.085),.018),(P_(.05,.045,1.0),P_(.05,.045,.958),.013),(P_(0,.05,1.0),P_(0,.055,1.08),.016),(P_(.02,-.055,.985),P_(.075,-.045,1.04),.010)): bag("pelvis",seg(X,p,q),r)
            bag("kus"+a,seg(X,P_(.030,-.020,1.520),P_(.165,-.005,1.540)),.009); bag("kus"+a,seg(X,P_(.178,.022,1.530),P_(.065,.068,1.480)),.009); bag("kus"+a,seg(X,P_(.065,.068,1.480),P_(.085,.070,1.360)),.009,.7)
        z=X[:,2]-dz; bag("gov",seg(X,np.array([0,.048,1.06])+O,np.array([0,.045,1.50])+O),.020); bag("gov",seg(X,np.array([0,.02,1.50])+O,np.array([0,.0,1.66])+O),.020)
        e=np.sqrt((X[:,0]/.135)**2+((X[:,1]+.005)/.098)**2+np.maximum(abs(z-1.33)-.05,0)**2/.13**2); bag("gov",np.where((e<1)&(der>.018)&(z>1.13)&(z<1.53),0,9),.01,.5); bag("gov",np.where((der>.030)&(z>1.02)&(z<1.20)&(abs(X[:,0])<.12),0,9),.01,.04)
        s.ix={a:np.flatnonzero(s.kad==i) for i,a in enumerate(s.adlar)}; print("kemiğe bağlı düğüm",{a:len(v) for a,v in s.ix.items()})
    def bolum(s):   # deri parçası: aynı uzvun iki yüzü birbirine değiyor sayılmaz
        V=s.V; L=[]; 
        for a in "LR": f=un(WR[a]-EL[a]); L+=[seg(V,SH[a]+(EL[a]-SH[a])*.25,EL[a])-.045,seg(V,EL[a],WR[a])-.035,no(V-WR[a]-f*.09)-.085,seg(V,HC[a]+(KC[a]-HC[a])*.30,KC[a])-.080,seg(V,KC[a],AN[a])-.050,seg(V,AN[a],AN[a]+[0,-.15,-.05])-.030]
        L.append(np.where(V[:,2]>dz+.93,np.where(abs(V[:,0])<.17,-.02,.02),.2)); q=np.argmin(np.stack(L,1),1); k=s.w; ko=k["klL"]+k["klR"]+k["elL"]+k["elR"]; L=np.stack(L,1); kolk=[0,1,2,6,7,8]; L2=np.full_like(L,9.); L2[:,kolk]=L[:,kolk]; return np.where(ko>.5,np.argmin(L2,1),q)
    # ---- katı deri: el, ayak tabanı, boyun üstü
    def deri_kat(s):
        V,w=s.V,s.w; s.kat=np.zeros(s.n); s.pay=[]
        for a in "LR": f=un(WR[a]-EL[a]); r=sm(-.030,.004,(V-WR[a])@f)*(w["el"+a]+w["kl"+a]>.5); s.kat=np.maximum(s.kat,r); s.pay.append(("el"+a,np.flatnonzero(r>0))); q=sm(.066,.044,V[:,2])*(V[:,0]*KM.k_[a]>0); s.kat=np.maximum(s.kat,q); s.pay.append(("ayak"+a,np.flatnonzero(q>0)))
        b=sm(1.645,1.675,V[:,2]-dz); s.kat=np.maximum(s.kat,b); s.pay.append(("gov",np.flatnonzero(b>0))); s.elV=V.copy()
    def hedef(s,T):
        he=np.zeros((s.N,3)); Yt=np.zeros((s.n,3)); d=T["_d"]
        for a,i in s.ix.items():
            if a=="gov": he[i]=KM.gov(d,s.X[i])
            elif a[:4]=="onuc":   # ön kolun uç yarısı: burulma elden gelir
                b=a[4]; R,t=T["on"+b]; f=un(WR[b]-EL[b]); q=KM.lg(R.T@T["el"+b][0]); pr=q@f; u=np.clip(((s.X[i]-EL[b])@f)/KM.LO,0,1); r=KM.Ro.from_rotvec(np.outer(sm(.3,1.,u)*pr,f)).as_matrix(); he[i]=(np.einsum("nij,nj->ni",r,s.X[i]-EL[b])+EL[b])@R.T+t
            else: R,t=T[a]; he[i]=s.X[i]@R.T+t
        for a,i in s.pay: 
            if a=="gov": Yt[i]=KM.gov(d,s.V[i])
            else: R,t=T[a]; Yt[i]=s.elV[i]@R.T+t
        return he,Yt
    def carp(s): s.cS=(s.wC+s.WT*s.tem)*s.aa; A=(s.AS+s.St@sp.diags(s.cS+s.cv)@s.S).tocsr()[s.sira][:,s.sira].tocsc(); s.lu=sla.splu(A,permc_spec="NATURAL",diag_pivot_thresh=0,options=dict(SymmetricMode=True))
    def coz(s,b): o=np.empty_like(b); o[s.sira]=s.lu.solve(b[s.sira]); return o
    def normal(s,P): f=s.f4; a=np.cross(P[f[:,2]]-P[f[:,0]],P[f[:,3]]-P[f[:,1]]); N=np.stack([np.bincount(f.ravel(),np.repeat(a[:,k],4),s.n) for k in range(3)],1); return N/np.maximum(no(N)[:,None],1e-15)*s.sgn
    def kutup(s):
        F_=(s.G@s.x).reshape(s.m,3,3)
        def f(Fm):
            U,g,Vt=np.linalg.svd(Fm); d=np.sign(np.linalg.det(U)*np.linalg.det(Vt)); g[:,2]*=d; U[:,:,2]*=d[:,None]; y=np.maximum(g,.15)
            for _ in range(4): c=y.prod(1)-1; gr=np.stack([y[:,1]*y[:,2],y[:,0]*y[:,2],y[:,0]*y[:,1]],1); lam=((gr*(y-g)).sum(1)-c)/((gr**2).sum(1)+1e-9); y=np.maximum(g+gr*lam[:,None],.12)
            return s.wS*(U@Vt)+s.wV*((U*y[:,None,:])@Vt)
        return np.concatenate(list(HV.map(f,np.array_split(F_,40))))
    def donus(s,Y,Nn):
        e=Y[s.ek[:,1]]-Y[s.ek[:,0]]; C=np.stack([np.bincount(s.ek[:,0],s.eV[:,i]*e[:,j],s.n) for i in range(3) for j in range(3)],1).reshape(-1,3,3)+1e-5*np.einsum('ij,ik->ijk',s.NV,Nn); U,_,Vt=np.linalg.svd(C); d=np.sign(np.linalg.det(U)*np.linalg.det(Vt)); Vt[:,2]*=d[:,None]; return np.transpose(U@Vt,(0,2,1))
    def temas(s,Y,Nn):
        V=s.V; d,k=cKDTree(Y).query(Y,k=32,distance_upper_bound=.04,workers=10); ok=k<s.n; j=np.where(ok,k,0); rd=no(V[j]-V[:,None]); uz=ok&((s.bl[j]!=s.bl[:,None])|(s.bl[j]==12))&(rd>.032)&(rd>2.2*d)&((Nn[j]*Nn[:,None]).sum(2)<-.1); va=uz.any(1); il=np.argmax(uz,1); jj=j[np.arange(s.n),il]; dv=Y-Y[jj]; g=(dv*Nn[jj]).sum(1); va&=(no(dv-g[:,None]*Nn[jj])<.7*abs(g)+.006)&(g>-.020); return va,jj,g
    def git(s,T,tekrar,son=False,carpan=8):
        he,Yt=s.hedef(T); 
        if s.lu is None: s.carp()
        if hasattr(s,"heo"): s.x=s.x+s.coz(s.bw[:,None]*(he-s.heo)+s.St@(s.cv[:,None]*(Yt-s.Yto)))
        s.heo,s.Yto=he,Yt; s.xo=s.x.copy(); w=1.; say=0; H2=s.H**2
        for it in range(tekrar):
            P=s.kutup(); rhs=s.Gt@(np.repeat(s.vn,3)[:,None]*P.reshape(-1,3))*H2+s.bw[:,None]*he; Y=s.S@s.x; Y=Y+(s.kat[:,None]**2)*(Yt-Y); Nn=s.normal(Y); hf=Y.copy()
            if it%2==0: s.va,s.jj,g=s.temas(Y,Nn)
            else: g=((Y-Y[s.jj])*Nn[s.jj]).sum(1)
            b=s.va&(g<.0008); pay=np.where(s.kat[s.jj]<.7,.5,1.); hf[b]+=Nn[s.jj[b]]*((.0008-g[b])*pay[b]*1.2)[:,None]
            t_=s.zem+s.hv*np.clip(-Nn[:,2],0,1); q=(hf[:,2]<t_)&(s.kat<.99); hf[q,2]=t_[q]+.15*(t_[q]-hf[q,2]); bb=np.zeros(s.n,bool)
            for a,c,r in s.barlar: e=un(c-a); u=(hf-a)@e; v=hf-a-u[:,None]*e; L=no(v); m=(L<r+s.hv*.5)&(s.kat<.99); hf[m]+=v[m]/L[m][:,None]*((r+s.hv[m]*.5)-L[m])[:,None]*1.1; bb|=m
            if it%carpan==carpan//2 and (not son or it<tekrar-16):
                yt=(b|q|bb).astype(float)
                if abs(yt-s.tem).sum()>(E("CES",60) if son else E("CESY",350)): s.tem=yt; s.carp(); say=0
            R=s.donus(Y,Nn)[s.bi]; rhs+=s.LSt@(s.BET*np.einsum('ijk,ik->ij',R,s.LV))+s.St@(s.cS[:,None]*hf+s.cv[:,None]*Yt); y=s.coz(rhs); say+=1; rho=.9
            if son and say>=4: w=2/(2-rho**2) if say==4 else 4/(4-rho**2*w)
            else: w=1.
            xn=s.xo+w*(y-s.xo); s.xo=s.x; dx=no(xn-s.x); s.x=xn
        s.rap=dict(hareket=(1000*np.percentile(dx,[50,99.9])).round(3).tolist(),iciçe=int((s.va&(g<-.002)).sum()),derin=round(-1000*g[s.va].min(),1) if s.va.any() else 0,ters=int((np.linalg.det((s.G@s.x).reshape(s.m,3,3))<=0).sum()),deger=int(q.sum()),kemik=(1000*np.percentile(no(s.x-he)[s.bw>20],[50,99])).round(1).tolist(),sn=round(time.time()-s.t0)); return s.rap
    def deri(s): Y=s.S@s.x; return Y+(sm(0,1,s.kat)[:,None])*(s.Yto-Y)
