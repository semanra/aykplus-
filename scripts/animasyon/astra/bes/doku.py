"""Üç görünüşte ölçeğe bağlı eğim ve çizgi çıkarımı. Uzunluk birimi mm."""
import numpy as np,sys
from pathlib import Path
D=Path.cwd()
T=D/'build/bes'
sys.path.insert(0,str(D/'scripts/animasyon'))
from silu_oturt import sm,ga,Z,yum
from bolge import blur
from lif import png
from uv import renk,doku
scale=1752/620
def ip(t,*p):
    # Omuz, bilek ve dizde izlenen konturlara C1'e yakın geçiş ver.
    grid=np.arange(-50,1900)
    r=9 if p[0][0]<=0 or p[0][0]>=900 else 4
    return np.interp(t,grid,yum(np.interp(grid,*np.asarray(p).T),r))
def harita(ad):
    a=np.load(T/(ad+'.npy'))
    # Homolog iki tarafı aynı yarıdan al. Boyun ve sternumda simetrik uzat.
    if ad=='yan':I=a[:,610:1110]
    else:
        cx=882
        I=np.pad(a[:,cx:1490],((0,0),(40,0)),mode='reflect')
    I=I.copy()
    def smooth(x,r):return blur(blur(x,r),r)
    # Düşük frekansta ışığın yönünü üstten kabul et. Söndürümlü
    # Poisson çözümü ile eğimin yalnız 5–45 mm bandını tümle.
    s=smooth(I,4)-smooth(I,27)
    fy=np.fft.fftfreq(len(I))[:,None]*6.283
    fx=np.fft.rfftfreq(I.shape[1])[None,:]*6.283
    fx2=fx*fx+fy*fy
    integ=np.fft.irfft2(np.fft.rfft2(s)*(-1j*fy)/(fx2+.004),s=I.shape).astype('f')
    # Yerel vadi ve kenar. Liflerden geniş, kas gövdesinden dar çizgiler.
    p=blur(I,1)
    dy,dx=np.gradient(p)
    a,b=blur(dx*dx-dy*dy,6),blur(2*dx*dy,6)
    theta=.5*np.arctan2(b,a)
    X,Y=-np.sin(theta),np.cos(theta)
    edge=sm(.012,.085,np.hypot(dx,dy))
    valley=sm(.047,.235,smooth(I,9)-p)*(.35+.65*sm(.025,.25,blur(edge,3)))
    line=smooth(valley,2)
    # Orta ölçekte oluk çevresini genişlet, kas demetinin ortasında dolgunluk bırak.
    deep=np.tanh(3.8*smooth(valley,7))
    form=.12-.53*deep-.17*line+.118*np.tanh(1.45*integ)
    # Gradyan tensörüne dik yönde akış filtresi, özgün lif aralığını tut.
    yy,xx=np.indices(p.shape,dtype='f')
    f=p-smooth(p,4)
    band=f.copy()
    for j in (-5,-2,2,5):
        band+=f[np.rint(yy+j*Y).astype(int).clip(0,len(I)-1),np.rint(xx+j*X).astype(int).clip(0,I.shape[1]-1)]
    fiber=np.tanh(band*4.6)
    normal=-1.75*line-1.35*deep+.39*fiber+.34*np.tanh(integ*1.5)
    # Kabartmanın çevrelediği katı açı. Işık veya resim tonu albedoya girmez.
    h=6*form+normal
    oc=0.
    for dx,dy in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,-1),(-1,1)]:
        slope=0
        for r in [3,6,12,23]:
            slope=np.maximum(slope,(np.roll(h,(dy*r,dx*r),axis=(0,1))-h)*1.18/(r*np.hypot(dx,dy)))
        oc+=slope**2/(1+slope**2)
    print(ad,np.percentile(oc/8,[50,80,95,99,100]),flush=True)
    return np.stack((form,normal,oc/8),2).astype('f')
