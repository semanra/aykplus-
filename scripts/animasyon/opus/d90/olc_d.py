import numpy as np,sys
d=np.load(sys.argv[1]); p=np.load(sys.argv[2]); on=int(p["on"]); V0=d["V0"]; g=(V0[:,2]>.8)&(V0[:,2]<1.05)&(V0[:,1]>-.02)&(abs(V0[:,0])<.2); z=d["V"][on:,g,2].min(1); s=np.abs(np.r_[0,p["P"][on+1:]])
for nm,m in(("kalça",g),("ayak L",(V0[:,2]<.12)&(V0[:,0]>0)),("ayak R",(V0[:,2]<.12)&(V0[:,0]<0)),("diz L",(abs(V0[:,2]-.53)<.08)&(V0[:,0]>0)),("diz R",(abs(V0[:,2]-.53)<.08)&(V0[:,0]<0)),("el L",(V0[:,0]>.46)&(V0[:,2]<1.2)),("el R",(V0[:,0]<-.46)&(V0[:,2]<1.2))): print(nm,(d["V"][on:,m,2].min(1)*1000).round()[::2])
if len(sys.argv)>3:
    import os; e=np.load("hz.npz")["z"] if os.path.exists("hz.npz") else np.full(len(s),.098); y=e-z-.009; np.savez("hz.npz",s=s,z=y); print("yeni kalça z",y.round(3))
