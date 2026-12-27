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
ENS=(.0075*np.exp(-((V0[:,2]-1.605)/.040)**2)+.0115*np.exp(-((V0[:,2]-1.640)/.024)**2))*sm(-.030,.010,V0[:,1])*sm(.085,.050,abs(V0[:,0]))   # ense, kafanın altındaki basamağı doldurur
BYN=.0035*np.exp(-((V0[:,2]-1.570)/.045)**2)*sm(.095,.060,abs(V0[:,0]))   # boyun biraz kalın
TPK=sm(.030,.074,V0[:,1])*sm(.115,.085,V0[:,2]); fk={s:B.index('foot.'+s) for s in 'LR'}
def topuk(P,M):
    for s,yon in(('L',V0[:,0]>0),('R',V0[:,0]<0)):
        r=M[fk[s]][:3,:3]; a=r@np.array([0,1.,0]); u=r@np.array([0,0,1.]); alt=sm(.040,.004,V0[:,2]); P=P-(yon*TPK*(.0085+.0025*sm(.016,.0,V0[:,2])+.0075*sm(.045,.085,V0[:,2])))[:,None]*a+(yon*TPK*alt*.0010)[:,None]*u
    return P
BAL=.0075*np.exp(-((V0[:,2]-.355)/.055)**2)*sm(-.030,.030,V0[:,1])   # baldır dolgunluğu
UST=sm(1.655,1.700,V0[:,2]); RAD=np.c_[V0[:,0],V0[:,1]+.043,0*V0[:,0]]; RAD=RAD/(np.linalg.norm(RAD,axis=1,keepdims=True)+1e-9)
# --- 4. tur biçim: insan oranları (yalnız duruşlarda, deri yönünde metre)
_x,_y,_z=abs(V0[:,0]),V0[:,1],V0[:,2]; _g=lambda q,m,s:np.exp(-((q-m)/s)**2); kolm=np.zeros(n); 
for k,b in enumerate(B):
    if any(s in b for s in("upperarm","lowerarm","wrist","finger","metacarpal")): kolm+=W[:,k]
gvd=1-sm(.25,.7,kolm); ark_=sm(-.02,.03,_y); onu=sm(.0,-.04,_y)
POPO=gvd*ark_*_g(_x,.088,.062)*(.0085*_g(_z,1.045,.055))                               # üst-orta dolgun
POPO_K=gvd*ark_*_g(_x,.088,.066)*(.0070*_g(_z,1.066,.052)-.0065*_g(_z,.992,.024)+.0042*_g(_z,.895,.035))         # kalça bükülünce: üst daha dolgun, uç yuvarlak
YANK=gvd*_g(_z,1.000,.045)*sm(.125,.165,_x)*.0085                                        # kalça yanı çukuru
UYL=gvd*(.0100*_g(_z,.780,.110)*onu*sm(.03,.07,_x)+.0090*_g(_z,.800,.100)*sm(.150,.190,_x))     # uyluk ön ve dış kavis
ax_=np.array([.111,-.159,-.107]); ax_/=np.linalg.norm(ax_); tk_=(np.c_[_x,_y,_z]-np.array([.381,-.019,1.307]))@ax_; kl=sm(.4,.8,kolm)
KOLB=kl*(.0035*_g(tk_,-.115,.055)+.0030*_g(tk_,.035,.040)-.0030*_g(tk_,.150,.030))+(.0015*_g(_z,1.435,.045)*sm(.150,.195,_x)*sm(.05,.0,abs(tk_+.26)-.12))
DIZI=-.0028*gvd*_g(_z,.555,.030)-.0022*gvd*_g(_z,.125,.030)                                   # diz ve ayak bileği ince
# ayak: ön kısım biraz dar, iç kemer belirgin
AY_=sm(.075,.045,_z)*sm(.0,-.05,_y); AYX=-.09*AY_*(_x-.205)*np.sign(V0[:,0]); KEM=sm(.045,.015,_z)*sm(.205,.165,_x)*_g(_y,-.065,.045)
EN_=np.array([-.75268,-.0006,-.65839]); ED_=np.array([.42164,-.76848,-.48132]); eq_=np.c_[_x,_y,_z]-np.array([.4922,-.1778,1.2005]); et_=eq_@ED_; elw=sum(W[:,k] for k,b in enumerate(B) if b.startswith(('wrist','metac','finger')))
ELS=-.0055*elw*_g(et_,.058,.034)*sm(.004,-.012,eq_@EN_)*sm(.06,.04,abs(eq_@np.cross(EN_,ED_)))   # el sırtı kubbesi düzleşir
ASL=-.0034*_g(_z,.150,.050)*sm(.015,.045,_y); KOSE=-.0095*ark_*gvd*_g(_z,.945,.030)*sm(.105,.150,_x); YARK=-.0012*ark_*_g(_x,.0,.012)*_g(_z,1.0,.05)
SEK=ASL+YARK+ELS-.0015*KEM+POPO+YANK+UYL+KOLB+DIZI
def bukum(M):   # kalça bükülmesi 0-1, sol ve sağ
    pl=M[B.index('root')][:3,:3] if 'root' in B else np.eye(3); o={}
    for s in 'LR': f=M[B.index('upperleg01.'+s)][:3,:3]; c=(np.trace(pl.T@f)-1)/2; o[s]=float(sm(25,85,np.degrees(np.arccos(np.clip(c,-1,1)))))
    return o
