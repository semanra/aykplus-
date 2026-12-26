# gövde yanı (eğik karın, testere, kanat kası) çizimi: tc2.npy üstüne işler
import numpy as np,cv2
from scipy import ndimage as ndi
from scipy.interpolate import splprep,splev
S,Y0,Y1=10,1.12,1.45; SY=3000; MD=.0026; H=int((Y1-Y0)*SY); W=180*S
Z=np.repeat((Y1-(np.arange(H)+.5)/SY)[:,None],W,1); TT=np.repeat(((np.arange(W)+.5)/S)[None],H,0); L=np.full((H,W),.38,'f'); KB=np.zeros((H,W),'f')
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
def gur(u,v,t): R=np.random.default_rng(t).standard_normal((512,64)); return ndi.map_coordinates(R,[u%512,v%64],order=3,mode='wrap')
def cizgi(f,z,sp,tohum,uc=0.):
    """kalem çizgisi lifler: aralık sp (m), her çizgi ayrı yerde başlar ve biter"""
    f=f+.0011*gur(f/.02,z*9,tohum+3); j=np.floor(f/sp); r=np.zeros(f.shape)
    for dj in(-1,0,1):
        k=j+dj; c=(k+.5+.30*np.sin(k*12.9898+tohum))*sp; g=.5+.5*np.sin(k*7.233+tohum*1.7); guc=np.clip(.55+.75*gur(k*3.37+tohum,z*6.5,tohum+21)+.55*uc,0,1)
        r=np.maximum(r,guc*(.55+.45*g)*np.exp(-((f-c)/(.00055+.00045*guc))**2))
    return r
P=[("kanat",[(74,1.47),(77,1.42),(80,1.37),(83,1.33),(87,1.30),(90.5,1.265),(98,1.235),(106,1.20),(113,1.163),(120,1.14),(150,1.14),(150,1.47)],lambda x,y:y*.93+x*.30+2.2*x*y),
("e1",[(40,1.13),(66,1.140),(100,1.145),(111,1.163),(104,1.198),(96,1.232),(88,1.262),(76,1.284),(58,1.262),(40,1.24)],lambda x,y:y*.80-x*.60),
("e2",[(40,1.244),(58,1.265),(76,1.287),(88,1.265),(86,1.298),(76,1.318),(58,1.297),(40,1.275)],lambda x,y:y*.85-x*.5),
("e3",[(40,1.278),(58,1.300),(76,1.321),(85,1.302),(82,1.333),(70,1.350),(58,1.334),(40,1.312)],lambda x,y:y*.88-x*.45),
("t1",[(40,1.315),(58,1.337),(70,1.353),(81,1.337),(79,1.367),(68,1.378),(58,1.363),(40,1.35)],lambda x,y:y*.92-x*.38),
("t2",[(40,1.353),(58,1.366),(68,1.381),(78,1.371),(76,1.40),(64,1.408),(40,1.395)],lambda x,y:y*.95-x*.30),
("t3",[(40,1.398),(64,1.411),(75,1.404),(73,1.45),(40,1.45)],lambda x,y:y*.95-x*.30)]
for i,(ad,p,fn) in enumerate(P):
    p=np.array(p); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.c_[p[:,0]*S,(Y1-p[:,1])*SY].round().astype(np.int32)],1); m=cv2.GaussianBlur(m.astype('f'),(0,0),9)>.5
    d=ndi.distance_transform_edt(m,sampling=(1/SY,MD/S))[m]; x=(TT[m]-90)*MD; y=Z[m]-1.28; f=fn(x,y); t=70+i; pr=np.sqrt(np.clip(d/max(d.max()*.6,.008),0,1)); pr=np.minimum(pr,1)
    n1=gur(f/.0036+40*i,(x+y)*12,t); v=.60+.15*(pr-.62)+.02*n1+.03*gur(f/.013,(x+y)*5,t+5)-.32*cizgi(f,x-y,.0072,t,1-pr)-.12*cizgi(f+.003,x-y,.005,t+13,1-pr)-.24*np.exp(-(d/.0014)**2)-.07*np.exp(-d/.006)
    L[m]=v; KB[m]=pr
ag=sm(56,66,TT)*(1-sm(116,134,TT))*sm(1.150,1.162,Z)*(1-sm(1.395,1.425,Z))
d=np.load("tc_p.npz"); Q=d["P"]; s=(d["km"]<.6)&(Q[:,2]>Y0+.002)&(Q[:,2]<Y1-.002); q=Q[s]; a=np.degrees(np.arctan2(abs(q[:,0]),-(q[:,1]+.005))); al=lambda k:ndi.map_coordinates(cv2.GaussianBlur(k,(0,0),1.),[(Y1-q[:,2])*SY-.5,a*S-.5],order=1,mode='nearest')
R=np.load("tc2.npy"); g=al(ag.astype('f')); y,x=d["iy"][s],d["ix"][s]; R[y,x,0]=R[y,x,0]*(1-g)+al(L)*g; R[y,x,3]=R[y,x,3]*(1-g)+al(KB)*.6*g; np.save("tc2.npy",R)
