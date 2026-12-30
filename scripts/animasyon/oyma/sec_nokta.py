"""python sec_nokta.py durus.npz aci:yuk:uzak:z[:y] GxY x,y ... : resimdeki noktanın gövdedeki (dinlenme) yeri"""
import numpy as np,sys
D=np.load("D_0_B.npz")["P"]; P=np.load(sys.argv[1])["P"].astype(float); q=[float(a) for a in sys.argv[2].split(":")]; W,H=map(int,sys.argv[3].split("x")); A,e=np.radians(q[:2]); T=np.array([0,q[4] if len(q)>4 else 0,q[3]]); c=T+q[2]*np.array([np.sin(A)*np.cos(e),-np.cos(A)*np.cos(e),np.sin(e)])
f=(T-c)/q[2]; r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); v=P-c; z=v@f; k=85/36*max(W,H); X=np.stack([W/2+k*(v@r)/z,H/2-k*(v@u)/z],1)
for s in sys.argv[4:]: a=np.array(s.split(","),float); d=np.linalg.norm(X-a,axis=1); i=np.flatnonzero(d<3); i=i[z[i]<z[i].min()+.012] if len(i) else i; print(s,"dinlenme",D[i].mean(0).round(3) if len(i) else None,"poz",P[i].mean(0).round(3) if len(i) else None,len(i))
