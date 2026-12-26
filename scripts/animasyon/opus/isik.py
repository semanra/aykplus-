# parlama katmanı: python isik.py GÜÇ(0-1) kareler...  (kare.png + kare_a.png -> kare_i.png)   maske: R ana kas, G yardımcı kas, B dolgunluk, A beden
import cv2,numpy as np,sys
def ramp(x,R): k=np.array([r[0] for r in R]); c=np.array([[int(r[1][i:i+2],16) for i in(4,2,0)] for r in R],float)/255; return np.stack([np.interp(x,k,c[:,j]) for j in range(3)],-1)
TUR=[(0,"00201f"),(.20,"045f59"),(.42,"0fa99d"),(.62,"2fe0d0"),(.80,"8ff7ec"),(.93,"d8fffb"),(1.,"ffffff")]
MOR=[(0,"14052a"),(.20,"3f1585"),(.42,"7d35e0"),(.62,"a364ff"),(.80,"cfaaff"),(.93,"efe2ff"),(1.,"ffffff")]
def isik(im,ma,p=1.,mor=False,alt=.0):
    """p: parlama gücü 0-1. p=0 iken ana kas yine renkli ama sönük."""
    f=im.astype(float)/255; o=im.shape[0]/900.; b=lambda x,s:cv2.GaussianBlur(x,(0,0),max(s*o,.3)); al=ma[...,3]/255.; m1=b(ma[...,2]/255.,.6); m2=b(ma[...,1]/255.,.6); ce=b(ma[...,0]/255.,2.5); g=f.mean(2)
    R=MOR if mor else TUR; C=np.array((1.,.39,.64) if mor else (.82,.90,.16))
    aydin=b(g*al,9)/np.maximum(b(al,9),.05); det=g-b(g,5)                     # form ışığı ve lif ayrıntısı ayrı
    cek=np.clip(ce,0,1)**1.1                                                   # kasın ortası
    x1=.17+.30*aydin+.20*cek*(.35+.65*p)+(.05+.19*p)*(.35+.65*cek)+det*(1.15+.25*p)   # ana kas: ortası beyaza yakın, kenarı koyu
    x2=.16+.34*aydin+det*1.0+.05*p
    T1=ramp(np.clip(x1,0,1),R); T2=ramp(np.clip(x2,0,1),R); q1=m1*(.62+.38*p); q2=m2*(.34+.16*p)
    r=f*(1-q2[...,None])+T2*q2[...,None]; r=r*(1-q1[...,None])+T1*q1[...,None]
    M=np.clip(m1+m2*.18,0,1); ek=lambda r,x,c:r+(1-np.clip(r,0,1))*np.clip(x,0,1)[...,None]*c
    ic=(b(m1*cek,10)*.30+b(m1,26)*.10)*p*al; r=ek(r,ic,C)                      # ışığın deriye sızması
    dis=1-al; h=(.95*b(M,3)+.80*b(M,10)+.75*b(M,30)+.5*b(M,70))*(.10+.90*p)
    ak=np.clip(b(M,2.5)*1.5-.45,0,1)[...,None]*.45*p; r=r+(1-np.clip(r,0,1))*np.clip(h,0,1.0)[...,None]*(C*(1-ak)+ak)*dis[...,None]
    return (np.clip(r,0,1)*255).round().astype('u1')
if __name__=="__main__":
    p=float(sys.argv[1])
    for a in sys.argv[2:]: cv2.imwrite(a[:-4]+"_i.png",isik(cv2.imread(a),cv2.imread(a[:-4]+"_a.png",-1),p))
