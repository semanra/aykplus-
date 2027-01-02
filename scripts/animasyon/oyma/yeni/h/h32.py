"""32 Bulgarian Split Squat: arka ayağın üstü sehpada; ön ayak dipte kaval dike yakın kalacak kadar ileride, taban tamamen yerde."""
from poz import *
NO,AD=32,"15 Bulgarian Split Squat"; GEN,DISA=.095,4.; KAM=[64,7,5.5,.80,.22]; YAN=[90,3,5.5,.80,.22]; ON=[0,4,5.5,.80]; SZ=.43; ZB=.02; BY=.80; ALET=[("sehpa","sehpa",dict(en=.145,sirt=.60,otur=.50,yuk=SZ))]; TUTUS="rahat"; KAS={21:1.,22:1.,23:1.,18:1.,19:.6,26:.5,27:.5,25:.35}
SEHPA=M4(ex([0,0,np.pi/2]),[-.10,BY+.02,SZ])      # sehpa enine durur: arka ayağın üstü kenarında
def poz(u):
    d=yeni(); F=ayak("L",GEN,0,DISA); A=F[0]; z0=HC["L"][2]-ZB; zd=.535; z=z0+(zd-z0)*u; y=A[1]+.115+.235*gec(0,1,u)*1.0
    govde(d,[.020*(1-u)+.008,y,z],egim=9+14*u,bel=-2-2*u,boyun=-6-10*u); kusak(d,yukari=-2,geri=4); basan(d,"L",*F,DISA)
    # arka ayak: üstü sehpada, taban yukarı bakar; bilek sehpa kenarının hemen gerisinde
    fd=rd(168); R=ex([fd,0,0])@ex([0,0,rd(HD)*-1*k_["R"]*-1*-1]); ust=float((TB["ayR"]@R.T)[:,2].min()); W=np.array([-.105,BY-.085,SZ-ust+.001]); bacak(d,"R",W,np.array([-.05,-1.,-.25]),R); d["parmakR"]=0.
    for s in "LR": k=k_[s]; S=omuz(d,s); L=np.sqrt(LA*LA+LO*LO+2*LA*LO*np.cos(rd(14))); kol(d,s,S+un([.20*k,-.03,-1])*L,np.array([.3*k,1,0]),don2(*eller.eksen(s)[::2],un([.15*k,-.10,-1]),[-k,0,.0]))
    return d,{"sehpa":SEHPA}
