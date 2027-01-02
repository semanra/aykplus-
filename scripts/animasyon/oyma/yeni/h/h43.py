"""43 Dumbbell Shoulder Press (oturarak): dambıl kulak hizasından başlar, dirsek biraz önde; başın üstüne iter, çarpıştırmaz."""
from poz import *
NO,AD=43,"23 Dumbbell Shoulder Press"; SZ,AC=.43,77.; KAM=[34,7,5.9,.84,-.04]; YAN=[90,2,5.9,.84]; ON=[0,4,5.9,.84]; AYK=[50,12,2.2,.15,-.45]; P_=dict(en=.145,sirt=.66,otur=.40,yuk=SZ,acik=AC); ALET=[("dL","dambil",{}),("dR","dambil",{}),("sehpa","sehpa",P_)]; DL_KG=DR_KG=18; KAS={2:1.,3:1.,7:.6,33:.35}; SEHPA=M4(t=[0,0,SZ]); DUZ=sehpa_yuz(SEHPA,AC,.66,.40); YAVAS="geri"
def poz(u):
    d=yeni(); govde(d,[0,-.098,SZ+.108],egim=-(90-AC)+2,bel=-3,boyun=5); kusak(d,yukari=3+23*gec(.1,1,u),geri=5*(1-u)); F={s:ayak(s,.190,-.515,14) for s in "LR"}; A={}
    for s in "LR": basan(d,s,*F[s],14,ic=0,ust=1)
    for s in "LR":
        k=k_[s]; S=omuz(d,s); L=LA+LO-.0055+.0925; us=np.array([.165*k,S[1]-.03,S[2]+np.sqrt(L*L-.04**2-.03**2)]); al=np.array([.375*k,S[1]-.085,S[2]+.170]); B=al*(1-u)+us*u+np.array([.165*k*np.sin(np.pi*u),0,0]); kavrat_db(d,s,B,[-k,-.10*(1-u),0],[0,0,1.],[.85*k,-.45,-1.+.6*u]); A["d"+s]=tutamak(d,s)
    A["sehpa"]=SEHPA; return d,A
