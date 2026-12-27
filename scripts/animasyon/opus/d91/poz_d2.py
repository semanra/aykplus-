"""90/90 kalça geçişi: kemik dönüşümleri doğrudan. poz_doksan.py govde.npz çıktı yön(+1/-1)"""
import numpy as np,sys
from numpy.linalg import norm
D=np.load(sys.argv[1],allow_pickle=True); V=D["co"].astype(float); W=D["W"]/D["W"].sum(1,keepdims=True); W=W.astype(float)
B=list(D["bones"]); ix={b:i for i,b in enumerate(B)}; hd=D["head"].astype(float); tl=D["tail"].astype(float)
# üst kemik: en yakın kuyruk yerine açık liste
def ust(b):
    s=b[-2:] if b[-2:] in(".L",".R") else ""; k=b[:-2] if s else b
    if b=="root": return None
    if k in("pelvis","spine05"): return "root"
    z={"upperleg01":"pelvis","upperleg02":"upperleg01","lowerleg01":"upperleg02","lowerleg02":"lowerleg01","foot":"lowerleg02","clavicle":"spine01","shoulder01":"clavicle","upperarm01":"shoulder01","upperarm02":"upperarm01","lowerarm01":"upperarm02","lowerarm02":"lowerarm01","wrist":"lowerarm02","breast":"spine02"}
    if k in z: return z[k]+(s if not z[k].startswith("spine") else "")
    if k.startswith("spine0"): return "spine0%d"%(int(k[-1])+1)
    if k=="neck01": return "spine01"
    if k in("neck02","neck03"): return "neck0%d"%(int(k[-1])-1)
    if k=="head": return "neck03"
    if k.startswith("toe"): return ("foot" if k.endswith("-1") else k[:-1]+str(int(k[-1])-1))+s
    if k.startswith("metacarpal"): return "wrist"+s
    if k.startswith("finger"):
        i,j=k[6:].split("-"); return ("finger%s-%d"%(i,int(j)-1) if j!="1" else ("wrist" if i=="1" else "metacarpal%d"%(int(i)-1)))+s
    return "head"
UST={b:ust(b) for b in B}; SIRA=[]
def ekle(b):
    if b in SIRA: return
    if UST[b]: ekle(UST[b])
    SIRA.append(b)
[ekle(b) for b in B]
n1=lambda v:v/(norm(v)+1e-12); dik=lambda v,a:n1(v-a*(v@a))
def Rot(ek,deg):
    a=np.radians(deg); x,y,z=n1(np.array(ek,float)); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def cerceve(a,f): a=n1(a); f=dik(f,a); return np.stack([a,f,np.cross(a,f)],1)
def yer(R,p0,p1): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p1-R@p0; return M
uy=lambda M,p:M[:3,:3]@p+M[:3,3]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def iki_kemik(h,a,L1,L2,kutup):
    d=a-h; u=norm(d); u2=min(u,(L1+L2)*.9985); d=n1(d); a=h+d*u2; c=(L1*L1-L2*L2+u2*u2)/(2*u2); r=np.sqrt(max(L1*L1-c*c,0)); return h+d*c+dik(kutup,d)*r,a
def rslerp(R0,R1,t):
    Q=R0.T@R1; c=np.clip((np.trace(Q)-1)/2,-1,1); th=np.arccos(c)
    if th<1e-6: return R0
    ek=np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]]); return R0@Rot(ek,np.degrees(th)*t)
def altmin(M,ad,s):
    k=[ix[b] for b in B if b.endswith("."+s) and b.startswith(ad)]; al=W[:,k].sum(1)>.6; P=np.zeros((al.sum(),3)); w=W[al][:,k]; w=w/w.sum(1,keepdims=True); h=np.c_[V[al],np.ones(al.sum())]
    for j,kk in enumerate(k): P+=w[:,j:j+1]*(h@M[B[kk]][:3].T)
    return P[:,2].min()
