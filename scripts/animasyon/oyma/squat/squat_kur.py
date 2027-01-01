"""squat_kur.py : squat'ın alt pozunun iskeleti ve bölge dışı derisi. Diz, dizler yukarıda oturuştan (111 derece) alınır; ayak ayaktan; gövde ayaktan, leğenle birlikte öne eğilir; kollar önde.
Çıktı: temel63/B_squat.npz (P,N), p_squat.npz (leğen, diz), baş ağı B_squat.npz. Ortam: KAVAL (öne eğim), DIZ (büküm), YAW (diz ve ayak ucu yönü), LEG (leğen eğimi), SIRT (omurgada ek bükülme), BOYUN, KOL (yatayın altı, derece), ARA (bilek x), OMZ (omuz kuşağının payı)"""
import numpy as np,os; from scipy.spatial.transform import Rotation as Ro; from iskel import D,hd,B,h3,B3,rij,A; from scipy.ndimage import gaussian_filter1d as gf
F=lambda a,b:float(os.environ.get(a,b)); no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:a/no(a)[...,None]; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); rd=np.radians
rot=lambda e,a:Ro.from_rotvec(np.multiply.outer(np.asarray(a,float),un(np.asarray(e,float)))).as_matrix(); uy=lambda R,p:np.einsum("nij,nj->ni",R,p)
def don(p,q): p=un(p); q=un(q); v=np.cross(p,q); return Ro.from_rotvec(v/max(no(v),1e-12)*np.arctan2(no(v),p@q)).as_matrix()
ST=np.load("N_ayakta.npz")["P"].astype(float); OR=np.load("N_orta.npz")["P"].astype(float); n=len(D); x,y,z=D.T; mi=np.load("ayna.npy"); Q=np.load("B_din.npz")["Q"]; kol={s:A["kl"+s]+A["el"+s] for s in "LR"}; kt=kol["L"]+kol["R"]; J=lambda a:hd[B.index(a)].astype(float)
ZT=.018; kav,dizb,yaw=rd(F("KAVAL",26)),rd(F("DIZ",114)),rd(F("YAW",25)); O=ST.copy(); M=np.tile(np.eye(4),(1,163,1,1))
# --- sol bacak (sağ = ayna)
hc,kc,an=J("upperleg01.L"),J("lowerleg01.L"),J("foot.L"); Lk=no(kc-an); Lu=no(kc-hc); r=np.array([np.sin(yaw),-np.cos(yaw),0]); b=x>-1e-6
An=np.array([F("ARA",.165),0,an[2]+ZT-ST[z<.1][:,2].min()]); Kn=An+Lk*(np.sin(kav)*r+np.cos(kav)*np.array([0,0,1])); sd=un(An-Kn)    # kaval yönü (dizden aşağı)
nn=un(np.cross(sd,np.array([0,0,1.]))); nn*=np.sign(nn@np.cross(-r,sd)) ; t=rot(nn,-dizb)@sd if (rot(nn,-dizb)@sd)[1]<(rot(nn,dizb)@sd)[1] else rot(nn,dizb)@sd   # uyluk yönü (kalçadan dize)
Hc=Kn-Lu*t; print("bilek",An.round(3),"diz",Kn.round(3),"kalça",Hc.round(3),"uyluk yataya açı",np.degrees(np.arcsin(-t[2])).round(1))
g=lambda P,m:rij(D[m][::5],P[m][::5]); ux=(z<.76)&(z>.69)&b&(x<.25); sx=(z<.45)&(z>.25)&b; Ru,tu=g(OR,ux); Rs,ts=g(OR,sx); to,so=Ru@un(kc-hc),Rs@un(an-kc); bo=np.degrees(np.arccos(to@so)); nO=un(np.cross(to,so)); nS=un(np.cross(t,sd)); fr=lambda a,c:np.stack([a,c,np.cross(a,c)],1); Rg=fr(t,nS)@fr(to,nO).T; Ko=.5*(Ru@kc+tu+Rs@kc+ts)
X=(OR-Ko)@Rg.T+Kn; ek=dizb-rd(bo); q=sm(.70,.545,z); i=np.flatnonzero(b&(z<.9)&(kt<.02)); Xb=X[i]; w=q[i]; Xb=Kn+uy(rot(nS,ek*(w-0)),Xb-Kn); print("dizde ek büküm",np.degrees(ek).round(1),"oturuştaki",bo.round(1))
RsN=rot(nS,ek)@Rg@Rs; # kavalın son dönüşü; ayak: kavalın yönü (yaw) kalır, taban yere paralel
tb=(x>0)&(z<.03); hl=D[tb&(y>.03)].mean(0); pr=D[tb&(y<-.13)].mean(0); ayo=np.degrees(np.arctan2((pr-hl)[0],-(pr-hl)[1])); ya=F("YAW",25)+F("AYD",-2)-ayo; Rfo=rot([0,0,1.],rd(ya)); print("ayağın kendi dışa açıklığı",ayo.round(1),"ek dönüş",ya.round(1))
d=ST[i]; rel=Ro.from_matrix(Rfo@RsN.T).as_rotvec(); a0=an+[0,0,0]; kv=(d-a0)@RsN.T+An; wf=sm(.155,.035,D[i,2]); tw=Ro.from_matrix(Rfo@RsN.T).as_matrix()@sd@sd*0; bu=np.arctan2(*(lambda v:(v@np.cross(-sd,un(r-(r@sd)*sd)),v@un(r-(r@sd)*sd)))((lambda v:v-(v@sd)*sd)(Rfo@un((pr-hl)*[1,1,0])))); bu0=np.arctan2(*(lambda v:(v@np.cross(-sd,un(r-(r@sd)*sd)),v@un(r-(r@sd)*sd)))((lambda v:v-(v@sd)*sd)(RsN@un((pr-hl)*[1,1,0])))); db=bu-bu0; print("kavala yayılan burulma",np.degrees(db).round(1)); Tb=rot(-sd,db); rel=Ro.from_matrix(Rfo@(Tb@RsN).T).as_rotvec(); wb=sm(.46,.07,D[i,2]); bur=lambda p:uy(rot(-sd,db*wb),p-An)+An; kv=bur(kv); Xb=np.where(D[i,2][:,None]<.47,bur(Xb),Xb); ayk=uy(Ro.from_rotvec(wf[:,None]*rel).as_matrix(),kv-An)+An; m=sm(.20,.30,D[i,2])[:,None]; kx=(X[i]-0); BL=(1-m)*ayk+m*Xb; print("bilek bükülmesi derece",np.degrees(no(rel)).round(1))
# --- leğen ve gövde
Rp=rot([1,0,0],rd(F("LEG",32))); Pc=np.array([0,hc[1],hc[2]]); tp=np.array([0,Hc[1],Hc[2]])-Rp@Pc; kay=Hc[0]-hc[0]; print("leğen genişlik farkı mm",(1000*kay).round(1))
BL[:,0]-=kay*1.0  # ayak aralığı, kalça genişliği tutsun diye içe alınır
Kn=Kn-[kay,0,0]; An=An-[kay,0,0]; Hc=Hc-[kay,0,0]
ts=np.linspace(.9,1.75,851); C=np.stack([0*ts,.03+0*ts,ts],1); aci=F("SIRT",1)*sm(1.14,1.42,ts)-F("BOYUN",22)*sm(1.49,1.64,ts); Rt=rot([1,0,0],rd(aci)); C2=C[0]+np.cumsum(np.einsum("nij,nj->ni",Rt,np.diff(C,axis=0,prepend=C[:1])),0)
def egri(p,s): j=np.clip(np.round((s-.9)/.001).astype(int),0,850); return uy(rot([1,0,0],rd(np.interp(s,ts,aci))),p-np.c_[0*s,.03+0*s,s])+np.stack([np.interp(s,ts,C2[:,k]) for k in range(3)],1)
se=z*(1-sm(.02,.6,kt))+1.47*sm(.02,.6,kt); G=egri(ST,se)
# --- kollar
for s,k in(("L",1),("R",-1)):
    Sg=egri(J("upperarm01."+s)[None],np.array([1.47]))[0]; c0=egri(J("clavicle."+s)[None],np.array([1.49]))[0]; iR=Rp.T; hed=np.array([-k*F("IC",.10),-np.cos(rd(F("KOL",22))),-np.sin(rd(F("KOL",22)))]); hed=un(iR@hed)   # gövde ekseninde hedef yön
    ua=un(J("lowerarm01."+s)-J("upperarm01."+s)); Rt_=rot([1,0,0],rd(np.interp(1.47,ts,aci))); ua=Rt_@ua; Rd=don(ua,hed); rv=Ro.from_matrix(Rd).as_rotvec(); pay=F("OMZ",.22)
    q=sm(.03,.20,x*k)*sm(1.30,1.45,se); q=np.maximum(q,kol[s]); j=np.flatnonzero((q>0)&(x*k>-.01)); yR=Ro.from_rotvec(rv*pay*q[j][:,None]).as_matrix(); G[j]=uy(yR,G[j]-c0)+c0; Sg=Ro.from_rotvec(rv*pay).as_matrix()@(Sg-c0)+c0
    j=np.flatnonzero(kol[s]>1e-5); rest=Ro.from_matrix(rot(hed,rd(k*F("BUR",18)))@Rd@Ro.from_rotvec(rv*pay).as_matrix().T).as_rotvec(); G[j]=uy(Ro.from_rotvec(rest*kol[s][j][:,None]).as_matrix(),G[j]-Sg)+Sg; print(s,"omuz dönüşü",np.degrees(no(rv)).round(),"kuşak payı",np.degrees(no(rv)*pay).round())
