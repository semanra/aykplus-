"""poz.py : poz verme yardımcıları (kukla düzeni). Ayak yere basar ve yerinde kalır, bacak ve kol ters çözümle gelir, el aleti kavrar. Açılar derece, uzunluk metre; ön -y, sol +x, yer z=0."""
import numpy as np,copy; from kemikler import *; import eller
TB=dict(np.load("taban.npz")); _D=np.load("y/el_duz.npz"); [TB.__setitem__("el"+s,_D["X"+s][::20].astype(float)-WR[s]) for s in "LR"]; HD=8.9      # dinlenmede ayağın kendi dışa açısı
BOGUM={s:np.array([.145*k_[s],-.128,.012]) for s in "LR"}      # parmak kökü (top) noktası
def yeni(): return copy.deepcopy(DIN)
def ayak(s,x,y,disa=5.,topuk=0.,z=0.):
    """topuk ortası (x dışa +, y) yerde; disa: parmak ucunun dışa açısı; topuk: topuğun kalkma açısı (parmak kökü yerde kalır, parmaklar düz) -> bilek yeri, ayak dönüşü, parmak açısı (radyan)"""
    k=k_[s]; Rz=ex([0,0,rd(disa-HD)*k]); A=np.array([x*k,y,0])-Rz@(TB["topuk"+s]*[1,1,0]); A[2]=AN[s][2]+z
    if abs(topuk)<1e-6: return A,Rz,0.
    A[2]-=(.0010+.000022*topuk)*min(1,topuk/5)      # kalkık topukta parmak kökü yere tam değsin (ölçüldü)
    c=A+Rz@(BOGUM[s]-AN[s]); R=Rz@ex([rd(topuk),0,0]); return c+R@(AN[s]-BOGUM[s]),R,rd(topuk)
def on_yon(disa,s): a=rd(disa); return np.array([np.sin(a)*k_[s],-np.cos(a),0])
def basan(d,s,A,R,fi,disa,ic=0.,ust=0.): bacak(d,s,A,on_yon(disa+ic,s)+np.array([0,0,float(ust)]),R); d["parmak"+s]=fi
def govde(d,pt,egim=0.,bel=0.,boyun=0.,yan=0.,don=0.): d["pt"]=np.asarray(pt,float); d["pel"]=ex([0,0,rd(don)])@ex([0,rd(yan),0])@ex([rd(egim),0,0]); d["bel"]=np.array([rd(bel),0,0]) if np.ndim(bel)==0 else rd(np.asarray(bel,float)); d["boy"]=np.array([rd(boyun),0,0]) if np.ndim(boyun)==0 else rd(np.asarray(boyun,float)); return d
def kusak(d,yukari=0.,geri=0.,one=0.,yan="LR"):      # kürek kuşağı: yukarı kaldırma, geri çekme / öne uzatma
    for s in yan: k=k_[s]; d["kus"+s]=np.array([0,rd(-yukari)*k,rd(geri-one)*k])
G_=eller.BARE
def el_ekseni(s):      # kapalı elde barın geçtiği çizgi (bileğe göre, dinlenme ekseninde) ve yönü (serçeden işarete)
    f,p,n=eller.eksen(s); D=np.load("el_bar.npz")["D"] if __import__("os").path.exists("el_bar.npz") else np.array([0,1.,0]); return f*G_[0]+n*G_[1],-un(f*D[0]+p*D[1]+n*D[2]),f,p,n
