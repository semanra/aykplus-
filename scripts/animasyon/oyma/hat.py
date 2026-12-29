"""python hat.py cizim.png cikti.json : dış hat eşleme noktaları (bizim -> 6 numara), kenar yönüne göre en yakın"""
import cv2,numpy as np,json,sys
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter,gaussian_filter1d
a=(cv2.imread("kare_mas.png",0)>127).astype(np.uint8); a=cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA)
b=(cv2.resize(cv2.imread("biz_mas.png",0),(1280,720),interpolation=cv2.INTER_AREA)>127).astype(np.uint8); a[:195]=0; b[:195]=0; b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
def kon(m):
    o=[]
    for c in cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]:
        if len(c)<120: continue
        p=gaussian_filter1d(c[:,0].astype(float),2,axis=0,mode="wrap"); t=np.roll(p,-3,0)-np.roll(p,3,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; o.append((p,np.stack([t[:,1],-t[:,0]],1)))
    return o
R=kon(a); p=np.concatenate([r[0] for r in R]); n=np.concatenate([r[1] for r in R]); T=cKDTree(np.c_[p,n*25]); out=[]; top=[]
for q,m in kon(b):
    dd,ii=T.query(np.c_[q,m*25]); k=p[ii]-q; k=np.stack([median_filter(k[:,j],25,mode="wrap") for j in(0,1)],1); k=gaussian_filter1d(k,5,axis=0,mode="wrap"); uy=(m*n[ii]).sum(1)>.75; top+=list(dd)
    for i in range(0,len(q),9):
        x,y=q[i]
        if uy[i] and np.hypot(*k[i])<30 and y>195 and not(y>505 and (x>855 or 385<x<470)) and not(y>540 and x<345) and not(y>590 and x<650 and x>495): out.append([[round(x,1),round(y,1)],[round(x+k[i,0],1),round(y+k[i,1],1)],1.])
json.dump({"piksel":out,"dinlenme":[]},open(sys.argv[2],"w")); s=np.abs(a.astype(int)-b).sum()/a.sum(); print("nokta",len(out),"hat farkı ort",np.mean(top).round(1),"alan farkı %",(100*s).round(1))
