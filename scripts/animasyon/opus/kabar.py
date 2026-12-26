# boyanan çizgilerden kabartma: kas sınırları oluk, kas ortası dolgun -> kabar.npy (T/2) 0..1
import numpy as np,cv2
from scipy import ndimage as ndi
L=np.load("td.npy")[...,0]; T=len(L)//2; L=cv2.resize(L,(T,T),interpolation=cv2.INTER_AREA); b=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
# kontur = kalın koyu çizgi (ince lifler elenir)
k=np.clip((.50-b(L,1.1))/.22,0,1); k=np.where(ndi.grey_opening(k,3)>.25,k,k*.25); l,n=ndi.label(k>.45,np.ones((3,3))); s=ndi.sum(k>.45,l,range(1,n+1)); k=np.where(np.r_[0,s][l]>60,k,k*.2)
d=ndi.distance_transform_edt(~((k>.45)&(np.r_[0,s][l]>60))); kub=1-(1-np.clip(d/34,0,1))**2; oluk=np.clip(b(k,1.5)*1.3+b(k,4)*1.0,0,1)
h=np.clip(b(kub.astype('f'),2.5)*.75+.25*(1-oluk),0,1)
e_=np.load("elm.npy")*.85; h=h*(1-e_)+h.mean()*e_
np.save("kabar.npy",h.astype('f')); cv2.imwrite("kabar.png",cv2.resize((h*255).astype('u1'),(1024,1024))); print(h.mean())
