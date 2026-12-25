import numpy as np,cv2
from scipy import ndimage as ndi
PX=1000.  # piksel / metre
A="C:/Users/aykaraali/Desktop/AYK-animasyon-deneme/gemini-anatomy/heykel-apose-"
def resim(ad):
    I=cv2.imdecode(np.fromfile(A+ad+".jpg",np.uint8),0).astype('f'); 
    bg=ndi.gaussian_filter(I,3); k=np.abs(bg-np.median(I[:,:60]))>7; k=ndi.binary_fill_holes(ndi.binary_closing(k,iterations=7)); l,n=ndi.label(k); k=l==1+np.argmax(ndi.sum(k,l,range(1,n+1))); k=ndi.binary_erosion(k,iterations=2)
    ys=np.where(k.any(1))[0]; return I,k,ys[0],ys[-1]
def apoz(D):
    V=D["co"].astype(float).copy(); b=[str(x) for x in D["bones"]]; W=D["W"]/D["W"].sum(1,keepdims=True); hd=D["head"]; h=np.c_[V,np.ones(len(V))]
    M=np.tile(np.eye(4),(len(b),1,1))
    def R(u,v):
        u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=np.cross(u,v); K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+u@v)
    for s,sg in(("L",1),("R",-1)):
        om,di,bi=[hd[b.index(x+"."+s)] for x in("upperarm01","lowerarm01","wrist")]
        R1=R(di-om,np.array([sg*.34,.03,-.94])); d1=om+R1@(di-om); R2=R(R1@(bi-di),np.array([sg*.115,-.09,-.24]))@R1
        for i,n in enumerate(b):
            if not n.endswith("."+s): continue
            if n.startswith("upperarm"): M[i,:3,:3]=R1; M[i,:3,3]=om-R1@om
            elif n.startswith(("lowerarm","wrist","finger","metac")): M[i,:3,:3]=R2; M[i,:3,3]=d1-R2@di
    return np.einsum('ij,jab,ib->ia',W,M[:,:3],h)
def siluet(V,F,eks,isaret):
    im=np.zeros((1900,1400),np.uint8); x=700+isaret*V[:,eks]*PX; y=1880-V[:,2]*PX; p=np.stack([x,y],1)
    for f in F: cv2.fillConvexPoly(im,cv2.convexHull(p[f].astype('f')).astype(np.int32),255)
    return ndi.binary_fill_holes(ndi.binary_closing(im>0,iterations=2))
