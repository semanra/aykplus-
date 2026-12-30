"""python yuzey.py ONEK YENI : ana kas sınırlarını resme değil ağın yüzeyine işler (her duruşta aynı yerde kalır); iki bacak aynı.
Bölgede resimden gelen çizgi ve oyma silinir, ton/lif silikleşir.
Katmana YD (mesafe), YG (güç), YS (silme), YT (ton) ekler.

B için topuk kütlesini yeniledikten sonra sırasıyla çalıştırın:
    AB=b D6=d6b.png python bir.py tek v_g kutle_d.npy t38/sil_a.npy
    python yuzey.py v_g w_s
"""
import numpy as np,sys,os,runpy
from scipy.spatial import cKDTree; from scipy.interpolate import CubicSpline; import scipy.sparse as sp
on,ye=sys.argv[1:3]; e=lambda k,v:float(os.environ.get(k,v)); T=runpy.run_path("yuzey_egri.py"); D=np.load("B_din.npz"); P,N,Q=D["P"],D["N"],D["Q"]; n=len(P); mi=np.load("ayna.npy"); C=np.load("bacak.npz"); CP,CN=C["P"],C["N"]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); sol=np.flatnonzero((P[:,0]<.004)&(P[:,2]<1.06)&(P[:,0]>-.27)); gor={}
def sec(a,x,y):   # görünüşte bu piksele düşen, öne bakan en yakın köşe
    if a not in gor:
        A=np.radians(a); R=np.array([np.cos(A),np.sin(A),0]); B=np.array([np.sin(A),-np.cos(A),0]); q=CP[sol]-np.array([0,0,.47])-B*2.9; z=-(q@B); s=85/36*2000; on_=(CN[sol]@B)>.02; gor[a]=(np.c_[500+s*(q@R)/z,1000-s*q[:,2]/z],z,on_)
    p,z,o=gor[a]; d=np.hypot(p[:,0]-x,p[:,1]-y); k=np.flatnonzero((d<4)&o)
    if not len(k): k=np.flatnonzero(o)[[d[o].argmin()]]; print("uzak",a,x,y,d[k].round(1))
    zn=z[k].min(); k=k[z[k]<zn+.012]; return sol[k[d[k].argmin()]]
