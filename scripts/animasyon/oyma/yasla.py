"""yasla.py girdi.npz cikti.npz [bas_girdi.npz bas_cikti.npz] : oturuşta gövdeyi belden geriye yaslar, omuzu gevşetir, kolu ayaktaki boy ve kalınlıkla yeniden kurar. Leğen, bacak 0 fark.
Ortam: YAT (geriye yatma, derece), KIS (oturuşta omurga çökmesi, .96 = %4), SIRT (göğüste öne yuvarlama), OMUZ (köprücük inişi, derece), BOYUN (başın geri dikilmesi), DIRSEK, UZ (kol boyu çarpanı),
ELL/ELR = "yön,uzaklık" : bileğin omuzdan yatay yönü (0 = tam arkaya, + dışa, göğse göre) ve uzaklığı (m; boşsa kolun yettiği yer). Sonra el_bas.py çalıştırılır (yazdığı satırla)."""
import numpy as np,sys,os; from scipy.spatial.transform import Rotation as Ro
import siklastir as SK; from elolc import nok,D,J,rij,w,ad; from kol_olc import dilim
F=lambda a,b:float(os.environ.get(a,b)); no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:a/no(a)[...,None]; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); rot=lambda e,a:Ro.from_rotvec(np.multiply.outer(np.asarray(a),un(np.asarray(e,float)))).as_matrix()
def don(p,q): p=un(p); q=un(q); v=np.cross(p,q); return Ro.from_rotvec(v/max(no(v),1e-12)*np.arctan2(no(v),p@q)).as_matrix()
K=np.load(sys.argv[1]); P=K["P"].astype(float); Q=np.load("B_din.npz")["Q"]; n=len(P); x,y,z=D.T; w=w/w.sum(1,keepdims=True); A={a:w[:,i] for i,a in enumerate(ad)}; kol={s:A["kl"+s]+A["el"+s] for s in "LR"}; kt=kol["L"]+kol["R"]
# --- 1) omurga eğrisi boyunca geriye yatma
S0,S1=F("S0",1.075),F("S1",1.385); se=z*(1-sm(.02,.6,kt))+1.50*sm(.02,.6,kt); ts=np.linspace(1.0,1.75,751)
zd=np.arange(1.12,1.61,.03); gv=(A["govde"]+A["kalca"]>.97)&(abs(x)<.16); M=[]
for a in zd: m=gv&(abs(z-a)<.012); R,t=rij(D[m],P[m]); M.append(R@np.array([0,.03,a])+t)
M=np.array(M); C=np.stack([np.interp(ts,zd,M[:,i]) for i in range(3)],1); ek=ts>zd[-1]; C[ek]=M[-1]+(ts[ek]-zd[-1])[:,None]*un(M[-1]-M[-3]); al=ts<zd[0]; C[al]=M[0]-(zd[0]-ts[al])[:,None]*np.array([0,0,1.])
from scipy.ndimage import gaussian_filter1d as gf; C=gf(C,18,axis=0,mode="nearest")
m=gv&(abs(z-1.40)<.02); Rg,_=rij(D[m],P[m]); yan=un((Rg@[1,0,0])*[1,1,0]); arka=np.cross([0,0,1.],yan)   # yan = figürün solu, arka = sırt yönü
aci=F("YAT",24)*sm(S0,S1,ts)-F("SIRT",0)*sm(1.28,1.48,ts)-F("BOYUN",14)*sm(1.50,1.64,ts); Rt=rot(-yan,np.radians(aci)); assert (Rt[600]@[0,0,1.]@arka)>0
dC=np.diff(C,axis=0,prepend=C[:1]); dC2=dC*(1-(1-F("KIS",1))*sm(1.12,1.18,ts)*(1-sm(1.46,1.52,ts)))[:,None]; C2=C[0]+np.cumsum(np.einsum("nij,nj->ni",Rt,dC2),0)
def egri(p,s): i=np.clip((s-1.0)/.001,0,749.999); j=i.astype(int); f=(i-j)[:,None]; c=C[j]*(1-f)+C[j+1]*f; c2=C2[j]*(1-f)+C2[j+1]*f; a=np.interp(s,ts,aci); return np.einsum("nij,nj->ni",rot(-yan,np.radians(a)),p-c)+c2
u=se>S0; bacak=A["uyL"]+A["uyR"]+A["blL"]+A["blR"]+A["ayL"]+A["ayR"]>.9999; O=P.copy(); O[u]=egri(P[u],se[u]); Rgs=rot(-yan,np.radians(np.interp(1.44,ts,aci)))@Rg; ust=Rgs@[0,0,1.]; on=Rgs@[0,-1,0]
# --- 2) omuz gevşer: köprücük ekleminden aşağı
Kk={}
for s,k in(("L",1),("R",-1)):
    c=J("clavicle."+s); m=(kt<.12)&(no(D-c)<.085); i=np.flatnonzero(m)[::5]; R,t=rij(D[i],O[i]); c2=R@c+t; q=sm(.035,.19,x*k)*sm(1.27,1.43,se)*(1-.0*z); q=np.maximum(q,kol[s]); al=np.radians(F("OMUZ"+s,F("OMUZ",5)))*q; j=np.flatnonzero(q>0); O[j]=np.einsum("nij,nj->ni",rot(on*-k,al[j]),O[j]-c2)+c2
