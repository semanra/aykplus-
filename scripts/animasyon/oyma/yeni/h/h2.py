"""2 Incline Dumbbell Press: sehpa 38 derece; dambıllar üst göğsün yanına iner, üstte çarpışmaz."""
from poz import *
NO,AD=2,"22 Incline Dumbbell Press"; SZ,AC=.43,38.; KAM=[36,10,5.5,.68,.10]; YAN=[90,2,5.5,.68,.10]; ON=[0,6,5.5,.68]; AYK=[50,12,2.2,.15,-.40]; P_=dict(en=.145,sirt=.86,otur=.34,yuk=SZ,acik=AC); ALET=[("dL","dambil",{}),("dR","dambil",{}),("sehpa","sehpa",P_)]; DL_KG=DR_KG=22; KAS={1:1.,2:.6,7:.6}; SEHPA=M4(t=[0,0,SZ]); DUZ=sehpa_yuz(SEHPA,AC,.86,.34)
def MASKE(a,S): return np.where(S.no==1,a*(.45+.55*S.sm(1.25,1.37,S.z)),a)      # üst göğüs lifleri daha güçlü
def poz(u):
    d=yeni(); govde(d,[0,-.062,SZ+.108],egim=-(90-AC)-1,bel=-4,boyun=8); kusak(d,yukari=-3+5*(1-u),geri=11+3*u-4*(1-u)); F={s:ayak(s,.235,-.47,16) for s in "LR"}; A={}
    for s in "LR": basan(d,s,*F[s],16,ic=0,ust=1)
    T=kur(d); R=T["gogus"][0]
    for s in "LR":
        k=k_[s]; S=omuz(d,s); L=LA+LO-.0052+.0925; us=np.array([.155*k,S[1]-.01,S[2]+np.sqrt(L*L-(.155-abs(S[0]))**2-1e-4)]); al=R@np.array([.365*k,-.170,1.372])+T["gogus"][1]; t=u; B=us*(1-t)+al*t+np.array([.165*k*np.sin(np.pi*t),0,0]); kavrat_db(d,s,B,[-k,-.12*u,0],[0,0,1.],[.85*k,-.55,-.9]); A["d"+s]=tutamak(d,s)
    A["sehpa"]=SEHPA; return d,A
