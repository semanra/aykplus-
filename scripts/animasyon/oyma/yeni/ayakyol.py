"""ayakyol.py : ayağın yuvarlanma payını hesaplar: yere değen deri kaymasın diye topuk noktasının izlemesi gereken yol (ayakyol.npz: f, L, R)"""
import numpy as np,os,sys; from ayaksim import *; from scipy.ndimage import gaussian_filter1d as gf
def adim(x,h=.006):
    v=[np.zeros(2)]
    for n in range(1,len(x)):
        w=np.clip(1-np.maximum(x[n,:,2]-x[n,:,2].min(),x[n-1,:,2]-x[n-1,:,2].min())/h,0,1); v.append(((x[n,:,:2]-x[n-1,:,:2])*w[:,None]).sum(0)/max(w.sum(),1e-9) if w.sum()>0 else v[-1])
    return np.array(v)
if __name__=="__main__":
    n=65; fs,X,A=yol(n); d=-np.cumsum(adim(X["L"]),0); print("gereken yol (cm), f her .25:",(d[::8]*100).round(1).tolist())
    np.savez("g/_yol.npz",f=fs,L=d); 
    T=np.array([kur(O.otur(f))["kalca_"] if 0 else 0 for f in fs])