def omuz(d,s): T=kur(d); return T["kus"+s][0]@SH[s]+T["kus"+s][1]
def kavrat(d,s,B,isaret,parmak_yon,dirsek,ince=True):
    """B: elin ortasındaki tutamak noktası; isaret: tutamak boyunca işaret parmağı yönü (dünya); parmak_yon: bilekten parmağa kaba yön; dirsek: dirseğin gideceği yan. Tutamak çevresindeki dönme bilek en az bükülecek kadar ayarlanır."""
    c,D,f,p,n=el_ekseni(s); a=un(isaret); en=None
    def dene(t):
        h=np.asarray(parmak_yon,float); h=un(h-(h@a)*a); h=ex(a*t)@h; R=fr(a,h)@fr(D,f).T; W=B-R@c; q=dict(d); kol(q,s,W,np.asarray(dirsek,float),R); T=kur(q); r=lg(T["on"+s][0].T@R); fo=un(WR[s]-EL[s]); egri=np.degrees(no(r-(r@fo)*fo)); return egri+.15*abs(np.degrees(r@fo)),q,egri
    T_=np.radians(np.arange(-60,61,10)) if ince else [0.]; L=[dene(t)[0] for t in T_]; t=T_[int(np.argmin(L))]
    if ince:
        for w in(5,2.5,1.2,.6,.3,.15,.07,.03):
            t=min((t-rd(w),t,t+rd(w)),key=lambda q:dene(q)[0])
    _,q,egri=dene(t); d.update(q); d["bilek_"+s]=egri; d["t_"+s]=float(np.degrees(t)); return d
def kavrat_db(d,s,B,isaret,parmak_yon,dirsek,pay=.85):      # serbest dambıl: sap ön kola dik dönsün, bilek yana kırılmasın
    a=np.asarray(isaret,float)
    for _ in range(3): kavrat(d,s,B,a,parmak_yon,dirsek); T=kur(d); fo=un(T["on"+s][0]@(WR[s]-EL[s])); a=un(np.asarray(isaret,float)-pay*(np.asarray(isaret,float)@fo)*fo)
    return kavrat(d,s,B,a,parmak_yon,dirsek)
# --- kütle merkezi (de Leva oranları, erkek), denge
KUT=dict(bas=.0694,govde=.4346,ust=.0271,on=.0162,el=.0061,uyluk=.1416,kaval=.0433,ayak=.0137)
def agirlik_merkezi(d,yuk=(),vucut=80.):
    T=kur(d); ap=lambda b,p:T[b][0]@np.asarray(p,float)+T[b][1]; L=[(KUT["bas"],gov(T["_d"],np.array([[0,-.015,1.76+dz]]))[0]),(KUT["govde"],gov(T["_d"],np.array([[0,.0,1.27+dz]]))[0])]
    for s in "LR": mi=lambda a,b,o:a+(b-a)*o; L+=[(KUT["ust"],ap("ust"+s,mi(SH[s],EL[s],.577))),(KUT["on"],ap("on"+s,mi(EL[s],WR[s],.457))),(KUT["el"],ap("el"+s,mi(WR[s],J("finger3-1."+s),.79))),(KUT["uyluk"],ap("uyluk"+s,mi(HC[s],KC[s],.41))),(KUT["kaval"],ap("kaval"+s,mi(KC[s],AN[s],.446))),(KUT["ayak"],ap("ayak"+s,AN[s]+[0,-.05,-.03]))]
    L=[(vucut*a,b) for a,b in L]+[(float(a),np.asarray(b,float)) for a,b in yuk]; return sum(a*b for a,b in L)/sum(a for a,_ in L)
def coz1(f,a,b,n=36):      # tek bilinmeyen: f artan ya da azalan, kök
    fa=f(a)
    for _ in range(n):
        m=.5*(a+b); v=f(m)
        if (v>0)==(fa>0): a,fa=m,v
        else: b=m
    return .5*(a+b)
def yum(u): return u*u*(3-2*u)
def M4(R=I,t=(0,0,0)): M=np.eye(4); M[:3,:3]=R; M[:3,3]=t; return M
def kolla(d,s,yon,bukum,isaret,dirsek,parmak=None):
    """kol 'yon' doğrultusunda, dirsek iç bükümü 'bukum' derece; tutamak ekseni 'isaret'. -> d, tutamak noktası"""
    S=omuz(d,s); L=np.sqrt(LA*LA+LO*LO+2*LA*LO*np.cos(rd(bukum))); v=un(yon); W=S+v*L; B=W+v*.095
    for _ in range(6): kavrat(d,s,B,isaret,v if parmak is None else parmak,dirsek,ince=_>=4); Wn=aci_bilek(d,s); B=B+(W-Wn)
    return d,B
