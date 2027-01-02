"""30 Hammer Curl: avuçlar hep birbirine bakar; çizimde tek kol kalkıyor, kollar sırayla çalışır."""
from poz import *
NO,AD=30,"07 Hammer Curl"; KAM=[58,5,5.3,.90]; ALET=[("dL","dambil",{}),("dR","dambil",{})]; DL_KG=DR_KG=12; KASLAR=[{(a,k):v for a,v in {5:1.,6:1.,8:.8,9:.8}.items()} for k in(1,-1)]; IKI=True
def kol_(d,s,u):
    k=k_[s]; f=9+117*u; ust=1+6*gec(.6,1,u); bukul(d,s,sagital(ust,.17*k),sagital(f,.10*k*(1-u)+.0*k),[0,-np.cos(rd(f)),np.sin(rd(f))]); return tutamak(d,s)
def poz2(a,b): d=yeni(); dik(d); kusak(d,yukari=-1,geri=3); return d,{"dL":kol_(d,"L",a),"dR":kol_(d,"R",b)}
def poz(u): return poz2(u,u)
