# uyluk + kalça kaslarını (açı, yükseklik) düzleminde çizer; tc.npy üstüne işler -> tc2.npy (renk, birincil, ikincil, kabarıklık)
import numpy as np,cv2
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator as PC
import acilim as A,sys
KV=len(sys.argv)>1 and sys.argv[1]=='kaval'
if KV: A.Z0,A.Z1=.10,.64
SX,SY=8,4000; A0=-125; W=360*SX; H=int((A.Z1-A.Z0)*SY); MD=.0016  # metre/derece
Z=A.Z1-(np.arange(H)+.5)/SY; TH=A0+(np.arange(W)+.5)/SX; rng=np.random.default_rng(4)
def gur(u,v,t): R=np.random.default_rng(t).standard_normal((512,64)); return ndi.map_coordinates(R,[u%512,v%64],order=3,mode='wrap')
# ad: (z, sol, sağ) ..., lif: 'boy' boyuna | (eğim) , güç: birincil, ikincil, kiriş uçları (üst,alt metre)
K={
"kasik":  dict(k=[(1.03,-22,-4),(.99,-52,-9),(.95,-84,-15),(.92,-86,-23),(.87,-93,-35),(.80,-95,-55),(.74,-95,-78),(.705,-94,-92)],g=(0,.62),u=(.02,.02),e=-.35),
"gracilis":dict(k=[(.95,-112,-84),(.92,-116,-86),(.87,-119,-93),(.78,-119,-95),(.70,-114,-93),(.62,-106,-90),(.55,-98,-86)],g=(0,.40),u=(.02,.12)),
"yarizar":dict(k=[(.965,206,248),(.92,206,244),(.87,206,241),(.78,205,241),(.70,212,246),(.65,222,252),(.60,238,256),(.55,248,262)],g=(0,.42),u=(.01,.10)),
"yarikiris":dict(k=[(.965,163,206),(.92,163,206),(.87,158,206),(.78,157,205),(.70,172,212),(.65,196,222),(.60,218,238),(.55,238,248)],g=(0,.42),u=(.01,.13)),
"iki_bas":dict(k=[(.94,96,163),(.92,96,163),(.87,96,158),(.78,99,157),(.70,99,150),(.65,96,131),(.60,86,112),(.55,78,96)],g=(0,.42),u=(.01,.09)),
"dis":    dict(k=[(.985,39,60),(.95,33,72),(.87,27,82),(.78,26,86),(.72,20,86),(.69,18,82),(.665,19,64),(.648,20,42)],g=(1,0),u=(.0,.030),e=.55),
"ic":     dict(k=[(.86,-24,-17),(.82,-40,-18),(.78,-50,-18),(.72,-66,-13),(.69,-68,-10),(.66,-62,-13),(.645,-48,-22)],g=(1,0),u=(.0,.008),e=-.75),
"on":     dict(k=[(1.085,13,17),(1.05,9,23),(1.03,5,30),(1.0,1,37),(.95,-5,32),(.87,-18,27),(.78,-18,26),(.72,-13,20),(.695,-10,14),(.655,-10,12)],g=(1,0),u=(.05,.045),orta=1),
"bant":   dict(k=[(1.01,66,82),(.985,64,84),(.95,74,88),(.87,83,96),(.78,87,99),(.72,87,99),(.65,76,96),(.60,54,84),(.57,42,76)],g=(0,.10),u=(9,9),duz=1),
"orta":   dict(k=[(1.165,62,138),(1.13,57,134),(1.08,53,119),(1.02,54,103),(.985,60,92),(.965,70,84)],g=(0,.58),u=(.0,.035)),
"tfl":    dict(k=[(1.14,30,58),(1.08,25,54),(1.03,31,55),(.995,43,56),(.975,51,56)],g=(0,.22),u=(.02,.04)),
"terzi":  dict(k=[(1.13,14,30),(1.08,6,22),(1.04,-2,10),(.95,-15,-3),(.87,-36,-19),(.78,-66,-49),(.70,-92,-70),(.62,-106,-84),(.55,-88,-70)],g=(0,.18),u=(.02,.05)),
}
if KV: K={
"nalin_d":dict(k=[(.49,102,109),(.40,103,122),(.34,109,160),(.26,109,162),(.20,111,158),(.15,116,152),(.11,118,150)],g=(0,0),u=(.01,.05)),
"nalin_i":dict(k=[(.49,262,266),(.40,262,286),(.34,200,292),(.26,198,294),(.20,202,290),(.15,208,285),(.11,210,280)],g=(0,0),u=(.01,.05)),
"asil":   dict(k=[(.38,168,192),(.33,158,202),(.27,157,203),(.20,160,200),(.11,162,198)],g=(0,0),u=(9,9)),
"baldir_d":dict(k=[(.635,128,176),(.60,118,177),(.50,103,179),(.42,105,179),(.37,116,177),(.345,134,168)],g=(0,0),u=(.05,.02)),
"baldir_i":dict(k=[(.635,186,226),(.60,183,238),(.50,181,264),(.42,181,268),(.36,183,260),(.325,196,242)],g=(0,0),u=(.05,.02)),
"kemik":  dict(k=[(.56,-62,-8),(.50,-88,-6),(.42,-88,-8),(.30,-74,-13),(.20,-68,-18),(.11,-72,-24)],g=(0,0),u=(9,9)),
"on_kaval":dict(k=[(.555,-4,26),(.50,-4,32),(.42,-6,40),(.30,-11,30),(.20,-16,8),(.11,-22,-4)],g=(0,0),u=(.03,.12)),
"uzun":   dict(k=[(.555,29,58),(.50,34,64),(.42,42,74),(.30,32,70),(.20,10,52),(.11,-2,42)],g=(0,0),u=(.03,.12)),
"yan":    dict(k=[(.565,61,90),(.50,66,100),(.42,76,103),(.30,72,107),(.20,54,109),(.11,46,112)],g=(0,0),u=(.03,.13)),
}
BUYUK=[(136,1.152),(150,1.150),(175,1.128),(196,1.10),(212,1.06),(224,1.01),(234,.955),(238,.945),(215,.932),(190,.915),(165,.912),(142,.908),(122,.903),(107,.908),(97,.925),(92,.95),(91,.975),(99,1.005),(112,1.05),(122,1.095)]
L=np.full((H,W),np.nan,'f'); M1=np.zeros((H,W),'f'); M2=np.zeros((H,W),'f'); KB=np.zeros((H,W),'f'); ZZ=np.repeat(Z[:,None],W,1); TT=np.repeat(TH[None],H,0)
def sar(m): return m
def kiy(m):   # metre cinsinden kenara uzaklık
    return ndi.distance_transform_edt(np.pad(m,1),sampling=(1/SY,MD/SX))[1:-1,1:-1]
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
def cizgi(f,z,sp,tohum,uc=0.):
    """kalem çizgisi lifler: aralık sp (m), her çizgi ayrı yerde başlar ve biter"""
    f=f+.0011*gur(f/.02,z*9,tohum+3); j=np.floor(f/sp); r=np.zeros(f.shape)
    for dj in(-1,0,1):
        k=j+dj; c=(k+.5+.30*np.sin(k*12.9898+tohum))*sp; g=.5+.5*np.sin(k*7.233+tohum*1.7); guc=np.clip(.55+.75*gur(k*3.37+tohum,z*6.5,tohum+21)+.55*uc,0,1)
        r=np.maximum(r,guc*(.55+.45*g)*np.exp(-((f-c)/(.00055+.00045*guc))**2))
    return r
