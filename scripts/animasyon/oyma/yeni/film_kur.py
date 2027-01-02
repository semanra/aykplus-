"""film_kur.py NO "anahtar u" [N=44] [yalnız u,u,..] : kuklalı film işi y/h/NO/f/is.json + veri.npz + kas maskesi. Yavaş yön N kare, hızlı yön her ikinci kare; iki uçta kısa duraklama."""
import sys,os,json,importlib,numpy as np,time; sys.path[:0]=["h"]; from poz import *; import kukla as KK
no_=sys.argv[1]; US=[float(x) for x in sys.argv[2].split(",")]; N=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3]!="-" else None; YAL=[float(x) for x in sys.argv[4].split(",")] if len(sys.argv)>4 else None; H=importlib.import_module("h"+no_); N=N or getattr(H,"KARE",44); d_=f"y/h/{no_}"; cik=f"{d_}/"+("f" if not YAL else "t"); os.makedirs(cik,exist_ok=True); BA=np.load("BA_ayakta.npz")["V"].astype(float)
def agir(u):      # kilit pozlar arasında yumuşak (Catmull-Rom) karışım; uçta doğrusal
    U=US; n=len(U)
    if n==1: return [1.]
    j=min(max(int(np.searchsorted(U,u,"right"))-1,0),n-2); h=U[j+1]-U[j]; t=np.clip((u-U[j])/h,0,1); w=np.zeros(n); h0,h1,g0,g1=2*t**3-3*t*t+1,-2*t**3+3*t*t,(t**3-2*t*t+t)*h,(t**3-t*t)*h; w[j]+=h0; w[j+1]+=h1
    for g,q in((g0,j),(g1,j+1)):
        a,b=max(q-1,0),min(q+1,n-1)
        if 0<q<n-1: w[b]+=g/(U[b]-U[a]); w[a]-=g/(U[b]-U[a])
        elif q==0: w[1]+=g/(U[1]-U[0]); w[0]-=g/(U[1]-U[0])
        else: w[n-1]+=g/(U[n-1]-U[n-2]); w[n-2]-=g/(U[n-1]-U[n-2])
    return w.tolist()
def maske():
    import siddet as S; L=getattr(H,"KASLAR",None) or [H.KAS]; o=[]
    for j,K in enumerate(L):
        t={}
        for k,v in K.items():
            ks=(k,) if isinstance(k,int) else k
            if isinstance(k,tuple): t[k]=v
            else: t[k,1]=v; t[k,-1]=v
        A=S.bitir(getattr(H,"MASKE",lambda a,S:a)(S.alan(t),S)); np.save(f"{d_}/m{j}.npy",A); o.append(f"{d_}/m{j}.npy")
    return o
KAP=KK.Kukla(np.arange(0,2397665,400)); NOK=[]
def alet_nok(tip,p):      # aletin dış noktaları (yerel)
    ci=lambda x,r:[[x,r*np.cos(a),r*np.sin(a)] for a in np.linspace(0,2*np.pi,24,endpoint=False)]; kt=lambda a,b:[[x,y,z] for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]
    if tip=="bar": px=p.get("px",.6); return sum([ci(k*(px+.25),.025)+ci(k*px,p.get("pr",.185))+ci(k*(px+.046),p.get("pr",.185)) for k in(1,-1)],[])
    if tip=="dambil": e=p.get("tut",.066)+p.get("boy",.062); return ci(e,p.get("r",.052))+ci(-e,p.get("r",.052))
    if tip=="sehpa": a=rd(p.get("acik",0)); s=p.get("sirt",.8); g=p.get("en",.145); h=p.get("yuk",.43); return kt((-g,-p.get("otur",.38),-h),(g,0,0))+kt((-.24,-p.get("otur",.38)+.04,-h),(.24,max(.29,s-.09 if a<.1 else 0),-h))+[[x,s*np.cos(a),s*np.sin(a)] for x in(-g,g)]
    if tip=="barfiks": w=p.get("en",.75); return kt((-w-.035,-.42,-p["h"]),(w+.035,.42,-p["h"]+.05))+ci(w,.03)+ci(-w,.03)
    if tip=="duvar": w=p.get("en",.7); return kt((-w,0,0),(w,.05,p.get("yuk",2.)))
    if tip=="kutu": return kt(p["a"],p["b"])
    return []
