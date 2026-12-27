import cv2,numpy as np,subprocess,shutil,sys
K=np.load('k.npy'); z=np.load('m6.npz'); A=z['a'].astype('f')/255; H=z['h'].astype('f')/255
R=[(0,"0a0416"),(.12,"241052"),(.28,"5a2bb8"),(.45,"8a48f0"),(.62,"a96eff"),(.80,"cfa9ff"),(1.,"f3eaff")]
k=np.array([r[0] for r in R]); c=np.array([[int(r[1][i:i+2],16) for i in(4,2,0)] for r in R],float)
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def boya(f,a,h,p):
    f=f.astype('f'); g=f.mean(2)/255; m=np.maximum(a,h); m=np.minimum(m,.35*m+.65*np.clip(bl(m,3.2)*1.25-.12,0,1))
    acik=np.clip((bl(g,3)-.075)/.10,0,1)                     # koyu gölgede renk söner
    m=m*acik; ort=bl(g*m,9)/np.maximum(bl(m,9),.05); ince=g-ort
    t=np.clip(.02+(.72+.26*p)*g+1.25*ince+.10*p*(bl(m,7)**2-.45),0,.86)
    r=np.stack([np.interp(t,k,c[:,j]) for j in range(3)],-1)
    w=(m*(.46+.44*p))[...,None]; o=f*(1-w)+r*w
    hale=np.clip(bl(m*np.clip(g*1.6,0,1),13)*.55+bl(m*np.clip(g*1.6,0,1),30)*.35,0,1)*(1-.75*m)
    return np.clip(o+hale[...,None]*np.array([255,100,164.])*.42*p,0,255).astype('u1')
n=128
def guc(i): u=i/n; return .30+.70*(.5-.5*np.cos(4*np.pi*u+np.pi))**1.1   # iki uçta parlak, geçişte sönük
if __name__=="__main__":
    O=[]
    for i in range(n): j=i if i<64 else 127-i; O.append(boya(K[i],A[j],H[j],guc(i)))
    ff=shutil.which('ffmpeg')
    if not ff:
        import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
    P=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','v22.mp4'],stdin=subprocess.PIPE)
    for t in range(3):
        for o in O: P.stdin.write(o.tobytes())
    P.stdin.close(); print('ffmpeg',P.wait())
    s=[O[i][60:700,240:1060] for i in(0,10,18,24,32,46)]; cv2.imwrite('o.png',np.vstack([np.hstack(s[:3]),np.hstack(s[3:])]))
    cv2.imwrite('o0.png',cv2.resize(O[2][380:680,400:900],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
    q=[cv2.resize(o,(640,360),interpolation=cv2.INTER_AREA).astype('f') for o in O]; e=[cv2.resize(o,(640,360),interpolation=cv2.INTER_AREA).astype('f') for o in K]
    d=lambda L:np.array([abs(L[i]-L[(i+1)%n]).mean() for i in range(n)]); x,y=d(q),d(e); print('kare farkı yeni/eski en çok',x.max().round(2),y.max().round(2),'fazla sıçrama',(x-y).max().round(2),int((x-y).argmax()),'dikiş',x[-1].round(2))