on,arka,yan=map(harita,['on','arka','yan'])
m=np.stack([yum(i,8) for i in np.load(T/'kesit.npy')])
def boya(q):
    x,y,z,kol,nx,ny,nz=q.T
    nx=nx*np.sign(x)
    x=abs(x)
    def ken(i):return np.interp(z,Z,m[i])
    def frac(v,l,h):return ((v-l)/np.maximum(10,h-l)).clip(0,1)
    # İşaret noktaları 620 px çalışma kopyasında. Ayak ve patellayı iki ayrı düzlemde izle.
    h=ip(z,(-4,803),(35,787),(90,747),(180,710),(320,658),(420,613),(505,579),(569,550),(620,528),(762,461),(925,404),(1080,337),(1150,304),(1320,231),(1360,222),(1430,194),(1535,154),(1580,144),(1640,118),(1706,94))
    # Uyluk ve baldır iç/dış kenarları. Vücudun ortasında bacakların ayrıldığı kesiti yumuşat.
    lo=ip(h,(392,0),(408,4),(454,7),(506,14),(560,23),(580,24),(615,21),(651,28),(715,35),(763,33),(805,43))
    hi=ip(h,(155,101),(192,72),(225,70),(269,57),(291,56),(315,60),(330,60),(376,70),(445,77),(505,69),(552,65),(576,62),(612,74),(643,71),(707,60),(751,62),(803,92))
    g=frac(x,ken(2),ken(1))
    body=lo+(hi-lo)*(.045+.91*g)
    # Üst göğüs, boyun ve omuz köprüsü tek bir çizgiyle devam eder.
    body=np.where(z>922,hi*x/np.maximum(65,ken(1)),body)
    body+=sm(1345,1430,z)*(x*.406-body)
    # Kolu Gemini A pozuna taşırken iç/dış kuşakları bağımsız tut.
    ha=ip(z,(960,390),(1030,360),(1110,330),(1180,302),(1250,272),(1310,246),(1380,211),(1440,189),(1540,152),(1580,145))
    left=ip(ha,(155,41),(193,68),(207,70),(237,78),(269,95),(286,100),(319,121),(355,153),(383,162))
    right=ip(ha,(155,79),(175,99),(203,105),(218,106),(250,121),(272,132),(307,151),(344,166),(367,179),(386,189))
    arm=left+(right-left)*(.065+.87*frac(x,ken(3),ken(0)))
    arm+=sm(1375,1430,z)*(body-arm)
    uz=sm(.08,.88,kol)
    X=body+(arm-body)*uz
    H=h+(ha-h)*uz*sm(1450,1380,z)
    f=renk(on,X*scale+40,H*scale)
    backH=H+sm(720,330,z)*sm(50,155,z)*3
    b=renk(arka,X*scale+40,backH*scale)
    yf,yb=ken(4),ken(5)
    af,ab=ken(6),ken(7)
    reach=sm(.05,.9,kol+.67*sm(1390,1470,z)*sm(130,220,x))
    t=frac(y,yf+(af-yf)*reach,yb+(ab-yb)*reach)
    mid=sm(.24,.76,t*.84+.16*(.5+.5*ny))
    abmap=f+(b-f)*mid[:,None]
    # Profilde kolun örttüğü gövdeyi ve elin örttüğü uyluğu kopyalama.
    hs=H+sm(729,937,z)*sm(1120,1000,z)*(1-uz)*16
    l=ip(hs,(129,303),(150,292),(177,284),(212,304),(248,306),(273,305),(321,296),(367,282),(405,265),(448,271),(490,278),(539,285),(570,296),(608,306),(650,311),(706,315),(749,309),(779,276),(800,239))
    r=ip(hs,(130,351),(151,355),(189,364),(221,356),(248,353),(273,347),(326,331),(365,309),(405,359),(445,353),(485,349),(535,340),(570,345),(611,363),(638,362),(697,355),(755,355),(798,360))
    sy=renk(yan,(l+(r-l)*(.065+.87*t))*scale-610,hs*scale)
    side=sm(.08,.62,nx)*sm(.09,.41,t)*sm(.93,.61,t)
    side*=np.maximum(reach,sm(876,785,z))
    # İç bacak düzlemi boş kalmasın. Baldırın yan demetlerini içe doğru döndür.
    side+=.55*sm(-.35,-.9,nx)*sm(.08,.37,t)*sm(.92,.63,t)*sm(780,615,z)*sm(98,186,z)
    # Vücudun yan dikişinde ağırlıklı ortalama. Ön kolun bilekteki kesitini azalt.
    M,K,C=(abmap+(sy-abmap)*side[:,None]).T
    fade=sm(4,45,z)*sm(1680,1625,z)*(1-uz*sm(1050,1002,z))
    fade*=1-.84*ga((z-555)/64)*sm(-48,0,y)
    fade*=1-.77*ga((z-975)/79)*sm(-38,-115,y)*(1-uz)
    fade*=1-.74*ga((z-1400)/55)*ga((x-167)/33)
    fade*=1-.46*sm(-.15,-.88,nx)*sm(1100,925,z)
    # Ayağın tarak kemiklerinin üzerinden parmaklara açılan tendon ve kirişler.
    toe=sm(-28,-116,y)*sm(-216,-165,y)*sm(16,45,z)*sm(108,63,z)
    u=(x-108+.289*y)/(1-.0038*y)
    tendon=sum(ga((u-k)/3) for k in (-27,-13,0,12,23))
    K+=toe*(1.25*tendon-K*.83)
    C+=toe*(.075*(1-tendon)-C*.72)
    cap=ga((z-1460)/87)*sm(128,201,x)
    alt=sm(1045,830,z)*(1-uz)
    # Üstten dolgu alan deltoid ve alt bacakta ince kesitlerin etkisini artır.
    K*=1+.48*cap+.31*alt+.13*uz
    C*=1+.65*cap+.57*alt+.13*uz
    return np.stack((M*fade,K*fade,np.exp(-2.45*C*fade)),1)
doku(boya,T,3072)
