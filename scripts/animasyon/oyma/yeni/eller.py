"""eller.py : elin kendi içindeki duruşu (dinlenme yerinde). kavra(s, c): barı kavrayan kapalı el; c=0 açık, 1 kapalı. Çıktı bütün köşeler ya da seçili köşeler için yer."""
import numpy as np; from scipy.spatial import cKDTree; import kemikler as KM; from kemikler import J,un,no,WR,Ro
G=np.load("govde2.npz",allow_pickle=True); Bn=[str(b) for b in G["bones"]]; co,GW=G["co"].astype(float),G["W"].astype(float); E0=np.load("E_ayakta.npz")["P"].astype(float); _w={}
def agir(s,i):   # yoğun köşeler i -> parmak kemiği ağırlıkları (eski ölçüde komşuluk)
    ad=["wrist."+s]+[b for b in Bn if b.endswith("."+s) and (b.startswith("finger") or b.startswith("metac"))]; k=1 if s=="L" else -1; j=np.flatnonzero((GW[:,[Bn.index(b) for b in ad]].sum(1)>.5)); d,q=cKDTree(co[j]).query(E0[i],k=6); w=1/np.maximum(d,1e-4)**2; w/=w.sum(1,keepdims=True); W=np.einsum("nk,nkb->nb",w,GW[j][q][:,:,[Bn.index(b) for b in ad]]); return ad,W/np.maximum(W.sum(1,keepdims=True),1e-9)
def eksen(s):
    f=un(J("finger3-1."+s)-WR[s]); p=J("finger5-1."+s)-J("finger2-1."+s); p=un(p-(p@f)*f); n=np.cross(f,p)*(-1 if s=="L" else 1); return f,p,un(n)   # parmak yönü, serçeye doğru, avuç içi
def donusler(s,c,aci=(52,80,42),bas=(18,30,45)):
    f,p,n=eksen(s); T={"wrist."+s:(np.eye(3),np.zeros(3))}; e=un(np.cross(f,n))   # f -> n
    for m in "1234": T[f"metacarpal{m}."+s]=T["wrist."+s]
    for g in "2345":
        R,t=T["wrist."+s]
        for j in "123":
            b=f"finger{g}-{j}."+s; o=J(b); 
            # parmağın kendi bükülme ekseni: kendi yönü ile avuç içi
            fd=un(J(f"finger{g}-3."+s)-J(f"finger{g}-1."+s)); ee=un(np.cross(fd,n)); Q=KM.ex(ee*np.radians(aci[int(j)-1]*c+(3 if 0 else 0))); R2=R@Q; t2=R@o+t-R2@o; R,t=R2,t2; T[b]=(R,t)
    R,t=T["wrist."+s]; B_=[J("finger1-%s."%j+s) for j in "123"]; d=[B_[1]-B_[0],B_[2]-B_[1],B_[2]-B_[1]]; HE=[.44*n+.88*f+.10*p,.24*n+.90*f+.38*p,-.55*n+.50*f+.72*p]   # başparmak barın altından öne çıkar, işaret parmağının üstüne kapanır
    for j in range(3):
        v=R@un(d[j]); h=un(HE[j]); x_=np.cross(v,h); R2=KM.ex(un(x_)*np.arctan2(no(x_),v@h)*c)@R; o=B_[j]; t2=R@o+t-R2@o; R,t=R2,t2; T[f"finger1-{j+1}."+s]=(R,t)
    return T
def duz(s,c=1.,b=12.):
    """yere basan el: her parmak kemiği avuç düzlemine paralel (b derece avuç yönüne)"""
    f,p,n=eksen(s); T={"wrist."+s:(np.eye(3),np.zeros(3))}; [T.__setitem__(f"metacarpal{m}."+s,T["wrist."+s]) for m in "1234"]
    for g in "12345":
        R,t=T["wrist."+s]; J_=[J(f"finger{g}-{j}."+s) for j in "123"]; u=J_[2]-J_[0]; h=un(u-(u@n)*n); ee=un(np.cross(h,n)); 
        d=[J_[1]-J_[0],J_[2]-J_[1],J_[2]-J_[1]]; 
        for j in range(3):
            a=np.degrees(np.arctan2(d[j]@n,d[j]@h)); Rj=KM.ex(ee*np.radians((b-a)*c)); o=J_[j]; t2=R@o+t-Rj@o; R,t=Rj,t2; T[f"finger{g}-{j+1}."+s]=(R,t)
    return T
def uygula(s,i,P,c,yer=False,**k):
    if (s,len(i)) not in _w: _w[s,len(i)]=agir(s,i)
    ad,W=_w[s,len(i)]; T=duz(s,c) if yer else donusler(s,c,**k); O=np.zeros((len(i),3))
    for a,w in zip(ad,W.T): R,t=T[a]; O+=w[:,None]*(P@R.T+t)
    return O
BARE=(.092,.021)   # barın elde yeri: bilekten parmak yönünde, avuç yönünde
