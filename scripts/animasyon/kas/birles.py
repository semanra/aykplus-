# RGBA resim + maske -> koyu zemin, mürekkep dış çizgi, turkuaz parlama
import sys,cv2,numpy as np
sys.path.insert(0,sys.argv[1]+"/scripts/animasyon/opus")
from isik import isik
def kare(on,p=1.,zemin=(10,9,9)):
    im=cv2.imread(on+".png",-1).astype("f")/255; a=im[...,3:]; z=np.ones_like(im[...,:3])*np.array(zemin,"f")/255
    rgb=im[...,:3]; g=rgb.mean(2,keepdims=True)
    rgb=np.clip((rgb-.5)*1.12+.5+.02,0,1)
    k=int(round(im.shape[0]/900*1.6)); ic=cv2.erode(a[...,0],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,)*2))
    o=(z*(1-a)+rgb*a*(.35+.65*cv2.GaussianBlur(ic,(0,0),.8)[...,None]))
    m=cv2.imread(on+"_a.png",-1); m=m.copy(); m[...,3]=cv2.imread(on+".png",-1)[...,3]
    return isik((o*255).clip(0,255).astype("u1"),m,p)
if __name__=="__main__":
    cv2.imwrite(sys.argv[2],np.hstack([kare(x) for x in sys.argv[3:]]))
