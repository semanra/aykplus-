"""belton.py [GUC=.85] : bel arkası ve yanındaki ton basamağını geniş geçişe çevirir (yalnız YT; çizgi, lif, şekil aynı).
Girdi *2_* yüzeyleri, çıktı *3_* : w2_s->w3_s, t2_bas->t3_bas, t2_orta->t3_orta, t2_bit->t3_bit"""
import numpy as np,sys,shutil; from PIL import Image; from scipy.spatial import cKDTree; Image.MAX_IMAGE_PIXELS=None
G=float(sys.argv[1]) if len(sys.argv)>1 else .85; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
D=np.load("D_0_B.npz")["P"].astype(float); x,y,z=D.T; YZ=[("w2_s","w3_s"),("t2_bas","t3_bas"),("t2_orta","t3_orta"),("t2_bit","t3_bit")]
b=np.flatnonzero((z>.86)&(z<1.46)&(abs(x)<.215)); im={}
def ton(K):
    T=np.zeros(len(b)); ys=K["YS"][b]
    for i,a in enumerate(K["ad"]):
        a=str(a)
        if a not in im: im[a]=np.asarray(Image.open(a).convert("RGB").getchannel(2).reduce(4),"f4")/255
        I=im[a]; u=K[f"uv{i}"][b]; T+=K[f"w{i}"][b]*(I[np.clip(((1-u[:,1])*I.shape[0]).astype(int),0,I.shape[0]-1),np.clip((u[:,0]*I.shape[1]).astype(int),0,I.shape[1]-1)]-.5)
    return T*(1-.85*ys)+K["YT"][b]
ref=None; d=D[b]; s=np.arange(0,len(b),23); S=d[s]; ag=cKDTree(S)
def bul(v,sig):   # gauss ortalaması, seyrek noktalarda
    o=np.empty(len(S)); L=ag.query_ball_point(S,2.2*sig)
    for i,l in enumerate(L): l=np.asarray(l); w=np.exp(-((S[l]-S[i])**2).sum(1)/(2*sig*sig)); o[i]=(w*v[l]).sum()/w.sum()
    return o
dd,ii=ag.query(d,k=6); wi=np.exp(-(dd/.006)**2)+1e-9; wi/=wi.sum(1)[:,None]; ya=lambda v:(wi*v[ii]).sum(1)
m=sm(.99,1.06,d[:,2])*sm(1.36,1.27,d[:,2])*sm(-.06,.0,d[:,1]-np.interp(d[:,2],[.9,1.1,1.3,1.45],[-.0,-.01,-.02,-.02]))
for a,c in YZ:
    K=dict(np.load(a+"_katman.npz")); T=ton(K)
    ts=np.array([0.]); ks=bul(ya(T[s]*1.)[s],.011); gs=bul(ks,.055); e=G*m*ya(gs-ks)
    # omurganın iki yanındaki keskin yatay basamak: enine geniş, dikine dar ortalama -> dikine geniş ortalama
    from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
    r=np.flatnonzero((d[:,1]>.0)&(abs(d[:,0])<.14)&(d[:,2]>1.05)&(d[:,2]<1.27)); gx,gz=(d[r,0]+.14)/.004,(d[r,2]-1.05)/.001; ix,iz=gx.astype(int),gz.astype(int); sh=(71,221); T1=T+e
    A=np.bincount(ix*221+iz,T1[r],71*221).reshape(sh); C=np.bincount(ix*221+iz,minlength=71*221).reshape(sh).astype(float)
    f=lambda sz:gf(A,(3.5,sz),mode="nearest")/np.maximum(gf(C,(3.5,sz),mode="nearest"),1e-6)
    e2=np.zeros(len(b)); mm=sm(.13,.10,abs(d[r,0]))*sm(1.07,1.10,d[r,2])*sm(1.25,1.22,d[r,2]); e2[r]=mm*mc(f(16.)-f(1.2),[gx-.5,gz-.5],order=1,mode="nearest"); e=e+e2
    K["YT"]=K["YT"].copy(); K["YT"][b]+=e.astype(K["YT"].dtype); np.savez(c+"_katman.npz",**K); shutil.copy(a+"_h.npy",c+"_h.npy")
    print(c,"düzeltme en çok %.2f"%abs(e).max(),"arka orta ton (z 1.06-1.30) önce",np.round([T[(d[:,1]>.03)&(d[:,0]>.02)&(d[:,0]<.07)&(abs(d[:,2]-q)<.01)].mean() for q in np.arange(1.06,1.32,.04)],2),"sonra",np.round([(T+e)[(d[:,1]>.03)&(d[:,0]>.02)&(d[:,0]<.07)&(abs(d[:,2]-q)<.01)].mean() for q in np.arange(1.06,1.32,.04)],2),flush=True)
