"""Ön+arka izdüşümü, yan harita ve karışımı aynı yan görünüşte gösterir -> yanbak.png"""
YB=int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 560
import re,sys,numpy as np,cv2
src=open("yansit.py",encoding="utf8").read(); sys.argv=["x","b_din.npz","_tmp_h.npy"]; exec(src)
s_=P[:,0]>.03
def ser(v):
    im=np.zeros((1600,1200),np.float32); w=im.copy(); o=np.where(s_&(nx>.05))[0]
    np.add.at(im,(np.round(r[o]).astype(int),np.round(xy[o]).astype(int)),v[o]); np.add.at(w,(np.round(r[o]).astype(int),np.round(xy[o]).astype(int)),1)
    a=cv2.GaussianBlur(im,(0,0),.9); b=cv2.GaussianBlur(w,(0,0),.9); return np.where(b>.02,a/np.maximum(b,.02),0),b>.02
def gol(h,m):
    gy,gx=np.gradient(h/1.25); n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return np.clip((n*np.array([-.55,-.6,.58])).sum(2),0,1)*m*235
fbh=ho*on+ha*(1-on); out=[]
for v in(fbh,hy,h+3.4): i,m=ser(v); out.append(gol(i,m))
w,m=ser(ws.astype(float)); out.append(w*230)
im=np.hstack([cv2.resize(o[YB:YB+440,490:730],None,fx=2.6,fy=2.6,interpolation=cv2.INTER_CUBIC) for o in out]); im=cv2.cvtColor(np.clip(im,0,255).astype("uint8"),cv2.COLOR_GRAY2BGR)
for k in range(4):
    for x in range(500,730,40): X=int((x-490)*2.6+k*624); cv2.line(im,(X,0),(X,8),(0,255,255),1); cv2.putText(im,str(x),(X,20),0,.4,(0,255,255),1)
for y in range(YB+20,YB+440,40): Y=int((y-YB)*2.6); cv2.putText(im,str(y),(0,Y),0,.42,(0,255,255),1)
cv2.imwrite("yanbak.png",im)
