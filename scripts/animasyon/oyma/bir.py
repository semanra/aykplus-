"""python bir.py kare|ayakta CIKTI_ONEK [kutle.npy sil.npy] : oyma + kütle + ayrıntı katmanlarını birleştirir -> ONEK_h.npy, ONEK_katman.npz
kare: 6 numaranın karesi (gördüğü yer), sonra aynası (öbür taraf), kalan yer ayaktaki görünüşler. ayakta: yalnız ayaktaki görünüşler (iki yan aynı)."""
import numpy as np,sys,os
from scipy.spatial import cKDTree
mod,on=sys.argv[1:3]; e=lambda k,v:float(os.environ.get(k,v)); D=np.load("B_din.npz"); P=D["P"]; n=len(P)
if not os.path.exists("ayna.npy"): d,i=cKDTree(P).query(P*np.array([-1,1,1],"f4"),workers=-1); np.save("ayna.npy",i.astype("i4")); print("ayna en çok mm",(d.max()*1000).round(2))
mi=np.load("ayna.npy"); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); A=np.load("ayakta_uv.npz")
H=np.load("uY_h.npy").astype("f4"); H=.5*(H+H[:,mi]); H[0]=np.where(H[0]<0,H[0]*e("OLUK",.45),H[0]*e("GOBEK",.8)); H[1]*=.35   # ayaktaki harita: iki yan ortalanır, oluk sığ
w6=sm(.35,.6,np.load("uK_wd.npy")); wh=sm(.35,.6,np.load("uK_w.npy"))
# kare eğik yüzeyde esner: orada ayaktaki görünüşe geç (uyluk içi ve baldır içi hariç, orayı yalnız kare görüyor)
Kd=np.load("uD.npz"); f_,el_,d_,hz_=np.load("p12.npz")["kam"]; q_=Kd["P"]-np.array([0,-d_*np.cos(el_),hz_+d_*np.sin(el_)]); bak=-(Kd["N"]*q_).sum(1)/np.linalg.norm(q_,axis=1); ici=sm(.25,.6,-np.sign(P[:,0])*D["N"][:,0])*sm(1.0,.80,P[:,2])*(abs(P[:,0])<.33)
eg_=np.maximum(sm(e("EG0",.28),e("EG1",.5),bak),ici)
w6=w6*eg_; wh=wh*eg_
# arka baldır: bizdeki poz 6 dan 20 piksel yukarıda; kareyi oturmuş pozdaki yerine nokta nokta oturt (biz -> 6, 1280x720 piksel)
uv6=np.load("uK_uv.npy").copy()
if mod=="kare":
    from scipy.interpolate import RBFInterpolator
    O=np.load("v_otur.npz"); fw_=np.array([0,np.cos(el_),-np.sin(el_)]); up_=np.array([0,np.sin(el_),np.cos(el_)]); q_=O["P"]-np.array([0,-d_*np.cos(el_),hz_+d_*np.sin(el_)]); z_=q_@fw_
    px=np.c_[1280*(.5+2.57086*q_[:,0]/z_),720*(.5-4.57042*(q_@up_)/z_)]; bk=-(O["N"]*q_).sum(1)/np.linalg.norm(q_,axis=1)
    cift=np.array([(365,532,370,554),(400,544,397,562),(415,553,411,563),(450,542,440,554),(473,556,464,563),(470,576,462,579),(475,600,466,605),(440,627,436,617),(420,615,420,605),(400,601,400,592),(380,586,380,586),(365,578,364,585),(350,576,352,590),(345,533,347,557),(420,580,415,585),(500,570,500,570),(500,630,500,630),(520,600,520,600),(490,540,490,540)],float)
    bald=((P[:,0]<0)*(P[:,0]>-.33)*sm(.60,.52,P[:,2])*sm(.05,.10,P[:,2])).astype("f4"); m_=np.flatnonzero(bald>0); y_=RBFInterpolator(cift[:,:2],cift[:,2:],kernel="thin_plate_spline",smoothing=2)(px[m_]); yu=np.c_[y_[:,0]/1280,1-y_[:,1]/720]
    uv6[m_]=uv6[m_]*(1-bald[m_,None])+yu*bald[m_,None]; import cv2; mk=cv2.GaussianBlur(cv2.erode((cv2.resize(cv2.imread("kare_mas.png",0),(1280,720))>127).astype("f4"),np.ones((3,3))),(0,0),1.2); gor=np.zeros(n,"f4"); gor[m_]=mk[np.clip(y_[:,1].round().astype(int),0,719),np.clip(y_[:,0].round().astype(int),0,1279)]*sm(.0,.09,bk[m_])   # 6 nın gövdesi dışına düşen yerde ayaktaki görünüş kalır
    w6=np.maximum(w6*(1-bald),bald*gor); wh=wh*(1-bald)
