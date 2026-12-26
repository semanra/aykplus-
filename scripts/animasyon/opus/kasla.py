# renkli kas haritalarını dokuya işler -> kas.npy (T/2,T/2,6: kırmızı quad, mavi kalça, camgöbeği tfl/orta kalça/sartorius, yeşil arka bacak, sarı iç bacak, mor baldır) + kasb.npy (dolgunluk)
import numpy as np,cv2
from scipy import ndimage as ndi
import giydir as g
R=[(255,0,0),(0,0,255),(0,255,255),(0,255,0),(255,255,0),(255,0,255)]; n=len(g.P); A=np.zeros((n,7),'f'); B=np.zeros(n,'f'); G=np.zeros(n,'f')
for t,f in(("on:0:h:0:.93:1.95","r_on"),("arka:180:h:0:.93:1.95","r_arka"),("yan:90:g:0:.93:1.95","r_yan"),("icbacak:270:b:0:.50:1.12","r_icbacak")):
    a=cv2.resize(cv2.imread(f"gem/{f}.png"),(1024,1536),interpolation=1)[...,::-1].astype('f'); sat=a.max(2)-a.min(2); d=np.stack([np.abs(a-np.array(r)).sum(2) for r in R],-1); k=np.where(sat>110,d.argmin(2)+1,0); 
    if f=="r_on": k[:,:][(k==6)]=0
    # kontur çizgileri arasını kapat
    al=np.zeros(k.shape,'u1'); [np.maximum(al,cv2.morphologyEx((k==i).astype('u1'),cv2.MORPH_CLOSE,np.ones((7,7)))*i,out=al) for i in range(1,7)]; k=np.where(k>0,k,al)
    dol=np.zeros(k.shape,'f')
    for i in range(1,7):
        l,m=ndi.label(cv2.erode((np.where(sat>110,d.argmin(2)+1,0)==i).astype('u1'),np.ones((3,3)))); e=ndi.distance_transform_edt(l>0); mx=np.r_[1,ndi.maximum(e,l,range(1,m+1))] if m else np.ones(1); dol=np.maximum(dol,np.where(l>0,e/np.maximum(mx[l],6),0))
    dol=cv2.GaussianBlur(dol.astype('f'),(0,0),4)
    for ay in((False,True) if f in("r_yan","r_icbacak") else (False,)):
        for c in range(7):
            v,w=g.isle(t,(k==c).astype('f')*255,ayna=ay,uss=6.); A[:,c]+=v*w
        v,w=g.isle(t,dol*255,ayna=ay,uss=6.); B+=v*w; G+=w
T=g.T//2; y=g.U["y"]//2; x=g.U["x"]//2; o=np.zeros((T,T,7),'f'); s=np.zeros((T,T),'f'); ok=G>1e-7; A/=np.maximum(G,1e-9)[:,None]; B/=np.maximum(G,1e-9)
o[y[ok],x[ok],:6]=A[ok,1:]; o[y[ok],x[ok],6]=B[ok]; s[y[ok],x[ok]]=1; q=ndi.distance_transform_edt(s==0,return_distances=False,return_indices=True); o=o[q[0],q[1]]; o=np.stack([cv2.GaussianBlur(o[...,i],(0,0),1.2) for i in range(7)],-1); np.save("kas.npy",o.astype('f2')); print("bulunan",ok.mean().round(3),[(o[...,i]>.5).mean().round(4) for i in range(6)])
