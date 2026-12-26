# iki yönü tek akışta birleştirir: s -1 .. +1, 40 kare
import numpy as np
from scipy.interpolate import CubicSpline
a,b=np.load("et_d-.npz"),np.load("et_d+.npz"); pa,pb=np.load("poz_d-.npz"),np.load("poz_d+.npz"); on=int(pa["on"])
print("ortadaki iki çözümün farkı mm",np.abs(a["V"][on]-b["V"][on]).max()*1000)
V=np.concatenate([a["V"][on+1:][::-1],[(a["V"][on]+b["V"][on])/2],b["V"][on+1:]]); M=np.concatenate([pa["M"][on+1:][::-1],[pa["M"][on]],pb["M"][on+1:]]); s=np.r_[a["P"][on+1:][::-1],0,b["P"][on+1:]]
N=60; t=np.linspace(0,1,N); u=-1+2*(t*t*(3-2*t)*.6+t**3*(10-15*t+6*t*t)*.4)
Vi=CubicSpline(s,V)(u); Mi=CubicSpline(s,M)(u); U,_,W=np.linalg.svd(Mi[:,:,:3,:3]); Mi[:,:,:3,:3]=U@W
z=Vi[...,2]; e=.010; z=np.where(z<e,e*np.exp(np.clip((z-e)/e,-9,0)),z); print("en alt mm",Vi[...,2].min()*1000,"->",z.min()*1000); Vi[...,2]=z
np.savez("d90h60.npz",V=Vi.astype('f'),M=Mi,P=u,V0=a["V0"]); print("en büyük kare hareketi mm",np.abs(np.diff(Vi,axis=0)).max()*1000)
