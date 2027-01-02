"""54 Barbell Curl: avuç öne, el omuz genişliğinde; dirsek gövde yanında sabit, yalnız ön kol döner."""
from poz import *
NO,AD=54,"06 Barbell Curl"; KAM=[56,5,5.3,.90]; ALET=[("bar","bar",dict(pr=.135,px=.56))]; BAR_KG=25; KAS={5:1.,6:1.,8:.55,9:.35}; EX=.240; PX=-.3; YAVAS="geri"
def poz(u):
    d=yeni(); dik(d); kusak(d,yukari=-1,geri=3); f=30.5+108.5*u; ust=3+7*gec(.5,1,u); S=omuz(d,"L"); E_=S+LA*un([.06,-np.sin(rd(ust)),-np.cos(rd(ust))]); r=np.sqrt(LO*LO+.095**2+2*LO*.095*.97-(EX-E_[0])**2); b=np.array([0,*(E_+r*sagital(f))[1:]])
    for i in range(5):
        for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[k,0,0],sagital(f+6),[PX*k*u+.02*k,.9,-.35*(1-u)-.75*u],ince=i>=3)
        h=d; T=kur(d); En=T["ust"+"L"][0]@EL["L"]+T["ustL"][1]; b=b+[0,*(.8*(E_-En)[1:]*(i<4))]
    d["_bilgi"]=dict(dirsek=En.round(3),hedef=E_.round(3)); return d,{"bar":M4(t=b)}
