# ayak bileği: beyaz bant ve sert kenarları erit, yerine baldırdan ayağa akan yumuşak kiriş izleri.  python ayakb.py td.npy td_h.npy
import numpy as np,cv2,sys
from scipy.ndimage import map_coordinates
U=np.load("uvmap2.npz"); P=(np.load("ince.npz")["V"][U["v"]]*U["l"][...,None]).sum(1).astype('f'); T=4096; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); z=P[:,2]; xa=abs(P[:,0]); y=P[:,1]
alt=z<.40; m=np.flatnonzero(alt); 
def har(a,s=4): q=np.zeros((T,T),'f'); q[U["y"][m],U["x"][m]]=a[m]; return cv2.GaussianBlur(cv2.dilate(q,np.ones((5,5))),(0,0),s)
k=har(ss(.360,.130,z)*ss(.050,.085,z)); mx=(xa-.185)/.035; my=(y-.02)/.045
# kemik çıkıntıları (iç/dış bilek) ve Aşil: biçim ışığı; önde kaval kirişi
ac=np.arctan2(y-.018,xa-.187); r_=ss(.21,.10,z); iz=lambda a0,g:np.exp(-(((ac-a0+np.pi)%(2*np.pi)-np.pi)/g)**2)
ton=.60+.10*iz(-np.pi/2,.30)-.07*(iz(-np.pi/2-.55,.16)+iz(-np.pi/2+.55,.16))+.15*iz(np.pi/2,.30)-.16*(iz(np.pi/2-.75,.24)+iz(np.pi/2+.75,.24))+.16*np.exp(-((z-.092)/.017)**2)*(iz(0,.42)+iz(np.pi,.42))-.12*np.exp(-((z-.062)/.012)**2)*(iz(.35,.5)+iz(np.pi-.35,.5))
tn=har(ton.astype('f'),3)/np.maximum(har(np.ones_like(z),3),1e-3)
m=np.arange(len(z)); dz=har(ss(.40,.44,z)*ss(.585,.55,z)*ss(-.01,.02,y),6); kas_=har(ss(.80,.83,z)*ss(.93,.90,z)*ss(.045,.030,xa),5)   # diz arkası bandı ve kasık: ayrıntı yumuşar
yum_=np.clip(.85*dz+.95*kas_,0,.95)
def ortak(L):   # doku parçasından bağımsız ton: (açı, yükseklik) kutularının ortalaması; iki yanda aynı
    s_=np.flatnonzero((z>.10)&(z<.40)); A=((ac[s_]+np.pi)/(2*np.pi)*48)%48; Z=(z[s_]-.10)/.30*30; ia=A.astype(int)%48; iz_=np.clip(Z.astype(int),0,29); w=np.zeros((30,48),'f'); t=w.copy(); np.add.at(w,(iz_,ia),1); np.add.at(t,(iz_,ia),L[U["y"][s_],U["x"][s_]])
    tk=lambda q:cv2.GaussianBlur(np.tile(q,(1,3)),(0,0),sigmaX=2.2,sigmaY=2.,borderType=cv2.BORDER_REPLICATE); G=tk(t)/np.maximum(tk(w),1e-3); v=np.zeros_like(z); v[s_]=map_coordinates(G,[Z-.5,A+47.5],order=1,mode='nearest'); return har(v,2)/np.maximum(kz1,1e-3)
kz1=har(np.ones_like(z),2); rg=np.random.default_rng(7); LF=har(1+.5*(sum(np.sin(ac*f_+g_+z*e_) for f_,g_,e_ in zip(rg.integers(14,46,8),rg.uniform(0,6.28,8),rg.uniform(-14,14,8)))/3.),2); LF=(LF-1)*.13*(har(np.ones_like(z),2)>.5)
for f in sys.argv[1:]:
    E=np.load(f); L=E[...,0]; b=lambda x,s:cv2.GaussianBlur(x,(0,0),s); BN=har(ss(.330,.265,z)*ss(.13,.17,z),8); kz=har(np.ones_like(z),2); L=L*(1-BN)+(ortak(L)+LF)*BN; de=L-b(L,7); E[...,0]=L*(1-k*.88)+np.clip(tn+.45*de*0+.55*de*(1-har(np.maximum(ss(.300,.200,z)*ss(.09,.13,z),ss(.060,.080,z)*ss(.20,.15,z)*ss(-.065,-.035,y)),6)),.15,.88)*k*.88; L=E[...,0]; bl=b(L,14); E[...,0]=L*(1-yum_)+(np.clip(bl,.45,.70)+.30*(b(L,1.5)-b(L,9)))*yum_; np.save(f,E)
print("bilek",float(k.max()))
