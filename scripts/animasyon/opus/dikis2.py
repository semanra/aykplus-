import numpy as np
A=np.array([(321,841),(344,846),(398,860),(429,866),(469,875),(492,881),(521,893),(544,914),(554,927),(560,940)],float); B=np.array([(848,841),(827,845),(771,861),(740,866),(700,875),(677,882),(650,892.5),(627,913),(616,927),(609,940)],float)[::-1]
for a in("form","normal","ufuk"):
    t=np.load(f"tx_{a}.npy")[::-1].copy(); k=t.shape[0]//1536; o=t.copy()
    for P in(A,B):
        for x in range(int(P[0,0]*k),int(P[-1,0]*k)+k):
            y=np.interp(x/k,P[:,0],P[:,1])*k; eg=abs(np.interp(x/k+1,P[:,0],P[:,1])-np.interp(x/k-1,P[:,0],P[:,1]))/2; r=int((7+4*min(eg,2.5))*k); y0,y1=int(y)-r,int(y)+r
            u=o[y0-3*k:y0+1,x].mean(0); d=o[y1:y1+3*k+1,x].mean(0); s=np.linspace(0,1,y1-y0+1)[:,None]; s=s*s*(3-2*s)
            t[y0:y1+1,x]=u*(1-s)+d*s
    if a=="normal":
        v=t*2-1; v/=np.linalg.norm(v,axis=2,keepdims=True)+1e-9; t=v*.5+.5
    np.save(f"tz_{a}.npy",t[::-1].astype('f'))
