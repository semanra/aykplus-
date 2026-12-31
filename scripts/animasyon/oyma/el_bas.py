"""el_bas.py girdi.npz cikti.npz solX,solY sagX,sagY [solYon sagYon] : destek ellerini yere düz bastırır (omuz ve gövde 0 fark).
X,Y = bileğin yerdeki yeri (m), Yon = parmakların baktığı yön (derece, 0 = +x, 90 = arkaya). El dinlenme biçiminden kurulur: avuç düz, parmaklar eklem eklem yere iner,
bilek yay biçiminde bükülür, ön kol iki kemik hesabıyla yerine gelir, burulma bütün ön kola dağılır."""
import numpy as np,sys,os; from scipy.spatial.transform import Rotation as Ro; from scipy.optimize import least_squares
import siklastir as SK; from iskel import hd,B; from elolc import nok,rij
E_=lambda a,b:float(os.environ.get(a,b)); ZF=.018; Q=np.load("B_din.npz")["Q"]; n=SK.n
no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:a/no(a)[...,None]; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); D=np.load("D_0_B.npz")["P"].astype(float); K=np.load(sys.argv[1]); P=K["P"].astype(float); G=np.load("govde2.npz",allow_pickle=True); W0=G["W"].astype(float); tl=G["tail"].astype(float); J=lambda a:hd[B.index(a)].astype(float)
A=np.load("agirlik.npz"); ad=[str(a) for a in A["ad"]]; w=A["W"].astype(float); w/=w.sum(1,keepdims=True); mi=np.load("ayna.npy")
s_=np.linspace(0,1,17); b0=np.stack([np.outer(1-s_,1-s_),np.outer(1-s_,s_),np.outer(s_,s_),np.outer(s_,1-s_)],-1).reshape(-1,4); kose=SK.grid[:,[0,0,16,16],[0,16,16,0]]
def yogun(v):   # kontrol ağındaki ağırlığı 2,4 milyon köşeye yumuşak yay
    q=(v[kose]@b0.T); o=np.zeros(n); o[SK.grid.reshape(len(kose),-1).ravel()]=q.ravel(); return o
def yum(v,k,m):  # dört köşe ortalamasıyla yumuşatma (yalnız m bölgesi)
    q=Q[m[Q].any(1)]
    for _ in range(k): o=v[q].mean(1); s=np.bincount(q.ravel(),np.repeat(o,4),n); c=np.bincount(q.ravel(),minlength=n); v=np.where(c>0,s/np.maximum(c,1),v)
    return v
