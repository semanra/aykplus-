# video denetimi: kare farkı, döngü dikişi, ışık düzgünlüğü, özet sayfa
import cv2,numpy as np,sys
for v in sys.argv[1:]:
    c=cv2.VideoCapture(v); K=[]
    while True:
        ok,f=c.read()
        if not ok: break
        K.append(f)
    n=len(K)//3; k=[cv2.resize(f,(360,360),interpolation=cv2.INTER_AREA).astype('f') for f in K[:n+1]]; d=np.array([abs(a-b).mean() for a,b in zip(k,k[1:])]); dd=abs(np.diff(d)); print(v,len(K),"kare",K[0].shape,"en çok fark",d.max().round(2),"dikiş",d[-1].round(2),"farktaki en büyük ani değişim",dd.max().round(2),"kare",int(dd.argmax()),"kenara değen",max(int((f[[0,-1]].max(-1)>60).sum()+(f[:,[0,-1]].max(-1)>60).sum()) for f in K[:n:4]))
    s=[cv2.resize(K[int(i)],(400,400),interpolation=cv2.INTER_AREA) for i in np.linspace(0,n-1,12)]; cv2.imwrite(v[:-4]+"_s.png",np.vstack([np.hstack(s[i:i+4]) for i in(0,4,8)]))
