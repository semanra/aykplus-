# işlemci önizleme: on.py et.npz çıktı.png "k,k" "açı:yük:uzak:hz,..." 
import numpy as np,cv2,sys
d=np.load(sys.argv[1]); F=np.load("govde.npz")["faces"]; B=600; R=[]
P_=np.load(sys.argv[5]) if len(sys.argv)>5 else None; G=np.load("govde.npz",allow_pickle=True); hi=list(G["bones"]).index("head")
u,v=np.meshgrid(np.linspace(0,np.pi,9),np.linspace(0,2*np.pi,13)); kb=np.stack([.08*np.sin(u)*np.cos(v),-.05+.1*np.sin(u)*np.sin(v),1.75+.115*np.cos(u)],-1).reshape(-1,3); kf=np.array([[i*9+j,i*9+j+1,i*9+j+10,i*9+j+9] for i in range(12) for j in range(8)])
for ac in sys.argv[4].split(","):
    a,yk,uz,hz=map(float,ac.split(":")); a=np.radians(a); e=np.array([np.sin(a)*uz,-np.cos(a)*uz,yk]); f=np.array([0,0,hz])-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); up=np.cross(r,f); s=[]
    for k in sys.argv[3].split(","):
        V=d["V"][int(k)].astype(float); FF=F
        if P_ is not None: M=P_["M"][int(k)][hi]; V=np.vstack([V,kb@M[:3,:3].T+M[:3,3]]); FF=np.vstack([F,kf+len(d["V"][0])])
        c=V-e; z=c@f; x=B/2+c@r/z*B*1.95; y=B/2-c@up/z*B*1.95; q=V[FF]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        im=np.full((B,B,3),18,np.uint8); L=np.array([-.4,-.6,.7])@np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]); sh=np.clip(n@(L/np.linalg.norm(L)),0,1)*190+35; on=(n@-f>-0.2)
        pt=(np.stack([x,y],1)[FF]*8).round().astype(np.int32); zf=z[FF].mean(1)
        for i in np.argsort(-zf):
            if ((q[i].mean(0)-e)@n[i])<0: g=int(sh[i]); cv2.fillConvexPoly(im,pt[i],(g,g,g),cv2.LINE_AA,3)
        s.append(im)
    R.append(np.hstack(s))
cv2.imwrite(sys.argv[2],np.vstack(R))
