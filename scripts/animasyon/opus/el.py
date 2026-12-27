# el dokusu: bilekte sert sınır yok; el sırtında parmaklara giden kirişler, eklem ve kemik arası gölgeler, avuçta yumuşak yastıklar.  python el.py td.npy td_h.npy
import numpy as np,cv2,sys
g=np.load("govde.npz",allow_pickle=True); B=[str(b) for b in g["bones"]]; hd,tl=g["head"].astype(float),g["tail"].astype(float); W=g["W"]/g["W"].sum(1,keepdims=True); c0=g["co"].astype(float); vi=np.load("ince.npz")["V"][:len(c0)]
def h(b):   # eklem yeri: doku modelinin kendi duruşunda (kemiğin deri noktalarından sert dönüşüm)
    m=W[:,B.index(b+".L")]>.5; a,e=c0[m],vi[m]; ca,ce=a.mean(0),e.mean(0); u,_,vt=np.linalg.svd((a-ca).T@(e-ce)); R=vt.T@np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))])@u.T; return R@(hd[B.index(b+".L")]-ca)+ce
U=np.load("uvmap2.npz"); V=np.load("ince.npz")["V"]; T=4096; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); G=lambda x,s:np.exp(-(x/s)**2)
import scipy.spatial as sps
P=(V[U["v"]]*U["l"][...,None]).sum(1); P[:,0]=abs(P[:,0]); w=h("wrist"); D=h("finger3-1")-w; Ln=np.linalg.norm(D); D/=Ln; cr=h("finger2-1")-h("finger5-1"); N=np.cross(D,cr); N/=np.linalg.norm(N); Y=np.cross(N,D)   # N avuç yönü
# D ekseni önkolla aynı değil: önkol bölümünde kendi ekseni
q=P-w; m=np.flatnonzero((np.linalg.norm(q,axis=1)<.25)&(q@D>-.075)&(P[:,2]>.9)); q=q[m]; t=q@D; n=q@N
sirt=ss(.002,-.010,n); ton=np.full(len(m),.665)
def cizgi(p0,p1,q):   # doğruya el sırtı düzleminde uzaklık ve boyunca oran
    a=p1-p0; a2=a-N*(a@N); L=np.linalg.norm(a2); a2/=L; r=q+w-p0; s=(r@a2)/L; y=r@np.cross(N,a2); return y,s
bilek_=w-N*.0
for i in(2,3,4,5):
    kok=h(f"finger{i}-1"); y,s=cizgi(w+(kok-w)*.12,kok,q); ag=ss(-.10,.18,s)*ss(1.12,.92,s)
    ton+=sirt*ag*(.115*G(y,.0021)-.105*(G(y-.0050,.0026)+G(y+.0050,.0026)))
    ton+=sirt*.10*G(np.linalg.norm((q-(kok-w))-np.outer((q-(kok-w))@N,N),axis=1),.0075)            # yumruk eklemi açık
    if i<5:
        k2=h(f"finger{i+1}-1"); y,s=cizgi(w+(kok+k2-2*w)*.5*.35,(kok+k2)/2,q); ton-=sirt*.085*G(y,.0040)*ss(.0,.35,s)*ss(1.15,.75,s)   # kemik arası oluk
for i in(1,2,3,4,5):
    for j in(2,3):
        e=h(f"finger{i}-{j}")-w; dd=np.linalg.norm(q-e,axis=1); f_=(h(f"finger{i}-{j}")-h(f"finger{i}-{j-1}")); f_/=np.linalg.norm(f_); al=(q-e)@f_
        ton+=(dd<.02)*sirt*(.05*G(dd,.010)-.075*(G(al-.0035,.0011)+G(al+.0005,.0010)+G(al+.0045,.0011))*G(dd,.0125))   # boğum çizgileri
        ton-=(dd<.02)*(1-sirt)*.10*G(al,.0016)*G(dd,.014)
# avuç: başparmak ve serçe yastığı arası gölge, el ayası çizgileri
bp=(h("finger1-2")-w)*.55; ton+=(1-sirt)*(.05*G(np.linalg.norm(q-bp,axis=1),.022)-.10*G(np.linalg.norm(q-D*.062,axis=1),.020))
# bilek: önkol kirişleri ele doğru erir
y=q@Y; ton+=ss(-.075,-.02,t)*ss(.03,-.01,t)*(.030*np.sin(y/.0024)*G(y,.030))
ton-=.05*G(t+.004,.010)
k=ss(-.062,-.012,t)
def har(a,s): z=np.zeros((T,T),'f'); c=np.zeros((T,T),'f'); z[U["y"][m],U["x"][m]]=a; c[U["y"][m],U["x"][m]]=1; z=cv2.GaussianBlur(z,(0,0),s); c=cv2.GaussianBlur(c,(0,0),s); return z/(c+1e-4),c
tn,_=har(ton.astype('f'),1.1); kk,_=har(k.astype('f'),4); mm=np.zeros((T,T),'f'); mm[U["y"][m],U["x"][m]]=1; mm=cv2.dilate(mm,np.ones((5,5))); kk=kk*mm
e_=h("lowerarm01"); dq=np.linalg.norm(np.c_[abs(P[:,0]),P[:,1:]]-e_,axis=1); de_=np.zeros((T,T),'f'); de_[U["y"],U["x"]]=ss(.075,.045,dq); de_=cv2.GaussianBlur(cv2.dilate(de_,np.ones((5,5))),(0,0),4)   # dirsek içindeki parlak nokta
def dirs(L): return L-de_*np.clip(L-.64,0,1)*.85
for f in sys.argv[1:]: E=np.load(f); E[...,0]=dirs(E[...,0]); E[...,0]=E[...,0]*(1-kk)+np.clip(tn,.2,.88)*kk; np.save(f,E)
print("el",len(m),float(ton.min()),float(ton.max()))
