"""el_gecis.py : Astra'nın tutuşundan (kavra3_L/R.npz) y/el_kapali.npz ve el_bar.npz'yi kurar; bilek-avuç dibi bandında (f<50 mm) yer değiştirmeyi yumuşatır, el seçiminin kenarında sıfırlar."""
import numpy as np,scipy.sparse as sp,eller; from kemikler import *; import yogunla as YG; from squat_d import el_yon
P=np.load("A_ayakta.npz")["P"].astype(float); W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); Q=YG.Q; o={}; BD={}
for a in "LR":
    z=np.load(f"../yeni-astra/kavra3_{a}.npz"); i,X0=z["i"],z["X"].astype(float); f=un(WR[a]-EL[a]); sec=np.flatnonzero((w[:,ad.index("el"+a)]+w[:,ad.index("kl"+a)]>.5)&(((P-WR[a])@f)>-.06)); m=np.full(len(P),-1); m[sec]=np.arange(len(sec)); d=np.zeros((len(sec),3)); d[m[i]]=X0-P[i]; fx=((P[sec]-WR[a])@f)*1000
    q=m[Q]; q=q[(q>=0).all(1)]; e=np.r_[q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]; A=sp.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(sec),)*2); A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    ic=np.zeros(len(sec)); ic[m[i]]=1; ic*=(fx>-22); s=ic.copy()
    for _ in range(220): s=ic*(A@s)      # seçim kenarına uzaklık benzeri yumuşak pay
    s=sm(0,.9,s/max(s.max(),1e-9))*sm(-22,-2,fx)+(fx>30)*1.; s=np.clip(s,0,1)*ic; b=(sm(62,40,fx)*ic)[:,None]; d=d*s[:,None]; d0=d.copy()
    for _ in range(700): d=d+b*.9*(A@d-d); d*=np.where(ic>0,1,0)[:,None]
    o["i"+a]=i; o["X"+a]=(P[i]+d[m[i]]).astype("f4"); F=np.stack(eller.eksen(a),1); v=el_yon(a,{"gogus":(np.eye(3),None)})[0]@F; v=v if v[1]>0 else -v; BD[a]=v; U=un(F@v); c=WR[a]+F@np.array([.092,0,.021]); q_=o["X"+a]-c; r=np.linalg.norm(q_-(q_@U)[:,None]*U,axis=1); kn=np.zeros(len(sec),bool); kn[np.unique(np.r_[e[(ic[e[:,0]]>0)&(ic[e[:,1]]==0),0],e[(ic[e[:,1]]>0)&(ic[e[:,0]]==0),1]])]=True; print(a,"bara en yakın mm",round(1000*(r.min()-.0135),3),"seçim kenarında kalan kayma mm",round(1000*np.linalg.norm(d[kn],axis=1).max(),3))
np.savez("y/el_kapali_k3.npz",**o); np.savez("y/el_bar_k3.npz",D=BD["L"],DL=BD["L"],DR=BD["R"])
