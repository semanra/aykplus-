"""python yere.py durus.npz cikti.npz : bacak ve elleri ortak zemine (z=0,018) oturtur; kaydırma bacak boyunca yumuşak değişir, kas oyması bozulmaz"""
import numpy as np,sys
from scipy.interpolate import PchipInterpolator as Pc
K=np.load(sys.argv[1]); P=K["P"].astype(float); R=np.load("B_din.npz")["P"].astype(float); Z=.018; x,z=R[:,0],R[:,2]; dz=np.zeros(len(P)); s=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
bac=(abs(x)<.33)&(z<.95); nod=np.array([.03,.10,.22,.34,.49,.62,.74]); 
for sg in(1,-1):
    m=bac&(x*sg>0); al=np.array([P[m&(abs(z-n)<(.035 if n<.2 else .05)),2].min() for n in nod]); f=Pc(np.r_[nod,.90],np.r_[(Z+.001-al)*(np.array([.5,.45,.4,.8,1,1,1]) if sg>0 else 1),0]); dz[m]=f(np.clip(z[m],.03,.90)); print("bacak",sg,"mm",(1000*(Z+.001-al)).round())
for sg in(1,-1):
    m=(abs(x)>.18)&(x*sg>0)&(z>.75)&(z<1.45)&((z>1.0)|(abs(x)>.33)); al=P[m,2].min(); dz[m]+=(Z+.001-al)*s((1.38-z[m])/.36)*s((abs(x[m])-.19)/.10); print("el",sg,"mm",round(1000*(Z+.001-al)))
P[:,2]+=dz; t=Z+.006; q=P[:,2]; P[:,2]=np.where(q<t,t-.006*(1-np.exp((q-t)/.006)),q); np.savez(sys.argv[2],P=P.astype("f4"),N=K["N"]); print("en alçak",P[:,2].min().round(4))
