"""kemikler.py : yeni oranlı figürün iskeleti. Duruş (sözlük) -> her kemiğin katı hareketi. Bacak ve kol için iki kemikli ters çözüm.
Duruş alanları: pel (R 3x3), pt (iki kalça ortasının yeri), bel, boy (dönme vektörü, omurgaya yayılır), her yan için kus (kürek-köprücük kuşağı), ust (üst kol, göğüse göre R), dir (dirsek açısı), pro (ön kol burulması), el (R, dünya), uy (uyluk R, leğene göre), diz (açı), ayk (ayak R, dünya), tib (kaval burulması)"""
import numpy as np; from scipy.spatial.transform import Rotation as Ro
K=np.load("kemik.npz"); AD=[str(b) for b in K["ad"]]; Y=K["yer"].astype(float); dz=float(K["dz"]); J=lambda a:Y[AD.index(a)].copy()
no=lambda a:np.linalg.norm(a,axis=-1); un=lambda a:np.asarray(a,float)/np.linalg.norm(a); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); ex=lambda v:Ro.from_rotvec(v).as_matrix(); lg=lambda R:Ro.from_matrix(R).as_rotvec(); rd=np.radians; I=np.eye(3)
HC={s:J("upperleg01."+s) for s in "LR"}; KC={s:J("lowerleg01."+s) for s in "LR"}; AN={s:J("foot."+s) for s in "LR"}; SH={s:J("upperarm01."+s) for s in "LR"}; EL={s:J("lowerarm01."+s) for s in "LR"}; WR={s:J("wrist."+s) for s in "LR"}; SC={s:J("clavicle."+s) for s in "LR"}; PC=.5*(HC["L"]+HC["R"]); k_={"L":1,"R":-1}
LU,LK,LA,LO=no(KC["L"]-HC["L"]),no(AN["L"]-KC["L"]),no(EL["L"]-SH["L"]),no(WR["L"]-EL["L"])
def fr(a,c): a=un(a); c=np.asarray(c,float); c=un(c-(c@a)*a); return np.stack([a,c,np.cross(a,c)],1)
DN={s:un([np.cos(rd(6)),-k_[s]*np.sin(rd(6))*-1*0+0,0]) for s in "LR"}   # diz menteşesi (x ekseni)
DIRN={s:un(np.cross(EL[s]-SH[s],WR[s]-EL[s])) for s in "LR"}             # dirsek menteşesi: artı açı = bükülme
# omurga
SS=np.linspace(.75,1.80,1051)+dz; C0=np.stack([0*SS,.030+0*SS,SS],1); w1=sm(1.07,1.38,SS-dz); w2=sm(1.49,1.66,SS-dz); w3=sm(1.20,1.43,SS-dz); SGO=1.42+dz
def omurga(d): R=Ro.from_rotvec(np.outer(w1,d["bel"])+np.outer(w3,[rd(d.get("sirt",0.)),0,0]))*Ro.from_rotvec(np.outer(w2,d["boy"])); Rm=R.as_matrix(); C=C0[0]+np.cumsum(np.einsum("nij,nj->ni",Rm,np.diff(C0,axis=0,prepend=C0[:1])),0); i0=np.searchsorted(SS,1.03+dz); C+=C0[i0]-C[i0]; return Rm,C
def gov(d,p,s=None):   # gövde noktası p (dinlenme), yükseklik etiketi s -> dünya
    Rm,C=d["_om"]; s=p[:,2] if s is None else np.broadcast_to(s,len(p)); f=np.clip((s-SS[0])/(SS[1]-SS[0]),0,len(SS)-1.001); j=f.astype(int); t=(f-j)[:,None]; c0=np.stack([0*s,.030+0*s,s],1); q=np.einsum("nij,nj->ni",Rm[j]*(1-t[:,:,None])+Rm[j+1]*t[:,:,None],p-c0)+C[j]*(1-t)+C[j+1]*t; return (q-PC)@d["pel"].T+d["pt"]
def kur(d):
    """duruş -> T[ad]=(R,t): x' = R x + t"""
    d=dict(d); d["_om"]=omurga(d); T={"pelvis":(d["pel"],d["pt"]-d["pel"]@PC)}; o=gov(d,np.stack([SC["L"]*[0,1,1]]+[SC["L"]*[0,1,1]+e*.1 for e in I]),SGO); Rg=((o[1:]-o[0])/.1).T; T["gogus"]=(Rg,o[0]-Rg@(SC["L"]*[0,1,1])); dn=lambda R,c,y:(R,y-R@c)
    for s in "LR":
        ap=lambda b,p:T[b][0]@p+T[b][1]; c=ap("gogus",SC[s]); T["kus"+s]=dn(Rg@ex(d["kus"+s]),SC[s],c); S=ap("kus"+s,SH[s]); Ru=Rg@d["ust"+s]; T["ust"+s]=dn(Ru,SH[s],S); E_=ap("ust"+s,EL[s]); Rf=Ru@d["dir"+s]; T["on"+s]=dn(Rf,EL[s],E_); W_=ap("on"+s,WR[s]); T["el"+s]=dn(d["el"+s],WR[s],W_)
        H=ap("pelvis",HC[s]); R=d["pel"]@d["uy"+s]; T["uyluk"+s]=dn(R,HC[s],H); Kn=ap("uyluk"+s,KC[s]); Rt=R@d["diz"+s]; T["kaval"+s]=dn(Rt,KC[s],Kn); A=ap("kaval"+s,AN[s]); T["ayak"+s]=dn(d["ayk"+s],AN[s],A); T["kapak"+s]=dn(R@ex(lg(d["diz"+s])*.60),KC[s],Kn)
    T["_d"]=d; return T
