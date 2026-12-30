"""python duz.py bas|orta CIKTI.npz : 90/90 pozlarını yere oturtur. bas = v_otur'un kalçası yere iner; orta = et hesabının bacakları + v_otur'un üst gövdesi. Uzuv boyları korunur, eller ve ayaklar yerdeki eğimini korur."""
import numpy as np,sys,os
from scipy.spatial.transform import Rotation as Ro
D=np.load("D_0.npz")["P"].astype(float); O=np.load("v_otur.npz")["P"].astype(float); w=np.load("agirlik.npz"); W=w["W"].astype(float); ad=[str(a) for a in w["ad"]]; W/=W.sum(1,keepdims=True); A={a:W[:,i] for i,a in enumerate(ad)}
G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; hd=G["head"].astype(float); Z=.018; x,y,z=D.T; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); S=np.array([-1,1,1.])
def rij(p,q): cx,cy=p.mean(0),q.mean(0); U,_,V=np.linalg.svd((p-cx).T@(q-cy)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@V))])@V).T; return R,cy-R@cx
HAL={}
def eklem(P,ad_,r=.075):   # eklem merkezi: çevredeki derinin yerel katı hareketiyle taşınır
    c=hd[B.index(ad_)]
    if ad_ not in HAL: HAL[ad_]=np.flatnonzero(np.linalg.norm(D-c,axis=1)<r)[::9]
    i=HAL[ad_]; R,t=rij(D[i],P[i]); return R@c+t
def don(a,b):  # a yönünü b yönüne en kısa yoldan
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
et_=lambda sg:(y>.03)&(z>.86)&(z<1.0)&(x*sg>.02)&(abs(x)<.16)
def uygula(P,T): # T: ad -> (R,t)
    Y=np.zeros_like(P)
    for a in ad: R,t=T.get(a,(np.eye(3),np.zeros(3))); Y+=A[a][:,None]*(P@R.T+t)
    return Y
def egil(H,K,H2,zK):  # K'nin z'si zK olacak şekilde, yatay yönü koruyarak döndür
    v=K-H; L=np.linalg.norm(v); dz=zK-H2[2]; yat=v[:2]/np.linalg.norm(v[:2])*np.sqrt(L*L-dz*dz); v2=np.r_[yat,dz]; R=don(v,v2); return R,H2-R@H,H2+v2
def indir(P,g,gy=0.):
    """kalça+gövde g kadar iner; dizler ve bilekler kendi yüksekliğinde kalır"""
    ile=np.array([0,gy,-g]); T={"kalca":(np.eye(3),ile),"govde":(np.eye(3),ile)}
    for s in "LR":
        H,K=eklem(P,"upperleg01."+s),eklem(P,"lowerleg01."+s); R,t,K2=egil(H,K,H+ile,K[2]); T["uy"+s]=(R,t); T["bl"+s]=T["ay"+s]=(np.eye(3),K2-K)
        H,K=eklem(P,"upperarm01."+s),eklem(P,"wrist."+s,.05); R,t,K2=egil(H,K,H+ile,K[2]); T["kl"+s]=(R,t); T["el"+s]=(np.eye(3),K2-K); print(s,"diz/el kayması mm",(1000*T["bl"+s][1]).round(),(1000*(K2-K)).round())
    return uygula(P,T),ile
def oturt(P,top=.012):   # kaba et eti oturunca aşağı yayılır: kalan boşluk yumuşak bir alanla kapanır
    for sg in(1,-1):
        al=(y>.045)&(z>.865)&(z<.985)&(x*sg>.015)&(abs(x)<.15); g=P[al,2].min()-Z+.004; print("  oturma eti boşluğu",sg,round(g*1000)); g=np.clip(g,0,.05)
        P[:,2]-=g*sm(1.09,.97,z)*sm(.80,.90,z)*sm(-.03,.05,y)*sm(-.01,.03,x*sg)*sm(.21,.12,x*sg)
        al=(y>.080)&(y<.105)&(z>.84)&(z<1.0)&(x*sg>.01)&(abs(x)<.17); g=np.clip(P[al,2].min()-Z-.003,0,.050)*1.35; print("  arka yanak boşluğu",sg,round(g*1000)); P[:,2]-=g*sm(1.08,.93,z)*sm(.80,.88,z)*sm(.03,.095,y)*sm(-.01,.03,x*sg)*sm(.22,.13,x*sg)
    return P
