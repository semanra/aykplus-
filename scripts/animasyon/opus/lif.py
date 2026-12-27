# boyanmış dokudan katmanlı kas: sınır çizgisi + kenardan ortaya ışık + ince lif (LIC).  python lif.py td_ham.npy td.npy
import numpy as np,cv2,sys,time,os
from scipy import ndimage as ndi
b=lambda x,s:cv2.GaussianBlur(x,(0,0),s); ss=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1)); t0=time.time()
def yon(L,s1=1.2,s2=7.):
    g=b(L,s1); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    n=1/(.004+b(gx*gx+gy*gy,10)); J=[b(q*n,s2) for q in(gx*gx-gy*gy,2*gx*gy,gx*gx+gy*gy)]; J2=[b(q*n,20) for q in(gx*gx-gy*gy,2*gx*gy,gx*gx+gy*gy)]
    coh=np.sqrt(J[0]**2+J[1]**2)/(J[2]+1e-6); w=ss(.25,.6,coh); c=J[0]/(J[2]+1e-6)*w+J2[0]/(J2[2]+1e-6)*(1-w); s=J[1]/(J[2]+1e-6)*w+J2[1]/(J2[2]+1e-6)*(1-w)
    th=.5*np.arctan2(s,c)+np.pi/2; return np.cos(th).astype('f'),np.sin(th).astype('f'),coh   # çizgi yönü
def lic(n,vx,vy,adim,h=1.5):
    H,W=n.shape; Y,X=np.mgrid[:H,:W].astype('f'); top=n.copy(); ag=1.
    for yn in(1,-1):
        x,y=X.copy(),Y.copy(); px,py=vx*yn,vy*yn
        for i in range(adim):
            x+=px*h; y+=py*h; a=cv2.remap(vx,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); c=cv2.remap(vy,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); q=np.where(a*px+c*py<0,-1,1).astype('f'); px,py=a*q,c*q
            w=.5+.5*np.cos(np.pi*(i+1)/(adim+1)); top+=w*cv2.remap(n,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); ag+=w
    top/=ag; top-=b(top,9); return top/(np.sqrt(b(top*top,24))+1e-6)
