"""(ortak parçalar) python duz.py bas|orta CIKTI.npz : 90/90 pozlarını yere oturtur. bas = v_otur'un kalçası yere iner; orta = et hesabının bacakları + v_otur'un üst gövdesi. Uzuv boyları korunur, eller ve ayaklar yerdeki eğimini korur."""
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
    H,E_,K=eklem(P,"upperarm01."+s),eklem(P,"lowerarm01."+s,.05),eklem(P,"wrist."+s,.05); a,b=np.linalg.norm(E_-H),np.linalg.norm(K-E_); c=hed-H; L=min(np.linalg.norm(c),(a+b)*.997); c/=np.linalg.norm(c); u=(a*a-b*b+L*L)/(2*L); h_=np.sqrt(max(a*a-u*u,0)); p=np.array([k*.10,1.,-.25]); p-=(p@c)*c; p/=np.linalg.norm(p); E2=H+u*c+h_*p; K2=H+L*c
    R1=don(E_-H,E2-H); R2=don(K-E_,K2-E2); print(s,"dirsek bükülmesi",round(np.degrees(np.arccos((E2-H)@(K2-E2)/a/b))),"bilek",K2.round(3)); U1=P@R1.T+H-R1@H; U2=P@R2.T+E2-R2@E_; w1=A["kl"+s]; w2=A["el"+s]; Uk=U1*(1-on_[:,None])+U2*on_[:,None]; return P+w1[:,None]*(Uk-P)+w2[:,None]*(K2-K)
def bosluk(P): return {sg:round(1000*(P[et_(sg),2].min()-Z),1) for sg in(1,-1)}
if __name__=="__main__":
    # üst gövde v_otur'dan, leğen ve bacaklar zemin temaslı et hesabından (et2.py); eller üç pozda aynı noktada
    import siklastir as SK
    ad_=sys.argv[1]; M=SK.subdiv(np.load(f"f_{ad_}.npz")["V"][-1].astype("f4")).astype(float); g=(z>1.30)&(z<1.48)&(abs(x)<.12); Rg,tg=rij(O[g][::40],M[g][::40]); U=O@Rg.T+tg
    u=np.maximum(sm(1.10,1.29,z),A["klL"]+A["klR"]+A["elL"]+A["elR"]); P=U*u[:,None]+M*(1-u[:,None])
    EX,EY=float(os.environ.get("ELX",".43")),float(os.environ.get("ELY",".205")); el={}
    for s,k in(("L",1),("R",-1)): q=(abs(x)>.40)&(x*k>0); v=O[q].mean(0)-eklem(O,"wrist."+s,.05); el[s]=np.degrees(np.arctan2(v[0]*k,-v[1]))
    yaw=112.
    # kaynak el: iki yanda da v_otur'un sol eli (aynalı), böylece aynı iz
    mi=np.load("ayna.npy"); OA=O[mi]*S
    if ad_ in("bas","orta") and os.environ.get("OLC"):
        for s in "LR": print("OMUZ",ad_,s,eklem(P,"upperarm01."+s,.05).round(4).tolist(),"KOL",round(float(np.linalg.norm(eklem(O,"upperarm01."+s,.05)-eklem(O,"lowerarm01."+s,.05))),4),round(float(np.linalg.norm(eklem(O,"wrist."+s,.05)-eklem(O,"lowerarm01."+s,.05))),4))
        sys.exit()
    for s,k in(("L",1),("R",-1)):
        src,w0=(O,eklem(O,"wrist.L",.05)) if s=="L" else (OA,None)
        if s=="R": w0=eklem(OA,"wrist.R",.05)
        hed=np.array([k*EX,EY,w0[2]]); Rz=Ro.from_euler("z",(yaw-el["L"])*k,degrees=True).as_matrix(); El=(src-w0)@Rz.T+hed
        P=kolbuk(P,s,k,hed); w2=A["el"+s][:,None]; P=P+w2*(El-P)
    if ad_=="orta": P=(P+P[mi]*S)/2
    b=dict(np.load("bas_poz4.npz")); g=(z>1.50)&(abs(x)<.09); R2,t2=rij(O[g][::20],P[g][::20])
    # baş karşıya bakar: göğüs dönüşünün çoğu boyunda geri alınır
    yw=Ro.from_matrix(R2).as_euler("ZXY",degrees=True)[0]; c=np.array([0,.01,1.60]); hz=(-.75*yw*sm(1.52,1.66,z)) if abs(yw)>2 else None; cb=eklem(P,"neck01",.07) if "neck01" in B else P[g].mean(0)
    V=b["V"]@R2.T+t2
    if hz is not None:
        Rh=Ro.from_euler("z",-.75*yw,degrees=True).as_matrix(); V=(V-cb)@Rh.T+cb; m=z>1.52; P[m]=Ro.from_rotvec(np.radians(hz[m])[:,None]*np.array([0,0,1.])).apply(P[m]-cb)+cb
    b["V"]=V.astype("f4"); np.savez(sys.argv[2].replace(".npz","_bas.npz"),**b); print("baş dönüşü",round(yw))
    for ad2,m in(("ayak L",A["ayL"]>.8),("ayak R",A["ayR"]>.8),("el L",A["elL"]>.9),("el R",A["elR"]>.9)): print(ad2,"en alçak-zemin mm",round(1000*(P[m,2].min()-Z),1),"merkez",P[m].mean(0).round(3),end=" | ")
    print(); np.savez(sys.argv[2],P=P.astype("f4"),N=np.load("v_otur.npz")["N"])
