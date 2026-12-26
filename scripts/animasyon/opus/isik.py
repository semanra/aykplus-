# parlama katmanı: python isik.py GÜÇ(0-1) kareler...  (kare.png + kare_a.png -> kare_i.png)   maske: R ana kas, G yardımcı kas, B dolgunluk, A beden
import cv2,numpy as np,sys
def ramp(x,R): k=np.array([r[0] for r in R]); c=np.array([[int(r[1][i:i+2],16) for i in(4,2,0)] for r in R],float)/255; return np.stack([np.interp(x,k,c[:,j]) for j in range(3)],-1)
TUR=[(0,"00201f"),(.20,"045f59"),(.42,"0fa99d"),(.62,"2fe0d0"),(.80,"8ff7ec"),(.93,"d8fffb"),(1.,"ffffff")]
MOR=[(0,"14052a"),(.20,"3f1585"),(.42,"7d35e0"),(.62,"a364ff"),(.80,"cfaaff"),(.93,"efe2ff"),(1.,"ffffff")]
def kontur(im,d,guc=.72):
    """önde duran uzvun kenarına ince mürekkep çizgisi (d: 16 bit derinlik, 3-7 m)"""
    o=im.shape[0]/900.; z=d.astype('f')/65535*4; z=np.where(z<.02,9,z); n=int(round(1.2*o)); r=int(round(6*o)); K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2)
    on=cv2.erode(z,K); fark=z-on; e=np.clip((fark-.030)/.03,0,1)*cv2.erode((z<8).astype('f'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)); e=np.clip((cv2.GaussianBlur(e.astype('f'),(0,0),.95*o)-.24)/.5,0,1); e=cv2.GaussianBlur(e,(0,0),.45*o)*guc; return (im*(1-np.clip(e,0,1)[...,None])).round().astype('u1')
def isik(im,ma,p=1.,mor=False,alt=.0):
    """p: parlama gücü 0-1. p=0 iken ana kas yine renkli ama sönük."""
    f=im.astype(float)/255; f=np.where(f>.70,.70+.62*(f-.70),f); o=im.shape[0]/900.; b=lambda x,s:cv2.GaussianBlur(x,(0,0),max(s*o,.3)); al=ma[...,3]/255.; m1=b(ma[...,2]/255.,.6); m2=b(ma[...,1]/255.,.6); ce=b(ma[...,0]/255.,2.5); g=f.mean(2)
    R=MOR if mor else TUR; C=np.array((1.,.39,.64) if mor else (.82,.90,.16))
    aydin=b(g*al,9)/np.maximum(b(al,9),.05); det=g-b(g,5)                     # form ışığı ve lif ayrıntısı ayrı
    cek=np.clip(ce,0,1); cek=cek*cek*(3-2*cek)                                 # kasın ortası: ışık buradan gelir
    x1=.10+.26*aydin+cek*(.14+.40*p)+det*(1.45+.35*p); x2=.17+.34*aydin+.16*cek*p+det*1.2
    T1=ramp(np.clip(np.where(x1>.72,.72+.55*(x1-.72),x1),0,1),R); T2=ramp(np.clip(x2,0,1),R); q1=m1*np.clip(.26+.30*p+(.20+.24*p)*cek,0,1); q2=m2*(.10+.32*p+(.08+.14*p)*cek)
    r=f*(1-q2[...,None])+T2*q2[...,None]; r=r*(1-q1[...,None])+T1*q1[...,None]; y3=np.clip(b(np.clip(m1+.55*m2,0,1),11)*1.25,0,1)*(1-np.clip(m1+m2,0,1))*al*(.03+.39*p); T3=ramp(np.clip(.22+.62*g,0,1),R); r=r*(1-y3[...,None])+T3*y3[...,None]; ek=lambda r,x,c:r+(1-np.clip(r,0,1))*np.clip(x,0,1)[...,None]*c
    ic=(b(m1*cek,5)*.22+b(m1*cek,14)*.34+b(m1,30)*.12)*p*al*(.35+.65*np.clip(g*1.6,0,1)); r=ek(r,ic,C)   # çevresine sızan ışık, koyu çizgileri örtmez
    M=np.clip(m1+m2*.18,0,1)
    dis=1-al; h=(.70*b(M,3)+.65*b(M,10)+.75*b(M,30)+.5*b(M,70))*(.10+.90*p)
    ak=np.clip(b(M,2.5)*1.5-.45,0,1)[...,None]*.45*p; r=r+(1-np.clip(r,0,1))*np.clip(h,0,1.0)[...,None]*(C*(1-ak)+ak)*dis[...,None]
    return (np.clip(r,0,1)*255).round().astype('u1')
if __name__=="__main__":
    p=float(sys.argv[1])
    for a in sys.argv[2:]: cv2.imwrite(a[:-4]+"_i.png",isik(kontur(cv2.imread(a),cv2.imread(a[:-4]+"_d.png",-1)),cv2.imread(a[:-4]+"_a.png",-1),p))