agac=cKDTree(P[sol])
def egri(nk,yum=23):
    p=np.array([P[sec(*q)] for q in nk],float); p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-4]]; t=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(p,axis=0),axis=1)))]; L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); s=CubicSpline(t,p)(np.linspace(0,t[-1],int(L/.0004)+2)); _,i=agac.query(s); s=P[sol[i]].astype(float)
    k=np.hanning(yum); k/=k.sum(); g=np.pad(s,((yum//2,yum//2),(0,0)),"edge"); return np.stack([np.convolve(g[:,j],k,"valid") for j in range(3)],1)
def uzak(s,m): d,i=cKDTree(s).query(P[sol],distance_upper_bound=m,workers=-1); return d*1000,np.minimum(i,len(s)-1)
GR=[]; G=np.zeros(len(sol)); S=G.copy(); KB=G.copy(); dm=np.full(len(sol),99.); NS=N[sol]; PS=P[sol]
def koy(sd,u,du):   # işaretli mesafe + güç; başka çizginin alanına girmeyen ilk gruba
    m=u>.001
    for q in GR:
        if not (q[1][m]>.001).any(): break
    else: q=[np.full(len(sol),9.),np.zeros(len(sol)),np.full(len(sol),99.)]; GR.append(q)
    y=(du<q[2])&(q[1]<=.001)|m; q[0][y]=sd[y]; q[2][y]=du[y]; q[1][m]=u[m]   # güç bitse de mesafe sürsün: komşu köşede işaret atlayıp sahte çizik çıkmasın
B_=[]
for hw,yk,nk in T["BANT"]:
    if nk is None:
        x,y,z=PS.astype(float).T*1000
        d=abs(z-197.5+.15*(y-10)-.035*(x+118))/1.012
        uc=np.ones(len(sol))
    else:
        s=egri(nk,95); d,i=uzak(s,.032)
        yy=np.cross(np.gradient(s,axis=0)[i],NS)
        yy/=np.maximum(np.linalg.norm(yy,axis=1),1e-9)[:,None]
        d=np.where(d<28,np.maximum(abs(((PS-s[i])*yy).sum(1))*1000,d-2),d)
        uc=sm(0,39,i*.4)*sm(0,9,(len(s)-1-i)*.4)
    B_.append((hw,yk,d,uc))
def bandici(j=-1):
    return np.maximum.reduce([np.zeros(len(sol))]+[sm(hw+2,hw-1.5,d)*uc for k,(hw,yk,d,uc) in enumerate(B_) if k>j])
bi=bandici()
for no,(g,nk) in enumerate(T["CIZ"]):
    s=egri(nk,61); d,i=uzak(s,.03); tg=np.gradient(s,axis=0)[i]; yy=np.cross(NS,tg); yy/=np.maximum(np.linalg.norm(yy,axis=1),1e-9)[:,None]; q_=((PS-s[i])*yy).sum(1)*1000; yon=np.sign(q_); d=np.where(d<25,np.maximum(abs(q_),d-3),d)
    if no<len(T["UYLUK"]):
        # Uçlarda önce kabartma, sonra ince çizgi sönsün. Oyuk dibinde çukur kalmasın.
        bas,son=T["UCLAR"][no]
        t=sm(0,bas,i*.4)*sm(0,son,(len(s)-1-i)*.4)
        u=g*t
        dm=np.minimum(dm,np.hypot(d/g**.5,16*(1-t)))
    elif nk==T["DIZ"][1]:
        # Kapağın eski U oluğunu hafiflet, gölgeyi esas olarak kemik versin.
        t=sm(0,24,np.minimum(i,len(s)-1-i)*.4)
        u=.45*g*t
        dm=np.minimum(dm,np.hypot(d/.49,10+8*(1-t)))
    else:
        u=np.clip(np.minimum(i,len(s)-1-i)*.4/18,0,1)*g*(1-bi)
        derinlik=d/np.maximum(u,.01)**.5
        if nk in (T["ASIL_DIS"][1],T["ASIL_IC"][1]):
            # Aşilin iki yanındaki oluklar topuk yastığına kesintisiz karışır.
            t=sm(.081 if nk==T["ASIL_DIS"][1] else .119,.16,PS[:,2])
            u*=t
            derinlik=np.maximum(derinlik,19*(1-t))
        dm=np.minimum(dm,derinlik)
    koy(np.minimum(d,20)*yon,u*sm(7,5,d),d)
    G=np.maximum(G,u*np.exp(-(d/3.)**2)); S=np.maximum(S,u*np.exp(-(d/6.5)**2))
# Eğimli kenar ve dışındaki dar temas gölgesi. Çaprazların kesişiminde
# alttaki kayış sıkışır, üstteki kesintisiz geçer.
for j,(hw,yk,d,uc) in enumerate(B_):
    r=d-hw
    ic=sm(1.85,-2.3,r)*uc
    ust=1-bandici(j)
    koy(r-.55,.25*uc*ust*sm(5,3,abs(r-.55)),abs(r-.55))
    golge=uc*np.exp(-((r-1.55)/1.85)**2)
    G*=1-ic
    S=S*(1-ic)+.67*golge-.065*ic
    KB=KB*(1-.83*ic)+yk*ic*(1-.085*np.minimum(d/hw,1)**2)-.13*golge
    # Kas kabartması tabanını kayış altında düzleştir, kenarında çukur açma.
    dm=np.maximum(dm,23*sm(5,-1,r)*uc)
print("grup",len(GR))
z=P[sol,2]; nx,ny,nz=N[sol].T; M=np.load(on+"_katman.npz"); alti=M["w0"][sol]+M["w1"][sol]
# Uyluk ön ve dış yüzü, terzi kasının iç kenarına kadar.
uy=sm(1.01,.94,z)*sm(.50,.53,z)*sm(.30,-.02,ny)*sm(.45,.18,nx)
# Tek bacak görünüşünün koordinatları yalnız dinlenme ağında hesaplanır.
# Bu alanlar ve bütün kabartılar daha sonra köşe numarasıyla taşınır.
def gorunum(a):
    x,y,h=CP[sol].T.astype(float)
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    r=2000*85/36/(2.9-s*x+c*y)
    return 500+r*(c*x+s*y),1000-r*(h-.47)
def tepe(x): return np.exp(-x*x)
def serit(x,y,noktalar):
    t,k,w=np.array(noktalar).T
    return tepe((x-CubicSpline(t,k)(y.clip(t[0],t[-1])))/np.interp(y,t,w))
X,Y=gorunum(0); L,V=gorunum(-90)
yan=sm(-.54,-.84,nx)*sm(420,473,L)*sm(80,245,V)*sm(854,718,V)
ic=sm(-.20,-.63,ny)*sm(104,240,Y)*sm(736,615,Y)*sm(.95,.72,nx)
uy=np.maximum.reduce([uy,yan,ic])
dis=serit(L,V,[(150,560,25),(333,511,22),(460,502,19),(571,518,17),(708,534,16)])
genis=serit(L,V,[(210,610,45),(440,569,40),(598,557,24),(696,559,21)])
arka=serit(L,V,[(210,451,31),(440,455,31),(613,480,21),(702,491,17)])
orta=serit(X,Y,[(112,537,25),(315,535,59),(460,529,47),(603,532,25),(690,550,14)])
kas_govde=yan*(.95*dis+1.75*genis+1.45*arka)*sm(774,535,V)
on_yuz=sm(-.28,-.71,ny)*sm(114,284,Y)*sm(710,501,Y)
# Orta kasın tepe noktası aşağıda dışa kayar ve diz üstünde incelir.
omurga=serit(X,Y,[(115,547,18),(302,554,31),(450,538,24),(598,532,13),(673,546,10)])
kas_govde+=(1.35*orta+1.75*omurga)*on_yuz
kas_govde+=1.65*serit(X,Y,[(330,631,18),(470,604,26),(554,599,35),(650,613,32),(704,632,21)])*sm(352,506,Y)*sm(716,602,Y)*sm(-.24,-.71,ny)
S+=.115*on_yuz*(.6*orta-.85*omurga)
KB+=kas_govde

def kemik(x,y):
    # Diz kapağı. Üstte geniş düzlem, alta inildikçe daralan iki yan yüz.
    # 0 derece tek bacak görünüşündeki mevcut oluğun içinde kalır.
    maske=sm(-.33,-.76,ny)*sm(680,723,y)*sm(1420,1310,y)
    def oval(x0,y0,rx,ry):
        return tepe((x-x0)/rx)*tepe((y-y0)/ry)
    u=(y-771+.08*(x-572))/43
    v=(x-571+.14*(y-772))/(30-8*np.clip(u,-1,1))
    kapak=np.exp(-(.81*v**4+.72*u**4+.12*(v*v+u*u)))
    alt=oval(564,803,16,24)
    yanlar=oval(535,775,14,33)+oval(610,787,15,35)
    bogum=oval(513,790,22,31)+oval(626,787,21,31)
    # Patella bağı, kaval çıkıntısı ve kavalın ön kenarı. Çizgi katmanına girmez.
    bag=oval(562,837,15,51)
    cikinti=oval(565,883,19,25)
    oluk=oval(541,859,13,23)+oval(591,845,17,24)
    yer=[(851,563,14),(942,568,15),(1040,575,12),(1140,573,11),
         (1230,571,10),(1330,575,9),(1400,578,8)]
    uzun=sm(856,924,y)*sm(1420,1190,y)
    kenar=serit(x,y,yer)*uzun
    duzlem=serit(x-14,y,[(a,b,1.65*c) for a,b,c in yer])*uzun
    h=4.9*kapak+1.55*alt-1.55*yanlar+2.2*bogum+1.3*bag+3.85*cikinti-1.6*oluk
    h+=2.7*kenar-.75*duzlem
    koyu=.23*yanlar+.23*oluk+.185*duzlem+.245*oval(569,817,29,15)
    acik=.155*kapak+.16*cikinti+.125*kenar
    return maske*h,maske*(koyu-acik)
kh,ks=kemik(X,Y)
KB+=kh
S+=ks

# Aşilin iki yanındaki hafif gölge. Topuğun yanındaki sıkışmış lifler azalır.
tx,ty,tz=PS.T*1000
topuk=sm(160,92,tz)*sm(4,20,tz)*sm(-26,45,ty)
tm=-tx-np.interp(tz,[0,45,65,85,110,160],[155,138,131,122,116,113])
S+=topuk*sm(36,66,ty)*(.20*tepe((abs(tm)-21)/12)*tepe((tz-99)/36)
                          -.085*tepe((tm-3)/30)*tepe((tz-52)/23))
ust=.045*sm(.3,.6,alti); bald=sm(.545-ust,.515-ust,z)*sm(.012,.028,z)
dz=P[sec(0,603,785)]; R=np.maximum(np.maximum(bald,uy*e('UYLUK',1)),sm(.05,.03,np.linalg.norm(P[sol]-dz,axis=1))); H=np.load(on+"_h.npy"); E_=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); G_=sp.coo_matrix((np.ones(2*len(E_),"f4"),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(n,n)).tocsr(); G_.data[:]=1; G_=sp.diags((1/np.maximum(np.asarray(G_.sum(1)).ravel(),1)).astype("f4"))@G_
def yay(v):
    o=np.zeros((n,)+v.shape[1:],"f4"); o[sol]=v; r=np.flatnonzero(P[:,0]>0); o[r]=o[mi[r]]; return o
R,G,S,KB=[yay(v) for v in(R,G,S,KB)]; GR=[(yay(np.clip(a,-15,15)),yay(u)) for a,u,_ in GR]; kas=yay(1-np.exp(-(dm/9)**2)); duz=H[0].copy()
# Komşu ortalamasının topuk ekini baldıra taşımaması için farkı yerel
# olarak ayrı süz. Üstte eski kütlenin aynı komşuluk ortalaması kalsın.
ek=None
if on=="v_g" and os.path.exists("kutle_d.npy"):
    alt=np.flatnonzero(P[:,2]<.245)
    ek=(np.load("kutle_d.npy")-np.load("kutle_c.npy"))[alt]
    duz[alt]-=ek
    alt_ag=G_[alt][:,alt]
for _ in range(200):
    duz=.3*duz+.7*(G_@duz)
    if ek is not None: ek=.3*ek+.7*(alt_ag@ek)
if ek is not None: duz[alt]+=ek*sm(.16,.134,P[alt,2])
for _ in range(8): R=.3*R+.7*(G_@R)
yeni=duz-e("OYUK",1.5)*G+e("KAS",1.8)*(kas-.55)+KB; H[0]=H[0]*(1-R)+yeni*R; H[1]*=1-R; np.save(ye+"_h.npy",H.astype("f4"))
s=dict(M)
# Bant ve topuk dışında lifler ile fotoğraf tonunu koru.
lif=(1-.87*yay(bi)*R)*(1-.72*yay(topuk)*R)
for i in range(len(s["ad"])): s[f"w{i}"]*=lif
s.update(YS=R.astype("f4"),YT=((-e("GOLGE",.33)*S+.03)*R).astype("f4"))
for i,(a,u) in enumerate(GR):
    s[f"YD{i}"]=a.astype("f4")
    s[f"YG{i}"]=(u*R).astype("f4")
np.savez(ye+"_katman.npz",**s)
print("bölge",(R>.5).sum(),"h",H[0].min().round(1),H[0].max().round(1))