def aci_bilek(d,s): T=kur(d); return T["el"+s][0]@WR[s]+T["el"+s][1]
def tutamak(d,s):      # elin tuttuğu aletin 4x4'ü: yerel x = işaret parmağı yönü
    T=kur(d); c,D,f,p,n=el_ekseni(s); R=T["el"+s][0]; x=R@D; y=R@f; y=un(y-(y@x)*x); return M4(np.stack([x,y,np.cross(x,y)],1),aci_bilek(d,s)+R@c)
def duz_el(s,ileri):      # yere basan avuç: parmaklar 'ileri', avuç yere
    f,p,n=eller.eksen(s); return don2(f,n,un(ileri),[0,0,-1])@_D["Rd"+s]
def el_bas(d,s,x,y,ileri,dirsek,z=0.):      # avuç yerde, bilek merkezi (x,y) üstünde
    R=duz_el(s,ileri); W=np.array([x*k_[s],y,z-float((TB["el"+s]@R.T)[:,2].min())]); return kol(d,s,W,np.asarray(dirsek,float),R)
def gec(a,b,t): return yum(np.clip((t-a)/(b-a),0,1))
def dik(d,gen=.100,disa=7.,ic=-2.,kal=-.016,**k):      # ayakta nötr duruş: kalça genişliği, dizler kilitsiz
    F={s:ayak(s,gen,0,disa) for s in "LR"}; A=F["L"][0]; govde(d,[0,A[1]+kal,HC["L"][2]-.0030],**k)
    for s in "LR": basan(d,s,*F[s],disa,ic=ic)
    return F
def bukul(d,s,ust,on,isaret,tekrar=7):
    """dirsek kıvırma: üst kol 'ust', ön kol 'on' yönünde; tutamak ekseni 'isaret' -> tutamak noktası"""
    S=omuz(d,s); E_=S+un(ust)*LA; W=E_+un(on)*LO; B=W+un(on)*.092; p=E_-.5*(S+W); p=p if no(p)>1e-3 else np.array([0,1.,0])
    for i in range(tekrar): kavrat(d,s,B,isaret,on,p,ince=i>=tekrar-2); B=B+(W-aci_bilek(d,s))
    return B
def sagital(f,x=0.): a=rd(f); return np.array([x,-np.sin(a),-np.cos(a)])      # aşağıdan öne/yukarı f derece
def mentese(gen,disa,e,diz,kusk,bel=2.,boy=-26.,yuk=None,hed=-.055,u=1.):
    """kalça menteşesi: gövde eğimi e, diz bükümü sabit; kaval açısı ortak ağırlık merkezi ayak ortasında kalacak kadar. yuk(q) -> [(kg, yer)]"""
    F={s:ayak(s,gen,.0,disa) for s in "LR"}; A=F["L"][0]; r=on_yon(disa,"L")
    def kur_(kap):
        Kn=A+LK*(np.sin(rd(kap))*r+np.cos(rd(kap))*np.array([0,0,1])); t=rd(kap-diz); H=Kn+LU*np.array([0,-np.sin(t),np.cos(t)]); q=yeni(); govde(q,[0,H[1],H[2]],egim=e,bel=bel,boyun=boy); kusak(q,**kusk); [basan(q,s,*F[s],disa) for s in "LR"]; return q
    return kur_(coz1(lambda k:(lambda q:agirlik_merkezi(q,yuk(q) if yuk else ())[1]-(A[1]+hed))(kur_(k)),-16,24,16))