DIN=dict(pel=I,pt=PC.copy(),bel=np.zeros(3),boy=np.zeros(3),**{a+s:v for s in "LR" for a,v in(("kus",np.zeros(3)),("ust",I),("dir",I),("el",I),("uy",I),("diz",I),("ayk",I))})
def ikiz(H,A,l1,l2,yon):   # H kök, A uç, yon: eklemin gideceği yan
    v=A-H; L=min(no(v),(l1+l2)*.9995); a=un(v); c=(l1*l1+L*L-l2*l2)/(2*l1*L); y=yon-(yon@a)*a; return H+a*l1*c+un(y)*l1*np.sqrt(max(1-c*c,0)),H+a*L
def bacak(d,s,A,yon,ayk=None):
    """ayak bileği A'ya, diz 'yon' tarafına; uy ve diz alanlarını doldurur"""
    H=d["pel"]@(HC[s]-PC)+d["pt"]; Kn,A=ikiz(H,A,LU,LK,np.asarray(yon,float)); u,t=un(Kn-H),un(A-Kn); n=un(np.cross(u,t))
    # menteşe: bükülünce kaval uyluğun arkasına gider: n = +x dönüşü, n x ... işareti dinlenme ile aynı
    R=fr(u,n)@fr(KC[s]-HC[s],DN[s]).T; 
    d["diz"+s]=R.T@fr(t,n)@fr(AN[s]-KC[s],DN[s]).T; d["uy"+s]=d["pel"].T@R
    if ayk is not None: d["ayk"+s]=ayk
    return d
def kol(d,s,W,yon,el):
    """bilek W'ye, dirsek 'yon' tarafına, elin dünya dönüşü el"""
    T=kur(d); S=T["kus"+s][0]@SH[s]+T["kus"+s][1]; E_,W=ikiz(S,W,LA,LO,np.asarray(yon,float)); u,f=un(E_-S),un(W-E_); n=un(np.cross(u,f)); R=fr(u,n)@fr(EL[s]-SH[s],DIRN[s]).T; d["dir"+s]=R.T@fr(f,n)@fr(WR[s]-EL[s],DIRN[s]).T; d["ust"+s]=T["gogus"][0].T@R; d["el"+s]=el; return d
def don2(a,b,c,e):   # a->c, b~->e olan dönme
    return fr(c,e)@fr(a,b).T
def ara(a,b,t):
    """iki duruş arası: eklem eklem ara dönüş (ayak ve el dünya dönüşü)"""
    sl=lambda R,Q:R@ex(t*lg(R.T@Q)); o={}
    for k in DIN: u,v=a[k],b[k]; o[k]=sl(u,v) if np.ndim(u)==2 else (1-t)*np.asarray(u)+t*np.asarray(v)
    return o
def donme(d,s):   # uyluğun iç (+) / dış (-) dönmesi: kaval düzleminin, leğene göre aynı yöndeki dönmesiz uyluktan farkı (önce açma, sonra bükme sırası)
    R=d["uy"+s]; u=R@un(KC[s]-HC[s]); a=R@DN[s]; f=np.arctan2(-u[1],-u[2]); ab=np.arcsin(np.clip(u[0]*k_[s],-1,1)); n0=ex([-f,0,0])@np.array([np.cos(ab),0,np.sin(ab)*k_[s]]); return np.degrees(np.arctan2(np.cross(n0,a)@u,n0@a))*-k_[s]
def aci(d):   # okunur eklem açıları
    T=kur(d); ap=lambda b,p:T[b][0]@p+T[b][1]; r={}
    for s in "LR":
        H,Kn,A=ap("pelvis",HC[s]),ap("uyluk"+s,KC[s]),ap("kaval"+s,AN[s]); S,E_,W_=ap("kus"+s,SH[s]),ap("ust"+s,EL[s]),ap("on"+s,WR[s]); ic=lambda a,b,c:np.degrees(np.arccos(np.clip(un(a-b)@un(c-b),-1,1))); R=d["uy"+s]; u=R@un(KC[s]-HC[s]); fl=np.degrees(np.arctan2(-u[1],-u[2])); ab=np.degrees(np.arcsin(u[0]*k_[s])); r[s]=dict(kalca=H.round(3),diz=Kn.round(3),bilek=A.round(3),diz_ic=ic(H,Kn,A).round(1),bukum=fl.round(1),acma=ab.round(1),ic_donme=donme(d,s).round(1),omuz=S.round(3),dirsek=E_.round(3),el_bilek=W_.round(3),dirsek_ic=ic(S,E_,W_).round(1),bilek_bukum=np.degrees(no(lg(T["on"+s][0].T@T["el"+s][0]))).round(1))
    return r
