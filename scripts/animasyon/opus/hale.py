import cv2,numpy as np,sys
def hale(im,mor=False,g=1.,al=None):
    f=im.astype('f')/255; b,gr,r=f[...,0],f[...,1],f[...,2]; s=(np.minimum(b,r+9)-gr if mor else np.minimum(b,gr)-r); m=np.clip((s-.16)/.22,0,1); o=im.shape[0]/900.
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((int(9*o)|1,)*2)); a=cv2.GaussianBlur(m,(0,0),5*o); c=cv2.GaussianBlur(m,(0,0),17*o)
    dis=1-np.clip(cv2.GaussianBlur((f.max(2)>.13).astype('f'),(0,0),1.2*o),0,1); dis=dis if al is None else 1-np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((3,3))).astype('f')/255,(0,0),.9*o)*1.05,0,1); h=np.clip(a*1.5*dis+c*.95*dis,0,1)*g; k=np.array((1.,.36,.62) if mor else (.80,.87,.16),'f')
    return (np.clip(1-(1-f)*(1-h[...,None]*k),0,1)*255).round().astype('u1')
if __name__=="__main__":
    for p in sys.argv[2:]: cv2.imwrite(p.replace(".png","_h.png"),hale(cv2.imread(p),sys.argv[1]=="1",al=(lambda q:None if q is None else q[...,3])(cv2.imread(p.replace('.png','_a.png'),-1))))
