"""ayakolc.py durus.npz ... : ayakta duran figürün ayak ölçüleri (h dahil değil); + = figürün solu"""
import numpy as np,sys
D=np.load("D_0_B.npz")["P"].astype(float)
for f in sys.argv[1:]:
    P=np.load(f)["P"].astype(float)
    for s in(1,-1):
        m=(D[:,0]*s>0)&(D[:,2]<.2)&(abs(D[:,0])<.35); a=P[m]*[s,1,1]; ff=a[a[:,2]<.12]; yb=ff[:,1].max(); print(f,"sol" if s>0 else "sağ","uzunluk mm",round(1000*(yb-ff[:,1].min())),"en alt z",1000*a[:,2].min().round(4))
        r=[]
        for z in(.005,.015,.03,.045,.06,.08,.10,.13,.16):
            k=a[abs(a[:,2]-z)<.003]; t=k[k[:,1]>yb-.03]; g=k[k[:,1]>yb-.05]
            o=lambda q:(q[:,0].min()*100,q[:,0].max()*100) if len(q) else (np.nan,)*2
            A,B=o(t),o(g); r.append(f"z{z*100:4.1f}: merkez {sum(A)/2:5.1f} gen3 {A[1]-A[0]:4.1f} gen5 {B[1]-B[0]:4.1f} arka uç y {100*k[:,1].max():.1f}")
        print("  "+"\n  ".join(r))