def bas_ekle(): NOK.extend(v_["bV"][::20] for v_ in V)      # baş ayrı nesne: çerçeveye o da katılır
def kadraj():      # bütün karelerde figür ve alet tam görünsün: kamera yerinde, çerçeve daralır ya da genişler
    X=np.concatenate(NOK); q=H.KAM; A,e=rd(q[0]),rd(q[1]); T=np.array([q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3]]); C=T+q[2]*np.array([np.sin(A)*np.cos(e),-np.cos(A)*np.cos(e),np.sin(e)]); f=un(T-C); r=un(np.cross(f,[0,0,1.])); u=np.cross(r,f); Q=X-C; M=2000; F=85/36*M; x=M/2+F*(Q@r)/(Q@f); y=M/2-F*(Q@u)/(Q@f); x0,x1,y0,y1=x.min(),x.max(),y.min(),y.max(); w,h=x1-x0,y1-y0; o=h/w; bo=getattr(H,"FBO",None) or ([1080,810] if o<.66 else [1080,1080] if o<.86 else [1080,1350]); W=max(w/.90,h/.895*bo[0]/bo[1]); Hh=W*bo[1]/bo[0]; cx=(x0+x1)/2; alt=y1+.062*Hh if h/.895>=Hh*.99 else (y0+y1)/2+Hh/2+.012*Hh; print("kadraj",bo,"gövde/alet oranı",round(o,2),"doluluk",round(w/W,2),round(h/Hh,2)); return bo,[cx-W/2,alt-Hh,cx+W/2,alt,M,M]
guc=getattr(H,"GUC",lambda u:.50+.50*u**.7); IK=getattr(H,"IKI",False); NI,ND=18,4      # sıralı kol: kalkış 18, tepe 4, iniş 26, altta 4 kare; sonra öbür kol
ease=lambda t:.5-.5*np.cos(np.pi*t); u_=YAL or [ease(i/N) for i in range(N+1)]
if IK and not YAL: tek=[ease(i/NI) for i in range(NI)]+[1.]*ND+[ease(1-i/26) for i in range(26)]+[0.]*ND; uu=[(a,0.) for a in tek]+[(0.,a) for a in tek]; u_=[max(a) for a in uu]
elif IK: uu=[(a,0.) for a in YAL]
nf=getattr(H,"NEFES",0) if not YAL else 0; u_=list(u_)+[1+.05*(1-np.cos(np.pi*(i+1)/nf)) for i in range(nf)]; V=[]; KR=[]; agr=getattr(H,"MASKE_AGIR",lambda u:[1.])
for i,u in enumerate(u_):
    d,A=H.poz2(*uu[i]) if IK else H.poz(u); v=KK.poz_veri(d); NOK.append(KAP.bas(v)[0]); NOK+=[np.array(alet_nok(t_,p_))@np.asarray(A[a_])[:3,:3].T+np.asarray(A[a_])[:3,3] for a_,t_,p_ in H.ALET if len(alet_nok(t_,p_))]; v["bV"]=gov(kur(d)["_d"],BA,1.75+dz).astype("f4"); V.append(v); KR.append(dict(i=i,uv=list(uu[i]) if IK else None,ad=f"{i:03d}",u=float(u),w=agir(uu[i][0] if IK else u),wR=agir(uu[i][1] if IK else u),mw=[.30+.70*q**.7 for q in uu[i]] if IK else [float(guc(u)*a) for a in agr(u)],alet={a:M.tolist() for a,M in A.items()}))
np.savez(f"{cik}/veri.npz",**{a:np.stack([np.asarray(v[a],"f4" if a=="bV" else "f8") for v in V]) for a in V[0]})
KN_=KR[N+1:] if nf else []; KR_=KR; KR=KR[:N+1] if nf else KR; yav=getattr(H,"YAVAS","ileri"); a=[[k["ad"],1,1] for k in KR]; n=len(a); ters=[[k["ad"],1,1] for k in KR[::-1]]; u1,u2=getattr(H,"DUR",(7,7)); hizli=(lambda L:L[1:]) if getattr(H,"HIZ","")=="ayni" else (lambda L:L[2:-1:2]+[L[-1]])
ile,ger=(a,hizli(ters)) if yav=="ileri" else (hizli(a),ters); bas=[[a[0][0],1,u1]]; son=[[a[-1][0],1,u2]]+[[k["ad"],1,1] for k in KN_]+([[KN_[-1]["ad"],1,2]] if nf else [])+[[k["ad"],1,1] for k in KN_[::-1]]+[[a[-1][0],1,2]]*bool(nf); sira=bas+ile[1 if yav=="ileri" else 0:-1]+son+ger[0 if yav=="ileri" else 1:-1]+[[a[0][0],1,2]]
if IK: sira=[[k["ad"],1,1] for k in KR]
bas_ekle(); bo_,ke_=kadraj(); tu=getattr(H,"TUTUS","kapali"); J=dict(kesit=ke_,ilk="A_ayakta.npz",bas="BA_ayakta.npz",kam=H.KAM,bo=bo_,cik=cik,veri=f"{cik}/veri.npz",fark=[f"{d_}/d_{i}.npz" for i in range(len(US))],maskeler=maske() if not os.environ.get("MASKESIZ") else [f"{d_}/m{j}.npy" for j in range(len(getattr(H,'KASLAR',[1])))],el=None if tu=="acik" else f"y/el_{tu}.npz",ALET=H.ALET,kareler=KR_,sira=sira,gen=getattr(H,"GENLIK",1300),fps=24); json.dump(J,open(f"{cik}/is.json","w")); print(cik,len(KR),"kare, film",sum(s[2] for s in sira)/24,"sn")
