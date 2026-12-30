"""python yansit.py din.npz h.npy : üç görünüşün yüksekliğini dinlenme yüzeyine taşır"""
import numpy as np,sys,cv2
from scipy import ndimage as nd
import re; exec(re.search(r'KOL=np.array.*',open('oluk.py',encoding='utf8').read()).group(0).replace('KOL=','KOL_=')); D=np.load(sys.argv[1]); P=D["P"].astype(float); N=D["N"].astype(float); S=(1554-64)/1.86; Y0=1554.
H={v:np.load(f"yuk-{v}.npy") for v in("on","arka","yan","yankol")}; M={v:cv2.imread(f"mas2-{v}.png",0)>0 for v in H}
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# maske dışına taşma: en yakın iç değer
for v in H:
    i=nd.distance_transform_edt(~cv2.erode(M[v].astype(np.uint8),np.ones((5,5))).astype(bool) ,return_indices=True)[1]; H[v]=H[v][i[0],i[1]]
def sinir(m,r,c0):   # c0 içeren parça
    x=np.where(m[r])[0]
    if len(x)==0: return None
    k=np.split(x,np.where(np.diff(x)>2)[0]+1); k=min(k,key=lambda q:0 if q[0]<=c0<=q[-1] else min(abs(q[0]-c0),abs(q[-1]-c0))); return k[0],k[-1]
CX=603.; z=P[:,2]; rows=np.arange(int(Y0-z.max()*S)-2,int(Y0-z.min()*S)+3)
def esle(v,sg):
    X=CX+sg*P[:,0]*S; m=M[v]; r=Y0-z*S; ri=np.clip(np.round(r).astype(int)-rows[0],0,len(rows)-1); out=X.copy()
    kas=[]  # apış satırı
    ort=[q for q in rows if m[q,int(CX)]]; ap=max(ort); zap=(Y0-ap)/S
    for taraf in(-1,1):
        t=(X-CX)*taraf>=0; me=np.full(len(rows),np.nan); mi=me.copy(); ie=me.copy(); ii=me.copy()
        np_=np.where(t)[0]; o=np.argsort(ri[np_]); o=np_[o]; c=np.searchsorted(ri[o],np.arange(len(rows)+1))
        for k in range(len(rows)):
            a=o[max(c[max(k-1,0)],0):c[min(k+2,len(rows))]]
            if len(a)<4: continue
            q=(X[a]-CX)*taraf; me[k],mi[k]=q.max(),q.min()
            s=sinir(m,rows[k],CX+taraf*(q.max()*.55 if rows[k]>ap else 5)); 
            if s: e=sorted(((s[0]-CX)*taraf,(s[1]-CX)*taraf)); ie[k]=e[1]; ii[k]=max(e[0],0)
        def dz(x):
            i=np.arange(len(x)); ok=~np.isnan(x); return nd.gaussian_filter1d(np.interp(i,i[ok],x[ok]),2.5)
        me,mi,ie,ii=map(dz,(me,mi,ie,ii)); ii=np.where(rows>ap,ii,0); mi=np.where(rows>ap+3,mi,0)
        q=(X[t]-CX)*taraf; k=ri[t]; f=np.clip((q-mi[k])/np.maximum(me[k]-mi[k],1),0,1); out[t]=CX+taraf*(ii[k]+f*(ie[k]-ii[k]))
    k=sm(.50,.57,z); print(v,"kayma mm",np.abs((out-X)*k/S*1000).mean().round(2)); return X*k+out*(1-k),r
T_={v:np.load(f'ton-{v}.npy') for v in H}
al=lambda h,x,y:nd.map_coordinates(h,[y,x],order=3,mode="nearest")
xo,r=esle("on",1); ho=al(H["on"],xo,r); xa,_=esle("arka",-1); ha=al(H["arka"],xa,r)
# yan: ölçek + satır başına kenar (el yoksa)
yx=np.full(len(rows),np.nan); X0=float(sys.argv[3]) if len(sys.argv)>3 else 624.8; xy=X0+P[:,1]*S; ri=np.clip(np.round(r).astype(int)-rows[0],0,len(rows)-1); mb=np.full((len(rows),4),np.nan)
for k_,q in enumerate(rows):
    a_=np.abs(ri-k_)<2; x_=np.where(M["yan"][q])[0] if q<M["yan"].shape[0] else []
    if a_.sum()>4 and len(x_): mb[k_]=xy[a_].min(),xy[a_].max(),x_[0],x_[-1]
