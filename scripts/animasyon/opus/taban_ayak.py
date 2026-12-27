# ayak tabanı: boyama yok; koyu lekeler yerine düz deri + hafif topuk/ön ayak gölgesi.  python taban_ayak.py dosya.npy...
import sys; dos=sys.argv[1:]; sys.argv=["giydir.py"]
import numpy as np,cv2,giydir as g
P,U,T=g.P,g.U,g.T; N=(g.N[U["v"]]*(U["l"] if U["l"].ndim==3 else U["l"][...,None])).sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
k=ss(-.35,-.70,N[:,2])*ss(.060,.045,P[:,2]); k=np.maximum(k,ss(.012,.006,P[:,2])*ss(-.1,-.35,N[:,2]))
def har(a,s=4): z=np.zeros((T,T),'f'); z[U["y"],U["x"]]=a; z=cv2.dilate(z,np.ones((7,7))); return z
for f in dos:
    D=np.load(f); h=D.shape[0]; r=lambda z,s:cv2.GaussianBlur(cv2.resize(z,(h,h),interpolation=cv2.INTER_AREA),(0,0),s); m=r(har(k),4)
    y=P[:,1]; ton=.70-.09*ss(.004,.034,P[:,2])-.05*np.exp(-((y+.055)/.040)**2)-.10*np.exp(-((y+.178+.35*(abs(P[:,0])-.20)**1)/.007)**2)*ss(.002,.008,P[:,2]); D[...,0]=D[...,0]*(1-m)+r(har(ton.astype('f')),3)*m; D[...,1:]*=1-m[...,None]; np.save(f,D); print(f,(m>.5).sum())