if mod=="ayakta": w6=w6*0; wh=wh*0
if mod=="tek":   # her duruş için tek figür: ayaktaki görünüşler + bacak içi 6 nın karesinden (sol bacak), sağa aynalanır
    bi=np.where(P[:,0]>0,sm(.15,.5,-D["N"][:,0]),0)*(abs(P[:,0])<.33)*sm(1.0,.84,P[:,2])*sm(.10,.16,P[:,2]); gv=e('GOVDE',1)*sm(-.02,.04,P[:,2]-.90-.9*abs(P[:,0]))*sm(e('GUST',1.425),e('GUST',1.425)-.03,P[:,2])*np.where(P[:,2]>1.30,sm(.180,.155,abs(P[:,0])),abs(P[:,0])<.2)*sm(.20,.42,bak); wd_,ww_=np.load('uK_wd.npy'),np.load('uK_w.npy'); w6=np.maximum(sm(.35,.6,wd_)*bi*sm(.05,.2,bak),sm(.35,.6,wd_)*gv); wh=np.maximum(sm(.35,.6,ww_)*bi*sm(.05,.2,bak),sm(.35,.6,ww_)*gv)   # gv: göğüs altı, kaburga ve karın önü de 6 nın karesinden
bald=bald if mod=='kare' else 0; H=H*(1-.95*bald*gor) if mod=='kare' else H; w6m=sm(.35,.6,w6[mi])*(1-w6)*(1-bald); whm=sm(.35,.6,wh[mi])*(1-wh)*(1-bald); K=np.load("kK_h.npy").astype("f4")
h=(1-wh-whm)*H+wh*K+whm*K[:,mi]
if len(sys.argv)>3: ku=np.load(sys.argv[3]); si=np.load(sys.argv[4]); h=h*(1-si*e('SIL',1)); h[0]+=ku*e("KUT",1)
np.save(on+"_h.npy",h.astype("f4")); kal=1-w6-w6m; s=dict(ad=np.array([os.environ.get("D6","d6.png")]*2+[f+os.environ.get("AB","")+".png" for f in("don","darka","dyan2","dyan")]),uv0=uv6,w0=w6,uv1=np.load("uK_uv.npy")[mi],w1=w6m)
for i,v in enumerate(("on","arka","yan","yankol")): s[f"uv{i+2}"]=A[v]; s[f"w{i+2}"]=(A["w_"+v]*kal).astype("f4")
import scipy.sparse as sp; Q=D["Q"]; E_=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); G_=sp.coo_matrix((np.ones(2*len(E_),"f4"),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(n,n)).tocsr(); G_.data[:]=1; G_=sp.diags((1/np.maximum(np.asarray(G_.sum(1)).ravel(),1)).astype("f4"))@G_
W_=np.stack([s[f"w{i}"] for i in range(6)],1).astype("f4")
by_=sm(1.54,1.57,P[:,2])*sm(1.67,1.64,P[:,2])*sm(.35,.65,abs(D["N"][:,0]))*(abs(P[:,0])<.12)   # boyun yanı: iki görünüşün çizgisi zikzak yapıyor, orada yumuşat
if mod=="kare":   # koltuk altındaki minik kıvrım (6 nın karesinde 561,303 ve 727,301)
    kol_=np.maximum(sm(13,6,np.hypot(px[:,0]-561,px[:,1]-303)),sm(13,6,np.hypot(px[:,0]-727,px[:,1]-301)))*(bk>-.2)*(P[:,2]>1.1); by_=np.maximum(by_,np.maximum(kol_,kol_[mi]))
# uyluk içi: hiçbir görünüş görmüyor; esnemiş ayrıntı yerine düzgün kas yüzeyi
gor6=np.maximum(bak,bak[mi]); icu=sm(.55,.8,-np.sign(P[:,0])*D["N"][:,0])*sm(.50,.58,P[:,2])*sm(.92,.86,P[:,2])*(abs(P[:,0])<.2)*(1-sm(.3,.55,gor6 if mod!="ayakta" else gor6*0)); np.save(on+"_icu.npy",icu.astype("f4")); by_=np.maximum(by_,icu*e("ICU",1))
yan_=sm(.98,1.04,P[:,2])*sm(1.45,1.38,P[:,2])*(abs(P[:,0])<.2)*sm(.3,.55,abs(D["N"][:,0])); yan_=np.maximum(yan_,sm(.72,.84,P[:,2])*sm(1.12,1.04,P[:,2])*(abs(P[:,0])<.3)*sm(.04,.09,abs(P[:,0]))); Wg=W_.copy()   # yan karın: birleşim geniş geçişle
for _ in range(int(e("GENIS",150))): Wg=.3*Wg+.7*(G_@Wg)
for _ in range(16): W_=.4*W_+.6*(G_@W_)
W_=W_*(1-yan_[:,None])+Wg*yan_[:,None]; W_*=(1-.75*by_[:,None])
h_=h[0].copy()
for _ in range(120): h_=.3*h_+.7*(G_@h_)
h[0]=h[0]*(1-by_)+h_*by_; h[1]*=1-by_; np.save(on+"_h.npy",h.astype("f4"))
for i in range(6): s[f"w{i}"]=W_[:,i]
np.savez(on+"_katman.npz",**s); print(mod,"kare",w6.mean().round(3),"ayna",w6m.mean().round(3),"kalan",kal.mean().round(3),"h",h[0].min().round(1),h[0].max().round(1))