i_=np.arange(len(rows)); mb=np.stack([nd.gaussian_filter1d(np.interp(i_,i_[~np.isnan(c_)],c_[~np.isnan(c_)]),3) for c_ in mb.T],1)[ri]; w_=1-sm(.50,.57,z); xy=xy*(1-w_)+w_*(mb[:,2]+(xy-mb[:,0])/(mb[:,1]-mb[:,0])*(mb[:,3]-mb[:,2])); KO=sm(-.012,.012,abs(P[:,0])-(.20+np.maximum(1.36-z,0)*.35)); KO=np.maximum(KO,sm(1.33,1.37,z)); hy=al(H['yan'],xy,r)*(1-KO)+al(H['yankol'],X0+P[:,1]*S,r)*KO
nx,ny=N[:,0],N[:,1]; dis=np.sign(P[:,0])*nx  # + dış
kk=np.clip(al(np.load('kolyan.npy'),xy,r),0,1); bu=.42*sm(1.02,1.06,z)*sm(1.165,1.135,z)*(ny>0); ws=sm(0,.12,dis-.74+bu)*sm(.02,.05,abs(P[:,0])); on=sm(.10,-.10,ny) if False else 1-sm(-.10,.10,ny)
fb=ho*on+ha*(1-on); ic=sm(.55,.95,-dis)*sm(.0,.02,abs(P[:,0])); fb=fb*(1-ic*.55)+2.6*ic*.55
h=fb*(1-ws)+hy*ws
fb=al(T_['on'],xo,r)*on+al(T_['arka'],xa,r)*(1-on); fb*=1-ic*.7; t=fb*(1-ws)+(al(T_['yan'],xy,r)*(1-KO)+al(T_['yankol'],X0+P[:,1]*S,r)*KO)*ws
pa=sm(-.075,-.115,P[:,1])*sm(.10,.07,z); pa=np.maximum(pa,sm(.03,.012,z)); el=(abs(P[:,0])>.33)*sm(1.04,.99,z); pa=np.maximum(pa,.7*el); h=(h-3.4)*(1-.9*pa); t=t*(1-pa); 
h*=1-.16*sm(1.0,1.08,z)
# ayak sırtı tendonları: bilek önünden parmak köklerine
xb=abs(P[:,0]); yy=P[:,1]; NZ=np.load(sys.argv[1])["N"][:,2].astype(float); tk=np.zeros(len(P))
for tx,ty in((.126,-.152),(.151,-.150),(.169,-.146),(.186,-.138),(.202,-.133)):
    q=np.clip((yy+.045)/(ty+.045),0,1); x_=.150+(tx-.16)*.25+(tx-(.150+(tx-.16)*.25))*q; tk=np.maximum(tk,np.exp(-((xb-x_)/(.0032+.001*q))**2)*sm(-.03,-.06,yy)*sm(ty-.012,ty+.004,yy))
ay=sm(.15,.5,NZ)*sm(.12,.09,z)*sm(-.03,-.06,yy)*sm(-.165,-.145,yy); h=h+ay*(2.1*tk-.7)
np.save(sys.argv[2],np.stack([h,t]).astype("f4")); print("h",h.min(),h.max())

# ayrıntı katmanlarının yeri (0-1) ve ağırlığı: ön, arka, yan, yan kol
xk=X0+P[:,1]*S; uv=lambda x:np.stack([x/1200,1-r/1600],1).astype("f4"); ger=(1-pa); kap=np.clip(al((cv2.GaussianBlur((np.array(cv2.fillPoly(np.zeros((1600,1200),np.uint8),[KOL_],1))).astype(np.float32),(0,0),3)),xy,r),0,1)
np.savez("ayakta_uv.npz",on=uv(xo),arka=uv(xa),yan=uv(xy),yankol=uv(xk),w_on=(on*(1-ws)*(1-.25*ic)*ger).astype("f4"),w_arka=((1-on)*(1-ws)*(1-.25*ic)*ger).astype("f4"),w_yan=(ws*(1-KO)*ger).astype("f4"),w_yankol=(ws*KO*ger).astype("f4"))
