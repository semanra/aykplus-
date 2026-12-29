"""python poz6.py govde.npz cikti_poz.npz : 6 numaranın ilk karesindeki oturuş, kemik dönüşleri (M). Kol noktaları gövdede varsa kollar da."""
import numpy as np,json,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
G=np.load(sys.argv[1],allow_pickle=True); B=[str(b) for b in G["bones"]]; bi={b:i for i,b in enumerate(B)}; E=json.load(open("ebe.json")); h0=G["head"].astype(float); V=G["co"].astype(float); WW=G["W"]
W_,H_=1280,720
def kam(p):
    f,el,d,hz=p; T=np.array([0,0,hz]); c=T+d*np.array([0,-np.cos(el),np.sin(el)]); fw=(T-c)/d; r=np.array([1.,0,0]); return f,c,r,np.cross(r,fw),fw
def izd(X,k): f,c,r,u,fw=k; q=np.atleast_2d(X)-c; z=q@fw; return np.stack([640+f*(q@r)/z,H_/2-f*(q@u)/z],1)
sira=[]
def ekle(b):
    if b in sira: return
    if E[b]: ekle(E[b])
    sira.append(b)
[ekle(b) for b in B]
def fk(R,t):   # R: kemik -> ana kemiğe göre ek dönüş (dünya eksenlerinde), t: kök yeri
    T={}
    for b in sira:
        e=E[b]; q=R.get(b,np.eye(3)); m=np.eye(4)
        if e is None: m[:3,:3]=q; m[:3,3]=t-q@h0[bi[b]]
        else: m[:3,:3]=T[e][:3,:3]@q; m[:3,3]=T[e][:3,:3]@h0[bi[b]]+T[e][:3,3]-m[:3,:3]@h0[bi[b]]
        T[b]=m
    return T
ap=lambda T,b,x:T[b][:3,:3]@x+T[b][:3,3]
ay=(V[:,0]>.05)&(V[:,2]<.05); uc=V[ay][np.argmin(V[ay][:,1])]; to=V[ay][np.argmax(V[ay][:,1])]; kt=V[ay&(V[:,0]>np.percentile(V[ay&(V[:,1]<uc[1]+.06)][:,0],92))]; kt=kt[np.argmin(kt[:,1])]; print('parmak',uc.round(3),kt.round(3)); yar=np.array([1,1,1.]); ayn=np.array([-1,1,1.])
P0=dict(cukur=[0,-.075,1.56],gobek=[0,-.115,1.218],apis=[0,-.055,.955],siasL=[.125,-.085,1.13],siasR=[-.125,-.085,1.13],omL=[.25,-.02,1.45],omR=[-.25,-.02,1.45])
rv=lambda a:Ro.from_rotvec(a).as_matrix(); SP=["spine05","spine04","spine03","spine02","spine01"]
def kur(x):
    R={"root":rv([x[0],x[25],x[26]])}; [R.__setitem__(b,rv([x[1]/5,x[27]/5,x[28]/5])) for b in SP]
    for s,o in(("L",9),("R",17)): R["upperleg01."+s]=rv(x[o:o+3]); R["lowerleg01."+s]=rv([x[o+3],0,x[o+4]]); R["foot."+s]=rv(x[o+5:o+8])
    return fk(R,x[2:5])
KP=dict(omL=(782,272),omR=(508,272),cukur=(648,243),gobek=(648,423),apis=(636,553),dizL=(832,604),siasL=(716,468),siasR=(576,460),bilL=(586,626),ucL=(520,618),ktL=(514,668),dizR=(460,614),bilR=(374,580),ucR=(268,602),ktR=(290,568))
Zh=dict(dizL=.066,bilL=.05,dizR=.066,bilR=.052,ktL=.02,ucR=.022)
def nok(x):
    T=kur(x); n={"cukur":ap(T,"spine01",np.array(P0["cukur"])),"gobek":ap(T,"spine04",np.array(P0["gobek"])),"apis":ap(T,"root",np.array(P0["apis"])),"omL":ap(T,"spine01",np.array(P0["omL"])),"omR":ap(T,"spine01",np.array(P0["omR"])),"siasL":ap(T,"root",np.array(P0["siasL"])),"siasR":ap(T,"root",np.array(P0["siasR"]))}
    for s,m in(("L",yar),("R",ayn)): n["diz"+s]=ap(T,"lowerleg01."+s,h0[bi["lowerleg01."+s]]); n["bil"+s]=ap(T,"foot."+s,h0[bi["foot."+s]]); n["uc"+s]=ap(T,"foot."+s,uc*m); n["kt"+s]=ap(T,"foot."+s,kt*m); n["to"+s]=ap(T,"foot."+s,to*m)
    n["kal"]=ap(T,"upperleg01.L",h0[bi["upperleg01.L"]]); return n,T
