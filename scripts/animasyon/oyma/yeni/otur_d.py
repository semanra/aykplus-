"""otur_d.py : 90/90 kalça geçişinin iskeleti. otur(f): f=-1 figürün SOL bacağı önde (dizler sola yatık), 0 dizler yukarıda, +1 SAĞ bacak önde.
Topuklar ve eller yerinden kaymaz; bacak, kalça-topuk ekseni çevresinde döner; leğen öndeki bacağa biraz döner ve oraya yaslanır."""
import numpy as np; from kemikler import *; import os
F=lambda a,b:float(os.environ.get(a,b))
TOPX,TOPY=F("TOPX",.345),F("TOPY",-.525); KAY,YAW=F("KAY",.08),rd(F("LYAW",44)); GYAW=F("GYAW",.22); YAT=rd(F("YAT",-20)); HZ=F("HZ",.092); ELX,ELY=F("ELX",.30),F("ELY",.39); YUV=rd(F("YUV",6)); KZ=F("KZ",.062); HEX,HEY=F("HEX",.345),F("HEY",-.508)
TB=np.load('taban.npz'); ALT=lambda a,R:-float((TB[a]@R.T)[:,2].min())   # ayak/el en alçak noktası zemine değsin diye bilek yüksekliği
_yl=dict(np.load(os.environ.get("AYAKYOL","ayakyol.npz"))) if os.path.exists(os.environ.get("AYAKYOL","ayakyol.npz")) else None   # ayağın yuvarlanma payı (ayakyol.py): topuk, yere değen deri kaymayacak kadar yer değiştirir
def pay(s,f):
    if _yl is None: return np.zeros(2)
    u=f if s=="L" else -f; return np.array([np.interp(u,_yl["f"],_yl["L"][:,0])*(1 if s=="L" else -1),np.interp(u,_yl["f"],_yl["L"][:,1])])
bir=lambda t:np.clip(t,0,1)
def otur(f):
    d=dict(DIN); g=-f   # g>0: sol önde
    d["pt"]=np.array([KAY*g,0,HZ+.012*(1-abs(f))*0]); d["pel"]=ex([0,0,YAW*g])@ex([0,YUV*g,0])@ex([YAT,0,0]); by=ex([0,0,-YAW*g*(1-GYAW)]); d["bel"]=lg(ex([YAT,0,0]).T@by@ex([0,-YUV*g*.8,0])@ex([YAT,0,0]))+np.array([rd(7),0,0]); d["boy"]=np.array([rd(7),0,-YAW*g*GYAW*.6])
    for s in "LR":
        k=k_[s]; H=d["pel"]@(HC[s]-PC)+d["pt"]; za=.062; axy=np.array([TOPX*k,TOPY]); TP=np.array([HEX*k,HEY])+pay(s,f)   # TP: topuğun yerdeki sabit noktası; ayak bileği onun çevresinde dolaşır
        for _ in range(14):
          A=np.array([*axy,za]); v=A-H; a=un(v); on=g*k   # on>0: bu bacak önde olur (diz dışa yatar)
          # diz dairesi: kalça-bilek ekseni çevresinde; 0 = yukarı, 90 = dışa
          L=no(v); c=(LU*LU+L*L-LK*LK)/(2*LU*L); m=H+a*LU*c; r=LU*np.sqrt(1-c*c); yu=un(np.array([0,0,1.])-a[2]*a); di=np.cross(yu,a); di=di*np.sign(di[0]*k); q=(m[2]-KZ)/r; son=np.pi/2+np.arcsin(np.clip(q/max(no(yu*[0,0,1]),1e-6),-1,1))
          w=son*np.sign(on)*abs(f) if on!=0 else 0.
          y=np.cos(w)*yu+np.sin(w)*di; 
          bacak(d,s,A,y); T=kur(d); Rt=T["kaval"+s][0]
          # ayak: topuk yerde; kavalla birlikte döner, parmak ucu kavalın önünde kalır
          d["ayk"+s]=ayak_yonu(Rt,s,f*0+w); za=ALT('ay'+s,d['ayk'+s])+.0005; axy=.5*axy+.5*(TP-(d['ayk'+s]@TB['topuk'+s])[:2])
    for s in "LR":
        k=k_[s]; W=np.array([ELX*k,ELY,ALT('el'+s,el_yerde(s))+.0005]); d["kus"+s]=np.array([0,rd(-3)*k,rd(8)*k]); kol(d,s,W,np.array([.25*k,1.,.15]),el_yerde(s))
    return d
def ayak_yonu(Rt,s,w):
    """ayak kavala göre dinlenmedeki dik açıya yakın kalır; dik dururken taban yere basar, yatınca yan yatar"""
    k=k_[s]; fd=un(J("toe2-1."+s)*[1,1,0]-AN[s]*[1,1,0]); dik=un(KC[s]-AN[s]); f=Rt@fd; yat=np.clip(abs(w)/rd(85),0,1); f0=f*[1,1,0]; f0=un(f0); ust=Rt@np.array([0,0,1.]); duz=don2(fd,[0,0,1],f0,[0,0,1]); ser=Rt@ex(np.array([1.,0,0])*rd(F("PARM",22))); return duz@ex(sm(.0,.75,yat)*lg(duz.T@ser))
def el_yerde(s):
    import eller; f,p,n=eller.eksen(s); k=k_[s]; return don2(f,n,un([.55*k,1.,0]),[0,0,-1])   # parmaklar arkaya-dışa, avuç yere
if __name__=="__main__":
    from cop import cop; fs=(-1,-.5,0); cop("g/cop_o.png",[(otur(f),None) for f in fs],o=330)
    for f in fs: a=aci(otur(f)); print("f",f); [print("  ",s,{k:(v.tolist() if hasattr(v,"tolist") else v) for k,v in a[s].items()}) for s in "LR"]
