# renk maskeleri: kas bütünü boyanır, kirişe doğru yumuşakça biter.  python maske.py   (td.npy squat, td_h.npy 90/90; L'ye dokunmaz)
import numpy as np,cv2
U=np.load("uvmap2.npz"); P=(np.load("ince.npz")["V"][U["v"]]*U["l"][...,None]).sum(1).astype('f'); T=4096; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def har(a): z=np.zeros((T,T),'f'); z[U["y"],U["x"]]=a; return cv2.GaussianBlur(cv2.dilate(z,np.ones((7,7))),(0,0),3)
z,y,x=P[:,2],P[:,1],abs(P[:,0]); S=np.load("td_ham.npy"); H=np.load("td_h_ham.npy"); b=lambda q,s=2.5:cv2.GaussianBlur(q,(0,0),s)
on=har((y<.03).astype('f'))
def ada(M,en=2500):   # küçük kopuk lekeleri sil
    n,l,s,_=cv2.connectedComponentsWithStats((M>.15).astype('u1'),connectivity=8); k=np.r_[0,(s[1:,4]>en)].astype('f'); return M*cv2.dilate(k[l].astype('f'),np.ones((9,9)))
for K_ in(S,H):
    for c in(1,2,3): K_[...,c]=ada(K_[...,c])
# squat: terzi kası (gri şerit) yardımcı renk alır; bütün renk dizin üstünde yumuşak biter
terzi=H[...,1]*on*har(ss(.93,.88,z)*ss(.56,.64,z)); m1=S[...,1]*har(ss(.545,.60,z)); m2=np.maximum(S[...,2],.75*terzi)*(1-S[...,1])*har(ss(.565,.68,z))
# arka uyluk: delikler dolar, renk dizin üstünde tek düzgün çizgide biter (yırtık leke kalmaz)
ar_=har(ss(.0,.03,y)); k_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(91,91)); dol=b(cv2.morphologyEx((np.maximum(S[...,2],S[...,1])>.3).astype('u1'),cv2.MORPH_CLOSE,k_).astype('f'),6)*(1-S[...,1]); boya=har(ss(.66,.79,z)); m2=m2*(1-ar_)+np.maximum(m2*boya,.80*dol*boya*har(ss(.0,.03,y)))*ar_
td=np.load("td.npy"); en=har(ss(1.600,1.640,z)*ss(-.055,-.02,y)); td[...,0]=td[...,0]*(1-.55*en)+.665*.55*en; # kalça yanındaki düz kiriş yaması: kasa doğru akan ince lif izleri
a_=np.arctan2(y,x-.10); rg=np.random.default_rng(4); ls=sum(np.sin(a_*f+g+z*e)*w for f,g,e,w in zip(rg.uniform(60,190,9),rg.uniform(0,6.28,9),rg.uniform(-9,9,9),rg.uniform(.6,1,9)))/3.2
kr=har(ss(.70,.78,z)*ss(1.0,.95,z)*ss(.115,.140,x)); L_=td[...,0]; duz_=np.clip((L_-.66)/.12,0,1)*kr; td[...,0]=L_+(har(ls*.5+.5)-.72)*.20*cv2.GaussianBlur(duz_,(0,0),4)
byn=har(ss(1.47,1.53,z)*ss(1.66,1.62,z)*ss(.10,.075,x)); L_=td[...,0]; bl=cv2.GaussianBlur(L_,(0,0),40); td[...,0]=L_+(bl-L_)*.30*byn; td[...,1]=b(m1); td[...,2]=b(m2,4); td[...,3]=S[...,3]*har(ss(.545,.60,z)); np.save("td.npy",td)
# 90/90: kalça (büyük+orta) ana renk; kasık ve üst iç uyluk hafif yardımcı renk
h1=H[...,1]*np.maximum(1-on,har(ss(.97,1.01,z))); h2=.70*H[...,2]*har(ss(.50,.60,z))
th=np.load("td_h.npy"); th[...,0]=th[...,0]*(1-.55*en)+.665*.55*en; onu_=on*har(ss(.56,.62,z)*ss(.80,.72,z)); L_=td[...,0]; b2=cv2.GaussianBlur(L_,(0,0),32); th[...,0]=L_+np.maximum(b2-L_,0)*.50*onu_; th[...,1]=b(h1); th[...,2]=b(h2,2.5); th[...,3]=H[...,3]*np.maximum(1-on,har(ss(.97,1.01,z))); np.save("td_h.npy",th); print("tamam")