tkol=((np.c_[abs(x),y,z]-hd[B.index("upperarm01.L")])@(hd[B.index("lowerarm01.L")]-hd[B.index("upperarm01.L")]))/((hd[B.index("lowerarm01.L")]-hd[B.index("upperarm01.L")])**2).sum(); on_=sm(.86,1.12,tkol)   # 0 üst kol, 1 ön kol
def kolbuk(P,s,k,hed):   # bileği hedefe götür, dirsek arkaya bükülür (iki kemik)
    H,E_,K=eklem(P,"upperarm01."+s),eklem(P,"lowerarm01."+s,.05),eklem(P,"wrist."+s,.05); a,b=np.linalg.norm(E_-H),np.linalg.norm(K-E_); c=hed-H; L=min(np.linalg.norm(c),(a+b)*.997); c/=np.linalg.norm(c); u=(a*a-b*b+L*L)/(2*L); h_=np.sqrt(max(a*a-u*u,0)); p=np.array([k*.35,1.,.1]); p-=(p@c)*c; p/=np.linalg.norm(p); E2=H+u*c+h_*p; K2=H+L*c
    R1=don(E_-H,E2-H); R2=don(K-E_,K2-E2); print(s,"dirsek bükülmesi",round(np.degrees(np.arccos((E2-H)@(K2-E2)/a/b))),"bilek",K2.round(3)); U1=P@R1.T+H-R1@H; U2=P@R2.T+E2-R2@E_; w1=A["kl"+s]; w2=A["el"+s]; Uk=U1*(1-on_[:,None])+U2*on_[:,None]; return P+w1[:,None]*(Uk-P)+w2[:,None]*(K2-K)
