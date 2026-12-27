# deneme görüntüsü: python goz.py mor|tur çıktı.png "dosya:y:x:boy" ...  ( | ile satır ayır)
import cv2,numpy as np,sys
from isik import isik,kontur
R=[]
for s in " ".join(sys.argv[3:]).split("|"):
    S=[]
    for q in s.split():
        n,y,x,b,*p=q.split(":"); y,x,b=int(y),int(x),int(b); i=isik(kontur(cv2.imread(n+".png"),cv2.imread(n+"_d.png",-1)),cv2.imread(n+"_a.png",-1),float(p[0]) if p else .8,sys.argv[1]=="mor",et=float(p[1]) if len(p)>1 else 1.); S.append(cv2.resize(i[y:y+b,x:x+b],(800,800),interpolation=cv2.INTER_AREA if b>800 else cv2.INTER_CUBIC))
    R.append(np.hstack(S))
cv2.imwrite(sys.argv[2],np.vstack(R))
