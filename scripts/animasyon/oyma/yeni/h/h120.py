"""120 Reverse Lunge: sağ bacak geri, sol (kameraya yakın) ayak yerinde. Ayak kaldırılıp parmak köküne konur; dipte iki diz ~90, arka diz yerden 3-4 cm."""
from poz import *
NO,AD=120,"03 Reverse Lunge"; GEN,DISA=.095,4.; KAM=[66,6,5.5,.86,.16]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=12
KAS={21:1.,22:1.,23:1.,18:1.,19:.6,26:.5,27:.5,25:.35}
ARKA_Y=1.03      # arka ayağın parmak kökü: başlangıçtaki yerinden geriye adım
from scipy.interpolate import PchipInterpolator as Pc
IN,YA,ZA,EA=.68,.50,.55,12.; TOP_=Pc([0,.18,.68,1],[0,24,58,79])
def poz(u):
    d=yeni(); FL=ayak("L",GEN,0,DISA); AL=FL[0]; a=gec(0,IN,u); b=gec(.16,1,u); top=float(TOP_(u)); kal=.085*np.sin(np.pi*np.clip(u/IN,0,1))**2
    FR=ayak("R",GEN+.014*a,ARKA_Y*a,DISA*(1-a)+2*a,top,z=kal)
    if u<IN: R=FR[1]; FR=(FR[0],R,FR[2]*gec(.25,IN,u))      # havadayken parmaklar gevşek, yere inerken düz
    z0=HC["L"][2]-.0035; zd=.520; h=b; y=AL[1]-.014+(.395+.014-.0)*(YA*a+(1-YA)*b); z=z0+(zd-z0)*(ZA*a+(1-ZA)*h)
    govde(d,[.050*np.sin(np.pi*np.clip(u/.50,0,1))**1.,y,z],egim=7*b+EA*a*(1-b),bel=-2*b,boyun=-4*b); kusak(d,yukari=-3,geri=5)
    basan(d,"L",*FL,DISA,ic=0); basan(d,"R",*FR,DISA*(1-a)+2*a,ic=1)
    A_={}
    for s in "LR": k=k_[s]; kolla(d,s,[.20*k,.02,-1],8,[0,-1,0],[.3*k,1,0]); A_["d"+s]=tutamak(d,s)
    return d,A_
