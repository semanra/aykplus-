"""69 Push-Up: eller ve parmak kökleri yerde sabit; baştan topuğa düz çizgi, dirsek gövdeyle 45 derece, göğüs yere ~3 cm."""
from poz import *
NO,AD=69,"04 Push-Up"; KAM=[58,9,5.4,.36,.05]; YAN=[90,2,5.4,.36,.05]; ON=[0,10,4.4,.36,0]; AYK=[130,12,2.0,.14,.95]; BOY=(480,330); ALET=[]; TUTUS="duz"
KAS={1:1.,7:.6,2:.6,16:.25,14:.25}; TY=.94; DISA=4.; GEN=.07; EX,EY=.285,-.335
def T_el(x,y):      # yere basan sol elin bileği
    q=yeni(); govde(q,[0,-.07,.28],egim=84); el_bas(q,"L",x,y,[-.06,-1,0],un([.72,.75,.25])); return aci(q)["L"]["el_bilek"]
def poz(u):
    d=yeni(); dip=u
    # ayak: parmak kökü yerde, topuk kalkık; gövde bilekten başa tek çizgi
    def kur_(be,to):
        q=yeni(); F={s:ayak(s,GEN,TY,DISA,to) for s in "LR"}; A=.5*(F["L"][0]+F["R"][0]); v=np.array([0,-np.cos(rd(be)),np.sin(rd(be))]); L=.9975*(LU+LK); H=A+v*np.sqrt(L*L-(GEN-.094)**2); H[0]=0
        govde(q,H+np.array([0,0,.004]),egim=90-be,bel=0,boyun=-4); kusak(q,yukari=0,geri=2+10*dip,one=10*(1-dip))
        for s in "LR": basan(q,s,*F[s],DISA,ust=-2)
        return q
    b_=rd(8+110*dip); L_=np.sqrt(LA*LA+LO*LO+2*LA*LO*np.cos(b_)); to=84-4*dip      # kol açısı düzgün artar: düz kol yakınında ani bükülme olmasın
    Wl=T_el(EX,EY); be=coz1(lambda b:no(omuz(kur_(b,to),"L")-Wl)-L_,-6,35,20); d=kur_(be,to)
    for s in "LR": k=k_[s]; el_bas(d,s,EX,EY,[-.06*k,-1,0],un([.72*k,.75,.25]))
    d["_bilgi"]=dict(egim=round(be,1)); return d,{}
