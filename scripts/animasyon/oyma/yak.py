# python yak.py cizim.png yak.png x0,y0,x1,y1 ... : 6 ile aynı kareden yakın plan, 10 piksel ızgara çentikli
import cv2,numpy as np,sys
b=cv2.imread(sys.argv[1],-1).astype(float); al=b[...,3:]/255; b=(b[...,:3]*al+np.array([13,14,12])*(1-al)).astype('uint8'); a=cv2.imread('v6_0.png'); k=b.shape[1]/1280; o=[]
for t in sys.argv[3:]:
    x0,y0,x1,y1=map(int,t.split(',')); z=900/(x1-x0); s=[]
    for i,f in((a,1),(b,k)):
        c=cv2.resize(i[int(y0*f):int(y1*f),int(x0*f):int(x1*f)],(900,int((y1-y0)*z)),interpolation=cv2.INTER_CUBIC)
        for x in range(x0-x0%-20,x1,20): cv2.putText(c,str(x),(int((x-x0)*z),12),0,.4,(0,255,255),1); cv2.line(c,(int((x-x0)*z),14),(int((x-x0)*z),20),(0,255,255),1)
        for y in range(y0-y0%-20,y1,20): cv2.putText(c,str(y),(2,int((y-y0)*z)+4),0,.4,(0,255,255),1)
        s.append(c)
    o.append(np.hstack(s))
cv2.imwrite(sys.argv[2],np.vstack(o))