def boya(m,f,s,z,tohum,g,kir,orta=0,duz=0,cg=1.):
    """f: lif eksenine dik uzaklık (m); s: 0..1 kas eni; kir: kiriş oranı"""
    d=kiy(m)[m]; prof=np.sqrt(np.clip(d/np.maximum(d.max()*.75,.006),0,1))
    n1=gur(f/.0032+40*tohum,z*14+tohum,tohum); n2=gur(f/.0013+90,z*22,tohum+50); n3=gur(f/.012,z*5,tohum+99)
    lif=.020*n1+.030*n3-.34*cizgi(f,z,.0068,tohum,1-prof)-.13*cizgi(f+.0031,z,.0047,tohum+13,1-prof)+.05*cizgi(f+.0015,z,.0068,tohum+29)
    v=.60+.17*(prof-.62)+lif*(1-.72*kir)+.24*kir*prof
    if orta: v+=.11*np.exp(-((s-.5)/.045)**2)*sm(.80,.98,z)-.05*np.exp(-((s-.43)/.02)**2)
    if duz: v=.66+.35*lif+.03*prof; prof=prof*.25
    v-=cg*((.24 if KV else .40)*np.exp(-(d/.0014)**2)+(.08 if KV else .13)*np.exp(-d/.0055))
    L[m]=v; kn=sm(.0008,.0026,d); M1[m]=g[0]*kn*(1-.80*kir); M2[m]=g[1]*kn*(1-.80*kir); KB[m]=prof*(1-.45*kir)
for i,(ad,q) in enumerate(K.items()):
    k=np.array(sorted(q["k"])); zz=k[:,0]; l,r=PC(zz,k[:,1])(Z),PC(zz,k[:,2])(Z); ic=(Z>=zz[0])&(Z<=zz[-1])
    for kay in(-360,0,360):
        t=TT-kay; s=(t-l[:,None])/np.maximum(r-l,1e-3)[:,None]; m=ic[:,None]&(s>0)&(s<1)
        if not m.any(): continue
        # yuvarlak uçlar
        if ad in("ic","dis"): m=ndi.binary_opening(m,iterations=30)
        sv,z=s[m],ZZ[m]; en=np.interp(z,zz,(k[:,2]-k[:,1])*MD); ge=np.median((k[:,2]-k[:,1])*MD); u=q["u"]
        if u[0]>1: kir=np.full(z.shape,.80)
        else: kir=np.maximum(1-sm(0,max(u[0],1e-4),zz[-1]-z),1-sm(0,u[1],z-zz[0]))
        e=q.get("e"); f=sv*ge if e is None else (t[m]*MD*np.cos(np.arctan(e))+z*e*.9)
        if ad=="orta": f=sv*.075
        boya(m,f,sv,z,i+3,q["g"],kir,q.get("orta",0),q.get("duz",0),.6 if q.get("duz") else 1.)
