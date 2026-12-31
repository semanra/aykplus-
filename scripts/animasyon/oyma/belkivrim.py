"""belkivrim.py girdi.npz cikti.npz [SIG=14] : bel arkasındaki keskin yatay kıvrımı yumuşatır. Düzeltme ayakta figürde ölçülür (dinlenme ağı), her poza kendi normali yönünde aynen verilir."""
import numpy as np,sys; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); no=lambda a:np.linalg.norm(a,axis=-1); SG=float(sys.argv[3]) if len(sys.argv)>3 else 14.
R=np.load("D_0_B.npz"); D,ND=R["P"].astype(float),R["N"].astype(float); x,y,z=D.T; Q=np.load("B_din.npz")["Q"]
r=np.flatnonzero((y>.0)&(ND[:,1]>.35)&(abs(x)<.13)&(z>1.10)&(z<1.31)); gx,gz=(x[r]+.13)/.002,(z[r]-1.10)/.002; sh=(131,106); i=gx.astype(int)*106+gz.astype(int)
C=np.bincount(i,minlength=131*106).reshape(sh).astype(float); A=np.bincount(i,y[r],131*106).reshape(sh); f=lambda sx,sz:gf(A,(sx,sz),mode="nearest")/np.maximum(gf(C,(sx,sz),mode="nearest"),1e-6)
# birinci düzen eğim korunur: iki kez uygulanmış gauss farkı (yalnız dik yönde)
d1=f(1.,SG/2)-f(1.,.7); e=np.zeros(len(D)); m=sm(.115,.075,abs(x[r]))*sm(1.13,1.165,z[r])*sm(1.275,1.24,z[r]); e[r]=m*mc(d1,[gx-.5,gz-.5],order=1,mode="nearest")*ND[r,1]
K=np.load(sys.argv[1]); P=K["P"].astype(float); O=P+K["N"]*e[:,None]; a=np.cross(O[Q[:,2]]-O[Q[:,0]],O[Q[:,3]]-O[Q[:,1]]); N=np.stack([np.bincount(Q.ravel(),np.repeat(a[:,j],4),len(O)) for j in range(3)],1); N/=np.maximum(no(N)[:,None],1e-15); N*=np.sign((N*K["N"]).sum()); q=abs(e)>1e-7; N=np.where(q[:,None],N,K["N"])
np.savez(sys.argv[2],P=O.astype("f4"),N=N.astype("f4")); print("değişen köşe",q.sum(),"en çok mm %.2f / %.2f"%(1e3*e.max(),1e3*e.min()))
