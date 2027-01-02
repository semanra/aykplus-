"""83 One-Arm Dumbbell Row: sağ diz ve sağ el sehpada, sol ayak yerde tam taban; sırt yere paralel, gövde dönmez, dirsek kalçaya çekilir."""
from poz import *
NO,AD=83,"20 One-Arm Dumbbell Row"; SZ=.40; KAM=[74,7,5.3,.62,-.08]; YAN=[90,2,5.3,.62,-.08]; ON=[0,5,5.0,.62]; ALET=[("dL","dambil",{}),("sehpa","sehpa",dict(en=.145,sirt=.62,otur=.62,yuk=SZ))]; DL_KG=20; TUTUS="kd"; YAVAS="geri"
KAS={(11,1):1.,(10,1):1.,(12,1):.8,(4,1):.55,(5,1):.45,(8,1):.35,(10,-1):.35}; SX=-.10; SEHPA=M4(t=[SX,-.10,SZ])
def poz(u):
    d=yeni(); e=80; F=ayak("L",.265,.40,14); zH=SZ+.053+LU*np.cos(rd(6)); pel=np.array([.005,.235,zH-.004]); govde(d,pel,egim=e,bel=2,boyun=-26); kusak(d,yukari=-2,geri=-6+15*gec(.1,1,u),yan="L"); kusak(d,yukari=-2,geri=-2,yan="R"); basan(d,"L",*F,14,ic=-4)
    H=(lambda T:T["pelvis"][0]@HC["R"]+T["pelvis"][1])(kur(d)); K_=np.array([-.10,H[1]-LU*np.sin(rd(8)),SZ+.053]); R=ex([rd(82),0,0])@ex([0,0,rd(HD)*1.]); W=np.array([-.105,K_[1]+LK*np.cos(rd(1.5)),SZ+.053]); bacak(d,"R",W,np.array([0,-.25,-1.]),R)
    Sr=omuz(d,"R"); el_bas(d,"R",.135,Sr[1]-.035,[.05,-1,0],[-.5,.8,0.],z=SZ)
    S=omuz(d,"L"); w=u; f=np.array([.05,0,-1.]); ust=un((1-gec(0,1,u))*np.array([.07,.03,-1.])+gec(0,1,u)*np.array([.20,.80,-.05])); on=un(np.array([-.02,-.16*w-.02,-1.])); bukul(d,"L",ust,on,[0,-1,0]); return d,{"dL":tutamak(d,"L"),"sehpa":SEHPA}
