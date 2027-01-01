"""film_bak.py VIDEO CIKTI.png k1 k2 ... : kareleri dizer, kareler arası fark (sıçrama) yazar"""
import cv2,numpy as np,sys
v=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    o,f=v.read()
    if not o: break
    F.append(f)
print(len(F),F[0].shape,v.get(cv2.CAP_PROP_FPS)); i=[min(int(x),len(F)-1) for x in sys.argv[3:]]; h=len(i)//2; cv2.imwrite(sys.argv[2],np.vstack([np.hstack([F[k] for k in i[:h]]),np.hstack([F[k] for k in i[h:]])]))
d=[float(np.abs(F[k+1].astype(int)-F[k]).mean()) for k in range(len(F)-1)]; print([round(x,2) for x in d])
