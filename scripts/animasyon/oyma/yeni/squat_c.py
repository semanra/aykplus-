"""squat_c.py kafes.npz cikti_klasoru N(iniş adımı) "u değerleri" [son tekrar] : ayaktan bara, oradan en alta iner; istenen u'larda durur ve tam çözer. Çıktı: s_<u>.npz (kaba deri, düğümler, bar)"""
import numpy as np,sys,os,pickle; from beden import *; from squat_d import *; import eller
K,cik,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); US=[float(q) for q in sys.argv[4].split(",")]; SON=int(sys.argv[5]) if len(sys.argv)>5 else 60; os.makedirs(cik,exist_ok=True); B=Beden(K); B.zem=-9
def el_(c):
    for a,i in B.pay:
        if a[:2]=="el": B.elV[i]=eller.uygula(a[2],B.ids[i],B.V[i],c)
def barla(b): B.barlar=[(b-np.array([1.1,0,0]),b+np.array([1.1,0,0]),BARR)]
def yaz(ad,d,b): Y=B.deri(); np.savez(f"{cik}/{ad}.npz",Y=Y,x=B.x,bar=b,xo=B.xo); pickle.dump(d,open(f"{cik}/{ad}.pkl","wb"))
ARA=int(E('ARA',6)); d0,b0,_=squat(0.); M=14; DV=os.environ.get('DEVAM')
for i in range(1,0 if DV else M+1):
    t=i/M; el_(t); d=ara(DIN,d0,t); B.git(kur(d),5)
B.zem=0.
if DV:   # kayıttan sürdür: DEVAM=dosya.npz,u
    f_,u0=DV.split(','); u0=float(u0); el_(1.); d,b,_=squat(u0); barla(b); B.x=np.load(f_)['x'].copy(); B.xo=B.x.copy(); B.heo,B.Yto=B.hedef(kur(d)); print('sürdürüldü',B.git(kur(d),30,True),flush=True)
else:
    u0=0.; barla(b0); print("bar altında",B.git(kur(d0),SON,True),flush=True); 
    if 0. in US: yaz("s_0.00",d0,b0)
for i in range(1,N+1):
    u=i/N
    if u<=u0+1e-6: continue
    d,b,e=squat(u); barla(b); B.git(kur(d),ARA,ARA>8); yaz('s_%.3f'%u,d,b)
    if any(abs(u-q)<.5/N for q in US): r=B.git(kur(d),SON,True); print("u %.2f"%u,r,flush=True); yaz("s_%.2f"%u,d,b)
