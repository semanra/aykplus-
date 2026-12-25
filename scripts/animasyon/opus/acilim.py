# uyluk ve kalça yüzeyini (açı, yükseklik) düzlemine açar. açı: 0 ön, 90 dış, 180 arka, 270 iç
import numpy as np,cv2
from scipy import ndimage as ndi
Z0,Z1=.52,1.17; SY=2000; SX=4   # px/m, px/derece
d=np.load("tb_p.npz"); V=d["V"]; g=(d["kolA"]<.3)&(V[:,0]>0.0)
zz=np.arange(.09,Z1+.03,.005); cx=[];cy=[]
for z in zz:
    m=g&(abs(V[:,2]-z)<np.partition(abs(V[g,2]-z),24)[24]+.004); cx.append((V[m,0].min()+V[m,0].max())/2); cy.append((V[m,1].min()+V[m,1].max())/2)
cx=ndi.gaussian_filter1d(cx,13); cy=ndi.gaussian_filter1d(cy,13)
def ac(P):
    x=abs(P[:,0])-np.interp(P[:,2],zz,cx); y=P[:,1]-np.interp(P[:,2],zz,cy); return np.degrees(np.arctan2(x,-y))%360,P[:,2]
if __name__=="__main__":
    P=d["P"]; O=np.load("tb.npy"); s=(d["km"]<.3)&(P[:,2]>Z0)&(P[:,2]<Z1)&(P[:,0]>0); a,z=ac(P[s]); c=O[d["iy"][s],d["ix"][s]]
    H=int((Z1-Z0)*SY); im=np.zeros((H,360*SX,3),'f'); w=np.zeros((H,360*SX),'f'); i=((Z1-z)*SY).astype(int).clip(0,H-1); j=(a*SX).astype(int).clip(0,360*SX-1); np.add.at(im,(i,j),c); np.add.at(w,(i,j),1)
    b=lambda q:cv2.GaussianBlur(q,(0,0),1.6); im=b(im)/(b(w)[...,None]+1e-4); g_=(np.clip(im[...,0],0,1)*255).astype('u1'); o=cv2.cvtColor(g_,cv2.COLOR_GRAY2BGR)
    for q in range(0,360,30): cv2.line(o,(q*SX,0),(q*SX,H),(0,110,190),1); cv2.putText(o,str(q),(q*SX+2,12),0,.45,(0,220,255),1)
    for q in np.arange(.55,Z1,.05): k=int((Z1-q)*SY); cv2.line(o,(0,k),(360*SX,k),(0,110,190),1); cv2.putText(o,f"{q:.2f}",(2,k-3),0,.45,(0,220,255),1)
    cv2.imwrite("acilim.png",o); print(o.shape,cx[::12].round(3),cy[::12].round(3))