G=G@Rp.T+tp
# --- birleştir: uyluk ile leğen arasında kaba geçiş (çözücü burayı yeniden hesaplar)
RuN=Rg@Ru; uy_=(D[i]-hc)@RuN.T+Hc; w=sm(.80,.72,D[i,2])[:,None]; BL=np.where(D[i,2][:,None]>.72,w*BL+(1-w)*uy_,BL); g_=sm(1.10,.93,D[i,2]+.25*np.maximum(D[i,1],0)*0)[:,None]; G[i]=(1-g_)*G[i]+g_*BL
S=np.array([-1,1,1.]); sag=x<-1e-6; alt=(z<1.12)&(kt<.02); O=G; O[sag&alt]=(O[mi]*S)[sag&alt]
a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),n) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); u=(z>1.2)&(kt<.01); N*=np.sign((N[u]@Rp*np.load("N_ayakta.npz")["N"][u]).sum())
np.savez("temel63/B_squat.npz",P=O.astype("f4"),N=N.astype("f4"))
def yaz(ad,R,p0,p1): M[0,B3.index(ad),:3,:3]=R; M[0,B3.index(ad),:3,3]=p1-R@p0
yaz("root",Rp,Pc,Rp@Pc+tp); yaz("lowerleg01.L",RsN,kc,Kn); yaz("lowerleg01.R",np.diag(S)@RsN@np.diag(S),kc*S,Kn*S); np.savez("p_squat.npz",M=M)
H=dict(np.load("B_ayakta.npz")); V=H["V"].astype(float); H["V"]=(egri(V,np.full(len(V),1.70))@Rp.T+tp).astype("f4"); np.savez("B_squat.npz",**H); np.save("temel63/p_squat_h.npy",np.load("w5_s_h.npy")); open("c/z_squat.log","w").write("")
print("en alçak z",O[:,2].min().round(4),"baş üstü",H["V"][:,2].max().round(3))
