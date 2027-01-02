"""192 Cat-Cow: el omuz altında, diz kalça altında; yalnız omurga hareket eder. u=0 kedi (sırt yukarı), u=1 inek (bel çukur). Mor."""
from poz import *
ST,HK=13.,.05; EB=np.array([.200,-.225,.0235]); KARE=60; HIZ="ayni"; NO,AD=192,"30 Cat-Cow"; RENK="mor"; KAM=[74,6,4.9,.40,.02]; YAN=[90,2,4.9,.40,.02]; ON=[0,6,4.9,.40]; AYK=[110,12,2.2,.10,.62]; BOY=(480,360); ALET=[]; TUTUS="duz"; KASLAR=[{10:1.,12:.9,13:.9,11:.6},{10:.6,11:.9,13:1.,12:.6}]; YAVAS="ileri"; DUR=(10,10); GUC=lambda u:1.; MASKE_AGIR=lambda u:[1-u,u]
def poz(u):
    d=yeni(); c=1-2*u; f=(c*1.0); kz=.056; KY=.20; HY=KY-HK*max(c,0)**2; bel=(56*c+10*c*abs(c))-6
    def g(e): q=yeni(); govde(q,[0,0,1],egim=e,bel=bel,boyun=30*c-8-4*max(c,0)**2); kusak(q,yukari=0,geri=-7*c,one=6*c); q["sirt"]=max(c,0)**2*ST; T=kur(q); H=T["pelvis"][0]@HC["L"]+T["pelvis"][1]; q["pt"]=q["pt"]+np.array([0,HY-H[1],kz+np.sqrt(LU*LU-(HY-KY)**2)-.001-H[2]]); return q
    L8=np.sqrt(LA*LA+LO*LO+2*LA*LO*np.cos(rd(7))); e=coz1(lambda e:no(omuz(g(e),"L")-EB)-L8,-10,140,24); d=g(e); d["_bilgi"]=dict(e=round(float(e),1))
    for s in "LR": k=k_[s]; R=ters_ayak(s,172); W=np.array([.105*k,KY+np.sqrt(LK*LK-(ayak_alt(s,R)-kz)**2),ayak_alt(s,R)+.0005]); bacak(d,s,W,np.array([0,-.2,-1.]),R)
    for s in "LR": k=k_[s]; el_bas(d,s,.20,-.225,[.06*k,-1,0],[.15*k,1.,0.])
    return d,{}
