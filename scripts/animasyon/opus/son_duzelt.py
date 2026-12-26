# her duruşa aynı son dokunuş: boyun kıvrımları yumuşar ve az kalınlaşır, parmaklar dolgunlaşır.  python son_duzelt.py girdi.npz çıktı.npz
import numpy as np,sys,scipy.sparse as sp
D=np.load("govde.npz",allow_pickle=True); F=D["faces"]; B=[str(b) for b in D["bones"]]; W=D["W"]/D["W"].sum(1,keepdims=True); V0=np.load("e9d.npz")["V0"]; n=len(V0)
E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); K=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)); K=sp.diags(1/np.asarray(K.sum(1)).ravel())@K
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
def nrm(P): f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros((n,3)); [np.add.at(N,T[:,k],f) for k in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
if ((V0-V0.mean(0))*nrm(V0)).sum()<0: raise SystemExit("normal ters")
boy=(sm(1.505,1.545,V0[:,2])*sm(.125,.075,abs(V0[:,0])))[:,None]
par=np.zeros(n); ay=np.zeros(n)
for k,b in enumerate(B):
    if "finger" in b: par+=W[:,k]
    if "toe" in b: ay+=W[:,k]
kd=np.array([K[i].nnz for i in range(n)]); sinir=np.zeros(n,bool); say={}
for a,b in np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]): e=(min(a,b),max(a,b)); say[e]=say.get(e,0)+1
for (a,b),c in say.items():
    if c==1: sinir[a]=sinir[b]=True
boyun=np.zeros(n)
for k,b in enumerate(B):
    if "neck" in b or b=="head": boyun+=W[:,k]
KS=.017; kis=sm(1.500,1.640,V0[:,2])*sm(.150,.095,abs(V0[:,0])); hi=B.index("head"); ince_=sm(1.53,1.57,V0[:,2])*sm(1.68,1.63,V0[:,2])*sm(.10,.075,abs(V0[:,0]))
TRP=.011*np.exp(-((V0[:,2]-1.500)/.032)**2-((abs(V0[:,0])-.078)/.036)**2)*sm(-.075,-.030,V0[:,1])   # omuz-boyun eğimi dolgunlaşır
ENS=.0075*np.exp(-((V0[:,2]-1.605)/.040)**2)*sm(-.030,.010,V0[:,1])*sm(.085,.050,abs(V0[:,0]))   # ense, kafanın altındaki basamağı doldurur
BYN=.0035*np.exp(-((V0[:,2]-1.570)/.045)**2)*sm(.095,.060,abs(V0[:,0]))   # boyun biraz kalın
TPK=sm(.030,.074,V0[:,1])*sm(.115,.085,V0[:,2]); fk={s:B.index('foot.'+s) for s in 'LR'}
def topuk(P,M):
    for s,yon in(('L',V0[:,0]>0),('R',V0[:,0]<0)):
        r=M[fk[s]][:3,:3]; a=r@np.array([0,1.,0]); u=r@np.array([0,0,1.]); alt=sm(.040,.004,V0[:,2]); P=P-(yon*TPK*(.0125+.006*alt+.006*sm(.045,.085,V0[:,2])))[:,None]*a+(yon*TPK*alt*.0045)[:,None]*u
    return P
BAL=.0075*np.exp(-((V0[:,2]-.355)/.055)**2)*sm(-.030,.030,V0[:,1])   # baldır dolgunluğu
UST=sm(1.655,1.700,V0[:,2]); RAD=np.c_[V0[:,0],V0[:,1]+.043,0*V0[:,0]]; RAD=RAD/(np.linalg.norm(RAD,axis=1,keepdims=True)+1e-9)
def uygula(P,R=None):   # R: başın dönüşü; verilirse boyun kısalır ve incelir (yalnız duruşlarda, ana modelde değil)
    P=P.copy()
    for _ in range(26):   # Taubin: hacim koruyarak yumuşat
        for l in(.6,-.62): Q=P+l*(K@P-P); Q[sinir]=P[sinir]; P=P*(1-boy)+Q*boy
    tp=(sm(.35,.9,ay)*.8)[:,None]
    if R is not None:
        for _ in range(6):
            for l in(.55,-.50): Q=P+l*(K@P-P); Q[sinir]=P[sinir]; P=P*(1-tp)+Q*tp   # parmak boğumları yumuşasın
    m=boy[:,0]*sm(1.67,1.60,V0[:,2])*(.0045 if R is None else .0010)+sm(.3,.9,par)*.0011+sm(.4,.95,ay)*.0010+(BAL+TRP+ENS+BYN)*(R is not None); m[sinir]=0; P=P+nrm(P)*m[:,None]
    if R is not None: P=P-(UST*.013)[:,None]*(RAD@R.T)   # boynun üst halkası kafanın içine girsin (dışarıda kalırsa 'bone' çizgisi)
    return P if R is None else P-(kis[:,None]*KS)*(R@np.array([0,0,1.]))
if __name__=="__main__":
    d=dict(np.load(sys.argv[1])); V=d["V"]; M=np.load(sys.argv[3])["M"] if len(sys.argv)>3 else None
    if M is not None: d["BK"]=np.stack([-KS*(m[hi][:3,:3]@np.array([0,0,1.])) for m in M])
    d["V"]=(uygula(V.astype(float)) if V.ndim==2 else np.stack([uygula(v.astype(float),None if M is None else M[i][hi][:3,:3]) if M is None else topuk(uygula(v.astype(float),M[i][hi][:3,:3]),M[i]) for i,v in enumerate(V)])).astype(V.dtype); np.savez(sys.argv[2],**d); print(sys.argv[2],"en büyük değişim mm",(np.linalg.norm(d["V"]-V,axis=-1).max()*1000).round(1))
