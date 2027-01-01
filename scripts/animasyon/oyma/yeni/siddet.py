"""siddet.py : duruşa göre kas ışığı şiddeti (köşe başına). Kaslar arasındaki etiketsiz boşluklar (kas kirişi, yan kalça, diz üstü) en yakın kasa katılır; yanan kaslar birbirine yumuşak geçer.
squat(g) : g genel güç (0-1). otur(f) : f -1 sol önde, 0 dizler yukarıda, 1 sağ önde. Çıktı (n,3): şiddet, 0, 1"""
import numpy as np,os
E=np.load("etiket.npz"); no,yan=E["no"].astype(int),E["yan"].astype(int); D=np.load("D_0_B.npz")["P"].astype(float); Q=np.load("B_din.npz")["Q"]; n=len(D); x,y,z=D.T; kom=np.r_[Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]; der=np.bincount(kom[:,0],minlength=n)+np.bincount(kom[:,1],minlength=n); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
if os.path.exists("m/dolu.npy"): no=np.load("m/dolu.npy")
else:   # boşluk doldurma: kalça ve uyluk çevresinde etiketsiz köşelere komşudan yayılır
    W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; w=W["W"]/W["W"].sum(1,keepdims=True); kol=w[:,[ad.index(a) for a in("klL","klR","elL","elR")]].sum(1); BAC=[18,19,20,21,22,23,24,25,26,27]; kasik=(abs(x)<.045)&(y<.01)&(z>.86)&(z<1.01); sakrum=(abs(x)<.03)&(y>.03)&(z>.985); hedef=(no==0)&(z>.655)&(z<1.10)&(kol<.05)&~kasik&~sakrum
    for _ in range(400):
        bos=hedef&(no==0); 
        if not bos.any(): break
        for a,b in((0,1),(1,0)): i,j=kom[:,a],kom[:,b]; m=bos[i]&np.isin(no[j],BAC); no[i[m]]=no[j[m]]
    np.save("m/dolu.npy",no)
import siklastir as SK; import scipy.sparse as sp
AD=4; ids,f4=np.unique(SK.four(SK.grid[:,::AD,::AD]),return_inverse=True); f4=f4.reshape(-1,4); nc=len(ids); _k=np.r_[f4[:,[0,1]],f4[:,[1,2]],f4[:,[2,3]],f4[:,[3,0]]]; A_=sp.csr_matrix((np.ones(2*len(_k)),(np.r_[_k[:,0],_k[:,1]],np.r_[_k[:,1],_k[:,0]])),shape=(nc,nc)); A_=sp.diags(1/np.asarray(A_.sum(1)).ravel())@A_; ters=np.full(n,-1); ters[ids]=np.arange(nc); gc=ters[SK.grid[:,::AD,::AD]]; t_=np.arange(17)/AD; i_=np.minimum(t_.astype(int),16//AD-1); M_=np.zeros((17,16//AD+1)); M_[np.arange(17),i_]=1-(t_-i_); M_[np.arange(17),i_+1]+=t_-i_
def yum(v,k):   # kaba ağda yumuşatır (k: yoğun ağdaki tekrar karşılığı), çift doğrusal geri açar
    c=v[ids].copy()
    for _ in range(max(1,round(k/AD**2))): c=.5*c+.5*(A_@c)
    o=np.zeros(n); o[SK.grid]=np.einsum("ia,pab,jb->pij",M_,c[gc],M_); return o
def alan(t):   # t: {(kas,yan):şiddet}
    S=np.zeros(n); s=np.where(x>=0,1,-1)
    for (k,a),g in t.items(): S[(no==k)&(s==a)]=g
    return S
def bitir(S,k=130): S=np.clip(yum(S,k),0,1); return np.stack([S,0*S,0*S+1],1).astype("f4")
SQ={18:1.,19:1.,20:.92,21:.86,22:1.,23:1.,24:.64,25:.52,26:.32,27:.32,13:.30}
def squat(g=1.): S=alan({(k,a):v*g for k,v in SQ.items() for a in(1,-1)}); S*=sm(.590,.650,z); S=np.where(no==13,S*sm(1.27,1.08,z),S); o=bitir(S); o[:,0]*=1-(1-sm(.018,.062,abs(x)))*sm(.955,.988,z)*sm(1.10,1.06,z)*sm(.012,-.012,y); return o   # kasık ortası yanmaz; kasık z .965'te biter, altı iç uyluktur ve yanar
ON={18:1.,19:1.,20:1.,22:0.}; AR={18:.46,19:.50,20:.50}; YU={18:.50,19:.50,20:.46}
def otur(f):
    t={}
    for a in(1,-1):
        on=np.clip(-f*a,0,1); ar=np.clip(f*a,0,1); yu=1-abs(f)
        for k in(18,19,20,25): t[k,a]=ON.get(k,0)*on+AR.get(k,0)*ar+YU.get(k,0)*yu
    S=alan(t); r=np.sqrt((abs(x)-.125)**2+(y+.085)**2+(1.35*(z-1.05))**2); kok=sm(.155,.06,r)*np.isin(no,[20,21,22,24])*(y<.02); r2=np.sqrt((abs(x)-.125)**2+(y+.09)**2+(z-1.01)**2); kok2=sm(.20,.07,r2)*np.isin(no,[20,21,22,23,24,25])*(y<.03)*sm(.035,.075,abs(x))   # kalça ön kökü (kalça bükücüler): önden de görünsün
    for a in(1,-1): on=np.clip(-f*a,0,1); ar=np.clip(f*a,0,1); S=np.where((x*a>=0)&(kok2>0),np.maximum(S,(.95*on*kok2+(.45*ar+.42*(1-abs(f)))*kok)*(kok2>0)),S)
    return bitir(S,160)
if __name__=="__main__":
    np.save("m/sq100.npy",squat(1)); np.save("m/o-100.npy",otur(-1.)); np.save("m/o000.npy",otur(0.)); print("dolan köşe",int((no!=E["no"]).sum()))
