"""Resimden yükseklik haritası (mm): kas göbeği + sınır oluğu + ince lif. Çıktı yuk-*.npy (h), ton-*.npy (ince ton)
Yan resimde kolun kapattığı yer elle çizilen kas sınırlarıyla doldurulur (KOL, CIZ, LIF)."""
import numpy as np, cv2
from scipy import ndimage as nd
from scipy.interpolate import splprep,splev
# yan resim, piksel. Kol + el bölgesi
KOL=np.array([[572,330],[705,330],[700,560],[672,632],[652,672],[640,700],[628,745],[624,780],[612,888],[500,888],[500,740],[545,694],[553,660],[566,640],[570,540],[572,430]],np.int32)
CIZ=[ # kas sınırları (sonda 1: uç incelir): leğen kenarı, tfl ön / arka + bant ön kenarı, büyük kalça ön kenarı, bant arka
 [(545,658),(556,645),(578,635),(610,628),(645,622),(664,628),(692,650)], [(549,664),(553,715),(564,775),(577,832),(582,862),(582,900)], [(603,642),(607,690),(604,745),(595,800),(585,845),(582,866)],
 [(684,655),(660,685),(641,716),(633,745)], [(636,752),(632,800),(627,860),(622,900)]]
# lif alanları: iki kenar eğrisi arası, tel sayısı, güç, uçlarda sönme (baş, son)
LIF=[([(551,672),(556,715),(566,775),(578,835)],[(601,650),(604,690),(601,745),(592,800),(582,842)],15,1.,.10,.45),
 ([(608,644),(613,690),(622,725),(631,748)],[(680,656),(656,686),(640,714),(633,742)],19,1.,.10,.25),
 ([(545,740),(549,800),(556,860),(560,905)],[(556,740),(566,795),(577,845),(580,905)],9,.7,.15,.05),
 ([(640,380),(612,440),(585,485),(556,530)],[(636,618),(618,622),(592,632),(566,645)],34,.9,.30,.06),
 ([(588,860),(588,900)],[(618,860),(616,900)],6,.25,.3,.02)]
def alan(shape,A,B,q,g,b0,b1,tohum):
    A,B=egri(A,700),egri(B,700); rs=np.random.default_rng(tohum); n=600; c=np.zeros(n)
    for sg,k in((n/q/5.2,1.),(n/q/2.2,.8)): x=nd.gaussian_filter1d(rs.normal(size=n),sg); c+=k*x/x.std()
    c/=c.std(); u=np.linspace(0,1,n); v=np.linspace(0,1,700); w=np.clip(v/b0,0,1)*np.clip((1-v)/b1,0,1); w=w*w*(3-2*w); ken=np.clip(np.minimum(u,1-u)/.05,0,1)
    X=A[:,None]*(1-u[None,:,None])+B[:,None]*u[None,:,None]; kay=np.stack([np.interp(u+.012*np.sin(7*t+tohum),u,c) for t in v]); D=kay*w[:,None]*ken[None]*g
    p=np.round(X.reshape(-1,2)).astype(int); im=np.zeros(shape,np.float64); s_=im.copy(); np.add.at(im,(p[:,1],p[:,0]),D.ravel()); np.add.at(s_,(p[:,1],p[:,0]),1)
    a,b=cv2.GaussianBlur(im,(0,0),.55),cv2.GaussianBlur(s_,(0,0),.55); return np.where(b>.05,a/np.maximum(b,.05),0).astype(np.float32)
KM=[None]
def egri(p,n=400):
    p=np.array(p,float); t,_=splprep(p.T,s=0,k=min(3,len(p)-1)); return np.stack(splev(np.linspace(0,1,n),t),1)
def ort(g,m,s):
    a=cv2.GaussianBlur((g*m).astype(np.float32),(0,0),s); b=cv2.GaussianBlur(m.astype(np.float32),(0,0),s); return a/np.maximum(b,1e-3)
