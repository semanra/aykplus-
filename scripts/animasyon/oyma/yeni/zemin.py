"""zemin.py : saydam çizilmiş figürü (film_e.py) kas ışığıyla birleştirip istenen zemine koyar. Figür bir kez çizilir, zemin sonradan seçilir.
birlestir(klasör, ad, 'koyu'|'acik', renk='turkuaz', guc=1, olcek) -> RGB. Zemin renkleri uygulamanın tema değerleridir (src/markup.html)."""
import numpy as np,cv2,os; from PIL import Image; from isik10 import isik
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
TEMA=dict(koyu=("#232327","#141416"),acik=("#F6F6F8","#E6E6EB")); BG=np.array((12,14,13.)); HALE=dict(turkuaz=(31,209,193.),mor=(163,100,255.))      # koyu: --t-elev ile --t-elev2 arası -> --t-surface; açık: --t-elev0 -> --t-elev2
def golge(g,w,h):
    z=np.load(g); n=int(z["n"]); ZB=z["ZB"]; M=np.unpackbits(z["M"])[:(len(ZB)-1)*n*n].reshape(-1,n,n).astype("f4"); G=float(z["h"]); px=2*G/n; T=np.zeros((n,n),"f4"); dip=np.zeros((n,n),"f4")
    for k,m in enumerate(M):
        zo=.5*(ZB[k]+min(ZB[k+1],1.6)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),"u1")); b=cv2.GaussianBlur(m,(0,0),(.006+.30*zo)/px); T=np.maximum(T,b*(1-.25*min(zo,1)))
        if ZB[k+1]<=.065: dip=np.maximum(dip,cv2.GaussianBlur(m,(0,0),(.005+.5*zo)/px)*np.exp(-zo/.05))
    S=1-(1-.62*T)*(1-.55*dip); v=abs(np.linspace(-1,1,n)); v=np.clip((1-v)/.28,0,1); v=v*v*(3-2*v); S=S*np.minimum.outer(v,v).astype('f4'); k4=z["k4"].astype("f4"); s4=((np.array([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)])+G)/(2*G)*n-.5).astype("f4"); return cv2.warpPerspective(S,cv2.getPerspectiveTransform(s4,k4),(w,h),flags=cv2.INTER_LINEAR)
def zem(tema,w,h):
    a,b=map(H,TEMA[tema]); y,x=np.mgrid[:h,:w]; d=np.hypot((x-w/2)/(.62*w),(y-.56*h)/(.60*h)); t=np.clip(d,0,1); t=(t*t*(3-2*t))[...,None]; return a*(1-t)+b*t
def yakin(A,es): _,L=cv2.distanceTransformWithLabels((~es).astype("u1"),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros(L.max()+1,int); t[L[es]]=np.flatnonzero(es); return t[L]
def isikli(d,ad,renk="turkuaz",guc=1.,gen=None):
    """-> figürün ışıklı rengi (kenarı arka plansız), A, hale (0-1)"""
    im,ma=[np.array(Image.open(f"{d}/{p}{ad}.png").convert("RGBA")) for p in("","m_")]; h,w=im.shape[:2]; gen=gen or w; p=max(0,(gen-w)//2); pad=lambda a:np.pad(a,((p//3,p//3),(p,p),(0,0))); im,ma=pad(im),pad(ma).astype(float); ma[...,0]=np.clip(ma[...,0]*guc,0,255); A=im[...,3]/255.
    q=yakin(A,A>.98); halka=cv2.dilate((A>.02).astype("u1"),np.ones((9,9),"u1"))>0; im2,ma2=im.copy(),ma.copy(); im2[halka]=im.reshape(-1,4)[q[halka]]; im2[halka,3]=255; ma2[halka]=ma.reshape(-1,4)[q[halka]]; ma2[halka,3]=255; ol=gen/600
    C=isik(im2,ma2,renk,ol=ol).astype(float); L0=isik(im,ma,renk,ol=ol).astype(float); c=HALE[renk]; e=np.clip(1-(1-L0/255)/(1-BG/255),0,1); e=(e*np.array(c)).sum(2)/(np.array(c)**2).sum()*255; dis=A<.004; q=yakin(A,dis); e=cv2.GaussianBlur(e.ravel()[q],(0,0),1.5); kes=lambda a:a[p//3:p//3+h,p:p+w]
    if ma[...,1].max()>3: y_=ma2[...,1]/255.; t=np.clip((y_-.22)/.50,0,1); k_=cv2.GaussianBlur((.34+.66*t*t*(3-2*t))*(y_>.01)+1.*(y_<=.01),(0,0),1.2)[...,None]; C=C*k_+im2[...,:3]*(1-k_); e=e*cv2.GaussianBlur(np.clip(ma2[...,1]/255./.8,.15,1),(0,0),9)      # yardımcı kas daha soluk (maskenin 2. kanalı: kasın göreli payı)
    return kes(C),kes(A),kes(e)
def koy(C,A,e,S,tema,renk="turkuaz",tane=None):
    h,w=A.shape; Z=zem(tema,w,h); c=np.array(HALE[renk]); e=e[...,None]
    if tema=="koyu": Z=Z*(1-.80*S[...,None]); Z=255*(1-(1-Z/255)*(1-c/255*np.clip(e,0,.9)))
    else: gr=np.array((58,60,68.)); q=.80*S[...,None]**.85; Z=Z*(1-q)+gr*q; a=np.clip(e*.62,0,.6); Z=Z*(1-a)+np.array((52,222,205.) if renk=="turkuaz" else c)*a
    Z=Z+(tane if tane is not None else np.random.default_rng(1).uniform(-.5,.5,(h,w,1))); A=A[...,None]; return np.clip(C*A+Z*(1-A)+.5,0,255).astype("u1")
def birlestir(d,ad,tema,renk="turkuaz",guc=1.,gen=None): C,A,e=isikli(d,ad,renk,guc,gen); return koy(C,A,e,golge(f"{d}/g_{ad}.npz",A.shape[1],A.shape[0]),tema,renk)
if __name__=="__main__":
    import sys; d,cik,gen=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[]
    for ad in sys.argv[4:]: X=isikli(d,ad,gen=gen); S=golge(f"{d}/g_{ad}.npz",X[1].shape[1],X[1].shape[0]); R.append(np.vstack([koy(*X,S,t) for t in("koyu","acik")]))
    Image.fromarray(np.hstack(R)).save(cik)