def cizgi(n,vx,vy,adim,h=1.5):   # çizgiyi kendi yönünde birleştirir
    H,W=n.shape; Y,X=np.mgrid[:H,:W].astype('f'); top=n.copy(); ag=1.
    for yn in(1,-1):
        x,y=X.copy(),Y.copy(); px,py=vx*yn,vy*yn
        for i in range(adim//2):
            x+=px*h*2; y+=py*h*2; a=cv2.remap(vx,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); c=cv2.remap(vy,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); q=np.where(a*px+c*py<0,-1,1).astype('f'); px,py=a*q,c*q
            w=.5+.5*np.cos(np.pi*(i+1)/(adim//2+1)); top+=w*cv2.remap(n,x,y,cv2.INTER_LINEAR); ag+=w
    return top/ag
def sinir(L):
    """kas sınırı: kalın, koyu, uzun çizgiler (0-1); ikincil: ince çizgiler"""
    s=cv2.resize(L,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); kap=cv2.morphologyEx(s,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))); der=np.clip(b(kap,3)-b(s,.9),0,1)   # yerel koyuluk
    guc=ss(.20,.42,der)*ss(.50,.30,b(s,1.0)); m=guc>.45; l,n=ndi.label(m,np.ones((3,3))); say=np.r_[0,ndi.sum(m,l,range(1,n+1))]; ob=ndi.find_objects(l); uz=np.r_[0,[max(o[0].stop-o[0].start,o[1].stop-o[1].start) for o in ob]]
    ana=guc*np.where(m,ss(45,130,uz[l]),ss(45,130,ndi.maximum_filter(uz[l],5))); return cv2.resize(ana.astype('f'),L.shape[::-1],interpolation=cv2.INTER_CUBIC),cv2.resize(der,L.shape[::-1]),kap
if __name__=="__main__":
    D=np.load(sys.argv[1]).astype('f'); L=D[...,0].copy(); H=len(L)
    vx,vy,coh=yon(L); print("yön",round(time.time()-t0)); an,der,kap=sinir(L); an=np.clip(an,0,1); print("sınır",round(time.time()-t0),an.mean())
    import hashlib; im_=hashlib.md5(L[::8,::8].tobytes()).hexdigest()[:10]; ON='lic_'+im_+'.npz'
    if os.path.exists(ON): q_=np.load(ON); ince,demet=q_['i'].astype('f'),q_['d'].astype('f')
    else:
      r=np.random.default_rng(3); n1=r.standard_normal(L.shape).astype('f'); ince=lic(b(n1,.75),vx,vy,26); demet=lic(b(r.standard_normal(L.shape).astype('f'),2.6),vx,vy,34); np.savez(ON,i=ince.astype(np.float16),d=demet.astype(np.float16))
    print("lif",round(time.time()-t0))
    # taban değer: çizgisiz yüzey
    kp=b(cv2.resize(kap,L.shape[::-1]),4); ten=ss(.735,.80,kp)*ss(.10,.04,b(der,6))   # kiriş: açık ve çizgisiz
    d=ndi.distance_transform_edt(an[::2,::2]<.35).astype('f'); ym=ndi.maximum_filter(b(d,2),size=61); ym=b(ym,16); dn=cv2.resize(b(ss(0,.9,d/np.clip(ym,9,42)),2.),L.shape[::-1]); print("uzaklık",round(time.time()-t0))
    kas=np.clip(1-ten,0,1)*ss(.12,.45,b(coh,5)); kas=b(kas,5)
    hac=.36+.40*dn                                            # kenar koyu, orta açık
    taban=.80*hac+.20*np.clip(kp,.35,.80); G=kas*taban+(1-kas)*np.clip(kp,.40,.87)
    lf=np.clip(ince,-2.2,2.2)*.036+np.clip(demet,-2.,2.)*.040; G+=lf*kas*(.45+.55*dn)
    ikinci=np.clip(der-.05,0,.5); G-=.34*ikinci*(1-.35*dn)                 # eski ince çizgilerin zayıf izi: elle çizilmiş his
    ic=ndi.distance_transform_edt(an>.35).astype('f'); mx=ndi.maximum_filter(ic,17); cz=b(ss(2.6,1.0,mx-ic)*(ic>0),.8); guc=np.clip(b(ndi.maximum_filter(an,9),2),0,1)      # çekirdek ≈3 mm, çevresi yumuşak gölge
    cz0=cizgi(cz*guc,vx,vy,22)*1.35; dr=ss(.16,.46,b(ndi.maximum_filter(b(der,1.5),13),10)); cz=ss(.16,.60-.10*dr,cz0)*(.35+.65*dr); cz=b(cz,.7); guc=1.
    G=G*(1-.55*an)+.46*.55*an; G=G*(1-cz*guc*.90)+.135*cz*guc*.90; G-=.10*b(cz*guc,8)
    np.savez("lif_ara.npz",an=an[::2,::2],dn=dn[::2,::2],kas=kas[::2,::2],ten=ten[::2,::2]); 
    koru=np.load("koru.npy") if os.path.exists("koru.npy") else 0
    yk=np.load('bilek.npy') if os.path.exists('bilek.npy') else 0; Ly=b(L,16); Ly=np.clip(Ly,.50,.74)+.42*(L-b(L,16))+.18*(b(L,4)-b(L,16)); L=L*(1-yk)+Ly*yk
    D[...,0]=np.clip(G*(1-koru)+L*koru,.05,.90); np.save(sys.argv[2],D); print("bitti",round(time.time()-t0))
    k=lambda i,y,x,s=700:cv2.resize((np.clip(i[y:y+s,x:x+s],0,1)*255).astype('u1'),(700,700)); cv2.imwrite("kk.png",np.vstack([np.hstack([k(L,1300,900),k(L,2850,1000),k(L,1850,600)]),np.hstack([k(D[...,0],1300,900),k(D[...,0],2850,1000),k(D[...,0],1850,600)])]))
