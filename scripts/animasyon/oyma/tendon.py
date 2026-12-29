"""Millimetre relief in the fitted, short-arm (govde2) bind space."""
from pathlib import Path
import numpy as np
def unit(x):
    return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def frame(a,b):
    c=unit(np.cross(a,b))
    return np.stack([unit(a),np.cross(c,unit(a)),c],-1)
def smooth(x,a,b):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def gauss(x,w):
    return np.exp(-.5*(x/w)**2)
with np.load(Path(__file__).with_name("govde2.npz")) as g:
    _h=g['head'].astype(float)*1000
    _t=g['tail'].astype(float)*1000
def axes():
    return frame(_h[63]-_h[54],_h[71]-_h[59])
_R=axes()
digits=[(j,l,frame(_t[j+(1 if j==56 else 2)]-_h[j],_R[:,2 if j==56 else 1]))
        for j,l in zip([59,63,67,71,56],[86.7,98.3,88.1,62.1,84.2])]

def tendon(rest_xyz,rest_normals):
    """Signed mm, rest positions in metres. Cull before evaluating local fields."""
    x=np.asarray(rest_xyz)
    h=np.zeros(len(x),dtype=np.float32)
    ids=np.flatnonzero((abs(x[:,0])>.345)&(x[:,2]<1.11)&(x[:,2]>.83)&
                       (x[:,1]>-.21)&(x[:,1]<.015))
    if not len(ids):return h
    X=x[ids].astype(np.float32)*1000
    N=np.asarray(rest_normals)[ids].astype(np.float32)
    N[:,0]*=np.sign(X[:,0])
    X[:,0]=abs(X[:,0])
    axis=_R[:,0].astype('f')
    X+=np.maximum(0,(X-_h[54].astype('f'))@axis-25)[:,None]*(.064/.936)*axis
    s,u,z=((X-_h[54].astype('f'))@_R.astype('f')).T
    nz=N@_R[:,2].astype('f')
    out=np.zeros(len(s),'f')
    # Common extensor bundle splits over the metacarpals. Narrow shallow
    # channels on either side preserve the broad crown in grazing light.
    I=np.flatnonzero((s>10)&(s<142)&(z>-11)&(nz>.02))
    a,b=s[I],u[I]
    for k,(j,l,q) in enumerate(digits[:4]):
        sx,ux,_=(_h[j]-_h[54])@_R
        t=np.clip((a-13)/(sx-21),0,1)
        off=b-((1-t)*[-9,-1,7,15][k]+t*(ux+[-1,-1,0,0][k])+
               [1.1,1.7,1.3,.6][k]*np.sin(t*np.pi))
        w=2.22+.47*t+.88*gauss(a-sx,11)
        r=off/w
        ribbon=1.52*np.exp(-.39*r*r)-.84*gauss(abs(r)-1.54,.37)
        ribbon+=.19*gauss(r+.45,.17)
        relief=ribbon*smooth(a,12,33)*smooth(a,sx+7,sx-11)
        relief+=gauss(off,6.3)*gauss(a-sx+6,6)*1.12
        relief-=.72*gauss(a-sx+1-.046*off*off,1.25)*gauss(off,6)
        out[I]+=relief*smooth(nz[I],.02,.65)*smooth(z[I],-9,4)
    # Thumb abductor and first dorsal interosseous
    r=b+16+.58*(a-20)
    out[I]+=(1.16*gauss(r,3.3)-.25*gauss(abs(r)-5,1.4))*smooth(a,14,32)*smooth(a,79,51)*smooth(nz[I],0,.6)
    # Softer transition between thumb and first metacarpal.
    ridge=b+17+.17*(a-50)
    out[I]+=(.49*gauss(ridge,5)-.33*gauss(ridge+7,2))*gauss(a-72,20)*smooth(nz[I],.1,.8)
    # Separate the two tendons across the radial border of the thumb.
    m=np.flatnonzero((s>12)&(s<99)&(u<-10))
    a=s[m]
    shaft=u[m]+13+.63*a
    line=z[m]+.66*a-15
    surface=smooth(-(N[m]@_R[:,1].astype('f')),.06,.78)*smooth(a,12,36)*smooth(a,96,69)
    for offset in [0,7.8]:
        dr=line+offset-.3*shaft
        out[m]+=surface*(1.35*gauss(dr,2.3)-.5*gauss(abs(dr)-3.7,1.2))
    for k,(j,l,q) in enumerate(digits):
        if k==4:
            m=(u<-37)&(z<-19)&(s<129)&(s>45)
        else:
            sx,ux,_=(_h[j]-_h[54])@_R
            m=(s>sx)&(s<sx+l+4)&(abs(u-ux)<46)
        I=np.flatnonzero(m)
        if not len(I):continue
        A,B,C=((X[I]-_h[j].astype('f'))@q.astype('f')).T
        nz=N[I]@q[:,2].astype('f')
        center=[-2.5,-2.6,-1.7,-1.6,0][k]*smooth(A/l,.97,.63)
        b=B-center
        mask=smooth(nz,.12,.74)*smooth(abs(b),10.6 if k!=4 else 13,6.4)*smooth(C,-4,2)
        v=np.zeros(len(A),'f')
        joints=[[27,55],[32,65],[26,56],[19,40],[46]][k]
        for i,pos in enumerate(joints):
            r=A-pos-.036*b*b+.13*np.sin(1.05*b)
            g=gauss(b,5.1)
            v+=g*(1.01*gauss(r,4.0)-.83*gauss(r,.76)-.43*gauss(r+2.85,.67)-.35*gauss(r-3.15,.7))
        # Superelliptical nail bed with a cuticle groove and rolled edge
        length=[13.5,14.3,13.4,11,14.8][k]; width=[5.65,5.8,5.45,4.6,7.45][k]
        dx=A-(l-length*.5-2.9)
        r=width*((abs(dx/(length*.5))**2.65+abs(b/width)**2.65)**(1/2.65)-1)
        v+=.29*smooth(r,.5,-1.2)+.24*gauss(r+.55,.59)-.42*gauss(r-.64,.64)
        out[I]+=v*mask
    h[ids]=np.clip(out,-.85,1.58)
    return h