_CEK={}
def cekis(u,gen,disa,EX,by,bz0,diz0,e_son,one,ic,isaret,geri=6.,ust_geri=-.12,kisa=0.):
    """yerden çekiş: bar tam dikey gider ve her fazda bacağa 1,5 mm yakındır; kol düz. Diz ve gövde açısı fazın düzgün eğrisi, gövdenin ileri-geri yeri bara değme koşulundan çözülür -> d, bar"""
    from scipy.interpolate import PchipInterpolator as Pc; import kukla as KK
    F={s:ayak(s,gen,0,disa) for s in "LR"}; L=LA+LO-.0012+.0925-kisa; dizu=lambda v:7+(diz0-7)*(1-v)**1.25
    def kur_(e,bz,o):
        q=yeni(); govde(q,[0,0,1.],egim=e,bel=1.5*e/60,boyun=-.42*e); kusak(q,yukari=-3,geri=geri); S=omuz(q,"L"); dx=EX-S[0]; h=np.sqrt(L*L-dx*dx-o*o); q["pt"]=np.array([0,by-o-S[1],1.+bz+h-S[2]]); return q
    def diz(q): T=kur(q); H=T["pelvis"][0]@HC["L"]+T["pelvis"][1]; D=no(H-F["L"][0]); c=(LU*LU+LK*LK-D*D)/(2*LU*LK); return 180-np.degrees(np.arccos(np.clip(c,-1,1)))-(max(0,D-(LU+LK))*4000)
    def bz_(e,o,v): return coz1(lambda z:diz(kur_(e,z,o))-dizu(v),bz0-.05,1.05,26)
    def e_(o): return coz1(lambda e:diz(kur_(e,bz0,o))-diz0,20,88,24)
    def tam(e,bz,o): q=kur_(e,bz,o); [basan(q,s,*F[s],disa,ic=ic) for s in "LR"]; return q
    anah=(gen,disa,EX,by,bz0,diz0,e_son,one,geri,ust_geri,kisa)
    if anah not in _CEK:
        K_=_CEK.setdefault("K",KK.Kukla(np.arange(0,2397665,23))); el=K_.W[:,10:14].sum(1)>.05; r=.0135
        def acik(q,bz): O=K_.bas(KK.poz_veri(q))[0][~el]; z=O[:,2]-bz; m=(abs(z)<r)&(abs(O[:,0])<.55); return (O[m,1]-np.sqrt(r*r-z[m]**2)).min()-by-.0015
        X=[0,.12,.25,.38,.5,.62,.74,.86,1.]; o0=coz1(lambda o:(lambda e:acik(tam(e,bz0,o),bz0))(e_(o)),-.12,.16,14); e0=e_(o0); eg=Pc([0,.3,.55,1],[e0,e0*1.01,e0*.84,e_son]); oo=[o0]
        for v in X[1:]: oo.append(coz1(lambda o:(lambda b:acik(tam(float(eg(v)),b,o),b))(bz_(float(eg(v)),o,v)),-.26,.16,13))
        _CEK[anah]=(eg,Pc(X,oo))
    eg,of=_CEK[anah]; e=float(eg(u)); o=float(of(u)); bz=bz0 if u<1e-6 else bz_(e,o,u); q=tam(e,bz,o); b=np.array([0,by,bz])
    for s in "LR": k=k_[s]; B=b+[EX*k,0,0]; kavrat(q,s,B,[isaret*k,0,0],un(B-omuz(q,s)),[.35*k,.9,-.1])
    q["_bilgi"]=dict(egim=round(e,1),omuz_one=round(o,3),bar=b.round(3)); return q,b
def yuz(c,n,u,lu,w,lw,kal=.07): return dict(c=np.asarray(c,float),n=un(n),u=un(u),lu=lu,w=un(w),lw=lw,kal=kal)      # temas yüzü: merkez, dış normal, iki eksen ve yarı boylar, kalınlık
def sehpa_yuz(M,acik=0.,sirt=.80,otur=.38,en=.145):
    R,t=M[:3,:3],M[:3,3]; a=rd(acik); y=np.array([0,np.cos(a),np.sin(a)]); n=np.array([0,-np.sin(a),np.cos(a)]); ex_=np.array([1.,0,0]); return [yuz(t+R@(y*sirt/2),R@n,R@y,sirt/2+.004,R@ex_,en),yuz(t+R@np.array([0,-otur/2,0]),R@np.array([0,0,1.]),R@np.array([0,1.,0]),otur/2+.004,R@ex_,en)]
def ters_ayak(s,yat=168.): return ex([rd(yat),0,0])@ex([0,0,rd(HD)*-k_[s]])      # ayak sırtı yerde, parmak geriye
def ayak_alt(s,R): return -float((TB["ay"+s]@R.T)[:,2].min())