def don(p,q): p=un(p); q=un(q); v=np.cross(p,q); return Ro.from_rotvec(v/max(no(v),1e-12)*np.arctan2(no(v),p@q)).as_matrix()
def rot(eks,a): return Ro.from_rotvec(np.asarray(eks)*a).as_matrix()
O=P.copy(); arg=[list(map(float,a.split(","))) for a in sys.argv[3:5]]; yon=[float(a) for a in sys.argv[5:7]] if len(sys.argv)>5 else [None,None]
for si,s in enumerate("LR"):
    kol=w[:,ad.index("kl"+s)]+w[:,ad.index("el"+s)]; m=np.flatnonzero(kol>1e-6); d=D[m]; k=1 if s=="L" else -1; N0=nok(P,s); S,E,H0=N0["S"],N0["E"],N0["H"]; Hr=J("wrist."+s); Er=J("lowerarm01."+s); kk=[J(f"finger{i}-1.{s}") for i in range(2,6)]; Or=np.mean(kk,0); bx=un(Hr-Er); a_=un(Or-Hr)
    # --- parmak ağırlıkları
    par=np.zeros((len(m),5,3)); el=np.zeros(n,bool); el[m]=True
    for i in range(5):
        for j in range(3): par[:,i,j]=yum(yogun(W0[:,B.index(f"finger{i+1}-{j+1}.{s}")]),12,el)[m]
    par[:,0,0]+=0; avuc=1-par.sum((1,2)); avuc=np.clip(avuc,0,1)
    ss=np.flatnonzero((abs((d-Hr)@bx+.125)<.025)); FR,Ft=rij(d[ss],P[m][ss]); fe=un(FR@bx); H0=FR@Hr+Ft; H0=H0+fe*(E_("BOY",.277)-(H0-E)@fe)   # bileğin düz ön kola göre yeri; ön kol boyu önceki pozla aynı
    th=(d-Hr)@un(bx+a_); el_=th>.0      # el tarafı
    # --- avuç düzlemi: yatay, parmak yönü psi
    psi=np.radians(yon[si]) if yon[si] is not None else np.arctan2(arg[si][1]-S[1],arg[si][0]-S[0]); f=np.array([np.cos(psi),np.sin(psi),0]); yan=un(kk[0]-kk[3]); yan=un(yan-(yan@a_)*a_); nr=np.cross(a_,yan); nr*=np.sign(nr@un((J("finger3-2."+s)-J("finger3-1."+s))*0+np.array([k*1.,0,0])))  # nr: elin sırtı dışa bakar (dinlenmede avuç gövdeye dönük)
    R0=np.stack([f,np.cross([0,0,1.],f),[0,0,1.]],1)@np.stack([a_,np.cross(nr,a_),nr],1).T
    pal=(avuc>.9)&(th>.012); top=pal&(th<.045); kok=pal&(th>.07); yn=(d-Or)@yan
    def egim(x):
        R=rot(R0@yan,x[0])@rot(f,x[1])@R0; z=(d@R.T)[:,2]; g=lambda q:np.percentile(z[q],.7)
        return [g(top)-g(kok)-E_("KOKALT",0)/1000, g((top|kok)&(yn>.008))-g((top|kok)&(yn<-.012))]
    x=least_squares(lambda x:np.array(egim(x))*100,[0,0],diff_step=1e-3).x; Rh=rot(R0@yan,x[0])@rot(f,x[1])@R0; zp=(d@Rh.T)[:,2]; bas=np.percentile(zp[top|kok],.7); BAT=E_("BAT",2.5)/1000
    # --- parmaklar: her boğum yere kadar
    M=lambda R,c0,c1:(R,c1-R@c0); hed=ZF-BAT; Th=np.array([0,0,hed-bas]); T={}
    for i in range(5):
        c=J(f"finger{i+1}-1.{s}"); Rp=Rh; cp=Rh@c+Th; ac=[]
        if i==0: bo=un(J("finger1-2."+s)-c); hy=np.cross(f,[0,0,1.])*(1 if ((Rh@yan)@np.cross(f,[0,0,1.]))>0 else -1); BA=np.radians(E_("BASP",48)); hedy=np.cos(BA)*f+np.sin(BA)*hy; v=Rh@un(tl[B.index("finger1-3."+s)]-c); v2=v*[1,1,0]; Rp=don(v,un(un(v2)*0+hedy)+[0,0,v[2]*0])@Rh
        for j in range(3):
            jj=J(f"finger{i+1}-{j+1}.{s}"); uc=J(f"finger{i+1}-{j+2}.{s}") if j<2 else tl[B.index(f"finger{i+1}-3.{s}")]; q=par[:,i,j]>.75; yo=Rp@un(uc-jj); eks=un(np.cross(yo,[0,0,1.])); best=None
            for an in np.radians(np.arange(-45,46,1.)):
                R=rot(eks,an)@Rp; z=((d[q]-jj)@R.T)[:,2]+cp[2]; e=abs(np.percentile(z,1.5)-(ZF-E_("PBAT",1.2)/1000))+.00006*abs(np.degrees(an))+ (.0004*max(0,-np.degrees(an)-12) if i else 0)
                u_=(R@(uc-jj)+cp)[2]-ZF; e+=E_("DUZ",.8)*abs(u_-(.008 if j==2 else .0095+.0015*(j==0))) if i else .25*abs(u_-(.0085 if j==2 else .013)); e+=(.0003*max(0,-np.degrees(an)-4) if (i and j) else 0)
                if best is None or e<best[0]: best=(e,an,R)
            R=best[2]; ac.append(round(np.degrees(best[1]))); T[i,j]=(R,cp-R@jj); cp=R@uc+cp-R@jj; Rp=R
        print(s,"parmak",i+1,"eklem açıları",ac,"uç yüksekliği mm",round(1000*(cp[2]-ZF),1))
    X=(d@Rh.T+Th)*avuc[:,None]
    for (i,j),(R,t) in T.items(): X+=par[:,i,j][:,None]*(d@R.T+t)
    X/=np.maximum(avuc+par.sum((1,2)),1e-9)[:,None]
    # --- yere yerleştir
    Hh=Rh@Hr+Th; kay=np.array([arg[si][0]-Hh[0],arg[si][1]-Hh[1],0]); X+=kay; Hh=Hh+kay
    # --- bilek yayı: ön kol yönü bilinmeden önce iki adımda çöz
    T0,T1=-E_("YAYA",38)/1000,E_("YAYE",26)/1000; tg=np.linspace(-.40,T1,900); dt=tg[1]-tg[0]
    def ekse(t): q=sm(-.02,.02,t)[:,None]; return un((1-q)*bx+q*a_)
    dr=ekse(tg); pr=np.cumsum((dr[1:]+dr[:-1])*dt/2,0); pr=np.vstack([[0,0,0],pr]); i0=np.argmin(abs(tg)); pr=pr-pr[i0]+Hr
    aO,bO=no(E-S),no(H0-E); H2=Hh.copy(); lam=0.
    LM=np.sqrt(aO**2+bO**2-2*aO*bO*np.cos(np.radians(E_("DIRSEK",164))))
    for _ in range(40):
        g=H2-S; L=no(g)
        if L>LM: r_=g*[1,1,0]; sh=-un(r_)*min((L-LM)*L/no(r_),.03); kay=kay+sh; X+=sh; Hh=Hh+sh; H2=H2+sh; g=H2-S; L=min(no(g),LM)
        g=g/no(g); ca=(aO**2+L*L-bO**2)/(2*aO*L); assert abs(ca)<1,(s,"kol yetmiyor",L,aO+bO); q=(E-S)-((E-S)@g)*g; q=un(q); q=rot(g,np.radians(E_("DIR"+s,0)))@q; E2=S+aO*ca*g+aO*np.sqrt(1-ca*ca)*q; on=un(H2-E2)
        Rf=don(Rh@bx,on)@Rh; rv=Ro.from_matrix(Rh@Rf.T).as_rotvec(); Rs=Ro.from_rotvec(sm(T0,T1,tg)[:,None]*rv).as_matrix()@Rf; dc=np.einsum("nij,nj->ni",Rs,dr)*(1+lam*sm(.0,-.05,tg))[:,None]; c=np.vstack([[0,0,0],np.cumsum((dc[1:]+dc[:-1])*dt/2,0)]); c=c-c[-1]+Rh@pr[-1]+Th+kay
        i1=np.argmin(abs(tg-T0)); H2=c[i1]-on*T0*1. ; H2=H2   # ön kol ekseninin bileğe uzantısı
    print(s,"bilek geriye bükümü",round(np.degrees(no(rv))),"dirsek",round(np.degrees(np.arccos(np.clip(un(S-E2)@un(H2-E2),-1,1)))),"bilek yüksekliği mm",round(1000*(c[i0][2]-ZF)),"bilek yeri",c[i0].round(3),"dirsek yeri",E2.round(3),"ön kol yere açı",round(np.degrees(np.arcsin(-on[2]))))
    # --- kolun üstü: bugünkü şeklin katı düzeltmesi
    R1=don(E-S,E2-S); R2=don(H0-E,H2-E2); p=P[m]; u1=(p-S)@R1.T+S; u2=(p-E)@R2.T+E2; ua=un(Er-J("upperarm01."+s)); t1=(d-Er)@un(ua+bx); tb=(d-Hr)@bx; q=sm(-.055,.055,t1)[:,None]; Y=(1-q)*u1+q*u2
    st=np.flatnonzero((tb>-.15)&(tb<-.10)); F0,_=rij(d[st],Y[st]); hs=(d[st]@bx-Hr@bx); c0=Y[st].mean(0); cs=np.array([np.interp(hs.mean(),tg,c[:,r]) for r in range(3)]); ax_=(cs-c0)@on; lam=ax_/(-(hs.mean())-.025); dc=np.einsum("nij,nj->ni",Rs,dr)*(1+lam*sm(.0,-.05,tg))[:,None]; c=np.vstack([[0,0,0],np.cumsum((dc[1:]+dc[:-1])*dt/2,0)]); c=c-c[-1]+Rh@pr[-1]+Th+kay; print(s,"ön kol altına yayılan uzama %",round(100*lam,1)); Fx=don(F0@bx,on)@F0; RR=Rf@Fx.T; rv2=Ro.from_matrix(RR).as_rotvec(); fi=rv2@on; print(s,"ön kolda dağıtılan burulma",round(np.degrees(fi)),"derece; istasyon sapması",round(np.degrees(no(rv2-fi*on)),2))
    qt=sm(-bO+.035,-.045,tb)*.35+np.clip((tb+bO-.035)/(bO-.08),0,1)*.65; Rt=Ro.from_rotvec((qt*fi)[:,None]*on).as_matrix(); ek=E2+on*((Y-E2)@on)[:,None]; Y1=np.einsum("nij,nj->ni",Rt,Y-ek)+ek
    # dinlenmeden: ön kolun altı ve bilek
    q_=sm(-.025,.025,th); t=(1-q_)*tb+q_*th; Ci=lambda V:np.stack([np.interp(t,tg,V[:,r]) for r in range(3)],1); pp,cc=Ci(pr),Ci(c); g_=sm(T0,T1,t); Rv=Ro.from_rotvec(g_[:,None]*rv).as_matrix()@(Rt@Fx); Y2=np.einsum("nij,nj->ni",Rv,d-pp)+cc
    eo=(st,); fark=no(Y1[st]-Y2[st]); print(s,"iki yöntem arası fark mm (birleşme)",(1000*np.percentile(fark,[50,95])).round(1))
    q=sm(-.17,-.07,tb)[:,None]; Y=(1-q)*Y1+q*Y2; q=(t>=T1)|(avuc<.999)&(th>.0); ge=sm(T1-.012,T1,t)[:,None]; ge=np.maximum(ge,(1-avuc)[:,None]*(th>0)[:,None]*0+0); Z=(1-ge)*Y+ge*X
    pf=(par.sum((1,2))>1e-4)&(th<T1); Z=np.where(pf[:,None],Y+(X-((d@Rh.T)+Th+kay)),Z)   # başparmak kökü yayın içinde kalıyorsa kendi hareketi eklenir
    # --- yer: yumuşak yassılma
    z=Z[:,2]-ZF; h=E_("SERT",1.6)/1000; al=w[m,ad.index("el"+s)]>.2; Z[:,2]=np.where(al,ZF+.0004+h*np.logaddexp(0,(z-.0004)/h),Z[:,2])
    kk_=kol[m][:,None]; O[m]=P[m]*(1-kk_)+Z*kk_ if False else P[m]+(Z-P[m])*sm(0,1,kol[m])[:,None]
u=O-P; ay=no(u)>1e-7; a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),n) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); e=np.zeros(n,bool); e[Q[ay[Q].any(1)].ravel()]=1
np.savez(sys.argv[2],P=np.where(ay[:,None],O,K["P"]).astype("f4"),N=np.where(e[:,None],N,K["N"]).astype("f4")); print("en alçak el mm",round(1000*(O[(w[:,ad.index("elL")]+w[:,ad.index("elR")])>.5][:,2].min()-ZF),2),"omuz üstü/gövde farkı",(1000*no(u[(w[:,ad.index("klL")]+w[:,ad.index("klR")]+w[:,ad.index("elL")]+w[:,ad.index("elR")])<1e-6]).max()).round(4))
