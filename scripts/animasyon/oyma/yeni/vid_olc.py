import cv2,sys,numpy as np; from tur_olc import V
R=[]
for p in sys.argv[1:]:
    v=cv2.VideoCapture(p); F=[]
    while 1:
        o,f=v.read()
        if not o: break
        F.append(f[:,:,::-1].copy())
    p95=[V(f)[0] for f in F]; d=np.abs(np.diff(p95)); dd=[float(np.abs(F[k+1].astype(int)-F[k]).mean()) for k in range(len(F)-1)]; print(len(F),F[0].shape,"ayakta/orta/en alt/çıkış ortası:",p95[3],p95[36],p95[65],p95[80],"en yüksek",max(p95),"kare arası en büyük V adımı",d.max(),"en büyük resim farkı",round(max(dd),2)); R.append(F)
if len(R)==2: cv2.imwrite("g/k_yan.png",np.vstack([np.hstack([r[k][:,:,::-1] for k in(3,36,65,80)]) for r in R])); g=[np.abs(a.astype(int)-b)[:150].mean() for a,b in zip(*R)]; print("üst bölge (ışıksız) farkı en çok",round(max(g),3))