def ris(x):
    k=kam(x[5:9]); n,_=nok(x); r=[]
    for a,q in KP.items(): w=5 if a[:3]=='bil' else 4 if a[:2]=="om" or a=="cukur" else 6 if a in("cukur","gobek","siasL","siasR") else 6 if a=="apis" else 7 if a[:2] in("di","bi") else 14; r+=list((izd(n[a],k)[0]-q)/w)
    for a,z in Zh.items(): r.append((n[a][2]-z)/(.006 if a in('bilR','ucR','dizR') else .02))
    r+=[(n["kal"][2]-.15)/.015,(x[5]-2000)/500,(np.degrees(x[6])-10)/.5,x[3]/.05,(x[8]-.45)/.03,(np.degrees(x[1])+10)/4,(np.degrees(x[0])+12)/4]+list(np.degrees(x[25:29])/10)
    for o in(9,17): r+=[(np.degrees(x[o+3])-95)/30,np.degrees(x[o+4])/12]+list(np.degrees(x[o+5:o+8])/np.array([60,28,28]))
    return np.array(r,float)
def bas(d,s_): # uyluk yönü d, baldır yönü s_ -> kalça dönüşü
    d=np.array(d,float); d/=np.linalg.norm(d); s_=np.array(s_,float); y=s_-(s_@d)*d; y/=np.linalg.norm(y); M_=np.stack([np.cross(y,-d),y,-d],1); return Ro.from_matrix(M_).as_rotvec()
x0=np.r_[np.r_[.15,.1,0,0,.12,2000,.1,3.6,.45, bas([.72,-.65,-.1],[-.75,-.6,0]),1.6,0,0,0,0, bas([-.55,-.8,-.1],[-.3,.9,0]),1.6,0,0,0,0],0,0,0,0]
s=least_squares(ris,x0,x_scale=np.r_[[.1]*2,[.05]*3,300,.1,.5,.1,[.3]*16,[.1]*4],max_nfev=400); x=s.x; k=kam(x[5:9]); n,T=nok(x)
print("maliyet",s.cost.round(1),"kamera f %.0f yük %.1f uzak %.2f hz %.2f"%(x[5],np.degrees(x[6]),x[7],x[8]),"yatma",np.degrees(x[:2]).round(1),"kök",x[2:5].round(3))
for a in n: print(a,n[a].round(3),(izd(n[a],k)[0]-KP[a]).round(1) if a in KP else "")
print("diz bükümü",np.degrees(x[[12,20]]).round(0),"burulma",np.degrees(x[[13,21]]).round(0),"ayak",np.degrees(x[14:17]).round(0),np.degrees(x[22:25]).round(0))
# kollar: gövde çözümü sabitken omuz, dirsek, bilek
KK=dict(dirL=(797,392),dirR=(503,390),bekL=(847,525),bekR=(448,527),parL=(934,590),parR=(362,592),basL=(872,582),basR=(424,584),serL=(914,597),serR=(382,599),kokL=(888,566),kokR=(408,566))
ZK=dict(bekL=.075,bekR=.075,parL=.012,parR=.012,basL=.014,basR=.014,kokL=.035,kokR=.035)
def kolR(y):
    R={}
    for s,o in(("L",0),("R",9)): R["clavicle."+s]=rv([0,y[o+8],0]); R["upperarm01."+s]=rv(y[o:o+3]); R["lowerarm01."+s]=rv([y[o+3],0,y[o+4]]); R["wrist."+s]=rv(y[o+5:o+8])
    for s,p in(("L",18),("R",19)):   # parmak kökleri: el ayası dik inerken parmaklar yere düz yatar
        w=h0[bi["wrist."+s]]; a=G["tail"][bi["finger3-3."+s]]-w; a=a/np.linalg.norm(a); b=h0[bi["finger5-1."+s]]-h0[bi["finger2-1."+s]]; b=b-a*(a@b); b=b/np.linalg.norm(b)
        for q in "2345": R["finger%s-1.%s"%(q,s)]=rv(b*y[p])
    return R
Tx=kur(x)
def kolnok(y):
    T=dict(Tx); R=kolR(y)
    for b in sira:
        if any(q in b for q in("clav","shoulder","arm","wrist","finger","metac")): e=E[b]; q=R.get(b,np.eye(3)); m=np.eye(4); m[:3,:3]=T[e][:3,:3]@q; m[:3,3]=T[e][:3,:3]@h0[bi[b]]+T[e][:3,3]-m[:3,:3]@h0[bi[b]]; T[b]=m
    n={}; tl=G["tail"].astype(float)
    for s in "LR": n["dir"+s]=ap(T,"lowerarm01."+s,h0[bi["lowerarm01."+s]]); n["bek"+s]=ap(T,"wrist."+s,h0[bi["wrist."+s]]); n["par"+s]=ap(T,"finger3-3."+s,tl[bi["finger3-3."+s]]); n["bas"+s]=ap(T,"finger1-3."+s,tl[bi["finger1-3."+s]]); n["ser"+s]=ap(T,"finger5-3."+s,tl[bi["finger5-3."+s]])
    for s in "LR": n["kok"+s]=ap(T,"finger3-1."+s,h0[bi["finger3-1."+s]])
    return n
