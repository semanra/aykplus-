# Dumbbell Lateral Raise: gövde + mat sabit (bitiş çizimi), kollar bükülür, dambıl katı parça olarak bileği izler
import os; from kukla import *; from PIL import Image
im=np.array(Image.open(os.path.dirname(os.path.abspath(__file__))+'/../../../img/hareket/6.webp').convert('RGBA')); k=2; X0=468
up=lambda x: cv2.resize(x,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
TA=up(im[:,0:512]); TB=up(im[:,X0:X0+512]); HW=TA.shape[:2]
K=np.array([(256,121,724,120),(245,120,714,116.5),(234,124,704,114.5),(226,133,693,117),(222,146,686,120.5),(222,161,679,124),(217,172,672,124.5),(215,187,664,125.5),(212,198,655,126),(207,210,646,124.5),(205,225,634,121),(204,245,619,121.5),(203,256,611,122),(204,263,607,123.5),(216.5,262,607,137.5),(220,256,611,141),(226,244,620,145),(233,230,632,149),(236,215,642,150.5),(237,203,652,150.5),(240,192,660,151.5),(245,181,671,154),(247,165,687,154),(245,155,703,150),(250,143,717,144),(257,131,725,131)],float)
IC=np.array([(226,168,706,138),(229,150,700,128),(243,151,712,145),(214,258,609,131),(228,185,672,140),(224,203,652,138),(216,225,634,134),(212,243,619,131),(235,135,704,124),(250,130,718,127)],float)
D=np.array([(227,264),(238,267),(246,278),(247,290),(241,301),(228,307.5),(218,308),(205,310),(192,304),(186,292),(187,280),(193,271),(203,267),(214,268)],float)   # A'daki dambıl dış hattı
DB=np.array([(588,104),(599,107),(607,117),(608.5,128),(603,141),(590,148),(582,150),(569,155.5),(556,150),(549,138),(549,125),(555,116),(566,112),(575,107)],float)-[X0,0]
gov=np.array([(258,130),(256,121),(262,110),(300,90),(300,250),(252,250),(254,210),(250,190),(247,181),(248,165),(247,155),(252,141)],float)
govB=np.array([(726,130),(724,119),(740,100),(780,90),(780,250),(720,250),(720,205),(708,165),(703.5,151),(718,143)],float)-[X0,0]
def ayna(P,ax): Q=P.copy(); Q[:,0]=2*ax-Q[:,0]; return Q
AXA,AXB=290.6,758.6-X0
def gri(p): return (p[...,:3]@np.array([.299,.587,.114],np.float32))[...,None]
kollar=[]
for yon in (0,1):
    f=(lambda P: P) if yon==0 else (lambda P: ayna(P,AXA)); g=(lambda P: P) if yon==0 else (lambda P: ayna(P,AXB))
    a,b=f(K[:,:2]),g(K[:,2:]-[X0,0]); ia,ib=f(IC[:,:2]),g(IC[:,2:]-[X0,0]); dA=ayna(D,291.9) if yon else D; dB=ayna(DB,759.2-X0) if yon else DB
    m=lambda P: maske(P*k,HW,False)>127
    L=Katman('kol%d'%yon,a*k,b*k,b*k,TA,TB,dar=True,adim=7*k,pay=6*k,ek=(ia*k,ib*k,ib*k),ust=([dA*k],[dB*k]),obur=(m(f(gov)),m(g(govB))))
    L.coz=arap([L],[],{0:[0,24,25,1]}); print(L.ad,len(L.V),'katlanan',L.katla)
    def par(T,P):
        o=T.copy(); mm=cv2.GaussianBlur(maske(P*k,HW),(0,0),.8); d=dis_temizle(T)&(edt(mm>127)<5); o[...,3]=np.where(d,0,mm); o[...,3]=np.minimum(o[...,3],cv2.GaussianBlur(np.where(d,0,255).astype(np.uint8),(0,0),.7)); return o
    L.dA,L.dB=par(TA,dA),par(TB,dB); s=-1 if yon else 1
    L.cA=(np.array([227,286.])if yon==0 else ayna(np.array([[227,286.]]),291.9)[0])*k; L.cB=(np.array([588-X0,126.]) if yon==0 else ayna(np.array([[588-X0,126.]]),759.2-X0)[0])*k
    L.bA,L.bB=(a[12]+a[15])/2*k,(b[12]+b[15])/2*k; L.s=s; kollar.append(L)
# sabit gövde: bitiş çizimi, kollar ve parlama saçağı çıkarılmış
dis=TB[...,3]<100; kes=np.zeros(HW,bool)
P=np.array([(530,60),(733,92),(741.5,104),(733,109.5),(724,115),(722,124),(716,136),(708,146),(701,152.5),(690,166),(530,190)],float)-[X0,0]
for q in (P,ayna(P,AXB)): kes|=maske(q*k,HW,False)>127
kes[150*k:255*k,(835-X0)*k:(925-X0)*k]=True   # ok işareti
al=cv2.GaussianBlur(np.where(kes|dis,0,1).astype(np.float32),(0,0),.7)*(TB[...,3]/255.); GOV=np.dstack([TB[...,:3].astype(np.float32)*al[...,None],al*255]).astype(np.float32)
GOV[...,:3]=GOV[...,:3]; ggr=gri(GOV)
AK=False
def akis_hazirla(hw):
    for l in kollar:
        x=l.coz(.5)[0]; a=ornek(l.tA,*haritala(x,l.F,l.V,HW)); b=ornek(l.tB,*haritala(x,l.F,l.VB,HW)); m=np.minimum(a[...,3],b[...,3])/255
        c=lambda p: cv2.createCLAHE(3,(8,8)).apply(np.clip(gri(p)[...,0],0,255).astype(np.uint8))
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setVariationalRefinementAlpha(40.); f=d.calc(c(a),c(b),None); n=np.linalg.norm(f,axis=2,keepdims=True); f=f*np.minimum(1,10/np.maximum(n,1e-6))*m[...,None]
        w=cv2.GaussianBlur(m,(0,0),9); f=np.dstack([cv2.GaussianBlur(f[...,i],(0,0),9)/np.maximum(w,.05) for i in (0,1)])
        l.f=np.c_[[cv2.remap(f[...,i],x[:,0].astype(np.float32)[None],x[:,1].astype(np.float32)[None],cv2.INTER_LINEAR)[0] for i in (0,1)]].T
def kay(T,d):
    gx,gy=np.meshgrid(np.arange(HW[1],dtype=np.float32),np.arange(HW[0],dtype=np.float32)); return ornek(T,gx-np.float32(d[0]),gy-np.float32(d[1]))
def renk(p,i): g=gri(p); return np.dstack([g+(p[...,:3]-g)*i,p[...,3:]])
def kare(t,isik,hw=None):
    w=np.clip((t-.3)/.4,0,1); w=w*w*(3-2*w); o=renk(GOV,isik*w)
    for l in kollar:
        x=l.coz(t)[0]; fv=getattr(l,'f',0)
        a=ornek(l.tA,*haritala(x+w*fv,l.F,l.V,HW)) if w<1 else 0; b=renk(ornek(l.tB,*haritala(x-(1-w)*fv,l.F,l.VB,HW)),isik) if w>0 else 0
        o=ustune(o,(1-w)*a+w*b)
        # dambıl: bilekten uzaklığı kutupsal ara değer
        i=[np.argmin(((l.V-p)**2).sum(1)) for p in (l.A[12],l.A[15])]; bl=(x[i[0]]+x[i[1]])/2; bl0=(l.V[i[0]]+l.V[i[1]])/2; bl1=(l.VT[i[0]]+l.VT[i[1]])/2
        ra,rb=l.cA-bl0,l.cB-bl1; ta,tb=np.arctan2(ra[1],ra[0]*l.s),np.arctan2(rb[1],rb[0]*l.s)%(2*np.pi); th=ta+(tb-ta)*t; r=np.hypot(*ra)*(1-t)+np.hypot(*rb)*t; c=bl+[r*np.cos(th)*l.s,r*np.sin(th)]
        dA=kay(l.dA,c-l.cA) if w<1 else 0; dB=kay(l.dB,c-l.cB) if w>0 else 0; o=ustune(o,(1-w)*dA+w*dB)
    return np.clip(o,0,255)
def zemin(o,c=(28,28,31)): a=o[...,3:]/255; return np.clip(o[...,:3]+np.array(c)*(1-a),0,255).astype(np.uint8)
if __name__=='__main__':
    akis_hazirla(None); fr=[zemin(kare(t,t))[70:660,150:1010] for t in (0,.25,.42,.5,.7,1)]; Image.fromarray(np.vstack([np.hstack(fr[:3]),np.hstack(fr[3:])])).save('dizi.png')
