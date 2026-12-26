# ortak kas çizimi: tablo (eksen, sol açı, sağ açı) -> renk ve kabarıklık haritası
import numpy as np,cv2
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator as PC
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
_k=open("kas_ciz2.py",encoding="utf-8").read(); exec(_k[_k.index("def gur"):_k.index("\n",_k.index("def gur"))]); exec(_k[_k.index("def cizgi"):_k.index("def boya(")])
def tablo(K,T0,T1,A0,MD,S=6,SY=3000,taban=.32,tohum0=0):
    H=int((T1-T0)*SY); W=360*S; t=np.repeat((T0+(np.arange(H)+.5)/SY)[:,None],W,1); F=np.repeat((A0+(np.arange(W)+.5)/S)[None],H,0); L=np.full((H,W),taban,'f'); KB=np.zeros((H,W),'f'); VAR=np.zeros((H,W),bool)
    for i,(ad,q) in enumerate(K.items()):
        k=np.array(sorted(q["k"])); c=t[:,0]; ic=(c>=k[0,0])&(c<=k[-1,0]); l,r=PC(k[:,0],k[:,1])(np.clip(c,k[0,0],k[-1,0])),PC(k[:,0],k[:,2])(np.clip(c,k[0,0],k[-1,0]))
        for kay in(-360,0,360):
            f_=F-kay; s=(f_-l[:,None])/np.maximum(r-l,1e-3)[:,None]; m=ic[:,None]&(s>0)&(s<1)
            if not m.any(): continue
            d=ndi.distance_transform_edt(np.pad(m,((1,1),(1,1)),'edge' if q.get("acik") else 'constant'),sampling=(1/SY,MD/S))[1:-1,1:-1][m]; pr=np.sqrt(np.clip(d/max(d.max()*.75,.005),0,1)); z=t[m]; e=q.get("e"); ge=np.median((k[:,2]-k[:,1])*MD)
            f=s[m]*max(ge,.012) if e is None else f_[m]*MD*np.cos(np.arctan(e))+z*e*.9
            u=q.get("u",(.03,.03)); kir=np.full(z.shape,.75) if u[0]>1 else np.maximum(1-sm(0,max(u[0],1e-4),z-k[0,0]),1-sm(0,max(u[1],1e-4),k[-1,0]-z)); kir=np.clip(kir,0,1); th=tohum0+i*7
            v=.60+.16*(pr-.62)+(1-.6*kir)*(.02*gur(f/.0036+40*i,z*14,th)-.36*cizgi(f,z,.0062,th,1-pr)-.14*cizgi(f+.003,z,.0045,th+13,1-pr))+.24*kir*pr
            if u[0]>1: pr=pr*.3
            v-=q.get("cg",1.)*(.36*np.exp(-(d/.0013)**2)+.10*np.exp(-d/.005)); L[m]=v; KB[m]=pr*(1-.45*kir); VAR|=m
    VAR=(cv2.morphologyEx(np.pad(VAR,((0,0),(90,90)),"wrap").astype("u1"),cv2.MORPH_CLOSE,np.ones((61,97),"u1"))>0)[:,90:-90]; ag=np.clip(ndi.distance_transform_edt(np.pad(VAR,((0,0),(60,60)),'wrap'),sampling=(1/SY,MD/S))[:,60:-60]/.004,0,1)
    return dict(L=L,KB=KB,ag=ag,T0=T0,A0=A0,S=S,SY=SY)
def oku(Q,ad,t,a): return ndi.map_coordinates(cv2.GaussianBlur(Q[ad].astype('f'),(0,0),.9),[(t-Q["T0"])*Q["SY"]-.5,((a-Q["A0"])%360)*Q["S"]-.5],order=1,mode='nearest')
