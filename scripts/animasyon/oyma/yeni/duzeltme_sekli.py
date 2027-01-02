"""duzeltme_sekli.py : her pozda et çözmek yerine hazır 'düzeltme şekilleri' karıştırılsa ne kadar yaklaşır? (ölçüm, plan için)
Kemik ağırlığıyla kaba bükme (LBS) + çözülmüş pozlardan alınan fark (yerel eksende) + aradaki pozlarda karıştırma; hata mm (bel altı)."""
import numpy as np,glob,pickle,os; import kemikler as KM; from kemikler import *
W=np.load("agirlik.npz"); ad=[str(a) for a in W["ad"]]; k=np.load("kafes.npz"); ids=k["ids"]; V=k["V"].astype(float); w=W["W"][ids].astype(float); w/=w.sum(1,keepdims=True); print(ad)
E_={"kl":"uyluk","uy":"uyluk"}; T0=kur(DIN); ANA=[a for a in ad]; 
MAP=dict(kalca="pelvis",uy="uyluk",bl="kaval",ay="ayak",kl="ust",el="on")
def es(a): return None if a=="govde" else MAP.get(a) if a in MAP else MAP[a[:-1]]+a[-1]
print({a:es(a) for a in ad if es(a)!=a})
def lbs(d):
    T=kur(d); R=np.zeros((len(V),3,3)); P=np.zeros_like(V)
    for i,a in enumerate(ad):
        q=w[:,i]; m=q>1e-4; b=es(a)
        if b is None: P[m]+=q[m,None]*KM.gov(T["_d"],V[m]); R[m]+=q[m,None,None]*(d["pel"])
        else: r,t=T[b]; P[m]+=q[m,None]*(V[m]@r.T+t); R[m]+=q[m,None,None]*r
    U,_,Vt=np.linalg.svd(R); return P,U@Vt
Z=V[:,2]-dz; alt=(Z<1.0)&(Z>.12)&(abs(V[:,0])<.30); aci=lambda d:np.array([np.degrees(np.linalg.norm(KM.lg(d["diz"+s]))) for s in "LR"])
def oku(F): L=[]; [L.append((lambda d,Y:(d,Y,*lbs(d)))(pickle.load(open(f[:-4]+".pkl","rb")),np.load(f)["Y"].astype(float))) for f in F]; return [(d,Y,P,R,np.einsum("nji,nj->ni",R,Y-P)) for d,Y,P,R in L]
def hata(Y,P): e=np.linalg.norm(Y-P,axis=1)[alt]*1000; return "ort %.1f  %%95 %.1f  en çok %.1f mm"%(e.mean(),np.percentile(e,95),e.max())
sq=sorted(f for f in glob.glob("y/s3/s_*.npz") if len(os.path.basename(f))==11); ot=sorted((f for f in glob.glob("y/o7n/o_*.npz") if len(os.path.basename(f))==12),key=lambda f:-float(os.path.basename(f)[2:-4])); print(len(sq),len(ot))
S=oku(sq); O=oku(ot)
for nm,L in(("squat",S),("90/90",O)):
    n=len(L); print(nm,n,"poz; diz",aci(L[0][0]).round(),aci(L[-1][0]).round()); H=[np.concatenate([np.linalg.norm(L[i][1]-L[i][2],axis=1)[alt] for i in range(1,n-1)])*1000]; print("  düzeltmesiz: ort %.1f %%95 %.1f"%(H[0].mean(),np.percentile(H[0],95)))
    for q in(3,4,5,7):
        an=np.unique(np.round(np.linspace(0,n-1,q)).astype(int)); E=[]
        for i in range(n):
            if i in an: continue
            j=np.searchsorted(an,i); a,b=an[j-1],an[j]; t=(i-a)/(b-a); dl=L[a][4]*(1-t)+L[b][4]*t; E.append(np.linalg.norm(L[i][1]-(L[i][2]+np.einsum("nij,nj->ni",L[i][3],dl)),axis=1)[alt]*1000)
        E=np.concatenate(E); print(f"  {q} örnek poz: ort {E.mean():.1f}  %95 {np.percentile(E,95):.1f}  en çok {E.max():.1f} mm")
# başka harekete taşıma: squattan alınan düzeltme, diz açısına göre 90/90'da
AS=np.array([aci(x[0])[0] for x in S]); sol=V[:,0]>0
for i in(0,len(O)//2,len(O)-1):
    d,Y,P,R,_=O[i]; dl=np.zeros_like(V)
    for s,m in((0,sol),(1,~sol)): a=np.clip(aci(d)[s],AS[0],AS[-1]); j=np.clip(np.searchsorted(AS,a),1,len(AS)-1); t=(a-AS[j-1])/(AS[j]-AS[j-1]); dl[m]=(S[j-1][4]*(1-t)+S[j][4]*t)[m]
    print("squat -> 90/90 poz",i,"diz",aci(d).round(),"| düzeltmesiz",hata(Y,P),"| squat düzeltmesiyle",hata(Y,P+np.einsum("nij,nj->ni",R,dl)))
