"""squat_d.py : barlı squat'ın iskeleti. squat(u): u=0 ayakta, 1 en alt. Bar üst sırtta, ayak ortasının üstünde dikey gider."""
import numpy as np; from kemikler import *; import eller
YA=rd(24); AX=.162; FY=rd(8.9); BARR=.014; BARC=np.array([0,.1165,1.566+dz]); GRIP=.405; KAP0,KAP1=rd(4),rd(32); PSI0,PSI1=rd(-3),rd(94.); SIRT=rd(-4); BOY=.55
def bacakli(d,k,ps,u=1.):
    r=np.array([np.sin(YA),-np.cos(YA),0]); A=np.array([AX,0,AN["L"][2]]); Kn=A+LK*un(np.sin(k)*r+np.cos(k)*np.array([0,0,1])-np.array([.11*(1-u)**1.5,0,0])); dx=HC["L"][0]-Kn[0]; q=np.sqrt(LU**2-dx**2); H=Kn+np.array([dx,q*np.sin(ps),q*np.cos(ps)]); return A,Kn,H,r
def el_yon(s,T):   # el: parmaklar yukarı, avuç öne (barı arkadan değil alttan-önden tutar)
    f,p,n=eller.eksen(s); Rg=T["gogus"][0]; yuk=Rg@un([.18*k_[s],.36,1.]); on=Rg@un([.10*k_[s],-1,.55]); return don2(f,n,yuk,on)
def squat(u,kol_=1.):
    k=KAP0+(KAP1-KAP0)*u**.85; ps=PSI0+(PSI1-PSI0)*u; A,Kn,H,r=bacakli(None,k,ps,u); d=dict(DIN); ya=YA-FY; lo,hi=rd(-15),rd(70); hedy=A[1]-.0575*np.cos(YA)
    def yap(e):
        d["pel"]=ex([e,0,0]); d["pt"]=np.array([0,H[1],H[2]]); d["bel"]=np.array([SIRT*u,0,0]); d["boy"]=np.array([-BOY*max(e,0),0,0]); return kur(d)
    bar=lambda T:T["gogus"][0]@BARC+T["gogus"][1]
    for _ in range(40):
        e=.5*(lo+hi); y=bar(yap(e))[1]
        if y>hedy: lo=e
        else: hi=e
    T=yap(e)
    for s in "LR": kk=k_[s]; M=np.array([kk,1,1]); bacak(d,s,A*M,(Kn-.5*(A+H)+np.array([0,-.02*(1-u),0]))*M,ex([0,0,ya*kk]))
    for s in "LR": d["kus"+s]=np.array([rd(-6),0,rd(13)*k_[s]])+np.array([0,rd(-5)*k_[s],0])
    T=kur(d); b=bar(T); Rg=T["gogus"][0]
    for s in "LR":
        Re=el_yon(s,T); f,p,n=eller.eksen(s); B_=b+Rg@np.array([GRIP*k_[s],0,0]); W=B_-Re@(f*eller.BARE[0]+n*eller.BARE[1]); kol(d,s,W,Rg@un([.10*k_[s],.10,-1.]),Re)
    return d,b,np.degrees(e)
if __name__=="__main__":
    for u in(0,.5,1): d,b,e=squat(u); a=aci(d)["L"]; print("u",u,"gövde eğimi",e.round(1),"bar",b.round(3)); print("  ",{k:(v.tolist() if hasattr(v,"tolist") else v) for k,v in a.items()})