def uygula(P,R=None,M=None):   # R: başın dönüşü; verilirse boyun kısalır ve incelir (yalnız duruşlarda, ana modelde değil)
    P=P.copy()
    for _ in range(26):   # Taubin: hacim koruyarak yumuşat
        for l in(.6,-.62): Q=P+l*(K@P-P); Q[sinir]=P[sinir]; P=P*(1-boy)+Q*boy
    tp=(sm(.35,.9,ay)*.8)[:,None]
    if R is not None:
        for _ in range(6):
            for l in(.55,-.50): Q=P+l*(K@P-P); Q[sinir]=P[sinir]; P=P*(1-tp)+Q*tp   # parmak boğumları yumuşasın
    m=boy[:,0]*sm(1.67,1.60,V0[:,2])*(.0045 if R is None else .0010)+sm(.3,.9,par)*.0011+sm(.4,.95,ay)*.0010+(BAL+TRP+ENS+BYN+SEK+(0 if M is None else (POPO_K+KOSE)*np.where(V0[:,0]>0,(fb:=bukum(M))['L'],fb['R'])))*(R is not None); m[sinir]=0; P=P+nrm(P)*m[:,None]
    if R is not None: P=P-(UST*.013)[:,None]*(RAD@R.T)   # boynun üst halkası kafanın içine girsin (dışarıda kalırsa 'bone' çizgisi)
    return P if R is None else P-(kis[:,None]*KS)*(R@np.array([0,0,1.]))
# Local landmarks in mm, mirrored about the sagittal plane.
x,y,z=1000*_x,1000*_y,1000*_z
g=_g
arch=g(x,153,36)*g(y,-63,39)*sm(56,16,z)
heel=g(y,78,28)*g(x,179,38)*(4*g(z,36,23)-2*g(z,72,18))
ankle=(6.4*g(x,215,16)*g(z,85,17)+5.6*g(x,139,16)*g(z,100,16))*g(y,8,24)
achilles=-5.6*g(abs(x-175),23,13)*g(y,44,24)*g(z,127,46)
foot_detail=(heel+ankle+achilles)*sm(8,26,z)*sm(230,190,z)

# Flatten the crown and recess the margins of the patella as the knee flexes.
dx=x-(146-.30*(z-550))
knee=sm(-32,-80,y)*sm(105,65,abs(z-552))
rim=g(abs(dx),39,16)*g(z,551,39)
cap=g(dx,0,32)*g(z,554,31)
patella=knee*(2.1*cap-2.8*rim-2*g(z,518,13)*g(dx,0,29))
flex_detail=knee*(-4.8*cap-1.6*rim)

t,h,w=1000*et_,1000*(eq_@EN_),1000*(eq_@np.cross(EN_,ED_))
dorsal=sm(8,-9,h)
knuckles=sum(g(t,a,14)*g(w,b,10) for a,b in [(84,36),(93,17),(88,-4),(76,-23)])
hand=(3.6*g(t,13,22)*g(w,0,36)+3.9*dorsal*knuckles)*elw
hand-=.70*sm(.35,.95,par)

from scipy.spatial import cKDTree
# Smooth the normal offsets in posed space, including close folds at finger joints.
local=np.flatnonzero((x>390)|(z<.230*1000))
KPR=sm(.3,.8,sum(W[:,k] for k,b in enumerate(B) if b.startswith(('toe2','toe3','toe4','toe5'))))   # küçük parmaklar yere basar
AYK_W=sm(.125,.060,V0[:,2])*(kolm<.5)
def detail(P,M):
    delta=np.zeros_like(P)
    depth=foot_detail+hand+patella
    for s,side in [('L',V0[:,0]>0),('R',V0[:,0]<0)]:
        rot=M[fk[s],:3,:3]
        delta[side]=AYX[side,None]*rot[:,0]+.0012*arch[side,None]*rot[:,2]
        thigh=M[B.index('upperleg02.'+s),:3,2]
        shin=M[B.index('lowerleg01.'+s),:3,2]
        depth[side]+=sm(.95,-.15,thigh@shin)*flex_detail[side]
    normals=nrm(P)
    shift=.001*depth[:,None]*(.75*normals+.25*(K@normals))
    tree=cKDTree(P[local])
    weights=tree.sparse_distance_matrix(tree,.026,output_type='coo_matrix')
    weights.data=np.exp(-(weights.data/.010)**2)
    shift[local]=(weights@shift[local])/np.asarray(weights.sum(1))
    delta+=shift
    delta*=np.minimum(1,.00899/(np.linalg.norm(delta,axis=1)+1e-12))[:,None]
    # ayak insan ölçüsüne: 30,2 -> 28,1 cm boy, 12,6 -> 10,3 cm en (1,85 m boyda); bilek çevresinde yumuşak biter
    for s,side,sg in [('L',V0[:,0]>0,1),('R',V0[:,0]<0,-1)]:
        q=V0-np.array([sg*.208,-.012,.077]); e=np.c_[-.10*q[:,0],-.07*q[:,1],0*q[:,0]]*(side*AYK_W)[:,None]
        e[:,2]-=.0038*KPR*side; delta+=e@M[fk[s],:3,:3].T
    return P+delta

if __name__=="__main__":
    d=dict(np.load(sys.argv[1])); V=d["V"]; M=np.load(sys.argv[3])["M"] if len(sys.argv)>3 else None
    if M is not None: d["BK"]=np.stack([-KS*(m[hi][:3,:3]@np.array([0,0,1.])) for m in M])
    d["V"]=(uygula(V.astype(float)) if V.ndim==2 else np.stack([uygula(v.astype(float),None if M is None else M[i][hi][:3,:3]) if M is None else detail(topuk(uygula(v.astype(float),M[i][hi][:3,:3],M[i]),M[i]),M[i]) for i,v in enumerate(V)])).astype(V.dtype); np.savez(sys.argv[2],**d); print(sys.argv[2],"en büyük değişim mm",(np.linalg.norm(d["V"]-V,axis=-1).max()*1000).round(1))
