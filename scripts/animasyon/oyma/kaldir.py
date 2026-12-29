"""python kaldir.py durus_ince.npz cikti.npz : yere giren ayağı (oyma okunduktan SONRA) baldırla birlikte bütün olarak kaldırır, sonra kalan teması yumuşak bastırır"""
import numpy as np,sys
K=np.load(sys.argv[1]); P=K["P"].copy(); R=np.load("B_din.npz")["P"]
for sg in(1,-1):
    m=(R[:,0]*sg>0)&(abs(R[:,0])<.33); ay=m&(R[:,2]<.12); al=max(0,.001-np.percentile(P[ay,2],.3)); a=np.clip((.50-R[:,2])/.42,0,1); a=a*a*(3-2*a); P[m,2]+=(al*a[m]).astype("f4"); print("ayak kalktı mm",round(al*1000,1))
t=.006; z=P[:,2]; P[:,2]=np.where(z<t,t*np.exp(np.clip((z-t)/t/3,-8,0)),z); np.savez(sys.argv[2],P=P,N=K["N"])
