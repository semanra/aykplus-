"""iskel.py : 63-68 pozlarında leğen ve uyluk kemiğinin katı hareketi (dinlenme -> duruş). Leğen: iskelet dosyasındaki kök dönüşü + deriye en iyi oturan öteleme; uyluk: kalça merkezi leğenden, diz merkezi deriden, burulma diz çevresinden."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
D=np.load("D_0_B.npz")["P"].astype(float); G=np.load("govde2.npz",allow_pickle=True); B=[str(b) for b in G["bones"]]; hd=G["head"].astype(float)
G3=np.load("govde3.npz",allow_pickle=True); B3=[str(b) for b in G3["bones"]]; h3=G3["head"].astype(float)
def rij(p,q): cx,cy=p.mean(0),q.mean(0); U,_,V=np.linalg.svd((p-cx).T@(q-cy)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@V))])@V).T; return R,cy-R@cx
W_=np.load("agirlik.npz"); ad=[str(a) for a in W_["ad"]]; W=W_["W"].astype(float); W/=W.sum(1,keepdims=True); A={a:W[:,i] for i,a in enumerate(ad)}
agir=A
def eklem(P,ad_,r=.075,ek=None): c=hd[B.index(ad_)]; m=np.linalg.norm(D-c,axis=1)<r; i=np.flatnonzero(m if ek is None else m&ek)[::9]; R,t=rij(D[i],P[i]); return R@c+t,R
def kemik(P,dosya):
    M=np.load(dosya)["M"][-1]; Rk=M[B3.index("root")][:3,:3]; x,y,z=D.T
    m=np.flatnonzero((z>1.02)&(z<1.14)&(y>.02)&(abs(x)<.10)&(A["kalca"]+A["govde"]>.8))[::7]; Rs,ts=rij(D[m],P[m]); t=(P[m]-D[m]@Rk.T).mean(0); T={"legen":(Rk,t)}
    for s,k in(("L",1),("R",-1)):
        hc=hd[B.index("upperleg01."+s)]; kc=hd[B.index("lowerleg01."+s)]; H=Rk@hc+t; Kn,Rd=eklem(P,"lowerleg01."+s); u=np.flatnonzero((z<.76)&(z>.655)&(x*k>0)&(abs(x)<.25))[::7]; Ru,_=rij(D[u],P[u])
        d0=(kc-hc)/np.linalg.norm(kc-hc); d1=(Kn-H)/np.linalg.norm(Kn-H); v=Ru@d0; c=np.cross(v,d1); Rx=Ro.from_rotvec(c/np.linalg.norm(c)*np.arcsin(np.clip(np.linalg.norm(c),0,1))).as_matrix(); Rf=Rx@Ru; T["uyluk"+s]=(Rf,H-Rf@hc); T["bil"+s]=(np.linalg.norm(kc-hc),np.linalg.norm(Kn-H),np.degrees(np.arccos(np.clip(v@d1,-1,1))),H,Kn)
    T["sac"]=(Rs,ts,Rk); return T
if __name__=="__main__":
    print({b:hd[B.index(b)].round(3).tolist() for b in("root","upperleg01.L","lowerleg01.L")},{b:h3[B3.index(b)].round(3).tolist() for b in("root","upperleg01.L","lowerleg01.L")})
    for p,f in(("bas","p12.npz"),("orta","p_orta.npz")):
        P=np.load(f"temel63/B_{p}.npz")["P"].astype(float); T=kemik(P,f); e=lambda R:Ro.from_matrix(R).as_euler("ZXY",degrees=True).round(0); print(p,"leğen iskelet",e(T["legen"][0]),"sakrum derisi",e(T["sac"][0]))
        for s in "LR": b=T["bil"+s]; print("  ",s,"uyluk dinlenme %.0f duruş %.0f mm, yön farkı %.0f"%(1000*b[0],1000*b[1],b[2]),"kalça merkezi",b[3].round(3),"yerden mm",round(1000*(b[3][2]-.018)),"diz",b[4].round(3))