def bosluk(P): return {sg:round(1000*(P[et_(sg),2].min()-Z),1) for sg in(1,-1)}
if __name__=="__main__":
    if sys.argv[1]=="bas":
        print("kaba et boşluğu mm",bosluk(O)); P=O; top=0
        for _ in range(3): g=min(bosluk(P).values())/1000+.012; P,i=indir(P,g); top+=g; print("indi",round(g*1000),bosluk(P))
        for s,k in(("L",1),("R",-1)):   # ayak kenarı topuktan parmağa yere değsin; kaydırma kaval boyunca söner
            f=(z<.13)&(x*k>0)&(A["ay"+s]>.5); no_=np.array([-.17,-.11,-.05,.01,.06]); al=np.array([P[f&(abs(y-q)<.028),2].min() for q in no_])-Z-.002; print("ayak altı boşluğu mm (parmak->topuk)",s,(1000*al).round())
            c=np.polyfit(no_,np.clip(al,0,.05),1); dz=np.clip(np.polyval(c,np.clip(y,-.19,.07)),0,.05); u_=np.clip((.50-z)/.42,0,1)**1.3*(x*k>0)*(abs(x)<.33)*(z<.5); P[:,2]-=u_*(dz*sm(.20,.09,z)+np.polyval(c,.02)*(1-sm(.20,.09,z)))
            print("   sonra",[round(1000*(P[f&(abs(y-q)<.028),2].min()-Z)) for q in no_])
        P=oturt(P); kay=(np.eye(3),np.array([0,0,-top])); print('bilekler',[eklem(P,'wrist.'+s,.05).round(3) for s in 'LR'])
    else:
        import siklastir as SK
        M=SK.subdiv(np.load("e_orta.npz")["V"][-1].astype("f4")).astype(float); g=(z>1.30)&(z<1.48)&(abs(x)<.12); Rg,tg=rij(O[g][::40],M[g][::40]); U=O@Rg.T+tg
        u=np.maximum(sm(1.10,1.27,z),A["klL"]+A["klR"]+A["elL"]+A["elR"]); P=U*u[:,None]+M*(1-u[:,None]); print("kaba et boşluğu mm",bosluk(P))
        # kollar simetrik, eller v_otur'daki gibi yerde (yalnız düşey eksende döner)
        T={}; dv={s:None for s in "LR"}
        for s,k in(("L",1),("R",-1)): dv[s]=(eklem(P,"wrist."+s,.05)-eklem(P,"upperarm01."+s))*[k,1,1]
        ort=(dv["L"]+dv["R"])/2; el={}
        for s,k in(("L",1),("R",-1)):
            q=(abs(x)>.40)&(x*k>0); v=O[q].mean(0)-eklem(O,"wrist."+s,.05); el[s]=np.degrees(np.arctan2(v[0]*k,-v[1]))
        yaw=np.mean(list(el.values())); print("el yönü derece",{a:round(b) for a,b in el.items()},"ortak",round(yaw))
        for s,k in(("L",1),("R",-1)):
            H=eklem(P,"upperarm01."+s); H2=(H+eklem(P,"upperarm01."+("R" if s=="L" else "L"))*S)/2; wO=eklem(O,"wrist."+s,.05); K=eklem(P,"wrist."+s,.05); v=ort*[k,1,1]; v*=np.linalg.norm(K-H)/np.linalg.norm(v); dz=wO[2]-H2[2]; v2=np.r_[v[:2]/np.linalg.norm(v[:2])*np.sqrt((v@v)-dz*dz),dz]; R=don(K-H,v2); T["kl"+s]=(R,H2-R@H)
            Rz=Ro.from_euler("z",(yaw-el[s])*k,degrees=True).as_matrix(); Rel=Rz@Rg.T; T["el"+s]=(Rel,H2+v2-Rz@wO-Rel@tg)  # P'deki el = Rg·O+tg; geri al, düşeyde döndür
        P=uygula(P,T); kay=(Rg,tg)
        for _ in range(3): g=min(bosluk(P).values())/1000+.012; P,i=indir(P,g); kay=(kay[0],kay[1]+i); print("indi",round(g*1000),bosluk(P))
        P=oturt(P)
        for s,k in(("L",1),("R",-1)): P=kolbuk(P,s,k,np.array([k*.465,.215,eklem(P,"wrist."+s,.05)[2]]))
        P=(P+P[np.load("ayna.npy")]*S)/2   # tam simetri
    b=dict(np.load("bas_poz4.npz")); V=b["V"]@kay[0].T+kay[1]
    if sys.argv[1]!="bas":
        # başın yanal eğimi ve kayması sıfır: ortalama yüzeyle aynı katı hareket
        g=(z>1.50)&(abs(x)<.09); R2,t2=rij(O[g][::20],P[g][::20]); V=b["V"]@R2.T+t2
    b["V"]=V.astype("f4"); np.savez(sys.argv[2].replace(".npz","_bas.npz"),**b)
    for ad_,m in(("ayak L",A["ayL"]>.8),("ayak R",A["ayR"]>.8),("baldır L",A["blL"]>.8),("baldır R",A["blR"]>.8),("uyluk L",A["uyL"]>.8),("uyluk R",A["uyR"]>.8),("el L",A["elL"]>.9),("el R",A["elR"]>.9)): print(ad_,"en alçak-zemin mm",round(1000*(P[m,2].min()-Z),1),end=" | ")
    print(); np.savez(sys.argv[2],P=P.astype("f4"),N=np.load("v_otur.npz")["N"])