import os
LEAN=float(os.environ.get('LEAN','21')); _dz=np.load('dz.npz') if os.path.exists('dz.npz') else None; DZ=lambda x:0. if _dz is None else float(np.interp(x,_dz['s'],_dz['z']))
_hz=np.load('hz.npz') if os.path.exists('hz.npz') else None
HKf=lambda s:.098 if _hz is None else float(np.interp(abs(s),_hz['s'],_hz['z']))
H0=(hd[ix["upperleg01.L"]]+hd[ix["upperleg01.R"]])/2
def poz(q,s,sp=None,sr=None,sh=None,sb=None):
    """q: ayakta(0) -> oturuş(1). s: -1..1 dizlerin yönü (+ = kendi solu, +x)"""
    sp=s if sp is None else sp; sr=s if sr is None else sr; sh=s if sh is None else sh; sb=sb or dict(L=s,R=s); ov={}; M={}; orta=1-sp*sp
    yp=float(os.environ.get('LEG','24'))*sp*q; yr=float(os.environ.get('GOG','13'))*sr*q; yh=27*sh*q; lean=-(LEAN+5*orta)*q
    hip=np.array([.012*sp*q,.0,1.011*(1-q)+(HKf(s)+DZ(sp))*q]); hip[1]=.12*np.sin(np.pi*q)
    Rp=Rot([0,1,0],float(os.environ.get('YAT','2.5'))*sp*q)@Rot([0,0,1],yp*.3)@Rot([1,0,0],lean)@Rot([0,0,1],yp*.7)
    ov["root"]=yer(Rp,H0,hip)
    eg=1.5*orta+float(os.environ.get('FLEX','0')); om=dict(spine05=(2.5+eg,.24,-1.),spine04=(2.5+eg,.24,-1.),spine03=(1.5+eg,.22,-1.),spine02=(.0+eg,.18,-1.),spine01=(-1.5,.12,-1.),neck01=(7,.34,1),neck02=(8,.33,1),neck03=(8,.33,1))
    ayak0={"L":np.array([.39,-.53,.077]),"R":np.array([-.39,-.53,.077])}
    for sd,sg in(("L",1),("R",-1)):
        s1=sb[sd]; as_=abs(s1); on=(sg*s1>0)
        A0=hd[ix["foot."+sd]]; hedef=ayak0[sd].copy()
        hedef[:2]+=as_*(np.array([-sg*.05,-.05]) if on else np.array([sg*.07,.07]))
        ayak0[sd]=hd[ix["foot."+sd]]*(1-q)+hedef*q
    def kur():
        M.clear()
        for b in SIRA:
            p=UST[b]
            if b in ov: M[b]=ov[b]; continue
            Mp=M[p] if p else np.eye(4)
            if b in om:
                d,y,ro=om[b]; bo=b.startswith("neck"); R=Mp[:3,:3]@Rot([0,0,1],y*((yh-yr) if bo else (yr-yp)))@Rot([1,0,0],d*q)@Rot([0,1,0],(-.8*sh if bo else float(os.environ.get('YAT2','.6'))*sr*ro)*q); M[b]=yer(R,hd[ix[b]],uy(Mp,hd[ix[b]]))
            elif b.startswith("clavicle"): sg_=1 if b.endswith("L") else -1; R=Mp[:3,:3]@Rot([0,1,0],sg_*(7.+7.*max(0,-sg_*sr))*q)@Rot([0,0,1],sg_*3.*q); M[b]=yer(R,hd[ix[b]],uy(Mp,hd[ix[b]]))
            else: M[b]=Mp
    kur()
    for sd,sg in(("L",1),("R",-1)):
        n=lambda k:ix[k+"."+sd]; h0,k0,a0=hd[n("upperleg01")],hd[n("lowerleg01")],hd[n("foot")]; s1=sb[sd]; as_=abs(s1); g=np.sign(s1) if s1 else 1.; L1,L2=norm(k0-h0),norm(a0-k0)
        h=uy(M["root"],h0); ank=ayak0[sd].copy(); on=(sg*s1>0); dz=0
        for _ in range(3):
            a=ank+np.array([0,0,dz]); fi=np.radians((91 if on else 99)*as_)
            d=n1(a-h); yuk=dik(np.array([0,-.05*(1-q)-1e-3,1.]) if q>.3 else np.array([0,-1.,.4]),d); yan=np.cross(yuk,d); yan=yan*np.sign(yan[0]*g if abs(yan[0])>1e-6 else 1)
            kutup=yuk*np.cos(fi)+yan*np.sin(fi)+np.array([sg*.10,0,0])*(1-as_)
            k,a=iki_kemik(h,a,L1,L2,kutup)
            Rf=cerceve(k-h,-(a-k)) @ cerceve(k0-h0,np.array([0,-1.,0])).T if norm(np.cross(n1(k-h),n1(a-k)))>.02 else cerceve(k-h,np.array([0,-1.,0]))@cerceve(k0-h0,np.array([0,-1.,0])).T
            Rs=cerceve(a-k,(k-h)) @ cerceve(a0-k0,np.array([0,-1.,0])).T if norm(np.cross(n1(k-h),n1(a-k)))>.02 else cerceve(a-k,np.array([0,-1.,0]))@cerceve(a0-k0,np.array([0,-1.,0])).T
            for b,R,p0,p1 in(("upperleg01",Rf,h0,h),("upperleg02",Rf,h0,h),("lowerleg01",Rs,k0,k),("lowerleg02",Rs,k0,k)): ov[b+"."+sd]=yer(R,p0,p1)
            duz=Rot([0,0,1],sg*24*q); Ra=rslerp(duz,Rs@Rot([1,0,0],38 if on else 24)@Rot([0,1,0],sg*(6 if on else -3)),sm(.12,.95,as_)); ov["foot."+sd]=yer(Ra,a0,a); kur()
            dz-=altmin(M,("foot","toe"),sd)-.001
        if __name__=="__main__" and q==1 and abs(s) in(0,1): print(f"s={s:+.0f} {sd} diz z={k[2]*1000:.0f}mm diz=({k[0]:.2f},{k[1]:.2f}) bilek=({a[0]:.2f},{a[1]:.2f},{a[2]:.2f}) diz açısı={180-np.degrees(np.arccos(n1(h-k)@n1(a-k))):.0f}")
        # kol
        o0,e0,w0=hd[n("upperarm01")],hd[n("lowerarm01")],hd[n("wrist")]; L1,L2=1.14*norm(e0-o0),1.14*norm(w0-e0); a1,a2=n1(e0-o0),n1(w0-e0); o=uy(M["shoulder01."+sd],o0)
        f3=hd[n("finger3-1")]; D0=n1(f3-w0); cr=hd[n("finger2-1")]-hd[n("finger5-1")]; N0=dik(np.cross(D0,cr),D0); N0*=-sg*np.sign(N0[0])
        qk=sm(.35,1,q); wdun=uy(M["shoulder01."+sd],w0); wh=np.array([sg*float(os.environ.get('EX','.27')),float(os.environ.get('EY','.31')),.05]); dz2=0
        Dh=n1(np.array([sg*.82,.57,0])); Fr=np.stack([D0,N0,np.cross(D0,N0)],1); Ft=np.stack([Dh,np.array([0,0,-1.]),np.cross(Dh,[0,0,-1.])],1)
        for _ in range(3):
            wt=wdun*(1-qk)+(wh+np.array([0,0,dz2]))*qk
            r0=cerceve(e0-o0,w0-e0); kt=n1((M["shoulder01."+sd][:3,:3]@-r0[:,1])*(1-qk)+np.array([sg*.25,1.,0])*qk); e,wr=iki_kemik(o,wt,L1,L2,kt)
            Ro=cerceve(e-o,-kt)@r0.T; Re=cerceve(wr-e,-kt)@cerceve(w0-e0,-(e0-o0)*0+r0[:,1]).T
            for b,R,p0,p1 in(("upperarm01",Ro@(np.eye(3)+.14*np.outer(a1,a1)),o0,o),("upperarm02",Ro@(np.eye(3)+.14*np.outer(a1,a1)),o0,o),("lowerarm01",Re@(np.eye(3)+.14*np.outer(a2,a2)),e0,e),("lowerarm02",Re@(np.eye(3)+.14*np.outer(a2,a2)),e0,e)): ov[b+"."+sd]=yer(R,p0,p1)
            Rw=rslerp(Re,Rot(np.cross([0,0,1.],Dh),-float(os.environ.get('ELP','7')))@Ft@Fr.T,qk); ov["wrist."+sd]=yer(1.05*Rw,w0,wr); kur()
            # parmaklar: yere yatık, hafif açık
            for i in range(1,6):
                aci=sg*{1:-46,2:-9,3:-1,4:7,5:16}[i]   # yelpaze: başparmak ayrık
                for j in(1,2,3):
                    b="finger%d-%d.%s"%(i,j,sd); y1=Rw@n1(tl[ix[b]]-hd[ix[b]]); yk=Rot([0,0,1],aci+(sg*(7*(j-1)) if i==1 else 0))@Dh; egim={1:.13,2:-.05,3:-.26}[j] if i>1 else {1:-.20,2:-.13,3:-.06}[j]
                    hed=n1(yk+np.array([0,0,egim])); up=np.array([0,0,1.]); R=rslerp(np.eye(3),cerceve(hed,up)@cerceve(y1,(Rw@-N0) if i>1 else n1((Rw@-N0)*.55+(Rw@np.cross(N0,D0))*sg*-.83*0+(Rw@-N0)*.45)).T,qk)@Rw
                    ov[b]=yer(1.05*R,hd[ix[b]],uy(M[UST[b]],hd[ix[b]])); kur()
            dz2-=(altmin(M,("wrist","finger","meta"),sd)+float(os.environ.get("GOM",".006")))*(1 if qk>.99 else 0)
        if __name__=="__main__" and q==1 and s==0: print(sd,"omuz",o.round(2),"bilek",wr.round(2),"istenen",wt.round(2),"kol boyu",round(L1+L2,3),"dirsek açısı",round(180-np.degrees(np.arccos(n1(o-e)@n1(wr-e)))))
    return np.array([M[b] for b in B])
