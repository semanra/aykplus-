"""python bitis.py : bitiş pozu = başlangıcın aynası (öbür yan); yüzey (kabartma, çizgi) yine kendi köşesinde kalır, yalnız kıvrım hafifletmesi aynalanır"""
import numpy as np
mi=np.load("ayna.npy"); S=np.array([-1,1,1.],"f4"); K=np.load("B_bas.npz"); np.savez("B_bit.npz",P=K["P"][mi]*S,N=K["N"][mi]*S)
h0=np.load("w_s_h.npy"); h=np.load("p_bas_h.npy"); i=np.argmax(abs(h0),0); r=np.take_along_axis(h,i[None],0)[0]/np.where(abs(np.take_along_axis(h0,i[None],0)[0])<1e-6,1,np.take_along_axis(h0,i[None],0)[0]); s=np.clip((1-r)/.80,0,1)*(abs(h0).max(0)>1e-6); s=s[mi]
np.save("p_bit_h.npy",(h0*(1-.80*s)).astype("f4")); k=dict(np.load("w_s_katman.npz")); k["YS"]=np.maximum(k["YS"],(.75*s).astype("f4"))
for a in("YG0","YG1","YG2"): k[a]=(k[a]*(1-.5*s)).astype("f4")
np.savez("p_bit_katman.npz",**k); b=dict(np.load("z_bas_bas.npz")); b["V"]=b["V"]*S; b["F"]=b["F"][:,::-1]; np.savez("z_bit_bas.npz",**b)
D=np.load("D_0_B.npz")["P"]; print("ayna eşleme hatası mm",np.percentile(np.linalg.norm(D[mi]*S-D,axis=1)*1000,[50,99,100]).round(2))
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; W=W["W"]
for f in("B_bas","B_orta","B_bit"):
    P=np.load(f+".npz")["P"]; print(f,{a:round(float(1000*(P[W[:,ad.index(a)]>.8,2].min()-.018)),1) for a in("ayL","ayR","elL","elR")},"kaba et",[round(float(1000*(P[(D[:,1]>.045)&(D[:,2]>.86)&(D[:,2]<1.0)&(D[:,0]*g>.015)&(abs(D[:,0])<.16),2].min()-.018)),1) for g in(1,-1)],"en alçak",round(float(1000*(P[:,2].min()-.018)),1))
