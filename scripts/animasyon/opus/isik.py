# parlama katmanı: python isik.py GÜÇ(0-1) kareler...  (kare.png + kare_a.png -> kare_i.png)   maske: R ana kas, G yardımcı kas, B dolgunluk, A beden
import cv2,numpy as np,sys
def ramp(x,R): k=np.array([r[0] for r in R]); c=np.array([[int(r[1][i:i+2],16) for i in(4,2,0)] for r in R],float)/255; return np.stack([np.interp(x,k,c[:,j]) for j in range(3)],-1)
TUR=[(0,"00201f"),(.20,"045f59"),(.42,"0fa99d"),(.62,"2fe0d0"),(.80,"8ff7ec"),(.93,"d8fffb"),(1.,"ffffff")]
MOR=[(0,"14052a"),(.20,"3f1585"),(.42,"7d35e0"),(.62,"a364ff"),(.80,"cfaaff"),(.93,"efe2ff"),(1.,"ffffff")]
def kontur(im,d,guc=.72):
    """önde duran uzvun kenarına ince mürekkep çizgisi (d: 16 bit derinlik, 3-7 m)"""
    o=im.shape[0]/900.; z=d.astype('f')/65535*4; z=np.where(z<.02,9,z); n=int(round(1.2*o)); r=int(round(6*o)); K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2)
    on=cv2.erode(z,K); fark=z-on; e=np.clip((fark-.030)/.03,0,1)*cv2.erode((z<8).astype('f'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)); e=np.clip((cv2.GaussianBlur(e.astype('f'),(0,0),.95*o)-.24)/.5,0,1); e=cv2.GaussianBlur(e,(0,0),.45*o)*guc; return (im*(1-np.clip(e,0,1)[...,None])).round().astype('u1')
TUR2=[(0,"04211f"),(.20,"0c6660"),(.40,"22a79f"),(.58,"1fd1c1"),(.78,"89f5e9"),(1.,"defff8")]
MOR2=[(0,"190b36"),(.20,"4c279c"),(.38,"7f47e6"),(.55,"a364ff"),(.76,"c79fff"),(1.,"f0e6ff")]
def isik(im,ma,p=1.,mor=False,alt=.0,et=1.):
    """Light the R/G muscle masks. B stores fullness, A covers the body."""
    out=im.copy()
    if et==0: return out
    scale=im.shape[0]/900.
    x,y,w,h=cv2.boundingRect(cv2.max(ma[:,:,1],ma[:,:,2]))
    if not w: return out
    pad=int(np.ceil(50*scale))+6
    roi=np.s_[max(0,y-pad):y+h+pad,max(0,x-pad):x+w+pad]
    f=im[roi].astype('f')/255
    fullness,helper,main,alpha=cv2.split(ma[roi].astype('f')/255)
    def blur(a,s):
        return cv2.GaussianBlur(a,(0,0),max(.3,s*scale))
    def feather(a):
        return np.minimum(a, .22*blur(a,1.1)+.78*blur(a,3.6))
    g=f.mean(2)
    local=blur(g*alpha,10)/np.maximum(blur(alpha,10),.04)
    detail=g-local
    belly=blur(fullness,2.7)*np.sqrt(blur(main,7))
    # Helper masks can already carry reduced strength.
    soft=blur(helper,7)
    fine=g-blur(g*alpha,2.6)/np.maximum(blur(alpha,2.6),.04)
    tone=.150+.40*g+.80*detail+.95*fine
    core=(.10+.13*p)*belly**1.65
    # Roll off bright fibres without flattening the centre.
    t=tone+core+.045*p
    t=np.clip(t-.60*np.maximum(t-.66,0),0,.86)
    u=np.clip(.13+.49*g+.75*detail+(.09+.05*p)*soft,0,.68)
    palette=MOR2 if mor else TUR2
    def tint(base,value,weight):
        color=ramp(value,palette).astype('f')
        return base+(color-base)*weight[...,None]
    r=tint(f,u,feather(helper)*(.98 if mor else .56))
    r=tint(r,t,feather(main)*(.91+.05*p))
    source=main+.22*helper
    halo=(.50*blur(source,2.2)+.16*blur(source,6))*(.4+.6*p)*(1-alpha)
    hue=np.array((1,.54,.73) if mor else (.88,.98,.35),'f')
    r+=(1-r)*halo[...,None]*hue
    out[roi]=np.rint(255*(f+et*(r-f))).clip(0,255).astype('u1')
    return out
if __name__=="__main__":
    p=float(sys.argv[1])
    for a in sys.argv[2:]: cv2.imwrite(a[:-4]+"_i.png",isik(kontur(cv2.imread(a),cv2.imread(a[:-4]+"_d.png",-1)),cv2.imread(a[:-4]+"_a.png",-1),p))



