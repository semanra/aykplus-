"""gov_olc.py poz... : gövdenin dilim dilim dönüşü ve yeri (dinlenmeye göre), omuzun göğüse göre yeri"""
import numpy as np,sys; from scipy.spatial.transform import Rotation as Ro; from elolc import nok,D,J,rij,w,ad
no=lambda a:np.linalg.norm(a,axis=-1); A={a:w[:,i] for i,a in enumerate(ad)}; gv=A["govde"]+A["kalca"]>.97
if __name__=="__main__":
  for f in sys.argv[1:]:
    P=np.load(f)["P"].astype(float); print(f); pr=None
    for z0 in np.arange(1.02,1.66,.05):
        m=gv&(abs(D[:,2]-z0)<.012)&(abs(D[:,0])<.17); R,t=rij(D[m],P[m]); c=np.array([0,.03 if z0<1.5 else .01,z0]); q=R@c+t; e=Ro.from_matrix(R).as_euler("ZXY",degrees=True)
        print("  z %.2f"%z0,"merkez",q.round(3),"dön(z) öne(x) yan(y)",e.round(1),"dilim arası mm",None if pr is None else round(1000*no(q-pr),1),"artık mm",round(1000*np.sqrt(((D[m]@R.T+t-P[m])**2).sum(1).mean()),1)); pr=q
    m=gv&(D[:,2]>1.36)&(D[:,2]<1.42)&(abs(D[:,0])<.12); R,t=rij(D[m],P[m])
    for s in "LR": n=nok(P,s); g=R.T@(n["S"]-t); print("  omuz",s,"yer",n["S"].round(3),"göğüs eksenine göre kayma mm (dış,arka,yukarı)",(1000*(g-J("upperarm01."+s))).round(0))
