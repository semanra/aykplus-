# kol açılımı (bükülmemiş duruş). eksen: omuz->dirsek->bilek ; s: eksen boyunca m ; açı: 0 ön(avuç yönü değil, -y), 90 üst/dış, 180 arka, 270 alt/iç
import numpy as np
D=np.load("gv4.npz",allow_pickle=True); b=[str(x) for x in D["bones"]]; hd=D["head"]
J=[hd[b.index(n+".L")].astype(float) for n in("upperarm01","lowerarm01","wrist")]
def cerceve(a,c):
    e=(c-a)/np.linalg.norm(c-a); on=np.array([0,-1.,0]); on-=on@e*e; on/=np.linalg.norm(on); ust=np.cross(e,on); ust*=np.sign(ust[2]) or 1; return e,on,ust
U=cerceve(J[0],J[1]); L=cerceve(J[1],J[2]); BU=np.linalg.norm(J[1]-J[0]); BL=np.linalg.norm(J[2]-J[1])
from scipy import ndimage as ndi
def ham(P,hangi):
    a,(e,on,ust)=(J[0],U) if hangi=="ust" else (J[1],L); q=np.array(P,float); q[:,0]=abs(q[:,0]); q=q-a; s=q@e; return s,q@on,q@ust
MRK={}
_V=D["co"]; _W=D["W"]/D["W"].sum(1,keepdims=True); _k=_W[:,[i for i,n in enumerate(b) if n.startswith(("upperarm","lowerarm","wrist"))]].sum(1)>.6; _V=_V[_k&(_V[:,0]>0)]
for h,s0,s1 in(("ust",.04,.25),("alt",.0,.22)):
    s_,x_,y_=ham(_V,h); z_=np.arange(s0,s1,.005); cx=[];cy=[]
    for z in z_:
        d_=abs(s_-z); m=d_<np.partition(d_,20)[20]+.003; cx.append((x_[m].min()+x_[m].max())/2); cy.append((y_[m].min()+y_[m].max())/2)
    MRK[h]=(z_,ndi.gaussian_filter1d(cx,8,mode='nearest'),ndi.gaussian_filter1d(cy,8,mode='nearest'))
def ac(P,hangi):
    s,x,y=ham(P,hangi); z,cx,cy=MRK[hangi]; x=x-np.interp(s,z,cx); y=y-np.interp(s,z,cy); return s,np.degrees(np.arctan2(y,x))%360,np.hypot(x,y)
if __name__=="__main__":
    import cv2
    print("eklem",[j.round(3).tolist() for j in J],"boy",round(BU,3),round(BL,3),"eksen",U[0].round(2),L[0].round(2),"ust",U[2].round(2))
    d=np.load("tc_p.npz"); P=d["P0"]; O=np.load("tc3.npy")[...,0]; k=d["km"]>.02; Q=P[k]; c=O[d["iy"][k],d["ix"][k]]
    for h,s0,s1 in(("ust",-.09,.30),("alt",-.03,.30)):
        s,f,r=ac(Q,h); m=(s>s0)&(s<s1)&(r<.12)
        for z in np.arange(s0+.03,s1,.05): q=m&(abs(s-z)<.006); print(h,z.round(2),"yarıçap",[int(1000*np.median(r[q&(abs((f-a+180)%360-180)<12)])) if (q&(abs((f-a+180)%360-180)<12)).any() else None for a in range(0,360,45)])
        H=int((s1-s0)*2500); W=1080; im=np.zeros((H,W),'f'); w=im.copy(); i=((s[m]-s0)*2500).astype(int).clip(0,H-1); j=(f[m]*3).astype(int).clip(0,W-1); np.add.at(im,(i,j),c[m]); np.add.at(w,(i,j),1); B=lambda q:cv2.GaussianBlur(q,(0,0),1.5); im=B(im)/(B(w)+1e-4); o=cv2.cvtColor((np.clip(im,0,1)*255).astype('u1'),cv2.COLOR_GRAY2BGR)
        for a in range(0,360,45): cv2.line(o,(a*3,0),(a*3,H),(0,110,190),1); cv2.putText(o,str(a),(a*3+2,12),0,.45,(0,220,255),1)
        for z in np.arange(0,s1,.05): y=int((z-s0)*2500); cv2.line(o,(0,y),(W,y),(0,110,190),1); cv2.putText(o,f"{z:.2f}",(2,y-3),0,.45,(0,220,255),1)
        cv2.imwrite(f"kolac_{h}.png",o)
    a=cv2.imread("kolac_ust.png"); c=cv2.imread("kolac_alt.png"); H=max(a.shape[0],c.shape[0]); p=lambda x:np.pad(x,((0,H-x.shape[0]),(0,10),(0,0))); cv2.imwrite("kolac.png",np.hstack([p(a),p(c)]))
