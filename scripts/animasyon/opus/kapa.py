# kalça arasında parlama maskesini kapatır; giydir.py + kabar.py sonrası bir kez
import sys; sys.argv=["giydir.py"]
import numpy as np,cv2
from giydir import P,U,T
D=np.load("td.npy"); h=D.shape[0]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
k=np.maximum(ss(1.045,.985,P[:,2])*ss(.870,.925,P[:,2])*ss(.020,.004,abs(P[:,0]))*ss(.0,.03,P[:,1]),ss(.870,.950,P[:,2])*ss(1.01,.98,P[:,2])*ss(.055,.012,abs(P[:,0]))*ss(.05,.01,P[:,1]))
m=np.zeros((T,T),'f'); m[U["y"],U["x"]]=k; m=cv2.dilate(m,np.ones((7,7))); m=cv2.resize(m,(D.shape[1],h),interpolation=cv2.INTER_AREA)
D[...,1:]*=(1-m[...,None]).astype(D.dtype); np.save("td.npy",D); print("kapandı",(m>.5).sum())