def risk(y):
    n=kolnok(y); r=[]
    for a,q in KK.items(): r+=list((izd(n[a],k)[0]-q)/(6 if a[:3] in("bek","dir") else 5 if a[:3] in("par","ser") else 12))
    for a,z in ZK.items(): r.append((n[a][2]-z)/(.03 if a[:3]=='bek' else .03))
    for s in "LR": r+=[(n["ser"+s][2]-.012)/.03,(n['par'+s][1]-.13)/.03,(n['ser'+s][1]-.19)/.03,(n['bas'+s][1]-.10)/.03]
    r+=[y[18]/.9,y[19]/.9]
    for o in(0,9): r+=[(np.degrees(y[o+8])+(6 if o==0 else -6))/2.5,np.degrees(y[o+4])/12,(np.degrees(y[o+3])+8)/12]+list(np.degrees(y[o:o+3])/60)+list(np.degrees(y[o+5:o+8])/90)
    return np.array(r,float)
en=None
for i0 in((.5,0,0),(.6,0,.6),(.4,0,-.6)):
  for b0 in((-1.2,0,0),(-1.2,0,1.5),(-1.4,0,-1.2)):
   for pb in(-.5,.5):
    y0=np.r_[i0,0,0,b0,0,np.array(i0)*[1,-1,-1],0,0,np.array(b0)*[1,-1,-1],0,pb,pb]; q=least_squares(risk,y0,max_nfev=150)
    if en is None or q.cost<en.cost: en=q
y=en.x; nk=kolnok(y); print("kol maliyet",en.cost.round(1)); [print(a,nk[a].round(3),(izd(nk[a],k)[0]-KK[a]).round(0) if a in KK else "") for a in nk]; print(np.degrees(y).round(0))
BUR=np.radians([float(q) for q in sys.argv[3].split(',')]) if len(sys.argv)>3 else np.zeros(2)
def poz(xx,t=1.):   # kalçadaki dönüş uyluk boyunca dağılır: kök az döner, dize doğru tamamlanır
    TW={}; R={"root":rv([xx[0],xx[25],xx[26]])}; [R.__setitem__(b,rv([xx[1]/5,xx[27]/5,xx[28]/5])) for b in SP]
    for s,o,bu in(("L",9,BUR[0]),("R",17,BUR[1])):
        ek=h0[bi["lowerleg01."+s]]-h0[bi["upperleg01."+s]]; ek=-ek/np.linalg.norm(ek); tw=rv(ek*bu*t)
        R["upperleg01."+s]=rv(xx[o:o+3]); TW[s]=tw; R["lowerleg01."+s]=rv([xx[o+3],0,xx[o+4]]); R["foot."+s]=rv(xx[o+5:o+8])
    R.update(kolR(y*t)); T=fk(R,xx[2:5])
    for s in "LR": # yalnız uyluk kökü kendi ekseninde döner, diz yerinde kalır
        b="upperleg01."+s; m=T[b].copy(); h=h0[bi[b]]; q=ap(T,b,h); m[:3,:3]=m[:3,:3]@TW[s]; m[:3,3]=q-m[:3,:3]@h; T[b]=m
    return np.stack([T[b] for b in B])
# ara duruşlar: dinlenmeden oturuşa, dönüş vektörleri adım adım (et hesabı sıcak başlasın)
xs=x.copy(); xr=np.zeros_like(x); xr[2:5]=h0[0]; xr[5:9]=x[5:9]; Q=[]; N=14
def egik(t):
    y=xr+(xs-xr)*t; return y
for t in np.linspace(0,1,N): Q.append(poz(egik(t),t))
np.savez(sys.argv[2],y=y,M=np.array(Q),P=np.linspace(0,1,N),x=x,kam=x[5:9])
# iskelet üstü örtüşme
import cv2
im=cv2.imread("v6_0.png"); M=Q[-1]; X=(np.einsum('vb,bij->vij',WW,M)@np.c_[V,np.ones(len(V))][:,:,None])[:,:3,0]; q=izd(X,k); kol=np.ones(len(V),bool)
for f_ in G["faces"]:
    if kol[f_].all(): cv2.polylines(im,[np.round(q[f_]*8).astype(int)],True,(0,220,255),1,cv2.LINE_AA,3)
cv2.imwrite(sys.argv[2][:-4]+"_poz.png",im)
