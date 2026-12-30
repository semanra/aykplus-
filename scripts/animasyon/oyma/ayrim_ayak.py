"""python ayrim_ayak.py resim maske katman.png cikti.png : ayaktaki görünüşlerde bacaklar: keskin ton, silik lif (ayrim.py'nin ayaktaki eşi)"""
import cv2,numpy as np,sys,os
e=lambda k,v:float(os.environ.get(k,v)); o=cv2.imread(sys.argv[3],-1).astype("f4")/65535; H,W=o.shape[:2]; im=cv2.cvtColor(cv2.imread(sys.argv[1]),6); h,w=im.shape; m=(cv2.resize(cv2.imread(sys.argv[2],0),(w,h))>0).astype("f4"); R=1.5
B=lambda a,s:cv2.GaussianBlur(a.astype("f4"),(0,0),s); ort=lambda a,s:B(a*m,s)/np.maximum(B(m,s),1e-3)
g=(.6*cv2.fastNlMeansDenoising(im,None,5,5,15)+.4*im)/255.; ys=np.flatnonzero(m.sum(1)>0); bas,son=ys[0],ys[-1]; b=np.clip((np.arange(h)-(bas+.47*(son-bas)))/(.05*(son-bas)),0,1); b=(b*b*(3-2*b))[:,None]*np.ones((1,w)); b=b.astype("f4")
L=np.maximum(ort(g,24*R),.16); t=np.clip((ort(g,.8*R)-ort(g,20*R))/L,-.55,.45)*np.clip(cv2.distanceTransform((m*255).astype("uint8"),2,5)/(4*R)-.3,0,1)
up=lambda a:cv2.resize(a.astype("f4"),(W,H),interpolation=cv2.INTER_CUBIC); b=up(b)
o[...,0]=o[...,0]*(1-b)+np.clip(.5+up(B(t,.6))*e("TONB",.7),0,1)*b; o[...,1]=.5+(o[...,1]-.5)*(1-b*(1-e("LIFB",.35)))
cv2.imwrite(sys.argv[4],(np.clip(o,0,1)*65535).astype("uint16"))
