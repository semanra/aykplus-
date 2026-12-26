"""90/90 kalça geçişi: kemik dönüşümleri doğrudan. poz_doksan.py govde.npz çıktı yön(+1/-1)"""
import numpy as np,sys
from numpy.linalg import norm
D=np.load(sys.argv[1],allow_pickle=True); YON=float(sys.argv[3]); V=D["co"].astype(float); W=D["W"]/D["W"].sum(1,keepdims=True); W=W.astype(float)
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
_hz=np.load('hz.npz') if os.path.exists('hz.npz') else None
HKf=lambda s:.098 if _hz is None else float(np.interp(abs(s),_hz['s'],_hz['z']))
H0=(hd[ix["upperleg01.L"]]+hd[ix["upperleg01.R"]])/2
def poz(q,s):
    """q: ayakta(0) -> oturuş(1). s: -1..1 dizlerin yönü (+ = kendi solu, +x)"""
    ov={}; M={}; as_=abs(s); g=np.sign(s) if s else 1.
    yaw=30*s*q; lean=-32*q
    hip=np.array([0,.0*q,1.011*(1-q)+HKf(s)*q]); hip[1]=.12*np.sin(np.pi*q)
    Rp=Rot([0,0,1],yaw*.3)@Rot([1,0,0],lean)@Rot([0,0,1],yaw*.7)
    ov["root"]=yer(Rp,H0,hip)
    om=dict(spine05=(-1,-.17),spine04=(-2,-.17),spine03=(-2,-.17),spine02=(-2,-.12),spine01=(-1,-.07),neck01=(11,-.08),neck02=(10,-.08),neck03=(9,-.06))
    ayak0={"L":np.array([.36,-.53,.077]),"R":np.array([-.36,-.53,.077])}
    for sd,sg in(("L",1),("R",-1)):
        on=(sg*s>0)  # önde kalan (dışa dönen) bacak mı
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
                d,y=om[b]; R=Mp[:3,:3]@Rot([0,0,1],y*yaw)@Rot([1,0,0],d*q); M[b]=yer(R,hd[ix[b]],uy(Mp,hd[ix[b]]))
            else: M[b]=Mp
    kur()
    for sd,sg in(("L",1),("R",-1)):
        n=lambda k:ix[k+"."+sd]; h0,k0,a0=hd[n("upperleg01")],hd[n("lowerleg01")],hd[n("foot")]; L1,L2=norm(k0-h0),norm(a0-k0)
        h=uy(M["root"],h0); ank=ayak0[sd].copy(); on=(sg*s>0); dz=0
        for _ in range(3):
            a=ank+np.array([0,0,dz]); fi=np.radians((91 if on else 99)*as_)
            d=n1(a-h); yuk=dik(np.array([0,-.05*(1-q)-1e-3,1.]) if q>.3 else np.array([0,-1.,.4]),d); yan=np.cross(yuk,d); yan=yan*np.sign(yan[0]*g if abs(yan[0])>1e-6 else 1)
            kutup=yuk*np.cos(fi)+yan*np.sin(fi)+np.array([sg*.10,0,0])*(1-as_)
            k,a=iki_kemik(h,a,L1,L2,kutup)
            Rf=cerceve(k-h,-(a-k)) @ cerceve(k0-h0,np.array([0,-1.,0])).T if norm(np.cross(n1(k-h),n1(a-k)))>.02 else cerceve(k-h,np.array([0,-1.,0]))@cerceve(k0-h0,np.array([0,-1.,0])).T
            Rs=cerceve(a-k,(k-h)) @ cerceve(a0-k0,np.array([0,-1.,0])).T if norm(np.cross(n1(k-h),n1(a-k)))>.02 else cerceve(a-k,np.array([0,-1.,0]))@cerceve(a0-k0,np.array([0,-1.,0])).T
            for b,R,p0,p1 in(("upperleg01",Rf,h0,h),("upperleg02",Rf,h0,h),("lowerleg01",Rs,k0,k),("lowerleg02",Rs,k0,k)): ov[b+"."+sd]=yer(R,p0,p1)
            duz=Rot([0,0,1],sg*22*q); Ra=rslerp(duz,Rs@Rot([1,0,0],12),sm(.12,.95,as_)); ov["foot."+sd]=yer(Ra,a0,a); kur()
            dz-=altmin(M,("foot","toe"),sd)-.001
        if __name__=="__main__" and q==1 and abs(s) in(0,1): print(f"s={s:+.0f} {sd} diz z={k[2]*1000:.0f}mm diz=({k[0]:.2f},{k[1]:.2f}) bilek=({a[0]:.2f},{a[1]:.2f},{a[2]:.2f}) diz açısı={180-np.degrees(np.arccos(n1(h-k)@n1(a-k))):.0f}")
        # kol
        o0,e0,w0=hd[n("upperarm01")],hd[n("lowerarm01")],hd[n("wrist")]; L1,L2=norm(e0-o0),norm(w0-e0); o=uy(M["shoulder01."+sd],o0)
        f3=hd[n("finger3-1")]; D0=n1(f3-w0); cr=hd[n("finger2-1")]-hd[n("finger5-1")]; N0=dik(np.cross(D0,cr),D0); N0*=-sg*np.sign(N0[0])
        qk=sm(.35,1,q); wdun=uy(M["shoulder01."+sd],w0); wh=np.array([sg*.28,.37,.05]); dz2=0
        Dh=n1(np.array([sg*.8,.6,0])); Fr=np.stack([D0,N0,np.cross(D0,N0)],1); Ft=np.stack([Dh,np.array([0,0,-1.]),np.cross(Dh,[0,0,-1.])],1)
        for _ in range(3):
            wt=wdun*(1-qk)+(wh+np.array([0,0,dz2]))*qk
            r0=cerceve(e0-o0,w0-e0); kt=n1((M["shoulder01."+sd][:3,:3]@-r0[:,1])*(1-qk)+np.array([sg*.25,1.,0])*qk); e,wr=iki_kemik(o,wt,L1,L2,kt)
            Ro=cerceve(e-o,-kt)@r0.T; Re=cerceve(wr-e,-kt)@cerceve(w0-e0,-(e0-o0)*0+r0[:,1]).T
            for b,R,p0,p1 in(("upperarm01",Ro,o0,o),("upperarm02",Ro,o0,o),("lowerarm01",Re,e0,e),("lowerarm02",Re,e0,e)): ov[b+"."+sd]=yer(R,p0,p1)
            Rw=rslerp(Re,Ft@Fr.T,qk); ov["wrist."+sd]=yer(Rw,w0,wr); kur()
            # parmaklar: yere yatık, hafif açık
            for i in range(2,6):
                for j in(1,2,3):
                    b="finger%d-%d.%s"%(i,j,sd); yon=n1(tl[ix[b]]-hd[ix[b]]); y1=Rw@yon; hed=y1.copy(); hed[2]=[0,.05,-.10,-.14][j]; hed[:2]=hed[:2]*.35+Dh[:2]*norm(hed[:2])*.65; R=rslerp(np.eye(3),cerceve(n1(hed),Rw@N0)@cerceve(y1,Rw@N0).T,qk)@Rw
                    ov[b]=yer(R,hd[ix[b]],uy(M[UST[b]],hd[ix[b]])); kur()
            dz2-=(altmin(M,("wrist","finger","meta"),sd)-.0005)*(1 if qk>.99 else 0)
        if __name__=="__main__" and q==1 and s==0: print(sd,"omuz",o.round(2),"bilek",wr.round(2),"istenen",wt.round(2),"dirsek açısı",round(180-np.degrees(np.arccos(n1(o-e)@n1(wr-e)))))
    return np.array([M[b] for b in B])
if __name__=="__main__":
    ON=9; SN=13; P=[(t,0.) for t in np.linspace(0,1,ON+1)]+[(1.,YON*t) for t in np.linspace(0,1,SN+1)[1:]]
    Ms=np.array([poz(q,s) for q,s in P]); np.savez(sys.argv[2],M=Ms,P=np.array([p[1]*1. if p[0]==1 else p[0]-2 for p in P]),on=ON)
    vh=np.c_[V,np.ones(len(V))]
    for k in(ON,len(P)-1):
        y=np.einsum('ij,jab,ib->ia',W,Ms[k][:,:3],vh); print("LBS en alt z mm",y[:,2].min()*1000, "ortası", y.mean(0).round(2))
