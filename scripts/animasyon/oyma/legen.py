"""legen.py GOVDE_mm LEGEN_mm cikti.npz cikti_bas.npz [YAY=.6] : başlangıç duruşunda (T0_bas) gövdeyi GOVDE, leğeni LEGEN mm indirir.
Bel bandındaki gerilme kapanır; el, ayak ve diz yerinde kalır; dirsek iki kemik hesabıyla bükülür; leğen inince altındaki et yassılıp yana ve arkaya yayılır."""
import numpy as np,sys,os
from iskel import hd,B,rij
d,e=float(sys.argv[1])/1000,float(sys.argv[2])/1000; YAY=float(sys.argv[5]) if len(sys.argv)>5 else .6; OM=float(os.environ.get("OM",0))/1000; GIR=os.environ.get("GIR","T0_bas.npz")
no=lambda a:np.linalg.norm(a,axis=-1); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
D=np.load("D_0_B.npz")["P"].astype(float); K=np.load(GIR); P=K["P"].astype(float); Q=np.load("B_din.npz")["Q"]; W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"].astype(float); w/=w.sum(1,keepdims=True); A={a:w[:,i] for i,a in enumerate(ad)}; x,y,z=D.T; n=len(P); u=np.zeros((n,3))
on=sm(.03,-.05,y)   # 1 = önde: indirme geniş alana yayılır; arkada yalnız gerilmiş bantta
r=(1-on)*sm(1.085,1.185,z)+on*sm(1.02,1.30,z); kol={s:A["kl"+s]+A["el"+s] for s in "LR"}; gov=1-kol["L"]-kol["R"]
bac=(z<1.02); leg_=sm(.66,1.0,z)*(1-r); zf=P[:,2]-.018; alt=sm(0,.11,zf)
u[:,2]-=gov*(r*d+leg_*e*alt)
if e>0:
    c=P[(abs(x)<.12)&(y>0)&(z>.9)&(z<1.05)].mean(0); b=YAY*e/.09*np.exp(-((zf-.035)/.035)**2)*sm(.86,.95,z)*sm(1.12,1.0,z)*sm(-.03,.03,y)*gov; dx=P[:,0]-c[0]; dx=dx*np.exp(-(dx/.20)**4); dy=np.clip(P[:,1]-c[1],0,None); u[:,0]+=b*dx; u[:,1]+=b*dy*sm(.0,.06,y)
for s,k in(("L",1),("R",-1)):   # OM: elle yaslanınca omuz kuşağı gövdeye göre bu kadar yukarıda kalır
    c_=hd[B.index("upperarm01."+s)]; u[:,2]+=OM*gov*np.exp(-(((x-c_[0])/.085)**2+((z-c_[2]-.02)/.10)**2))
    def ek(ad_,r_=.06): c=hd[B.index(ad_)]; i=np.flatnonzero((no(D-c)<r_)&(kol[s]>.3))[::5]; R,t=rij(D[i],P[i]); return R@c+t,c
    (S,Sr),(E_,Er),(H,Hr)=ek("upperarm01."+s,.08),ek("lowerarm01."+s),ek("wrist."+s,.05); S2=S-[0,0,d-OM]; a,b=no(E_-S),no(H-E_); g=H-S2; L=no(g); g/=L; ca=(a*a+L*L-b*b)/(2*a*L); assert abs(ca)<1,(s,a,b,L); f=(E_-S2)-((E_-S2)@g)*g; f/=no(f); E2=S2+a*ca*g+a*np.sqrt(1-ca*ca)*f
    aci=lambda p,q,o:np.degrees(np.arccos(np.clip((p-q)@(o-q)/no(p-q)/no(o-q),-1,1))); print(s,"dirsek açısı",aci(S,E_,H).round(1),"->",aci(S2,E2,H).round(1),"dirsek kayması mm",(1000*(E2-E_)).round(1))
    def don(p,q): p=p/no(p); q=q/no(q); v=np.cross(p,q); c=p@q; V=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+V+V@V/(1+c)
    R1=don(E_-S,E2-S2); R2=don(H-E_,H-E2); u1=(P-S)@R1.T+S2-P; u2=(P-H)@R2.T+H-P
    ax=(Er-Sr)/no(Er-Sr); bx=(Hr-Er)/no(Hr-Er); t1=(D-Er)@((ax+bx)/no(ax+bx)); t2=(D-Hr)@bx; q=sm(-.06,.06,t1)[:,None]; el=sm(-.05,.0,t2)[:,None]; ua=(1-q)*u1+q*u2*(1-el); u+=kol[s][:,None]*ua
u*=1; P2=P+u; a=np.cross(P2[Q[:,2]]-P2[Q[:,0]],P2[Q[:,3]]-P2[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),n) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); N=np.where((no(u)>1e-7)[:,None],N,K["N"])
np.savez(sys.argv[3],P=P2.astype("f4"),N=N.astype("f4")); H_=dict(np.load("z_bas_bas.npz")); H_["V"]=(H_["V"]-np.array([0,0,d],"f4")).astype("f4"); np.savez(sys.argv[4],**H_)
for ad_,m in(("el",(A["elL"]+A["elR"]>.95)),("ayak",z<.2),("diz",(z>.55)&(z<.66)),("baş dibi",z>1.52)): print(ad_,"kayma mm en çok",(1000*no(u[m])).max().round(1) if m.any() else "-")
print("en alt z",P2[:,2].min().round(4))