E=lambda t:(lambda u:u**3*(10-15*u+6*u*u))(np.clip(t,0,1)); faz=lambda t,a,c:-1+2*E((t-a)/(c-a))
def yol(t):   # t 0..1 : dizler sağdan sola; leğen önce, bacaklar az farkla, göğüs ve baş arkadan
    lr=dict(L=faz(t,.03,.90),R=faz(t,.09,.96)); return dict(s=(lr["L"]+lr["R"])/2,sp=faz(t,.0,.84),sr=faz(t,.12,.97),sh=faz(t,.16,1.),sb=lr)
if __name__=="__main__":
    ON=9; N1=6; N2=26; P=[(t,dict(s=0.)) for t in np.linspace(0,1,ON+1)]+[(1.,dict(s=-t)) for t in np.linspace(0,1,N1+1)[1:]]+[(1.,yol(t)) for t in np.linspace(0,1,N2+1)[1:]]
    Ms=np.array([poz(q,**k) for q,k in P]); np.savez(sys.argv[2],M=Ms,P=np.linspace(-2,1,len(P)),on=ON+N1); vh=np.c_[V,np.ones(len(V))]
    kal=np.array([W[:,[ix[b] for b in B if b.startswith(("root","pelvis","upperleg01"))]].sum(1)>.6])[0]
    for k in(ON,ON+N1,ON+N1+6,ON+N1+13,ON+N1+20,len(P)-1):
        y=np.einsum('ij,jab,ib->ia',W,Ms[k][:,:3],vh); print(k,end=' ') or print("en alt mm",round(y[:,2].min()*1000),"kalça alt",round(y[kal,2].min()*1000))
