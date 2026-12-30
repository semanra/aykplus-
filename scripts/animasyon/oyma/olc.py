# ton ölçüsü + yan yana (6 / bizim) : python olc.py cizim.png yan.png
import cv2,numpy as np,sys
from PIL import Image
s=Image.open(sys.argv[1]).convert('RGBA'); b=Image.new('RGB',s.size,(12,14,13)); b.paste(s,(0,0),s); b=np.array(b)[...,::-1]; a=cv2.imread('v6_0.png'); b1=cv2.resize(b,(1280,720),interpolation=cv2.INTER_AREA)
f=lambda n:cv2.resize(cv2.imread(n,0),(1280,720))>127
for n,g,m in(('6  ',a,f('kare_mas.png')),('biz',b1,f('biz_mas.png'))):
    g=cv2.cvtColor(g,6).astype('float32'); bh=lambda k:cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(2,(k,k)))[m].mean().round(1); print(n,np.percentile(g[m],[1,5,25,50,75,95,99]).round(),'çizgi 3/7/15/31',bh(3),bh(7),bh(15),bh(31))
k=s.width/1280; H=1000; q=lambda i,o,z:cv2.resize(i[int(20*z):int(690*z),int(0*z):int(1130*z)],(int(H*1130/670),H),interpolation=cv2.INTER_AREA if z>1 else cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2],np.hstack([q(a,0,1),q(b,0,k)]))
