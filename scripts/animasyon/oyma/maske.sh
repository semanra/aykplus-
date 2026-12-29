W="$(pwd -W)"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P ag.py -- $W/$1 $W/govde2.npz $W/govde2.npz $W/M 2 -.2 3 0 2>&1 | grep Error
python - $1 $2 <<'P'
import numpy as np,cv2,sys
K=np.load("M_0.npz")["P"].astype(float); Q=np.load("M_din.npz")["Q"]; f,el,d,hz=np.load(sys.argv[2])["kam"]; c=np.array([0,-d*np.cos(el),hz+d*np.sin(el)]); fw=np.array([0,0,hz])-c; fw/=np.linalg.norm(fw); r=np.array([1.,0,0]); u=np.cross(r,fw); q=K-c; z=q@fw; X=np.round(np.stack([640+f*(q@r)/z,360-f*(q@u)/z],1)*1.5*16).astype(np.int32)
im=np.zeros((1080,1920),np.uint8); [cv2.fillConvexPoly(im,t,255,cv2.LINE_8,4) for t in X[Q]]; cv2.imwrite("biz_mas.png",im)
P