# büyük kalça kası
if KV: BUYUK=[(300,2),(301,2),(301,2.001),(300,2.001)]
B=np.array(BUYUK,float); n=len(B); tt=np.arange(-3,n+4); from scipy.interpolate import CubicSpline as CS
kap=CS(np.arange(n+1),np.vstack([B,B[:1]]),bc_type='periodic')(np.linspace(0,n,600))
for kay in(-360,0,360):
    p=np.c_[(kap[:,0]+kay-A0)*SX,(A.Z1-kap[:,1])*SY]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[p.round().astype(np.int32)],1); m=m>0
    if not m.any(): continue
    t=TT[m]-kay; z=ZZ[m]; x=(t-165)*.00175; y=z-1.02
    f=y*.83-x*.56+.9*x*y-1.4*x*x*.35; kir=np.maximum(1-sm(.0,.030,(t-90)*.00175+(z-.86)*-.10),.0)*.9; kir=np.maximum(kir,(1-sm(.0,.020,(233-t)*.00175-(z-.95)*.27))*.55)
    boya(m,f,0*z,z,31,(1,0),np.clip(kir,0,1),cg=1-.75*(1-sm(.93,.99,z)))
cv2.imwrite("kas_kaval.png" if KV else "kas.png",np.vstack([(np.clip(np.nan_to_num(q,nan=.0),0,1)*255).astype('u1')[::3,::3] for q in(L,)]))
if __name__=="__main__":
    d=np.load("tc_p.npz"); P=d["P"]; O=np.load("tc.npy" if KV else "tc_k.npy"); T=len(O); s=(d["km"]<.45)&(P[:,2]>A.Z0+.004)&(P[:,2]<A.Z1-.004); a,z=A.ac(P[s]); u=((a-A0)%360)*SX-.5; v=(A.Z1-z)*SY-.5
    var=~np.isnan(L); var=ndi.binary_closing(np.pad(var,((0,0),(40,40)),'wrap'),iterations=8)[:,40:-40]; iy=ndi.distance_transform_edt(np.isnan(L),return_distances=False,return_indices=True); L_=L[iy[0],iy[1]]; L_[np.isnan(L)]=.24
    ag=np.clip(ndi.distance_transform_edt(var,sampling=(1/SY,MD/SX))/.004,0,1)
    t_=((TT+180)%360)-180; on_=1-sm(44,60,abs(t_)); kc=np.where(abs(t_-1)<15,sm(.655,.690,ZZ),sm(.632,.652,ZZ)); alt=kc*on_+sm(.565,.605,ZZ)*(1-on_); ag=ag*alt     # diz önü ve baldır: resim
    if KV: on=abs(((TT+180)%360)-180)<62; ag=np.clip(ndi.distance_transform_edt(var,sampling=(1/SY,MD/SX))/.004,0,1)*np.where(on,1-sm(.515,.55,ZZ),1-sm(.60,.63,ZZ))*sm(.145,.185,ZZ)
    al=lambda q:ndi.map_coordinates(cv2.GaussianBlur(q.astype('f'),(0,0),1.1),[v,u],order=1,mode='grid-wrap')
    g=al(ag)
    if not KV:
        q=P[s]; tt=np.degrees(np.arctan2(abs(q[:,0]),-(q[:,1]+.005))); zc=np.interp(tt,[0,14,22,30,40,60,80,110,140,160,176],[.93,.985,1.05,1.095,1.12,1.146,1.153,1.156,1.133,1.105,1.05]); g=g*(1-sm(zc-.016,zc-.006,q[:,2]))
        g=g*np.where(q[:,1]<0,1-(1-sm(0,.012,abs(q[:,0])-(.012+np.maximum(q[:,2]-.945,0)*.75)))*sm(.928,.945,q[:,2]),1.)
    R=np.zeros((T,T,4),'f'); R[...,0]=O[...,0]; E_=O[...,3] if O.shape[2]>3 else R[...,3]*0; R[...,3]=E_; yy,xx=d["iy"][s],d["ix"][s]
    R[yy,xx,0]=O[yy,xx,0]*(1-g)+al(L_)*g; R[yy,xx,1]=al(M1)*g; R[yy,xx,2]=al(M2)*g; R[yy,xx,3]=E_[yy,xx]*(1-g)+al(KB)*g*(.6 if KV else 1)
    do=np.zeros((T,T),bool); do[d["iy"],d["ix"]]=1; q=ndi.distance_transform_edt(~do,return_distances=False,return_indices=True); R=R[q[0],q[1]]; np.save("tc_k.npy" if KV else "tc2.npy",R); print("tamam",var.mean().round(3))