# --- 3) kol
yaz=[]
for s,k in(("L",1),("R",-1)):
    kl=kol[s]; m=np.flatnonzero(kl>1e-6); d=D[m]; J0=[J(a+"."+s) for a in("upperarm01","lowerarm01","wrist")]; a0,b0=no(J0[1]-J0[0]),no(J0[2]-J0[1]); uz=F("UZ",1.01); a_,b_=a0*uz,b0*uz; N=nok(O,s); S=N["S"]; ua=un(J0[1]-J0[0]); ba=un(J0[2]-J0[1])
    LM=np.sqrt(a_**2+b_**2-2*a_*b_*np.cos(np.radians(F("DIRSEK",171)))); hz=.044; dz=S[2]-hz; yn,uzk=(os.environ.get("EL"+s) or "30,").split(","); mx=np.sqrt(LM**2-dz**2) if LM>dz else 0.; h=min(float(uzk),mx) if uzk else mx; psi=np.radians(float(yn)); yo=np.cos(psi)*arka+np.sin(psi)*k*yan; H=np.array([S[0]+yo[0]*h,S[1]+yo[1]*h,hz]); g=H-S; L=no(g)
    print(s,"omuz",S.round(3),"yatay yetişme cm",round(100*mx,1),"seçilen",round(100*h,1),"bilek",H.round(3)); g=un(g); ca=(a_**2+L*L-b_**2)/(2*a_*L); q=(N["E"]-S)-((N["E"]-S)@g)*g; dy=un(arka*.8+k*yan*.6); q=un(dy-(dy@g)*g); q=rot(g,np.radians(F("DIR"+s,0)))@q; E=S+a_*ca*g+a_*np.sqrt(max(0,1-ca*ca))*q; u1,f1=un(E-S),un(H-E)
    # kol boyunca bugünkü dönüş (burulma) çizelgesi
    r=[(t,R) for t,c,R,kk,_ in dilim(O,s,np.arange(.0,.47,.01)) if c is not None]; tt=np.array([a for a,_ in r]); RR=np.stack([R for _,R in r]); RR=gf(RR,3,axis=0,mode="nearest"); U,_,V=np.linalg.svd(RR); RR=U@V
    def cer(t,ek,he): # istasyon dönüşü: ekseni ek -> he, burulma çizelgeden
        Rs=np.stack([don(R@ek,he)@R for R in RR]); q=np.stack([np.interp(t,tt,Rs[:,i,j]) for i in range(3) for j in range(3)],1).reshape(-1,3,3); U,_,V=np.linalg.svd(q); return U@V
    tu=(d-J0[0])@ua; tb=(d-J0[1])@ba; t1=(d-J0[1])@un(ua+ba)
    Yu=S+np.einsum("nij,nj->ni",cer(tu,ua,u1),d-J0[0]); Yf=E+np.einsum("nij,nj->ni",cer(np.clip(tb,-.06,.225)+a0,ba,f1),d-J0[1])
    uzu=(uz-1); Yu+=uzu*np.clip(tu,0,a0)[:,None]*u1; Yf+=uzu*np.clip(tb,0,b0)[:,None]*f1; q=sm(-.05,.05,t1)[:,None]; Y2=(1-q)*Yu+q*Yf
    Rd=don(N["E"]-S,u1); rv=Ro.from_matrix(Rd).as_rotvec(); wr=sm(F("WR0",0),F("WR1",1),kl[m]) if F("WRS",0) else kl[m]; Y1=S+np.einsum("nij,nj->ni",Ro.from_rotvec(wr[:,None]*rv).as_matrix(),O[m]-S)
    g=(sm(F("G0",.45),F("G1",.97),kl[m])*sm(.0,.12,tu))[:,None]; O[m]=(1-g)*Y1+g*Y2; print("  omuzda ek dönüş",round(np.degrees(no(rv))),"derece; kolun dikeyden açısı",round(np.degrees(np.arccos(-u1[2]))),"dirsek",E.round(3)); yaz.append((H,np.degrees(np.arctan2(yo[1],yo[0]))))
O[~((u)|(kt>1e-6))]=P[~((u)|(kt>1e-6))]
ay=no(O-P)>1e-7; a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),n) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15)
e=np.zeros(n,bool); e[Q[ay[Q].any(1)].ravel()]=1; N*=np.sign((N[~e]*K["N"][~e]).sum())
np.savez(sys.argv[2],P=np.where(ay[:,None],O,K["P"]).astype("f4"),N=np.where(e[:,None],N,K["N"]).astype("f4"))
if len(sys.argv)>4:
    B=dict(np.load(sys.argv[3])); V=B["V"].astype(float); B["V"]=egri(V,np.full(len(V),1.70)).astype("f4"); np.savez(sys.argv[4],**B); print("baş yatma",round(np.interp(1.7,ts,aci),1),"derece, en üst nokta",V[:,2].max().round(3),"->",B["V"][:,2].max().round(3))
print("EL_BAS",f"{yaz[0][0][0]:.3f},{yaz[0][0][1]:.3f} {yaz[1][0][0]:.3f},{yaz[1][0][1]:.3f} {yaz[0][1]:.0f} {yaz[1][1]:.0f}")
