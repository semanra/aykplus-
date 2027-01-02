"""1 Bench Press: ayak tabanı yerde, kalça ve kürekler sehpada; bar alt göğse iner, yukarıda omuz üstüne döner (hafif kavisli yol)."""
from poz import *
NO,AD=1,"21 Bench Press"; SZ=.43; KAM=[58,13,5.6,.50,.16]; YAN=[90,2,5.6,.55,.10]; ON=[0,8,5.6,.55,.1]; AYK=[50,12,2.2,.15,-.45]; ALET=[("bar","bar",{}),("sehpa","sehpa",dict(en=.145,sirt=.82,otur=.36,yuk=SZ))]; BAR_KG=70; KAS={1:1.,7:.6,2:.6}; EX=.415; SEHPA=M4(t=[0,0,SZ]); DUZ=sehpa_yuz(SEHPA,0,.82,.36)
def poz(u):
    d=yeni(); govde(d,[0,-.115,SZ+.118],egim=-91.5,bel=-5,boyun=6); kusak(d,yukari=-4,geri=12+3*u); F={s:ayak(s,.235,-.475,14) for s in "LR"}
    for s in "LR": basan(d,s,*F[s],14,ic=0,ust=1)
    T=kur(d); S=omuz(d,"L"); al=T["gogus"][0]@np.array([0,-.168,1.240])+T["gogus"][1]; L=LA+LO-.0012+.0925; dx=EX-S[0]; us=np.array([0,S[1]-.012,S[2]+np.sqrt(L*L-dx*dx-.012**2)]); b=us*(1-u)+al*u; b[0]=0; b[1]=us[1]+(al[1]-us[1])*(1-(1-u)**1.5)
    for s in "LR": k=k_[s]; kavrat(d,s,b+[EX*k,0,0],[-k,0,0],[0,.0,1.],[.9*k,-.62,-.9])
    return d,{"bar":M4(t=b),"sehpa":SEHPA}
