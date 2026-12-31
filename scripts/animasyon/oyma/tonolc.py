# python tonolc.py YUZEY : bel arkası ve yanında, yükseklik/açı boyunca katman ağırlıkları, ton ve lif; dikişin yeri
import numpy as np,sys; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
D=np.load("D_0_B.npz")["P"]; K=np.load(sys.argv[1]+"_katman.npz"); h,to=np.load(sys.argv[1]+"_h.npy"); x,y,z=D.T; im={}
def orn(m):
    T=np.zeros((m.sum(),3)); W=[]
    for i,a in enumerate(K["ad"]):
        a=str(a); 
        if a not in im: im[a]=np.asarray(Image.open(a).convert("RGB").reduce(4),"f4")/255
        I=im[a]; u=K[f"uv{i}"][m]; w=K[f"w{i}"][m]; W.append(w.mean()); q=I[np.clip(((1-u[:,1])*I.shape[0]).astype(int),0,I.shape[0]-1),np.clip((u[:,0]*I.shape[1]).astype(int),0,I.shape[1]-1)]; T+=w[:,None]*(q-[0,.5,.5])
    return T.mean(0),W
print("katmanlar",[str(a) for a in K["ad"]])
for ad,xs in(("arka orta x .02-.07",(.02,.07)),("arka dış x .09-.13",(.09,.13))):
    print(ad)
    for a in np.arange(.98,1.32,.02): m=(x>xs[0])&(x<xs[1])&(y>.03)&(z>a)&(z<=a+.02); t,w=orn(m); print("z %.2f çizgi %.2f lif %+.3f ton %+.3f  YS %.2f YT %+.3f oyuk %.2f |"%(a,*t,K["YS"][m].mean(),K["YT"][m].mean(),to[m].mean()),np.round(w,2))
print("bel çevresi z 1.10-1.16, önden (-y) arkaya"); c=np.degrees(np.arctan2(y-y[(z>1.1)&(z<1.16)&(abs(x)<.2)].mean(),x))
for a in range(-60,70,10): m=(z>1.10)&(z<1.16)&(x>0)&(x<.25)&(c>a)&(c<=a+10); t,w=orn(m); print("açı %d çizgi %.2f lif %+.3f ton %+.3f YS %.2f YT %+.3f |"%(a,*t,K["YS"][m].mean(),K["YT"][m].mean()),np.round(w,2))
