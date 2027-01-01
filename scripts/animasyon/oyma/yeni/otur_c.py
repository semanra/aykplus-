"""otur_c.py kafes.npz cikti N(yarım tur adımı) "f değerleri" [son tekrar] : ayaktan dizler yukarıda oturuşa, oradan sol bacak öne (f: 0 -> -1). Sağ yan, sonucun aynasıdır. Çıktı o_<f>.npz"""
import sys,pickle; from beden import *; from otur_d import *
K,cik,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); FS=[float(q) for q in sys.argv[4].split(",")]; SON=int(sys.argv[5]) if len(sys.argv)>5 else 60; os.makedirs(cik,exist_ok=True); B=Beden(K); B.zem=-9; import eller
def el_(c):
    for a,i in B.pay:
        if a[:2]=='el': B.elV[i]=eller.uygula(a[2],B.ids[i],B.V[i],c,yer=True)
def yaz(ad,d): np.savez(f"{cik}/{ad}.npz",Y=B.deri(),x=B.x,xo=B.xo); pickle.dump(d,open(f"{cik}/{ad}.pkl","wb"))
d0=otur(0.); ARA=int(E('ARA',6)); M=int(E("GIR",16))
DV=os.environ.get('DEVAM')   # DEVAM=o_0.00.npz: dizler yukarıdan sürdür
for i in range(1,0 if DV else M+1): t=i/M; el_(t); B.zem=-.15*(1-t)/.4 if t>.6 else -9; d=ara(DIN,d0,t); B.git(kur(d),5)
B.zem=0.
if DV: el_(1.); B.x=np.load(DV)["x"].copy(); B.xo=B.x.copy(); B.heo,B.Yto=B.hedef(kur(d0))
print("dizler yukarıda",B.git(kur(d0),SON,True),flush=True); 
if 0. in FS: yaz("o_0.00",d0)
YON=int(E('YON',-1))   # YON=1: öbür yana (sağ önde)
for i in range(1,N+1):
    f=YON*i/N; d=otur(f); B.git(kur(d),ARA,ARA>8)
    yaz("o_%.3f"%f,d)
    if any(abs(f-q)<.5/N for q in FS): print("f %.2f"%f,B.git(kur(d),SON,True),flush=True); yaz("o_%.2f"%f,d); B.xo=B.x.copy()
