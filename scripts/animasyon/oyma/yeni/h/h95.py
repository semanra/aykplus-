"""95 Overhead Barbell Press: bar köprücükten baş üstüne dik yol; baş geri çekilir, bar geçince öne gelir; üstte kürekler yukarı döner."""
from poz import *
NO,AD=95,"05 Overhead Press"; GEN,DISA=.100,7.; KAM=[36,5,6.0,1.04]; YAN=[90,2,6.0,1.04]; ON=[0,2,6.0,1.04]; ALET=[("bar","bar",dict(pr=.155,px=.56))]; BAR_KG=40
KAS={2:1.,3:1.,7:.65,33:.5,4:.35,16:.25}; EX=.322
from scipy.interpolate import PchipInterpolator as Pc; YOL_=Pc([0,.12,.30,.5,.75,1],[-.128,-.158,-.172,-.140,-.075,-.048])
def poz(u):
    d=yeni(); F={s:ayak(s,GEN,0,DISA) for s in "LR"}; A=F["L"][0]; t=u
    gec_=np.exp(-((t-.30)/.17)**2); z=1.418+t*(2.0785-1.418); y=float(YOL_(t))
    govde(d,[0,A[1]-.020-.010*gec_,HC["L"][2]-.0030],egim=-1*gec_,bel=-3*gec_*1.,boyun=-11*gec_-3*(1-gec(.0,.3,t))+3*gec(.5,1,t)); kusak(d,yukari=-1+27*gec(.15,1.0,t),geri=4*(1-t),one=3*(1-t))
    for s in "LR": basan(d,s,*F[s],DISA,ic=-2)
    b=np.array([0,y,z])
    for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[-k,0,0],[0,.30*(1-t)+.02,1],un([(1.10-.77*gec(0,.25,t))*k,-.75+.43*gec(0,.25,t)+.27*gec(.8,1,t),-1.1+.5*gec(.85,1,t)]))
    return d,{"bar":M4(t=b)}