def yuk(v,kolsuz=True,G=6.0,GE=1.5,IN=.95,OL=1.7):
    g=cv2.cvtColor(cv2.imread(f"figur-{v}.jpg"),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; m=(cv2.imread(f"mas-{v}.png",0)>0).astype(np.float32); kol=None
    if v=="yan" and kolsuz:
        k=np.zeros(g.shape,np.uint8); cv2.fillPoly(k,[KOL],1); kol=cv2.dilate(k,np.ones((5,5)))>0; KM[0]=cv2.GaussianBlur(cv2.dilate(k,np.ones((13,13))).astype(np.float32),(0,0),8); e=np.zeros_like(k); cv2.fillPoly(e,[np.array([[518,560],[672,470],[672,632],[640,700],[640,900],[522,900],[518,820]],np.int32)],1); m=np.where(kol,((e>0)|(m>0)&(np.indices(g.shape)[1]>545)|(np.indices(g.shape)[0]<620)&(m>0)),m).astype(np.float32)
    g0=cv2.bilateralFilter(g,5,.05,2); sag=m.copy(); yu=None
    if kol is not None: sag=m*(~kol)
    L=ort(g0,sag,45); n=(g0-L)*sag; s=np.sqrt(ort(n*n,sag,60)); n=n/np.maximum(s,.03)
    bh=lambda k:cv2.morphologyEx(cv2.GaussianBlur(g0,(0,0),.8),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    b=np.maximum(bh(9),bh(17)*.9)*sag; ic=nd.distance_transform_edt(m>0)
    gen=np.clip((cv2.GaussianBlur(b,(0,0),1.2)-.075)/.10,0,1)*np.clip(ic/6,0,1)
    if kol is not None:
        gen[cv2.dilate(kol.astype(np.uint8),np.ones((9,9)))>0]=0; c=np.zeros(g.shape,np.uint8)
        for p in CIZ: q=np.round(egri(p)*8).astype(np.int32); [cv2.line(c,tuple(map(int,q[i])),tuple(map(int,q[i+5])),int(255*min(1,(i+20)/90,(420-i)/90)),3 if 60<i<330 else 2,cv2.LINE_AA,3) for i in range(0,395,5)]
        c=c.astype(np.float32)/255; gen=np.maximum(gen,cv2.GaussianBlur(c,(0,0),1.)*kol)
        yu=cv2.GaussianBlur(cv2.dilate(kol.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),3.5); f=sum(alan(g.shape,*a_,11+k_) for k_,a_ in enumerate(LIF)); n=np.where(kol,0,n)
    cek=gen>.45; l,k=nd.label(cek,np.ones((3,3))); sl=nd.find_objects(l); boy=np.array([0]+[np.hypot(q[0].stop-q[0].start,q[1].stop-q[1].start) for q in sl]); cek=boy[l]>42
    zay=cv2.GaussianBlur((gen>.45).astype(np.float32)*(~cek),(0,0),2)
    d=np.minimum(nd.distance_transform_edt(~cek),ic+6); gob=ort((1-np.exp(-d/14.)).astype(np.float32),m,2.6)
    genis=ort(n,m,6)-ort(n,m,26); ince=ort(n,m,.7)-ort(n,m,3.2); ince=ince if yu is None else ince*(1-yu)+np.clip(.75*f,-1.8,1.1)*yu; keskin=cv2.GaussianBlur(gen*np.clip(1-zay*3,0,1),(0,0),1.4)
    h=G*gob+GE*np.clip(genis,-2,2)+IN*np.clip(ince,-1.8,1.1)-OL*keskin
    return h.astype(np.float32),m,np.clip(ince,-2,1.5)-1.3*keskin
if __name__=="__main__":
    h,m,t=yuk("yan",False); k=np.zeros(m.shape,np.uint8); cv2.fillPoly(k,[np.array([[604,285],[650,285],[700,330],[706,385],[690,470],[684,545],[660,610],[606,725],[590,870],[500,870],[478,765],[530,725],[552,690],[588,590],[606,520],[592,420],[572,370],[580,310]],np.int32)],1); np.save("yuk-yankol.npy",h); np.save("ton-yankol.npy",t); cv2.imwrite("mas2-yankol.png",(m*k*255).astype("uint8"))
    out=[]
    for v in("on","arka","yan"):
        h,m,t=yuk(v); np.save(f"yuk-{v}.npy",h); (np.save("kolyan.npy",KM[0]) if v=="yan" else None); np.save(f"ton-{v}.npy",t.astype("f4")); cv2.imwrite(f"mas2-{v}.png",(m*255).astype("uint8"))
        gy,gx=np.gradient(h/1.25); nrm=np.dstack([-gx,-gy,np.ones_like(h)]); nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
        s=np.clip((nrm*np.array([-.55,-.6,.58])).sum(2),0,1)*m*230+20*(1-m); out.append(s[540:1180,400:810] if v!="yan" else s[540:1180,440:850])
    cv2.imwrite("oluk.png",cv2.resize(np.hstack(out).astype("uint8"),None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC))
