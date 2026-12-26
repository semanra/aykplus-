# kalça arasında parlama maskesini kapatır; giydir.py + kabar.py sonrası bir kez
import sys; sys.argv=["giydir.py"]
import numpy as np,cv2
from giydir import P,U,T,isle
D=np.load("td.npy"); h=D.shape[0]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
k=np.maximum(ss(1.045,.985,P[:,2])*ss(.870,.925,P[:,2])*ss(.020,.004,abs(P[:,0]))*ss(.0,.03,P[:,1]),ss(.870,.950,P[:,2])*ss(1.01,.98,P[:,2])*ss(.055,.012,abs(P[:,0]))*ss(.05,.01,P[:,1]))
m=np.zeros((T,T),'f'); m[U["y"],U["x"]]=k; m=cv2.dilate(m,np.ones((7,7))); m=cv2.resize(m,(D.shape[1],h),interpolation=cv2.INTER_AREA)
D[...,1:]*=(1-m[...,None]).astype(D.dtype); 
def har(a): z=np.zeros((T,T),'f'); z[U["y"],U["x"]]=a; z=cv2.dilate(z,np.ones((7,7))); return cv2.GaussianBlur(cv2.resize(z,(D.shape[1],h),interpolation=cv2.INTER_AREA),(0,0),5)
ark=har(k*ss(-.02,.02,P[:,1])); on=har(.62*ss(.870,.95,P[:,2])*ss(1.005,.965,P[:,2])*ss(.062,.02,abs(P[:,0]))*ss(.02,-.02,P[:,1])); D[...,0]=(D[...,0]*(1-.62*ark)*(1-on)+on*.60)
# uyluk kasının kalça ucu: renk, çizilmiş kenara kadar
pg=np.zeros((1536,1024),'f'); cv2.fillPoly(pg,[(np.array([(150,238),(200,252),(238,270),(262,292),(267,306),(256,322),(228,331),(150,330)])*2.56).astype(int)],255.); pg=cv2.GaussianBlur(pg,(0,0),2)
for ay in(False,True):
    v,w=isle("kd90:90:h:.02:.56:.45",pg,uss=2.,ayna=ay); z=np.zeros((T,T),'f'); z[U["y"],U["x"]]=v*(w>1e-4); z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((5,5))); z=cv2.dilate(z,np.ones((3,3))); z=cv2.resize(z,(D.shape[1],h),interpolation=cv2.INTER_AREA); z=np.clip(z*1.3-.15,0,1); print("uç",(z>.5).sum())
    D[...,1]=np.maximum(D[...,1],z); D[...,2]*=1-z; D[...,3]=np.maximum(D[...,3],cv2.GaussianBlur(z,(0,0),10)*.30)
np.save("td.npy",D); print("kapandı",(m>.5).sum())
