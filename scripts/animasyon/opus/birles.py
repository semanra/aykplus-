# ekran parçalarını birleştir: birles.py AD:üst:alt ...  (numara = screenshot-…-N.png)
import cv2,glob,sys,numpy as np,os
K=os.path.expanduser("~/AppData/Local/Temp/claude-chrome-screenshots-*/")
for t in sys.argv[1:]:
    ad,u,a=t.split(":"); f=lambda n:cv2.imread(max(glob.glob(K+f"screenshot-*-{n}.png"),key=os.path.getmtime)); U,A=f(u),f(a); o=np.zeros((1248,832,3),'u1'); o[:640]=U; o[624:]=A[16:]; print(ad,"ek farkı",abs(U[608:].astype(int)-A[:32]).mean().round(2)); cv2.imwrite(f"gem/{ad}_ham.png",cv2.resize(o,(1664,2496),interpolation=cv2.INTER_CUBIC) if not ad.startswith("r_") else o)
